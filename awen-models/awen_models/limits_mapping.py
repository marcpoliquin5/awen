"""E-050: optical power limit and per-sample phase noise from stored device values (L0 closed form).

Registered in research/experiments/limits-mapping-rules/PREREGISTRATION.md (D-066):

* R4a - waveguide TPA limit: P = alpha_lin * A_eff / beta, alpha_lin [1/m] = loss_dB_per_cm * 100 / (10 log10 e).
* R4b - detector-saturation limit: P = P_sat * N_out * 10^(IL/10).
* device limit = min(R4a, R4b).
* R5 - per-sample phase noise: sigma_rw * sqrt(T).

Inputs are read at the registered commit with ``git show`` and hashed. L0; no device or hardware claim.

Usage (from awen-models/): python -m awen_models.limits_mapping --registration e050 --out results/limits-mapping/results.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, Callable, Mapping

import yaml

from .noise_mapping import _block, _number, environment, git_show

SCHEMA = "awen.limits-mapping-rules.v1"
REGISTERED_REV = {"e050": "d633f286c6652700156fb5d92bd98763d9cbd3b0"}
INPUTS = {
    "assumptions": "awen-spec/hardware_assumptions.yaml",
    "inventory": "awen-spec/hardcoded_device_defaults.yaml",
    "hal": "awen-runtime/src/hal_v0.rs",
    "capability": "awen-compiler/src/capability.rs",
}
REGISTERED_INPUTS = {
    "e050": {
        "assumptions": "782c38b38cfa858464d840a9eefe353c2615720a0337a85c9cae55afa162edf6",
        "inventory": "b016d565d1f23713cd27e7bc85df2a9c9cf2bb14a81741512a572964f5c64a46",
        "hal": "08e81a3e950e9ac7bb05decbe691cdc50a02cad6b1fef70fa581e6a56f3d0cb6",
        "capability": "d60ff9a27e69e249fe73959afd26055a84622259a9bf16d5b555bf1555744d68",
    }
}
N_OUT = 64
COUPLING_DB = 2.5
SAMPLE_PERIODS_S = (1e-9, 5e-11)  # PACE 1 GHz clock; the descriptor's own 20 GS/s
CENTRAL_PERIOD_S = 5e-11
CENTRAL_RATE = 0.25
EXPECTED_DEFAULTS = {"hal.power_handling_mw": 50.0, "hal.max_sustained_power_mw": 50.0,
                     "descriptor.phase_noise_radians": 1e-5}
INVENTORY_KEYS = {
    "hal.power_handling_mw": ("rt_hal_v0_device_capabilities_default", "power_handling_mw"),
    "hal.max_sustained_power_mw": ("rt_hal_v0_device_capabilities_default", "max_sustained_power_mw"),
    "descriptor.phase_noise_radians": ("pace_like_128_descriptor", "phase_noise_radians"),
}


def node(doc: Mapping[str, Any], dotted: str) -> Mapping[str, Any]:
    n: Any = doc["parameters"]
    for part in dotted.split("."):
        n = n[part]
    return n


def tpa_limit_w(loss_db_per_cm: float, area_um2: float, beta_cm_per_gw: float) -> float:
    alpha = loss_db_per_cm * 100.0 / (10.0 * math.log10(math.e))
    return alpha * area_um2 * 1e-12 / (beta_cm_per_gw * 1e-11)


def detector_limit_w(p_sat_mw: float, n_out: int, loss_db: float) -> float:
    return p_sat_mw * 1e-3 * n_out * 10.0 ** (loss_db / 10.0)


def compute(doc: Mapping[str, Any]) -> dict[str, Any]:
    loss = node(doc, "waveguide.strip_propagation_loss")["typical"]
    area = node(doc, "waveguide.strip_effective_area")["typical"]
    tpa = node(doc, "waveguide.strip_tpa_coefficient")
    p_sat = node(doc, "photodetector.saturation_power")["typical"]
    il = node(doc, "system.end_to_end_optical_loss")["typical"]
    rates = [float(p["sigma_rad_per_sqrt_s"]) for p in node(doc, "drift.published_designs")["points"]]
    values = []
    r4a = {c: tpa_limit_w(loss, area, tpa[c]) for c in ("low", "typical", "high")}
    for c, v in r4a.items():
        values.append({"rule": "R4a", "tpa_corner": c, "beta_cm_per_gw": tpa[c], "value_w": v})
    r4b = {l: detector_limit_w(p_sat, N_OUT, l) for l in (il - COUPLING_DB, il)}
    for l, v in r4b.items():
        values.append({"rule": "R4b", "loss_db": l, "value_w": v})
    for c, a in r4a.items():
        for l, b in r4b.items():
            values.append({"rule": "device_limit", "tpa_corner": c, "loss_db": l, "value_w": min(a, b),
                           "limited_by": "waveguide_tpa" if a <= b else "detector_saturation"})
    r5 = {}
    for rate in sorted(set(rates)):
        for t in SAMPLE_PERIODS_S:
            r5[(rate, t)] = rate * math.sqrt(t)
            values.append({"rule": "R5", "sigma_rw_rad_per_sqrt_s": rate, "sample_period_s": t, "value_rad": r5[(rate, t)]})
    if (CENTRAL_RATE, CENTRAL_PERIOD_S) not in r5:
        raise ValueError(f"registered central random-walk rate {CENTRAL_RATE} is not among the stored rates {rates}")
    central = {
        "hal.power_handling_mw": min(r4a["typical"], r4b[il]) * 1e3,
        "hal.max_sustained_power_mw": min(r4a["typical"], r4b[il]) * 1e3,
        "descriptor.phase_noise_radians": r5[(CENTRAL_RATE, CENTRAL_PERIOD_S)],
    }
    return {"values": values, "r4a": r4a, "r4b": r4b, "r5": r5, "central": central}


def predictions(res: Mapping[str, Any], defaults: Mapping[str, float]) -> dict[str, dict[str, bool]]:
    r4a, r4b, r5 = res["r4a"], res["r4b"], res["r5"]
    p1 = abs(r4a["typical"] * 1e3 - 236.4) <= 0.1 and all(220.0 <= v * 1e3 <= 255.0 for v in r4a.values())
    p2 = all(b > a for a in r4a.values() for b in r4b.values())
    limits = [v["value_w"] for v in res["values"] if v["rule"] == "device_limit"]
    p3 = all(defaults["hal.power_handling_mw"] < v * 1e3 and defaults["hal.max_sustained_power_mw"] < v * 1e3 for v in limits)
    p4 = all(1.0e-6 <= v <= 8.0e-6 and v < defaults["descriptor.phase_noise_radians"] for v in r5.values())
    return {"P1": {"kept": p1}, "P2": {"kept": p2}, "P3": {"kept": p3}, "P4": {"kept": p4}}


def code_defaults(hal_rs: str, capability_rs: str) -> dict[str, float]:
    hal = _block(hal_rs, "impl Default for DeviceCapabilities")
    descriptor = _block(capability_rs, "pub fn pace_like_128")
    return {"hal.power_handling_mw": _number(hal, "power_handling_mw"),
            "hal.max_sustained_power_mw": _number(hal, "max_sustained_power_mw"),
            "descriptor.phase_noise_radians": _number(descriptor, "phase_noise_radians")}


def run(registration: str = "e050", reader: Callable[[str, str], bytes] = git_show) -> dict[str, Any]:
    rev = REGISTERED_REV[registration]
    raw = {name: reader(rev, path) for name, path in INPUTS.items()}
    sha = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
    failures: list[dict[str, Any]] = []
    if sha != REGISTERED_INPUTS[registration]:
        failures.append({"check": "inputs", "got": sha, "pinned": REGISTERED_INPUTS[registration]})
    doc = yaml.safe_load(raw["assumptions"].decode("utf-8"))
    inv = yaml.safe_load(raw["inventory"].decode("utf-8"))
    res = compute(doc)
    defaults = code_defaults(raw["hal"].decode("utf-8"), raw["capability"].decode("utf-8"))
    by_key = {(e["block"], e["field"]): float(e["value"]) for e in inv["entries"]}
    inv_defaults = {k: by_key[v] for k, v in INVENTORY_KEYS.items()}
    if defaults != EXPECTED_DEFAULTS or inv_defaults != EXPECTED_DEFAULTS:
        failures.append({"check": "defaults", "code": defaults, "inventory": inv_defaults})
    if len(res["values"]) != 15:
        failures.append({"check": "grid", "values": len(res["values"])})
    want = 1.4 * 100 / (10 * math.log10(math.e)) * 0.11e-12 / 1.5e-11
    if abs(res["r4a"]["typical"] - want) > 1e-9 * want:
        failures.append({"check": "anchor", "got": res["r4a"]["typical"], "want": want})
    return {
        "schema": SCHEMA, "registration": registration, "rev": rev, "evidence_level": "L0",
        "verdict": "pass" if not failures else "fail", "failures": failures, "input_sha256": sha,
        "values": res["values"], "central": res["central"], "code_defaults": defaults,
        "inventory_defaults": inv_defaults, "predictions": predictions(res, defaults), "environment": environment(),
        "command": "python -m awen_models.limits_mapping --registration e050 --out results/limits-mapping/results.json",
        "note": "L0 closed-form estimates from published points of different chips; not one device, not measured.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registration", choices=sorted(REGISTERED_INPUTS), default="e050")
    parser.add_argument("--out", help="write the JSON result here (default: stdout)")
    args = parser.parse_args(argv)
    result = run(args.registration)
    text = json.dumps(result, indent=2, sort_keys=True, default=str) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
        print(f"{hashlib.sha256(text.encode('utf-8')).hexdigest()}  {args.out}  verdict={result['verdict']}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0 if result["verdict"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
