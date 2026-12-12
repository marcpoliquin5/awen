"""E-044 opt-in continuous hold: explicit residency, separate from reprogramming.

No default accounting or historical file is modified. This is a linear device
point applied to a declared hypothetical bank, not a physical chip measurement.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import math
from pathlib import Path
import platform
import subprocess
import sys

RULE = "residency_hold_v1"


def find_root() -> Path:
    for p in (Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents):
        if (p / "research/experiments/hold-and-laptop-energy/registration.json").is_file():
            return p
    raise FileNotFoundError("CLI experiment execution requires the recorded repository checkout")


def continuous_hold(*, heaters: int, phase_pi: float, p_pi_mW: float,
                    residence_s: float, positions: int, macs_per_position: int) -> dict:
    """Explicit units. No inferred residence, hardware capacity or average phase."""
    for name, value in (("heaters", heaters), ("positions", positions),
                        ("macs_per_position", macs_per_position)):
        if type(value) is not int or value < (0 if name == "heaters" else 1):
            raise ValueError(name + " must be an integer in its valid domain")
    for value in (phase_pi, p_pi_mW, residence_s):
        if not math.isfinite(value) or value < 0:
            raise ValueError("phase, power and residence must be finite and nonnegative")
    power = heaters * phase_pi * p_pi_mW * 1e-3
    energy = power * residence_s
    result = {"power_W": power, "call_J": energy, "J_per_position": energy / positions,
              "J_per_MAC": energy / (positions * macs_per_position)}
    if not all(math.isfinite(x) for x in result.values()):
        raise ValueError("hold result overflow")
    return result


def augment_envelopes(legacy: dict, hold: dict) -> dict:
    """A new namespace preserves old picks, exclusions and bounds verbatim."""
    result = {"rule": RULE, "continuous_heater_hold": copy.deepcopy(hold),
              "legacy_by_transmitter": copy.deepcopy(legacy), "augmented_by_transmitter": {}}
    for tx, bounds in legacy.items():
        augmented = copy.deepcopy(bounds)
        for corner in ("min", "max"):
            augmented[corner + "_J_per_token"] += hold["J_per_position"]
            augmented[corner + "_J_per_mac"] += hold["J_per_MAC"]
        result["augmented_by_transmitter"][tx] = augmented
    return result


def validate(result: dict) -> list[str]:
    failures = []
    points = result["points"]
    keys = [json.dumps(p["id"], sort_keys=True) for p in points]
    if len(points) != 1620 or len(set(keys)) != 1620:
        failures.append("grid cardinality/uniqueness")
    for i, p in enumerate(points):
        a = p["inputs"]
        if a["heaters"] != a["macs_per_position"] or p["call_MAC"] != a["positions"] * a["macs_per_position"]:
            failures.append(f"count identity {i}")
        # Independent arithmetic, without invoking the production helper.
        joules = a["heaters"] * a["phase_pi"] * (a["p_pi_mW"] / 1000) * a["residence_s"]
        expected = {"call_J": joules, "power_W": a["heaters"] * a["phase_pi"] * a["p_pi_mW"] / 1000,
                    "J_per_position": joules / a["positions"], "J_per_MAC": joules / p["call_MAC"]}
        for key, value in expected.items():
            if not math.isclose(value, p["continuous_heater_hold"][key], rel_tol=1e-12, abs_tol=1e-30):
                failures.append(f"equation {i}/{key}")
        for tx, old in result["baselines"][p["baseline_index"]]["by_transmitter"].items():
            new = p["augmented_by_transmitter"][tx]
            for corner, axis in itertools.product(("min", "max"), ("token", "mac")):
                key = f"{corner}_J_per_{axis}"
                addition = expected["J_per_position" if axis == "token" else "J_per_MAC"]
                if not math.isfinite(new[key]) or new[key] < 0 or not math.isclose(new[key], old[key] + addition, rel_tol=1e-12, abs_tol=1e-30):
                    failures.append(f"bound {i}/{tx}/{key}")
                if joules == 0 and new[key] != old[key]:
                    failures.append(f"zero anchor {i}")
    return failures


def run(root: Path | None = None) -> dict:
    import yaml

    root = find_root() if root is None else root
    folder = root / "research/experiments/hold-and-laptop-energy"
    provenance = json.loads(subprocess.check_output([sys.executable, str(folder / "protocol.py")]))
    assumptions = yaml.safe_load((root / "awen-spec/hardware_assumptions.yaml").read_text())
    power = assumptions["parameters"]["phase_shifter"]["thermo_optic_power_per_pi"]
    if power["unit"] != "mW" or power["source"] != "harris2014":
        raise ValueError("unexpected source/unit")
    baseline = json.loads((root / "awen-models/results/energy-per-mac-width/results.json").read_text())
    selected = [p for p in baseline["points"] if p["d"] in (64, 1024, 8192)
                and p["positions"] in (1, 128, 2048) and p["tile_k"] in (16, 64, 1024)
                and p["adc_rule"] == "host_partial_sums"]
    if len(selected) != 27:
        raise ValueError("registered baseline count")
    return compute_grid(selected, power, provenance)


def compute_grid(selected: list[dict], power: dict, provenance: dict) -> dict:
    """Explicit baseline data; shared arithmetic for the two registered protocols."""
    points = []
    for baseline_index, old in enumerate(selected):
        positions = old["positions"]
        schedules = [{"kind": "fixed_residence", "residence_s": t} for t in (0, 1e-6, 1e-3, 1)]
        schedules += [{"kind": "fixed_rate", "q_positions_per_s": q, "duty": u,
                       "residence_s": positions / (q * u)} for q in (1e3, 1e6, 1e9) for u in (.1, 1)]
        for schedule, phase, corner in itertools.product(schedules, (0, .5), ("low", "typical", "high")):
            inputs = {"heaters": old["call_counts"]["dac_weight"], "phase_pi": phase,
                      "p_pi_mW": power[corner], "residence_s": schedule["residence_s"],
                      "positions": positions, "macs_per_position": old["lowered_macs_per_token"]}
            # The upstream JSON stores exact integral values, occasionally as floats.
            for key in ("heaters", "positions", "macs_per_position"):
                if int(inputs[key]) != inputs[key]:
                    raise ValueError("nonintegral stored count")
                inputs[key] = int(inputs[key])
            identifier = {k: old[k] for k in ("d", "positions", "tile_k", "adc_rule")}
            identifier.update(schedule=schedule, phase_pi=phase, power_corner=corner)
            accounting = augment_envelopes(old["by_transmitter"], continuous_hold(**inputs))
            # Store the unchanged legacy picks/exclusions once per baseline.
            # Augmented fields below inherit all other metadata from that baseline.
            points.append({"id": identifier, "inputs": inputs, "baseline_index": baseline_index,
                           "call_MAC": old["call_counts"]["lowered_macs"], "rule": RULE,
                           "continuous_heater_hold": accounting["continuous_heater_hold"],
                           "augmented_by_transmitter": {tx: {k: v for k, v in bounds.items()
                               if k in ("min_J_per_token", "max_J_per_token", "min_J_per_mac", "max_J_per_mac")}
                               for tx, bounds in accounting["augmented_by_transmitter"].items()}})
    groups = {}
    for p in points:
        i = p["id"]
        if i["schedule"]["kind"] == "fixed_rate":
            s = i["schedule"]
            key = (s["q_positions_per_s"], s["duty"], i["phase_pi"], i["power_corner"])
            groups.setdefault(key, []).append(p["continuous_heater_hold"]["J_per_MAC"])
    p1 = all(all(math.isclose(x, xs[0], rel_tol=1e-12, abs_tol=1e-30) for x in xs) for xs in groups.values())
    prediction_points = [p for p in points if p["id"]["phase_pi"] == .5
                         and p["id"]["power_corner"] == "typical"
                         and p["id"]["schedule"].get("q_positions_per_s") == 1e6
                         and p["id"]["schedule"].get("duty") == 1]
    p2 = all(p["continuous_heater_hold"]["J_per_MAC"] > old["max_J_per_mac"]
             for p in prediction_points for old in selected[p["baseline_index"]]["by_transmitter"].values())
    anchor = continuous_hold(heaters=128 * 127, phase_pi=.5, p_pi_mW=power["typical"],
                             residence_s=1, positions=1, macs_per_position=1)
    result = {"version": "awen.continuous-heater-hold.v1", "rule": RULE,
              "provenance": provenance, "source": power, "environment": {"python": sys.version, "platform": platform.platform()},
              "boundary": "L0 linear estimate over L1 counts; hypothetical all-resident scalar-heater banks; heterogeneous component scenario sums; no physical device or system prediction",
              "equations": "W=H*f*Ppi_mW/1000; J=W*T; J/position=J/P; J/MAC=J/(P*M)",
              "unchanged_transient": "legacy weight_hold retains 66.9 pJ pi-reconfiguration; new T starts after programming/settling",
              "predictions": {"P1": {"kept": p1, "fixed_rate_groups": len(groups)},
                              "P2": {"kept": p2, "baseline_points": len(prediction_points)}},
              "unitary128_anchor": anchor, "baselines": selected,
              "metadata_rule": "Each augmented envelope inherits picks, exclusions and scenario metadata from baselines[baseline_index].by_transmitter; only four bounds are replaced.",
              "points": points}
    result["failures"] = validate(result)
    result["verdict"] = "pass" if not result["failures"] else "fail"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registration", choices=["e044"], required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    result = run()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"verdict": result["verdict"], "points": len(result["points"]), "predictions": result["predictions"]}))
    return int(result["verdict"] != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
