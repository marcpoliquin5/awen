"""System energy per lowered MAC versus model width, core size and reuse (E-040).

    python -m awen_models.width_scaling --registration e040 --out results/energy-per-mac-width/results.json

Run from ``awen-models/``. For every point of the registered grid (width ``d``, accumulation length ``tile_k``,
positions per compiled call ``P``, ADC rule) the per-token conversion counts of the ``llama-width`` family come
from the closed form (the E-024 counting rule, plus the labelled hypothetical ``single_readout`` rule). The
per-token terms come from ``awen_models.energy_accounting.account`` with the E-036 term set and
``scenario_envelope_v1``, called unchanged; the per-MAC division is the E-037 rule. Each envelope end is split
into input, weight and readout count classes (host transfer and memory movement split by the class of the code or
element they carry), and each series in ``d`` gets its width asymptote from the same per-event picks.

Anchors: at ``d = 64`` (the E-020 tiny Llama) and ``host_partial_sums``, the per-token counts and envelopes must
equal the stored E-024 and E-036 results. Capture cross-check: 12 ``torch.compile(backend=awen)`` captures of the
family (needs ``awen_native``, ``torch`` and ``transformers``) must equal the closed form.

Counts are L1 (L0 for ``single_readout``); envelopes are sums of labelled published points within one transmitter
model: not one physical device, not a measurement, not a speedup, savings or crossover figure (D-037, D-038, D-046).
See ``research/experiments/awen-photon-width-scaling/PREREGISTRATION.md``.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import platform
import subprocess
import sys
from math import ceil
from pathlib import Path
from typing import Any, Callable, Mapping, Optional, Sequence

from awen_models import energy_accounting as ea

CURVE = "awen.energy-per-mac-width-curve.v1"
COUNTS_CURVE = "awen.conversions-per-token-curve.v1"
TOTALS_ACCOUNTING = "awen.energy-per-token-accounting.v12"
TOTAL_RULE = ea.TOTAL_RULE_E036
TRANSMITTERS = tuple(ea.TRANSMITTER_MODELS)
WIDTHS = (64, 128, 256, 512, 1024, 2048, 4096, 8192)
TILE_KS = (16, 64, 128, 256, 1024)
POSITIONS = (1, 128, 2048)
ADC_RULES = ("host_partial_sums", "single_readout")
BUNDLED_CAPABILITY = "awen-compiler/capabilities/pace_like_128.json"  # its matrix_core.k bounds the simulated tile
ANCHOR_WIDTH = 64
ANCHOR_TILE_KS = (16, 64, 128)
ANCHOR_POSITIONS = (1, 128)
CAPTURE_WIDTHS = (64, 128, 256)
CAPTURE_TILE_KS = (16, 64)
CAPTURE_POSITIONS = (1, 32)
P1_BOUND = 1.10
REL_TOL = 1e-12
SHARE_TOL = 1e-9
# SHA-256 of the committed blobs this registration pins (PREREGISTRATION.md, Inputs).
REGISTERED_INPUTS = {
    "e040": {"assumptions": "cbe352199cf219c07457e686c3155e28e35cf3f44ef4912a77b4f5a834a0b8c2",
             "counts": "6cec0563175b6c0b5fb07bb068a7eb06338b19a3a7a3f67dd98f869da8432267",
             "totals": "0f78b7a14dc76f870c0ea7d4108053034a12abd0d3b81a23fcd57bee7f7b7e4b"},
}
INPUT_TERMS = ("dac_input", "modulator", "laser", "thermal_stabilization", "control_electronics")
WEIGHT_TERMS = ("dac_weight", "weight_hold")
READOUT_TERMS = ("adc", "optical_detection_floor")
CLASSES = ("input", "weight", "readout")
CLASS_COUNT = {"input": "dac_input", "weight": "dac_weight", "readout": "adc"}
SPLIT_RULE = ("input side: input DAC, modulator or laser, thermal stabilization, control electronics; weight side: "
              "weight DAC, weight hold; readout side: ADC, optical detection floor; host transfer split by the class "
              "of the code it carries (input DAC, weight DAC or ADC code); memory movement split by the class of the "
              "element it moves under the picked placement (input elements, streamed weights, ADC writes)")
DISCLOSURE = ("closed-form counts (L1 under host_partial_sums, L0 under the hypothetical single_readout rule) times "
              "labelled published points; scenario envelopes within one transmitter model; not one physical device; "
              "no accuracy, latency or area; no electronic baseline, crossover, speedup or savings claim")


@functools.lru_cache(maxsize=None)
def bundled_core_k() -> int:
    """``matrix_core.k`` of the bundled ``pace_like_128`` capability; larger ``tile_k`` are hypothetical core sizes."""
    try:
        assumptions = ea.find_assumptions(Path(__file__).resolve().parent)
    except FileNotFoundError:
        # A wheel lives outside the checkout; the documented commands run from the repository.
        assumptions = ea.find_assumptions()
    root = assumptions.parents[1]
    return int(json.loads((root / BUNDLED_CAPABILITY).read_text(encoding="utf-8"))["matrix_core"]["k"])


def family_config(d: int) -> dict[str, int]:
    """``llama-width``: the E-020 tiny Llama shape scaled with width ``d`` (``d = 64`` is ``TINY_LLAMA``)."""
    if d < 32 or d % 32:
        raise ValueError("d must be a positive multiple of 32")
    return {"vocab_size": 256, "hidden_size": d, "intermediate_size": 2 * d, "num_hidden_layers": 2,
            "num_attention_heads": d // 16, "num_key_value_heads": d // 32, "max_position_embeddings": 128,
            "tie_word_embeddings": False}


def projections(config: Mapping[str, int]) -> list[tuple[int, int]]:
    """``(inner, outputs)`` per lowered projection; the same rule as ``awen.conversions_curve.projections``."""
    hidden, mlp = config["hidden_size"], config["intermediate_size"]
    head_dim = config.get("head_dim", hidden // config["num_attention_heads"])
    q, kv = config["num_attention_heads"] * head_dim, config["num_key_value_heads"] * head_dim
    layer = [(hidden, q), (hidden, kv), (hidden, kv), (q, hidden), (hidden, mlp), (hidden, mlp), (mlp, hidden)]
    return layer * config["num_hidden_layers"] + [(hidden, config["vocab_size"])]


def call_counts(d: int, tile_k: int, positions: int, adc_rule: str = "host_partial_sums") -> dict[str, int]:
    """Closed-form totals for one compiled call over ``positions`` tokens."""
    shapes = projections(family_config(d))
    if adc_rule == "host_partial_sums":
        adc = sum(positions * outputs * ceil(inner / tile_k) for inner, outputs in shapes)
    elif adc_rule == "single_readout":
        adc = sum(positions * outputs for _, outputs in shapes)
    else:
        raise ValueError(f"unknown ADC rule {adc_rule!r}")
    return {"dac_input": sum(positions * inner for inner, _ in shapes),
            "dac_weight": sum(inner * outputs for inner, outputs in shapes), "adc": adc,
            "lowered_macs": sum(positions * inner * outputs for inner, outputs in shapes)}


def per_token_counts(counts: Mapping[str, int], positions: int) -> dict[str, float]:
    """Per-token counts exactly as E-024 stores them (call totals divided by ``P``)."""
    per = {key: counts[key] / positions for key in ("dac_input", "dac_weight", "adc")}
    per["total"] = sum(per.values())
    return per


def _choice_joules(row: Mapping[str, Any], pick: Mapping[str, Any]) -> float:
    for candidate, joules in ea._term_choices(row):
        if candidate == dict(pick):
            return joules
    raise KeyError(f"{row['term']}: pick {dict(pick)} is not one of its choices")


def decompose(rows: Sequence[Mapping[str, Any]], picks: Mapping[str, Any],
              per_token: Mapping[str, float]) -> dict[str, Any]:
    """Per-event energies (J per conversion of each class) for one envelope end, from its picks."""
    by_term = {row["term"]: row for row in rows}
    joules = {term: _choice_joules(by_term[term], pick) for term, pick in picks.items()}
    codes = sum(per_token[CLASS_COUNT[c]] for c in CLASSES)
    host_per_code = joules["host_transfer"] / codes
    placement = picks["memory_movement"]["placement"]
    reads, writes = ea.MEMORY_PLACEMENTS[placement]
    elements = sum(per_token[k] for k in reads) + sum(per_token[k] for k in writes)
    memory_per_element = joules["memory_movement"] / elements
    moved = set(reads) | set(writes)
    own = {"input": sum(joules.get(t, 0.0) for t in INPUT_TERMS),
           "weight": sum(joules.get(t, 0.0) for t in WEIGHT_TERMS),
           "readout": sum(joules.get(t, 0.0) for t in READOUT_TERMS)}
    per_event = {c: own[c] / per_token[CLASS_COUNT[c]] + host_per_code
                 + (memory_per_element if CLASS_COUNT[c] in moved else 0.0) for c in CLASSES}
    return {"memory_placement": placement, "host_J_per_code": host_per_code,
            "memory_J_per_element": memory_per_element, "J_per_event": per_event}


def asymptote(per_event: Mapping[str, float], tile_k: int, positions: int, adc_rule: str) -> float:
    """Limit of J per lowered MAC as ``d`` grows with the family's shape ratios fixed."""
    weight = per_event["weight"] / positions
    return weight + (per_event["readout"] / tile_k if adc_rule == "host_partial_sums" else 0.0)


def _close(a: float, b: float, tol: float = REL_TOL) -> bool:
    return abs(a - b) <= tol * max(abs(a), abs(b))


def point(doc: Mapping[str, Any], d: int, tile_k: int, positions: int, adc_rule: str) -> dict[str, Any]:
    counts = call_counts(d, tile_k, positions, adc_rule)
    per_token = per_token_counts(counts, positions)
    macs = counts["lowered_macs"] // positions
    acc = ea.account(doc, {"arch": f"llama-width-d{d}", "tile_k": tile_k, "positions": positions,
                           "per_token": per_token}, ea.TERMS_E036, total_rule=TOTAL_RULE)
    out: dict[str, Any] = {
        "d": d, "tile_k": tile_k, "positions": positions, "adc_rule": adc_rule,
        "count_level": "L1 (simulator rule)" if adc_rule == "host_partial_sums"
        else "L0 (hypothetical device counting rule, not simulated)",
        "tile_k_label": "within the bundled pace_like_128 capability" if tile_k <= bundled_core_k()
        else "hypothetical core size (exceeds the bundled pace_like_128 capability)",
        "call_counts": counts, "per_token_counts": per_token, "lowered_macs_per_token": macs,
        "conversions_per_mac": {c: per_token[CLASS_COUNT[c]] / macs for c in CLASSES},
        "not_sourced": acc["not_sourced"], "by_transmitter": {}}
    total = acc["total_J"]
    if not isinstance(total, Mapping):
        return out
    for name in TRANSMITTERS:
        env = total["by_transmitter"][name]
        row = {"excluded_terms": list(env["excluded_terms"]), "n_scenarios": env["n_scenarios"],
               "min_J_per_token": env["min_J"], "max_J_per_token": env["max_J"],
               "min_J_per_mac": env["min_J"] / macs, "max_J_per_mac": env["max_J"] / macs,
               "min_picks": env["min_picks"], "max_picks": env["max_picks"], "ends": {}}
        for end in ("min", "max"):
            parts = decompose(acc["terms"], env[f"{end}_picks"], per_token)
            env_total = env[f"{end}_J"]
            class_j = {c: parts["J_per_event"][c] * per_token[CLASS_COUNT[c]] for c in CLASSES}
            row["ends"][end] = {**parts, "J_per_mac_by_class": {c: v / macs for c, v in class_j.items()},
                                "share_by_class": {c: v / env_total for c, v in class_j.items()}}
        out["by_transmitter"][name] = row
    floor = next(r for r in acc["terms"] if r["term"] == "optical_detection_floor")
    out["optical_detection_floor_J_per_mac"] = {
        "caveat": "optics only, a lower bound on optical energy; a component, not a system figure",
        "by_effective_bits": {bits: v["per_token_J"] / macs for bits, v in floor["values"].items()}}
    return out


def check_point(p: Mapping[str, Any]) -> list[str]:
    failures = []
    if p["not_sourced"]:
        failures.append(f"terms not sourced: {p['not_sourced']}")
        return failures
    if set(p["by_transmitter"]) != set(TRANSMITTERS):
        failures.append("transmitter models are not the registered two")
    floor_max = max(p["optical_detection_floor_J_per_mac"]["by_effective_bits"].values())
    macs = p["lowered_macs_per_token"]
    for name, env in p["by_transmitter"].items():
        lo, hi = env["min_J_per_mac"], env["max_J_per_mac"]
        if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo <= hi):
            failures.append(f"{name}: per-MAC bounds are not finite with 0 < min <= max")
        if env["n_scenarios"] < 1:
            failures.append(f"{name}: no scenarios")
        if not (_close(lo * macs, env["min_J_per_token"]) and _close(hi * macs, env["max_J_per_token"])):
            failures.append(f"{name}: per-MAC bounds do not recompute the per-token bounds")
        for end, data in env["ends"].items():
            if abs(sum(data["share_by_class"].values()) - 1.0) > SHARE_TOL:
                failures.append(f"{name}/{end}: class shares do not sum to 1")
        if floor_max > hi:
            failures.append(f"{name}: optical detection floor exceeds the system envelope")
    return failures


def series(points: Sequence[Mapping[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    """Width asymptote per (tile_k, P, ADC rule, transmitter, end), from the picks at the largest width."""
    out, failures = [], []
    groups: dict[tuple, dict[int, Mapping[str, Any]]] = {}
    for p in points:
        groups.setdefault((p["tile_k"], p["positions"], p["adc_rule"]), {})[p["d"]] = p
    for (tile_k, positions, rule), by_d in sorted(groups.items()):
        top = by_d[max(by_d)]
        for name in TRANSMITTERS:
            if name not in top["by_transmitter"]:
                continue
            for end in ("min", "max"):
                per_event = top["by_transmitter"][name]["ends"][end]["J_per_event"]
                limit = asymptote(per_event, tile_k, positions, rule)
                value = top["by_transmitter"][name][f"{end}_J_per_mac"]
                same_picks = all(by_d[d]["by_transmitter"][name][f"{end}_picks"]
                                 == top["by_transmitter"][name][f"{end}_picks"] for d in by_d)
                row = {"tile_k": tile_k, "positions": positions, "adc_rule": rule, "transmitter": name, "end": end,
                       "picks_from_d": max(by_d), "picks_identical_across_d": same_picks,
                       "J_per_event": dict(per_event), "asymptote_J_per_mac": limit,
                       "J_per_mac_by_d": {str(d): by_d[d]["by_transmitter"][name][f"{end}_J_per_mac"]
                                          for d in sorted(by_d)},
                       "ratio_largest_d_to_asymptote": value / limit if limit > 0 else None}
                if not (limit > 0 and math.isfinite(limit)):
                    failures.append(f"tile{tile_k}/P{positions}/{rule}/{name}/{end}: asymptote not positive")
                elif not _close(asymptote(row["J_per_event"], tile_k, positions, rule), limit):
                    failures.append(f"tile{tile_k}/P{positions}/{rule}/{name}/{end}: asymptote does not recompute")
                out.append(row)
    return out, failures


def prediction_p1(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    cases = [r for r in rows if r["adc_rule"] == "host_partial_sums"]
    worst = max((r["ratio_largest_d_to_asymptote"] for r in cases), default=None)
    above = [f"tile{r['tile_k']}/P{r['positions']}/{r['transmitter']}/{r['end']}"
             for r in cases if r["ratio_largest_d_to_asymptote"] > P1_BOUND]
    return {"statement": ("under host_partial_sums, every d=8192 energy per MAC lies within 10% above its width "
                          "asymptote (all tile_k, P, transmitters and envelope ends)"),
            "bound": P1_BOUND, "cases": len(cases), "max_ratio": worst, "cases_above_bound": above,
            "outcome": "kept" if cases and not above else "not kept",
            "note": "a prediction about the accounting's structure, not a device; the verdict does not depend on it"}


def anchors(points: Sequence[Mapping[str, Any]], counts: Mapping[str, Any], totals: Mapping[str, Any]) -> list[str]:
    """``d = 64``, ``host_partial_sums``: per-token counts equal E-024, envelopes equal E-036 (tiny Llama points)."""
    failures = []
    stored_counts = {(p["tile_k"], p["positions"]): p for p in counts["points"] if p["arch"] == "llama"}
    stored_totals = {(p["tile_k"], p["positions"]): p for p in totals["points"] if p["arch"] == "llama"}
    ours = {(p["tile_k"], p["positions"]): p for p in points
            if p["d"] == ANCHOR_WIDTH and p["adc_rule"] == "host_partial_sums"}
    for key in [(t, n) for t in ANCHOR_TILE_KS for n in ANCHOR_POSITIONS]:
        label = f"anchor tile{key[0]}/P{key[1]}"
        if key not in ours or key not in stored_counts or key not in stored_totals:
            failures.append(f"{label}: point missing")
            continue
        if ours[key]["per_token_counts"] != stored_counts[key]["per_token"]:
            failures.append(f"{label}: per-token counts differ from E-024")
        env = stored_totals[key]["total_J"]["by_transmitter"]
        for name in TRANSMITTERS:
            got = ours[key]["by_transmitter"].get(name)
            if got is None or not (_close(got["min_J_per_token"], env[name]["min_J"])
                                   and _close(got["max_J_per_token"], env[name]["max_J"])):
                failures.append(f"{label}/{name}: envelope differs from E-036")
    return failures


def native_capture(d: int, tile_k: int, positions: int) -> dict[str, int]:
    """Counts from one ``torch.compile(backend=awen)`` capture of the family under the ideal contract."""
    import awen_native
    from awen.compile_llama import build

    payload = build(positions=positions, noise=awen_native.ideal_contract(), arch="llama", tile_k=tile_k,
                    overrides=family_config(d))
    report = payload["compile"]
    conv = report["conversions"]
    return {"dac_input": conv["dac_input"], "dac_weight": conv["dac_weight"], "adc": conv["adc"],
            "lowered_macs": report["counts"]["lowered_macs"]}


def captures(capture: Callable[[int, int, int], Mapping[str, int]]) -> tuple[list[dict[str, Any]], list[str]]:
    rows, failures = [], []
    for d in CAPTURE_WIDTHS:
        for tile_k in CAPTURE_TILE_KS:
            for positions in CAPTURE_POSITIONS:
                expected = call_counts(d, tile_k, positions)
                try:
                    got = dict(capture(d, tile_k, positions))
                except Exception as exc:  # report, never skip: the verdict needs all 12
                    failures.append(f"capture d{d}/tile{tile_k}/P{positions}: {type(exc).__name__}: {exc}")
                    continue
                match = got == expected
                rows.append({"d": d, "tile_k": tile_k, "positions": positions, "report_counts": got,
                             "closed_form": expected, "matches_closed_form": match})
                if not match:
                    failures.append(f"capture d{d}/tile{tile_k}/P{positions}: report counts differ from closed form")
    return rows, failures


def environment() -> dict[str, Any]:
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    return {"python": sys.version.split()[0], "platform": platform.platform(), "commit": commit}


def run(doc: Mapping[str, Any], counts: Mapping[str, Any], totals: Mapping[str, Any], registration: str = "e040",
        input_sha256: Optional[Mapping[str, str]] = None,
        capture: Optional[Callable[[int, int, int], Mapping[str, int]]] = native_capture,
        widths: Sequence[int] = WIDTHS, tile_ks: Sequence[int] = TILE_KS, positions: Sequence[int] = POSITIONS,
        adc_rules: Sequence[str] = ADC_RULES) -> dict[str, Any]:
    failures: dict[str, list[str]] = {}
    inputs = []
    if counts.get("curve") != COUNTS_CURVE or counts.get("verdict") != "pass":
        inputs.append(f"counts are not a passing {COUNTS_CURVE} result")
    if totals.get("accounting") != TOTALS_ACCOUNTING or totals.get("verdict") != "pass":
        inputs.append(f"totals are not a passing {TOTALS_ACCOUNTING} result")
    if input_sha256 is not None and dict(input_sha256) != REGISTERED_INPUTS[registration]:
        inputs.append("input SHA-256 differs from the registered inputs")
    if inputs:
        failures["inputs"] = inputs
    points = [point(doc, d, t, n, r) for r in adc_rules for t in tile_ks for n in positions for d in widths]
    expected_n = len(widths) * len(tile_ks) * len(positions) * len(adc_rules)
    if len(points) != expected_n:
        failures["grid"] = [f"{len(points)} points, expected {expected_n}"]
    for p in points:
        if found := check_point(p):
            failures[f"d{p['d']}/tile{p['tile_k']}/P{p['positions']}/{p['adc_rule']}"] = found
    rows, series_failures = series(points)
    if series_failures:
        failures["asymptotes"] = series_failures
    if anchor_failures := anchors(points, counts, totals):
        failures["anchors"] = anchor_failures
    capture_rows: list[dict[str, Any]] = []
    if capture is None:
        failures["captures"] = ["capture cross-check not run"]
    else:
        capture_rows, capture_failures = captures(capture)
        if capture_failures:
            failures["captures"] = capture_failures
    return {"curve": CURVE, "registration": registration, "evidence_level": "L1 (L0 for single_readout)",
            "unit": "J per lowered MAC", "disclosure": DISCLOSURE, "split_rule": SPLIT_RULE,
            "family": "llama-width (E-020 tiny Llama shape scaled with d; attention cores, norms and embeddings on "
                      "the host, not counted)",
            "accounting": TOTALS_ACCOUNTING, "total_rule": TOTAL_RULE, "assumption_set": doc.get("version"),
            "input_sha256": dict(input_sha256) if input_sha256 is not None else None,
            "grid": {"d": list(widths), "tile_k": list(tile_ks), "positions": list(positions),
                     "adc_rules": list(adc_rules)},
            "claims": "none: per-MAC scenario envelopes, class shares and width asymptotes; no device, baseline, "
                      "crossover, speedup or savings figure",
            "verdict": "fail" if failures else "pass", "failures": failures,
            "prediction_p1": prediction_p1(rows), "asymptotes": rows, "captures": capture_rows,
            "environment": environment(), "points": points}


def main(argv: list[str] | None = None) -> int:
    import yaml  # pyyaml, see the `test` / `assumptions` extras

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registration", choices=sorted(REGISTERED_INPUTS), default="e040")
    parser.add_argument("--assumptions", default=None, help="path to awen-spec/hardware_assumptions.yaml")
    parser.add_argument("--counts", default="results/conversions-per-token/results.json", help="stored E-024 result")
    parser.add_argument("--totals", default="results/energy-per-token-total/results.json", help="stored E-036 result")
    parser.add_argument("--out", help="write the JSON result here (default: stdout)")
    args = parser.parse_args(argv)
    paths = {"assumptions": Path(args.assumptions or ea.find_assumptions()), "counts": Path(args.counts),
             "totals": Path(args.totals)}
    raw = {name: path.read_bytes() for name, path in paths.items()}
    sha = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
    result = run(yaml.safe_load(raw["assumptions"]), json.loads(raw["counts"]), json.loads(raw["totals"]),
                 args.registration, input_sha256=sha)
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
        print(f"{hashlib.sha256(text.encode('utf-8')).hexdigest()}  {args.out}  verdict={result['verdict']}",
              file=sys.stderr)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
