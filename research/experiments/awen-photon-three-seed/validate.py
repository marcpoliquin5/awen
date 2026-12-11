"""E-041 pin checks and registered result checks; never trains or tunes a model."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import re
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTRATION = Path(__file__).with_name("PREREGISTRATION.md")
ANCHOR = "awen-models/results/photon-training/results.json"
REGIMES = ("standard", "noise-aware-100", "noise-aware-1000")
SEEDS = (1, 2, 3)
T95_DF2 = 4.302652729911275


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(root=ROOT, registration=REGISTRATION):
    pins = re.findall(r"\| committed input \| `([^`]+)` \| `([0-9a-f]{64})` \|", registration.read_text())
    require(len(pins) == 10, "registration must pin ten inputs")
    actual = {path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path, _ in pins}
    require(all(actual[path] == expected for path, expected in pins), "input fingerprint mismatch")
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--", *actual], cwd=root, text=True)
    require(not dirty, "dirty pinned source")
    return actual


def close(a, b):
    return math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15)


def wilson(accuracy, n):
    z = 1.96
    denominator = 1 + z * z / n
    centre = (accuracy + z * z / (2 * n)) / denominator
    half = z * math.sqrt(accuracy * (1 - accuracy) / n + z * z / (4 * n * n)) / denominator
    return [max(0.0, centre - half), min(1.0, centre + half)]


def contrast(values):
    mean = statistics.mean(values)
    sd = statistics.stdev(values)
    half = T95_DF2 * sd / math.sqrt(3)
    return {"gains_by_seed": dict(zip(map(str, SEEDS), values)), "mean": mean,
            "sample_sd": sd, "ci95_t_df2": [mean - half, mean + half]}


def validate(report, anchor):
    require(report["version"] == anchor["version"] == "awen.photon-noise-training.v1", "schema")
    require(report["fidelity"] == "simulated", "evidence level")
    require(report["seeds"] == list(SEEDS), "seed grid")
    require(report["dataset"]["test_examples"] == 10000, "test set size")
    for key in ("dataset", "settings", "base_contract", "wavelength_m"):
        require(report[key] == anchor[key], "historical anchor: " + key)
    require(len(report["points"]) == len(anchor["points"]) == 8, "point count")
    for point, old in zip(report["points"], anchor["points"]):
        require(set(point) == set(old), "point schema")
        require(all(close(point[k], old[k]) for k in old), "analytic anchor")
    require([p["photons_per_mac"] for p in report["points"]] ==
            [10, 30, 100, 300, 1000, 3000, 10000, 100000], "photon grid")
    expected_regimes = {r["regime"]["name"]: r["regime"] for r in anchor["runs"]}
    require(set(expected_regimes) == set(REGIMES), "historical regime schema")
    require(len(report["runs"]) == 9, "nine runs required")
    indexed = {}
    for run in report["runs"]:
        name, seed = run["regime"]["name"], run["seed"]
        require(name in REGIMES and seed in SEEDS, "unexpected run")
        require((name, seed) not in indexed, "duplicate run")
        require(run["regime"] == expected_regimes[name], "regime mismatch")
        require(math.isfinite(run["final_train_loss"]), "nonfinite loss")
        require(math.isfinite(run["train_seconds"]) and run["train_seconds"] >= 0, "training duration")
        accuracies = [run["ideal_accuracy"], *[p["accuracy"] for p in run["sweep"]]]
        require(len(accuracies) == 9, "eight noisy points and one ideal required")
        for accuracy in accuracies:
            require(math.isfinite(accuracy) and 0 <= accuracy <= 1, "invalid accuracy")
            require(abs(accuracy * 10000 - round(accuracy * 10000)) <= 1e-8, "accuracy grid")
        for point, registered in zip(run["sweep"], report["points"]):
            require(all(close(point[k], v) for k, v in registered.items()), "run point mismatch")
            require(len(point["ci95"]) == 2 and
                    all(abs(a - b) <= 1e-12 for a, b in zip(point["ci95"], wilson(point["accuracy"], 10000))),
                    "Wilson interval mismatch")
        indexed[name, seed] = run
    require(set(indexed) == {(name, seed) for name in REGIMES for seed in SEEDS}, "run coverage")
    for name in REGIMES:
        runs = [indexed[name, seed] for seed in SEEDS]
        expected = {"ideal_accuracy_mean": statistics.mean(r["ideal_accuracy"] for r in runs),
                    "sweep_accuracy_mean": [statistics.mean(r["sweep"][i]["accuracy"] for r in runs) for i in range(8)],
                    "sweep_accuracy_min": [min(r["sweep"][i]["accuracy"] for r in runs) for i in range(8)],
                    "sweep_accuracy_max": [max(r["sweep"][i]["accuracy"] for r in runs) for i in range(8)]}
        for key, value in expected.items():
            actual = report["summary"][name][key]
            if isinstance(value, list):
                require(len(actual) == 8 and all(abs(a-b) <= 1e-12 for a,b in zip(actual,value)), "summary mismatch")
            else:
                require(abs(actual-value) <= 1e-12, "ideal mean mismatch")
    contrasts = {name: contrast([indexed[name, seed]["sweep"][3]["accuracy"] -
                                indexed["standard", seed]["sweep"][3]["accuracy"] for seed in SEEDS])
                 for name in REGIMES[1:]}
    primary = contrasts["noise-aware-100"]
    kept = all(v > 0 for v in primary["gains_by_seed"].values()) and primary["ci95_t_df2"][0] > 0
    return {"version": "awen.photon-three-seed-verdict.v1", "mechanical_verdict": "pass",
            "fidelity": "simulated", "runs": 9, "noisy_accuracies": 72, "ideal_accuracies": 9,
            "primary_photons_per_mac": 300, "contrasts": contrasts, "P1": "kept" if kept else "not kept",
            "historical_primary_means": {name: anchor["summary"][name]["sweep_accuracy_mean"][3] for name in REGIMES}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--out", type=Path, default=ROOT / "awen-models/results/photon-three-seed")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    inputs = fingerprint()
    import awen_native
    import torch
    from awen_models.photon_training import MNIST_FILES, load_mnist
    native_path = Path(awen_native.__file__)
    native_binaries = sorted(native_path.parent.glob("*.so"))
    provenance = {"input_sha256": inputs,
                  "registration_commit": subprocess.check_output(["git", "log", "-1", "--format=%H", "--", str(REGISTRATION)], cwd=ROOT, text=True).strip(),
                  "run_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                  "python": platform.python_version(), "torch": torch.__version__, "torch_threads": torch.get_num_threads(),
                  "platform": platform.platform(), "dataset_sha256": MNIST_FILES,
                  "native_binaries": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in native_binaries},
                  "validator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    if args.preflight:
        data = load_mnist()  # existing loader verifies all four compressed hashes
        require(tuple(data["train_x"].shape) == (60000, 784), "training dataset shape")
        require(tuple(data["test_x"].shape) == (10000, 784), "test dataset shape")
        require(torch.get_num_threads() == 2, "registered thread limit")
        require(awen_native.default_contract() == json.loads((ROOT / ANCHOR).read_text())["base_contract"], "native default contract")
        provenance["status"] = "pass before training"
        (args.out / "preflight.json").write_text(json.dumps(provenance, indent=2) + "\n")
    else:
        report = json.loads((args.out / "results.json").read_text())
        try:
            result = validate(report, json.loads((ROOT / ANCHOR).read_text()))
        except (ValueError, KeyError, TypeError) as exc:
            result = {"version": "awen.photon-three-seed-verdict.v1", "mechanical_verdict": "fail", "reason": str(exc)}
        result["provenance"] = provenance
        (args.out / "verdict.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k:v for k,v in result.items() if k != "provenance"}, indent=2))
        require(result["mechanical_verdict"] == "pass", "mechanical validation failed")


if __name__ == "__main__":
    main()
