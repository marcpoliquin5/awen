"""E-047 noise-model mapping rules: closed-form values for six noise defaults from stored device values.

Registered in research/experiments/noise-mapping-rules/PREREGISTRATION.md (D-059). Three rules:

* R1 - receiver thermal noise in electrons rms per sample: n_th = i_n(B) * T / q, with T = 1 / f_s and the
  measured TIA input noise rescaled as white noise, i_n(B) = (i_meas / sqrt(B_meas)) * sqrt(B), B = f_s / 2.
* R2 - adjacent-output crosstalk from the per-MZI extinction ratio ER, L = 10^(-ER/10) per MZI over an N-deep
  mesh: spread bound c = N L / (N - 1), adjacent bound c = N L; crosstalk_db = 10 log10(c).
* R3 - PACE-like relative noise fractions at one detector per sample: N_fs = R * P_laser * 10^(-IL/10) / N_out
  * T / q; shot = 1 / sqrt(N_fs); thermal = n_th / N_fs; detector = sqrt(I_dark T / q) / N_fs; ENOB check
  (10 log10(0.5 / sigma^2) - 1.76) / 6.02 with sigma^2 the sum of the three squares.

Every input is read at the registered commit with ``git show <rev>:<path>`` and hashed. Evidence level L0
(closed form from labelled published points); no device, savings or hardware claim.

Usage (from awen-models/): python -m awen_models.noise_mapping --registration e047 --out results/noise-mapping/results.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Mapping

import yaml

SCHEMA = "awen.noise-mapping-rules.v1"
Q = 1.602176634e-19  # elementary charge, C (exact SI)
REPO = Path(__file__).resolve().parents[2]

REGISTERED_REV = {"e047": "a74ddc9be9d32628db3cf14172f31ad8837d0146"}
INPUTS = {
    "assumptions": "awen-spec/hardware_assumptions.yaml",
    "inventory": "awen-spec/hardcoded_device_defaults.yaml",
    "noise": "awen-compiler/src/noise.rs",
    "precision": "awen-compiler/src/precision.rs",
    "capability": "awen-compiler/src/capability.rs",
    "hal": "awen-runtime/src/hal_v0.rs",
}
REGISTERED_INPUTS = {
    "e047": {
        "assumptions": "13603675310f9e1d4ade3c5e2d82631ad26b91fe40d1ea7de3a41f7688877ff5",
        "inventory": "db26db288ce6be341dec9f478699c311a571bf287912f30ddc6c053eaab9ee38",
        "noise": "ae43608e5a7e9e5c4648b179e6cb549271843158b693066a7740bb68873ab7b7",
        "precision": "184895576355d23514d7cef0fb3fa3714c75e689de8e92f20bfae016b3a1cb5d",
        "capability": "d60ff9a27e69e249fe73959afd26055a84622259a9bf16d5b555bf1555744d68",
        "hal": "08e81a3e950e9ac7bb05decbe691cdc50a02cad6b1fef70fa581e6a56f3d0cb6",
    }
}

# Registered grid and free choices (PREREGISTRATION.md, Grid and Definitions).
R1_RATES_GSPS = (25.0, 1.0)
R1_MEASURED_RATE_GSPS = 25.0
# takahashi2023 post-layout simulated TIA bandwidth, a registered constant of R1 (PREREGISTRATION.md, R1).
R1_TIA_SIM_BW_HZ = 19.6e9
R2_ER_DB = (22.9, 26.8, 42.5)
R2_DEPTHS = (8, 64, 128)
R2_BOUNDS = ("spread", "adjacent")
R3_FIBER_COUPLING_DB = 2.5
R3_N_OUT = 64
R3_CLOCK_GSPS = 1.0
EXPECTED_DEFAULTS = {
    "contract.thermal_noise_electrons": 100.0,
    "contract.crosstalk_db": -35.0,
    "hal.crosstalk_db": -20.0,
    "descriptor.shot_noise_fraction": 5e-5,
    "descriptor.thermal_noise_fraction": 2e-5,
    "descriptor.detector_noise_fraction": 2e-5,
}
# Inventory (block, field) for each default, to check the code against the inventory.
INVENTORY_KEYS = {
    "contract.thermal_noise_electrons": ("noise_contract_default", "thermal_noise_electrons"),
    "contract.crosstalk_db": ("noise_contract_default", "crosstalk_db"),
    "hal.crosstalk_db": ("rt_hal_v0_device_capabilities_default", "crosstalk_db"),
    "descriptor.shot_noise_fraction": ("pace_like_128_descriptor", "shot_noise_fraction"),
    "descriptor.thermal_noise_fraction": ("pace_like_128_descriptor", "thermal_noise_fraction"),
    "descriptor.detector_noise_fraction": ("pace_like_128_descriptor", "detector_noise_fraction"),
}


def git_show(rev: str, path: str) -> bytes:
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=REPO, capture_output=True, check=True).stdout


def param(doc: Mapping[str, Any], dotted: str) -> Mapping[str, Any]:
    node: Any = doc["parameters"]
    for part in dotted.split("."):
        node = node[part]
    return node


def value(doc: Mapping[str, Any], dotted: str, corner: str) -> float:
    v = param(doc, dotted)[corner]
    if v is None:
        raise ValueError(f"{dotted}.{corner} is null in the assumption set")
    return float(v)


def stored_inputs(doc: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    """Every stored value the rules use, with its assumption path, corner and source key."""
    spec = {
        "tia_noise_uA": ("receiver.tia_input_noise_current", "typical"),
        "er_db_low": ("mzi.extinction_ratio", "low"),
        "er_db_typical": ("mzi.extinction_ratio", "typical"),
        "er_db_high": ("mzi.extinction_ratio", "high"),
        "responsivity_A_per_W": ("photodetector.responsivity", "typical"),
        "laser_total_mW": ("laser.pace_total_power_bound", "high"),
        "end_to_end_loss_dB": ("system.end_to_end_optical_loss", "typical"),
        "dark_current_nA": ("photodetector.dark_current", "typical"),
    }
    out = {}
    for name, (path, corner) in spec.items():
        out[name] = {"value": value(doc, path, corner), "path": path, "corner": corner,
                     "source": param(doc, path)["source"], "unit": param(doc, path)["unit"]}
    return out


def r1_electrons(i_meas_A: float, b_meas_Hz: float, rate_gsps: float) -> float:
    f_s = rate_gsps * 1e9
    i_n = i_meas_A / math.sqrt(b_meas_Hz) * math.sqrt(f_s / 2.0)
    if rate_gsps == R1_MEASURED_RATE_GSPS:
        i_n = i_meas_A  # the measured point itself, no rescaling
    return i_n * (1.0 / f_s) / Q


def r2_crosstalk_db(er_db: float, depth: int, bound: str) -> float:
    leak = 10.0 ** (-er_db / 10.0)
    c = depth * leak / (depth - 1) if bound == "spread" else depth * leak
    return 10.0 * math.log10(c)


def r3_fractions(responsivity: float, laser_W: float, loss_db: float, n_out: int, period_s: float,
                 n_th: float, dark_A: float) -> dict[str, float]:
    n_fs = responsivity * laser_W * 10.0 ** (-loss_db / 10.0) / n_out * period_s / Q
    shot = 1.0 / math.sqrt(n_fs)
    thermal = n_th / n_fs
    detector = math.sqrt(dark_A * period_s / Q) / n_fs
    sigma2 = shot ** 2 + thermal ** 2 + detector ** 2
    enob = (10.0 * math.log10(0.5 / sigma2) - 1.76) / 6.02
    return {"full_scale_photoelectrons": n_fs, "shot_noise_fraction": shot, "thermal_noise_fraction": thermal,
            "detector_noise_fraction": detector, "enob": enob}


def _block(text: str, header: str) -> str:
    start = text.index(header)
    depth, i = 0, text.index("{", start)
    for j in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        if depth == 0:
            return text[i:j + 1]
    raise ValueError(f"unterminated block {header}")


def _number(block: str, field: str) -> float:
    m = re.search(rf"\b{field}:\s*(?:Some\()?(-?[0-9][0-9_]*(?:\.[0-9_]*)?(?:e-?[0-9]+)?)", block)
    if not m:
        raise ValueError(f"{field} not found")
    return float(m.group(1).replace("_", ""))


def code_defaults(noise_rs: str, capability_rs: str, hal_rs: str) -> dict[str, float]:
    contract = _block(noise_rs, "impl Default for PhotonicNoiseContract")
    descriptor = _block(capability_rs, "pub fn pace_like_128")
    hal = _block(hal_rs, "impl Default for DeviceCapabilities")
    return {
        "contract.thermal_noise_electrons": _number(contract, "thermal_noise_electrons"),
        "contract.crosstalk_db": _number(contract, "crosstalk_db"),
        "hal.crosstalk_db": _number(hal, "crosstalk_db"),
        "descriptor.shot_noise_fraction": _number(descriptor, "shot_noise_fraction"),
        "descriptor.thermal_noise_fraction": _number(descriptor, "thermal_noise_fraction"),
        "descriptor.detector_noise_fraction": _number(descriptor, "detector_noise_fraction"),
    }


def inventory_values(inventory: Mapping[str, Any]) -> dict[str, float]:
    by_key = {(e["block"], e["field"]): float(e["value"]) for e in inventory["entries"]}
    return {name: by_key[key] for name, key in INVENTORY_KEYS.items()}


def compute(doc: Mapping[str, Any]) -> dict[str, Any]:
    """All 26 points, the 2 ENOB checks and the registered central values."""
    inp = stored_inputs(doc)
    i_meas = inp["tia_noise_uA"]["value"] * 1e-6
    b_meas = R1_TIA_SIM_BW_HZ
    points: list[dict[str, Any]] = []
    r1 = {}
    for rate in R1_RATES_GSPS:
        n = r1_electrons(i_meas, b_meas, rate)
        r1[rate] = n
        points.append({"rule": "R1", "rate_gsps": rate, "value": n, "unit": "electrons rms per sample",
                       "inputs": ["tia_noise_uA"], "note": "TIA bandwidth 19.6 GHz is a post-layout simulation"})
    ers = {"low": inp["er_db_low"]["value"], "typical": inp["er_db_typical"]["value"], "high": inp["er_db_high"]["value"]}
    if tuple(sorted(ers.values())) != tuple(sorted(R2_ER_DB)):
        raise ValueError(f"extinction ratios {ers} differ from the registered grid {R2_ER_DB}")
    for er in R2_ER_DB:
        for depth in R2_DEPTHS:
            for bound in R2_BOUNDS:
                points.append({"rule": "R2", "er_db": er, "depth": depth, "bound": bound,
                               "value": r2_crosstalk_db(er, depth, bound), "unit": "dB",
                               "inputs": ["er_db_low", "er_db_typical", "er_db_high"]})
    loss = inp["end_to_end_loss_dB"]["value"]
    checks = []
    r3 = {}
    for il in (loss - R3_FIBER_COUPLING_DB, loss):
        f = r3_fractions(inp["responsivity_A_per_W"]["value"], inp["laser_total_mW"]["value"] * 1e-3, il, R3_N_OUT,
                         1.0 / (R3_CLOCK_GSPS * 1e9), r1[R3_CLOCK_GSPS], inp["dark_current_nA"]["value"] * 1e-9)
        r3[il] = f
        for name in ("shot_noise_fraction", "thermal_noise_fraction", "detector_noise_fraction"):
            points.append({"rule": "R3", "loss_db": il, "quantity": name, "value": f[name], "unit": "fraction",
                           "full_scale_photoelectrons": f["full_scale_photoelectrons"],
                           "inputs": ["responsivity_A_per_W", "laser_total_mW", "end_to_end_loss_dB", "dark_current_nA",
                                      "tia_noise_uA"]})
        checks.append({"check": "ENOB", "loss_db": il, "value": f["enob"], "unit": "bits"})
    central = {
        "contract.thermal_noise_electrons": {"typical": r1[25.0]},
        "contract.crosstalk_db": {"low": r2_crosstalk_db(42.5, 64, "spread"),
                                  "typical": r2_crosstalk_db(26.8, 64, "spread"),
                                  "high": r2_crosstalk_db(22.9, 128, "adjacent")},
        "descriptor.shot_noise_fraction": {"typical": r3[loss]["shot_noise_fraction"]},
        "descriptor.thermal_noise_fraction": {"typical": r3[loss]["thermal_noise_fraction"]},
        "descriptor.detector_noise_fraction": {"typical": r3[loss]["detector_noise_fraction"]},
    }
    central["hal.crosstalk_db"] = dict(central["contract.crosstalk_db"])
    return {"inputs": inp, "points": points, "enob_checks": checks, "central": central, "r1": r1, "r3": r3}


def predictions(res: Mapping[str, Any], defaults: Mapping[str, float], measured_enob: float) -> dict[str, dict[str, Any]]:
    pts = res["points"]
    r1 = res["r1"]
    p1 = abs(r1[25.0] - 706.5) <= 0.5 and abs(r1[1.0] - 2821.0) <= 2.0 and min(r1.values()) >= 7 * defaults[
        "contract.thermal_noise_electrons"]
    r2 = [p for p in pts if p["rule"] == "R2"]
    p2 = (all(p["value"] > defaults["contract.crosstalk_db"] for p in r2 if p["er_db"] in (22.9, 26.8))
          and all(p["value"] < defaults["contract.crosstalk_db"] for p in r2 if p["er_db"] == 42.5 and p["bound"] == "spread")
          and r2_crosstalk_db(26.8, 8, "spread") < defaults["hal.crosstalk_db"] < r2_crosstalk_db(26.8, 8, "adjacent"))
    r3 = [p for p in pts if p["rule"] == "R3"]
    p3 = (all(p["value"] >= 10 * defaults["descriptor.shot_noise_fraction"] for p in r3 if p["quantity"] == "shot_noise_fraction")
          and all(p["value"] >= 10 * defaults["descriptor.thermal_noise_fraction"] for p in r3 if p["quantity"] == "thermal_noise_fraction")
          and all(5 * p["value"] <= defaults["descriptor.detector_noise_fraction"] for p in r3 if p["quantity"] == "detector_noise_fraction"))
    e = {c["loss_db"]: c["value"] for c in res["enob_checks"]}
    loss = max(e)
    p4 = abs(e[loss] - measured_enob) <= 1.0 and e[min(e)] > e[loss]
    return {"P1": {"kept": p1}, "P2": {"kept": p2}, "P3": {"kept": p3}, "P4": {"kept": p4, "enob": e,
                                                                              "measured_enob": measured_enob}}


def environment() -> dict[str, Any]:
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    return {"python": sys.version.split()[0], "platform": platform.platform(), "commit": commit,
            "pyyaml": getattr(yaml, "__version__", None)}


def run(registration: str = "e047", reader: Callable[[str, str], bytes] = git_show) -> dict[str, Any]:
    rev = REGISTERED_REV[registration]
    raw = {name: reader(rev, path) for name, path in INPUTS.items()}
    sha = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
    failures = []
    if sha != REGISTERED_INPUTS[registration]:
        failures.append({"check": "inputs", "got": sha, "pinned": REGISTERED_INPUTS[registration]})
    doc = yaml.safe_load(raw["assumptions"].decode("utf-8"))
    inventory = yaml.safe_load(raw["inventory"].decode("utf-8"))
    res = compute(doc)
    defaults = code_defaults(raw["noise"].decode("utf-8"), raw["capability"].decode("utf-8"), raw["hal"].decode("utf-8"))
    inv = inventory_values(inventory)
    if defaults != EXPECTED_DEFAULTS or inv != EXPECTED_DEFAULTS:
        failures.append({"check": "defaults", "code": defaults, "inventory": inv, "expected": EXPECTED_DEFAULTS})
    if len(res["points"]) != 26 or len(res["enob_checks"]) != 2:
        failures.append({"check": "grid", "points": len(res["points"]), "enob_checks": len(res["enob_checks"])})
    anchors = {
        "r1_25gsps": (res["r1"][25.0], 2.83e-6 * 40e-12 / Q),
        "r3_shot_10db": (res["r3"][10.0]["shot_noise_fraction"], 1.0 / math.sqrt(1.0 * 0.12 * 0.1 / 64 * 1e-9 / Q)),
    }
    for name, (got, want) in anchors.items():
        if abs(got - want) > 1e-9 * abs(want):
            failures.append({"check": "anchor", "name": name, "got": got, "want": want})
    measured_enob = value(doc, "system.pace_enob", "typical")
    return {
        "schema": SCHEMA, "registration": registration, "rev": rev, "evidence_level": "L0",
        "verdict": "pass" if not failures else "fail", "failures": failures,
        "input_sha256": sha, "inputs": res["inputs"], "points": res["points"], "enob_checks": res["enob_checks"],
        "central": res["central"], "code_defaults": defaults, "inventory_defaults": inv,
        "predictions": predictions(res, defaults, measured_enob),
        "anchors": {k: {"got": g, "want": w} for k, (g, w) in anchors.items()},
        "command": "python -m awen_models.noise_mapping --registration e047 --out results/noise-mapping/results.json",
        "environment": environment(),
        "note": "L0 closed-form estimates from labelled published points of different chips; not one device, not "
                "measured, no savings, speedup or hardware claim.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registration", choices=sorted(REGISTERED_INPUTS), default="e047")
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
