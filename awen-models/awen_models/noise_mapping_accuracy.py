"""E-048: MNIST accuracy of the E-041 networks with the E-047 noise values in the evaluation contract.

Registered in research/experiments/noise-mapping-accuracy/PREREGISTRATION.md (D-062). The nine E-041 networks
(standard, noise-aware-100, noise-aware-1000; seeds 1-3) are retrained exactly as E-041 does and evaluated on the
Rust compact noise model under six contracts C0-C5 that differ only in ``thermal_noise_electrons`` and
``crosstalk_db``, at the eight E-041 photon points. Every accuracy is an L1 simulation; no hardware claim.

Usage (from awen-models/): python -m awen_models.noise_mapping_accuracy --registration e048 --out results/noise-mapping-accuracy/results.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import yaml

SCHEMA = "awen.noise-mapping-accuracy.v1"
REPO = Path(__file__).resolve().parents[2]
REGISTERED_REV = {"e048": "5bfc95626bccb8098360aa5b09fcf6b96db46916"}
INPUTS = {
    "assumptions": "awen-spec/hardware_assumptions.yaml",
    "driver": "awen-models/awen_models/photon_training.py",
    "noise": "awen-compiler/src/noise.rs",
    "binding": "awen-native/src/lib.rs",
    "e041": "awen-models/results/photon-three-seed/results.json",
    "e041_validator": "research/experiments/awen-photon-three-seed/validate.py",
    "lockfile": "requirements/cpu-py312.txt",
}
REGISTERED_INPUTS = {
    "e048": {
        "assumptions": "8e3e6e4799004244e380e1ec8fc802409a9f3568c763e19b459838122ce3f26e",
        "driver": "02732a1e03f38cd6945b97fc02cde7a0f5a228a75b5af870c0cb5acbcdcdf047",
        "noise": "ae43608e5a7e9e5c4648b179e6cb549271843158b693066a7740bb68873ab7b7",
        "binding": "b71fc39de4b93b4b6cfb88b3c3d47d6a9b0b1af629c2e234984c21ba90e15017",
        "e041": "f9096c4d97de0c4b909c67cd72a3285843793cef7ab50d30af7a362791dc3f41",
        "e041_validator": "44b706c24b313b70ea239c556fdd0886291a26518e11cad4d8aaca80e20718ee",
        "lockfile": "b29fc80b944aa6b09efca437168fb0ec702d36f0995014fd1adf23bc092207bc",
    }
}
SEEDS = (1, 2, 3)
CONTRACT_NAMES = ("C0", "C1", "C2", "C3", "C4", "C5")
PRIMARY_POINT = 300.0
ANCHOR_TOLERANCE = 0.001
T_975_DF2 = 4.302652729911275  # Student t 0.975 quantile, df 2 (same constant as the E-041 validator)


def git_show(rev: str, path: str) -> bytes:
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=REPO, capture_output=True, check=True).stdout


def contract_values(doc: Mapping[str, Any], default: Mapping[str, Any]) -> dict[str, dict[str, float]]:
    """The two changed fields of C0-C5, from the defaults and the pinned noise_mapping entries."""
    nm = doc["parameters"]["noise_mapping"]
    th, xt = nm["thermal_noise_electrons"], nm["adjacent_crosstalk"]
    d_th, d_xt = float(default["thermal_noise_electrons"]), float(default["crosstalk_db"])
    return {
        "C0": {"thermal_noise_electrons": d_th, "crosstalk_db": d_xt},
        "C1": {"thermal_noise_electrons": float(th["typical"]), "crosstalk_db": d_xt},
        "C2": {"thermal_noise_electrons": d_th, "crosstalk_db": float(xt["typical"])},
        "C3": {"thermal_noise_electrons": float(th["typical"]), "crosstalk_db": float(xt["typical"])},
        "C4": {"thermal_noise_electrons": float(th["high"]), "crosstalk_db": float(xt["high"])},
        "C5": {"thermal_noise_electrons": float(th["typical"]), "crosstalk_db": float(xt["low"])},
    }


def paired(diffs: Sequence[float]) -> dict[str, float]:
    """Mean, sample SD and paired Student t 95% interval (df = n - 1; registered for n = 3)."""
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1)) if n > 1 else 0.0
    half = T_975_DF2 * sd / math.sqrt(n) if n == 3 else float("nan")
    return {"mean": mean, "sd": sd, "ci95": [mean - half, mean + half], "n": n}


def summarize(acc: Mapping[tuple[str, int, str, float], float], regimes: Sequence[str], points: Sequence[float]) -> dict:
    """Per regime, contract and point: mean accuracy; paired change against C0."""
    out: dict[str, Any] = {}
    for r in regimes:
        out[r] = {}
        for c in CONTRACT_NAMES:
            out[r][c] = {}
            for p in points:
                vals = [acc[(r, s, c, p)] for s in SEEDS]
                entry = {"mean": sum(vals) / len(vals), "per_seed": vals}
                if c != "C0":
                    entry["change_vs_C0"] = paired([acc[(r, s, c, p)] - acc[(r, s, "C0", p)] for s in SEEDS])
                out[r][c][str(p)] = entry
    return out


def predictions(acc: Mapping[tuple[str, int, str, float], float], regimes: Sequence[str], points: Sequence[float]) -> dict:
    summ = summarize(acc, regimes, points)
    p1 = all(summ[r]["C3"][str(PRIMARY_POINT)]["change_vs_C0"]["ci95"][1] < 0 for r in regimes)
    top = max(points)
    p2 = all(abs(acc[(r, s, "C3", top)] - acc[(r, s, "C0", top)]) <= 0.01 for r in regimes for s in SEEDS)
    p3 = all(abs(summ[r]["C2"][str(p)]["change_vs_C0"]["mean"]) < abs(summ[r]["C1"][str(p)]["change_vs_C0"]["mean"])
             for r in regimes for p in points if p >= 1000.0)
    p4 = all(summ[r]["C4"][str(p)]["mean"] < summ[r]["C0"][str(p)]["mean"] for r in regimes for p in points)
    return {"P1": {"kept": p1}, "P2": {"kept": p2}, "P3": {"kept": p3}, "P4": {"kept": p4}}


def anchor(acc: Mapping, ideal: Mapping, e041: Mapping[str, Any], points: Sequence[float]) -> list[dict[str, Any]]:
    """C0 and ideal accuracies against the stored E-041 records; returns the mismatches."""
    bad = []
    for run in e041["runs"]:
        r, s = run["regime"]["name"], run["seed"]
        if abs(ideal[(r, s)] - run["ideal_accuracy"]) > ANCHOR_TOLERANCE:
            bad.append({"regime": r, "seed": s, "point": "ideal", "got": ideal[(r, s)], "stored": run["ideal_accuracy"]})
        for pt in run["sweep"]:
            p = float(pt["photons_per_mac"])
            if p in points and abs(acc[(r, s, "C0", p)] - pt["accuracy"]) > ANCHOR_TOLERANCE:
                bad.append({"regime": r, "seed": s, "point": p, "got": acc[(r, s, "C0", p)], "stored": pt["accuracy"]})
    return bad


def environment() -> dict[str, Any]:
    import os
    import torch
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    return {"python": platform.python_version(), "torch": torch.__version__, "platform": platform.platform(),
            "torch_threads": torch.get_num_threads(), "omp_num_threads": os.environ.get("OMP_NUM_THREADS"),
            "commit": commit}


def run(registration: str = "e048", reader: Callable[[str, str], bytes] = git_show) -> dict[str, Any]:
    import awen_native

    from . import photon_training as pt

    rev = REGISTERED_REV[registration]
    raw = {name: reader(rev, path) for name, path in INPUTS.items()}
    sha = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
    failures: list[dict[str, Any]] = []
    if sha != REGISTERED_INPUTS[registration]:
        failures.append({"check": "inputs", "got": sha, "pinned": REGISTERED_INPUTS[registration]})
    doc = yaml.safe_load(raw["assumptions"].decode("utf-8"))
    e041 = json.loads(raw["e041"].decode("utf-8"))
    base = awen_native.default_contract()
    contracts = contract_values(doc, base)
    settings = pt.PhotonTrainSettings(hidden=128, epochs=3)
    if asdict(settings) != e041["settings"]:
        failures.append({"check": "settings", "got": asdict(settings), "e041": e041["settings"]})
    points = [float(p) for p in pt.DEFAULT_SWEEP]
    regimes = [r.name for r in pt.DEFAULT_REGIMES]
    data = pt.load_mnist()
    tx, ty = data["test_x"], data["test_y"]
    acc: dict[tuple[str, int, str, float], float] = {}
    ideal: dict[tuple[str, int], float] = {}
    records = []
    start = time.perf_counter()
    for regime in pt.DEFAULT_REGIMES:
        for seed in SEEDS:
            model, info = pt.train_mlp(data, regime, base, settings, seed)
            ideal[(regime.name, seed)] = pt.evaluate_rust(model, tx, ty, awen_native.ideal_contract(), seed, settings.tile_k)
            for c in CONTRACT_NAMES:
                cbase = dict(base, **contracts[c])
                for p in points:
                    a = pt.evaluate_rust(model, tx, ty, pt.contract_with_photons(cbase, p), 10_000 + seed, settings.tile_k)
                    acc[(regime.name, seed, c, p)] = a
                    lo, hi = pt.wilson_interval(round(a * len(tx)), len(tx))
                    records.append({"regime": regime.name, "seed": seed, "contract": c, "photons_per_mac": p,
                                    "accuracy": a, "ci95": [lo, hi]})
            records.append({"regime": regime.name, "seed": seed, "contract": "ideal", "accuracy": ideal[(regime.name, seed)],
                            "train": info})
    noisy = [r for r in records if r["contract"] != "ideal"]
    if len(noisy) != 432 or len(ideal) != 9:
        failures.append({"check": "grid", "noisy": len(noisy), "ideal": len(ideal)})
    mismatches = anchor(acc, ideal, e041, points)
    if mismatches:
        failures.append({"check": "anchor", "mismatches": mismatches})
    pred = predictions(acc, regimes, points) if not mismatches else {"not_scored": "anchor failed; not comparable with E-041"}
    return {
        "schema": SCHEMA, "registration": registration, "rev": rev, "evidence_level": "L1",
        "verdict": "pass" if not failures else "fail", "failures": failures, "input_sha256": sha,
        "contracts": contracts, "base_contract": base, "settings": asdict(settings), "points": points,
        "regimes": regimes, "seeds": list(SEEDS), "records": records,
        "summary": summarize(acc, regimes, points), "predictions": pred,
        "elapsed_seconds": time.perf_counter() - start, "environment": environment(),
        "command": "python -m awen_models.noise_mapping_accuracy --registration e048 --out results/noise-mapping-accuracy/results.json",
        "note": "L1 simulation of MNIST under the AWEN compact noise model; not hardware, no energy or speedup claim.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registration", choices=sorted(REGISTERED_INPUTS), default="e048")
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
