"""E-046: direct recomputation after the Harris2014 mW*us conversion correction."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess

from . import heater_hold as hold
from . import width_scaling as width

REGISTRATION_COMMIT = "d83afe0e9cc8ffd26c1b189d5c3d626489f90b2e"


def provenance(root: Path) -> dict:
    folder = root / "research/experiments/hold-and-laptop-energy"
    registration = json.loads((folder / "e046-registration.json").read_text(encoding="utf-8"))
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])
    paths = [p["path"] for p in registration["pins"]]
    code = ["awen-models/awen_models/corrected_heater_hold.py", "awen-models/awen_models/heater_hold.py",
            "awen-models/tests/test_corrected_heater_hold.py", "awen-models/tests/test_heater_hold.py",
            "research/experiments/hold-and-laptop-energy/plot_results.py"]
    for pin in registration["pins"]:
        if hashlib.sha256(git("show", "HEAD:" + pin["path"])).hexdigest() != pin["sha256"]:
            raise ValueError("registered input mismatch: " + pin["path"])
    if git("status", "--porcelain", "--", *(paths + code)).strip():
        raise ValueError("registered source must be committed and clean")
    return {"implementation_commit": git("rev-parse", "HEAD").decode().strip(),
            "registration_commit": REGISTRATION_COMMIT, "pins": registration["pins"],
            "new_code_sha256": {p: hashlib.sha256(git("show", "HEAD:" + p)).hexdigest() for p in code}}


def correction_failures(original: list[dict], corrected: list[dict], *, old_pJ: float, new_pJ: float) -> list[str]:
    """Independent old-plus-delta anchor; production baselines use the engine."""
    failures = []
    if len(original) != len(corrected):
        return ["baseline count mismatch"]
    for i, (old, new) in enumerate(zip(original, corrected, strict=True)):
        for key in ("d", "positions", "tile_k", "adc_rule", "call_counts", "per_token_counts", "lowered_macs_per_token"):
            if old[key] != new[key]:
                failures.append(f"baseline identity/count mismatch {i}/{key}")
        delta_token = (new_pJ - old_pJ) * 1e-12 * old["call_counts"]["dac_weight"] / old["positions"]
        delta_mac = delta_token / old["lowered_macs_per_token"]
        for tx in old["by_transmitter"]:
            for corner, axis in itertools.product(("min", "max"), ("token", "mac")):
                key = f"{corner}_J_per_{axis}"
                expected = old["by_transmitter"][tx][key] + (delta_token if axis == "token" else delta_mac)
                if not math.isclose(new["by_transmitter"][tx][key], expected, rel_tol=1e-12, abs_tol=1e-30):
                    failures.append(f"unit correction anchor {i}/{tx}/{key}")
    return failures


def validate(result: dict) -> list[str]:
    failures = hold.validate(result)
    original, corrected = result["historical_baselines"], result["baselines"]
    identities = {(p["d"], p["positions"], p["tile_k"], p["adc_rule"]) for p in corrected}
    if len(original) != 27 or len(corrected) != 27 or len(identities) != 27:
        failures.append("27 unique baselines required")
    failures += correction_failures(original, corrected, old_pJ=66.9, new_pJ=66900.)
    return failures


def run(root: Path | None = None) -> dict:
    import torch
    import yaml

    root = hold.find_root() if root is None else root
    proof = provenance(root)
    doc = yaml.safe_load((root / "awen-spec/hardware_assumptions.yaml").read_text(encoding="utf-8"))
    power = doc["parameters"]["phase_shifter"]["thermo_optic_power_per_pi"]
    published = doc["parameters"]["phase_shifter"]["published_designs"]
    if power["unit"] != "mW" or power["source"] != "harris2014" or published["unit"] != "pJ" or published["points"][0]["energy_per_pi_pJ"] != 66900.:
        raise ValueError("wrong corrected source/unit")
    old = json.loads((root / "awen-models/results/energy-per-mac-width/results.json").read_text(encoding="utf-8"))
    selected = [p for p in old["points"] if p["d"] in (64, 1024, 8192) and p["positions"] in (1, 128, 2048)
                and p["tile_k"] in (16, 64, 1024) and p["adc_rule"] == "host_partial_sums"]
    # Recompute the envelopes from the original accounting engine, not the delta.
    corrected = [width.point(doc, p["d"], p["tile_k"], p["positions"], p["adc_rule"]) for p in selected]
    result = hold.compute_grid(corrected, power, proof)
    result.update(version="awen.corrected-continuous-heater-hold.v1", historical_baselines=selected,
                  source_correction="Harris2014 Table I 66.9 mW*us = 66.9 nJ = 66900 pJ; old 66.9 pJ input is retained only in historical_baselines",
                  unchanged_transient="corrected 66900 pJ pi-reconfiguration is separate from steady holding after programming/settling")
    result["environment"]["torch"] = torch.__version__
    result["predictions"]["P2"]["failures"] = []
    for p in result["points"]:
        i = p["id"]
        if i["phase_pi"] == .5 and i["power_corner"] == "typical" and i["schedule"].get("q_positions_per_s") == 1e6 and i["schedule"].get("duty") == 1:
            for tx, baseline in corrected[p["baseline_index"]]["by_transmitter"].items():
                if p["continuous_heater_hold"]["J_per_MAC"] <= baseline["max_J_per_mac"]:
                    result["predictions"]["P2"]["failures"].append({"id": i, "transmitter": tx,
                        "hold_J_per_MAC": p["continuous_heater_hold"]["J_per_MAC"], "corrected_upper_J_per_MAC": baseline["max_J_per_mac"]})
    anchor_failures = correction_failures(selected, corrected, old_pJ=66.9, new_pJ=66900.)
    result["predictions"]["P3"] = {"kept": not anchor_failures, "failures": anchor_failures}
    result["failures"] = validate(result)
    result["verdict"] = "pass" if not result["failures"] else "fail"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registration", choices=["e046"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.out.exists():
        raise ValueError("fresh output directory required; preserve prior runs")
    result = run()
    args.out.mkdir(parents=True)
    (args.out / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"], "points": len(result["points"]),
                      "predictions": {k: v["kept"] for k, v in result["predictions"].items()}}))
    return int(result["verdict"] != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
