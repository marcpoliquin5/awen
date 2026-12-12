"""E-049: noise-aware retraining under the E-047 contract, evaluated under the default and E-047 contracts.

Registered in research/experiments/noise-mapping-retrain/PREREGISTRATION.md (D-063). Six regimes (the three E-041
regimes as anchors, three new regimes trained noise-aware under C3 at 300, 1000 and 3000 photons/MAC) x seeds 1-3,
each evaluated under C0 and C3 at the eight E-041 photon points and once without noise. L1 simulation only.

Usage (from awen-models/): python -m awen_models.noise_mapping_retrain --registration e049 --out results/noise-mapping-retrain/results.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

import yaml

from .noise_mapping_accuracy import contract_values, environment, paired

SCHEMA = "awen.noise-mapping-retrain.v1"
REPO = Path(__file__).resolve().parents[2]
REGISTERED_REV = {"e049": "440869d89d949d71b137c954bb36e90f8ecd5439"}
INPUTS = {
    "assumptions": "awen-spec/hardware_assumptions.yaml",
    "driver": "awen-models/awen_models/photon_training.py",
    "e048_driver": "awen-models/awen_models/noise_mapping_accuracy.py",
    "noise": "awen-compiler/src/noise.rs",
    "binding": "awen-native/src/lib.rs",
    "e048": "awen-models/results/noise-mapping-accuracy/results.json",
    "lockfile": "requirements/cpu-py312.txt",
}
REGISTERED_INPUTS = {
    "e049": {
        "assumptions": "8e3e6e4799004244e380e1ec8fc802409a9f3568c763e19b459838122ce3f26e",
        "driver": "02732a1e03f38cd6945b97fc02cde7a0f5a228a75b5af870c0cb5acbcdcdf047",
        "e048_driver": "9af665266c413a5dd2ca03e9b26c3552193d221107cf2f17f92b7b270823a794",
        "noise": "ae43608e5a7e9e5c4648b179e6cb549271843158b693066a7740bb68873ab7b7",
        "binding": "b71fc39de4b93b4b6cfb88b3c3d47d6a9b0b1af629c2e234984c21ba90e15017",
        "e048": "9c1199b94eb2388a923250fd5a5e4d0ee5fd1dd58d1c289a2611dcc45688be45",
        "lockfile": "b29fc80b944aa6b09efca437168fb0ec702d36f0995014fd1adf23bc092207bc",
    }
}
SEEDS = (1, 2, 3)
EVAL_CONTRACTS = ("C0", "C3")
ANCHOR_REGIMES = ("standard", "noise-aware-100", "noise-aware-1000")
# (name, training contract, training photons/MAC); None = noise-free training.
NEW_REGIMES = (("e047-aware-300", "C3", 300.0), ("e047-aware-1000", "C3", 1000.0), ("e047-aware-3000", "C3", 3000.0))
PRIMARY = ("e047-aware-1000", "noise-aware-1000", "C3", 1000.0)
RECOVERY_MARGIN = 0.05
ANCHOR_TOLERANCE = 0.001


def git_show(rev: str, path: str) -> bytes:
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=REPO, capture_output=True, check=True).stdout


def regime_names() -> list[str]:
    return list(ANCHOR_REGIMES) + [n for n, _, _ in NEW_REGIMES]


def recovery_point(acc: Mapping, ideal: Mapping, regime: str, points: Sequence[float]) -> float | None:
    """Lowest photon point where the regime's mean C3 accuracy is within RECOVERY_MARGIN of its mean ideal."""
    ideal_mean = sum(ideal[(regime, s)] for s in SEEDS) / len(SEEDS)
    for p in sorted(points):
        if sum(acc[(regime, s, "C3", p)] for s in SEEDS) / len(SEEDS) >= ideal_mean - RECOVERY_MARGIN:
            return p
    return None


def summarize(acc: Mapping, ideal: Mapping, points: Sequence[float]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for r in regime_names():
        out[r] = {"ideal_mean": sum(ideal[(r, s)] for s in SEEDS) / len(SEEDS),
                  "recovery_point_C3": recovery_point(acc, ideal, r, points)}
        for c in EVAL_CONTRACTS:
            out[r][c] = {str(p): {"mean": sum(acc[(r, s, c, p)] for s in SEEDS) / len(SEEDS),
                                  "per_seed": [acc[(r, s, c, p)] for s in SEEDS]} for p in points}
    new, old, c, p = PRIMARY
    out["primary_contrast"] = {"new": new, "old": old, "contract": c, "photons_per_mac": p,
                               **paired([acc[(new, s, c, p)] - acc[(old, s, c, p)] for s in SEEDS])}
    return out


def predictions(acc: Mapping, ideal: Mapping, points: Sequence[float]) -> dict[str, dict[str, Any]]:
    summ = summarize(acc, ideal, points)
    p1 = summ["primary_contrast"]["ci95"][0] > 0
    rec = {n: summ[n]["recovery_point_C3"] for n, _, _ in NEW_REGIMES}
    p2 = any(v is not None and v <= 3000.0 for v in rec.values())
    p3 = summ["e047-aware-300"]["C3"]["300.0"]["mean"] > 0.30
    p4 = all(summ[n]["ideal_mean"] < summ["standard"]["ideal_mean"] for n, _, _ in NEW_REGIMES)
    return {"P1": {"kept": p1}, "P2": {"kept": p2, "recovery_points": rec}, "P3": {"kept": p3}, "P4": {"kept": p4}}


def anchor(acc: Mapping, ideal: Mapping, e048: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The E-041-protocol regimes against the stored E-048 C0, C3 and ideal accuracies."""
    bad = []
    for rec in e048["records"]:
        r, s, c = rec["regime"], rec["seed"], rec["contract"]
        if r not in ANCHOR_REGIMES:
            continue
        if c == "ideal":
            got = ideal[(r, s)]
        elif c in EVAL_CONTRACTS:
            got = acc[(r, s, c, float(rec["photons_per_mac"]))]
        else:
            continue
        if abs(got - rec["accuracy"]) > ANCHOR_TOLERANCE:
            bad.append({"regime": r, "seed": s, "contract": c, "point": rec.get("photons_per_mac"), "got": got,
                        "stored": rec["accuracy"]})
    return bad


def run(registration: str = "e049", reader: Callable[[str, str], bytes] = git_show) -> dict[str, Any]:
    import awen_native

    from . import photon_training as pt

    rev = REGISTERED_REV[registration]
    raw = {name: reader(rev, path) for name, path in INPUTS.items()}
    sha = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
    failures: list[dict[str, Any]] = []
    if sha != REGISTERED_INPUTS[registration]:
        failures.append({"check": "inputs", "got": sha, "pinned": REGISTERED_INPUTS[registration]})
    doc = yaml.safe_load(raw["assumptions"].decode("utf-8"))
    e048 = json.loads(raw["e048"].decode("utf-8"))
    base = awen_native.default_contract()
    values = contract_values(doc, base)
    contracts = {c: dict(base, **values[c]) for c in EVAL_CONTRACTS}
    settings = pt.PhotonTrainSettings(hidden=128, epochs=3)
    points = [float(p) for p in pt.DEFAULT_SWEEP]
    regimes = [(r, "C0") for r in pt.DEFAULT_REGIMES] + [
        (pt.TrainingRegime(n, noisy=True, photons_per_mac=p), c) for n, c, p in NEW_REGIMES]
    data = pt.load_mnist()
    tx, ty = data["test_x"], data["test_y"]
    acc: dict[tuple[str, int, str, float], float] = {}
    ideal: dict[tuple[str, int], float] = {}
    records = []
    start = time.perf_counter()
    for regime, train_contract in regimes:
        for seed in SEEDS:
            model, info = pt.train_mlp(data, regime, contracts[train_contract], settings, seed)
            ideal[(regime.name, seed)] = pt.evaluate_rust(model, tx, ty, awen_native.ideal_contract(), seed, settings.tile_k)
            records.append({"regime": regime.name, "seed": seed, "contract": "ideal", "accuracy": ideal[(regime.name, seed)],
                            "training_contract": train_contract if regime.noisy else None,
                            "training_photons_per_mac": regime.photons_per_mac, "train": info})
            for c in EVAL_CONTRACTS:
                for p in points:
                    a = pt.evaluate_rust(model, tx, ty, pt.contract_with_photons(contracts[c], p), 10_000 + seed, settings.tile_k)
                    acc[(regime.name, seed, c, p)] = a
                    lo, hi = pt.wilson_interval(round(a * len(tx)), len(tx))
                    records.append({"regime": regime.name, "seed": seed, "contract": c, "photons_per_mac": p,
                                    "accuracy": a, "ci95": [lo, hi]})
    noisy = [r for r in records if r["contract"] != "ideal"]
    if len(noisy) != 288 or len(ideal) != 18:
        failures.append({"check": "grid", "noisy": len(noisy), "ideal": len(ideal)})
    mismatches = anchor(acc, ideal, e048)
    if mismatches:
        failures.append({"check": "anchor", "mismatches": mismatches})
    pred = predictions(acc, ideal, points) if not mismatches else {"not_scored": "anchor failed; not comparable with E-048"}
    return {
        "schema": SCHEMA, "registration": registration, "rev": rev, "evidence_level": "L1",
        "verdict": "pass" if not failures else "fail", "failures": failures, "input_sha256": sha,
        "contracts": {c: values[c] for c in EVAL_CONTRACTS}, "base_contract": base, "settings": asdict(settings),
        "points": points, "regimes": regime_names(), "new_regimes": [list(x) for x in NEW_REGIMES],
        "seeds": list(SEEDS), "records": records, "summary": summarize(acc, ideal, points), "predictions": pred,
        "elapsed_seconds": time.perf_counter() - start, "environment": environment(),
        "command": "python -m awen_models.noise_mapping_retrain --registration e049 --out results/noise-mapping-retrain/results.json",
        "note": "L1 simulation of MNIST under the AWEN compact noise model; not hardware, no energy or speedup claim.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registration", choices=sorted(REGISTERED_INPUTS), default="e049")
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
