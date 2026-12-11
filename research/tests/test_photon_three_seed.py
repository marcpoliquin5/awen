"""Synthetic checks of E-041's evidence validator, independent of its real outcomes."""
import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("e041_validate", ROOT / "research/experiments/awen-photon-three-seed/validate.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def synthetic(gain=0.05):
    anchor = json.loads((ROOT / validator.ANCHOR).read_text())
    report = copy.deepcopy(anchor)
    report["seeds"] = [1, 2, 3]
    report["runs"] = []
    for name in validator.REGIMES:
        template = next(r for r in anchor["runs"] if r["regime"]["name"] == name)
        for seed in validator.SEEDS:
            run = copy.deepcopy(template)
            run["seed"] = seed
            run["ideal_accuracy"] = 0.8
            for point in run["sweep"]:
                point["accuracy"] = 0.5 + (gain if name != "standard" else 0)
                point["ci95"] = validator.wilson(point["accuracy"], 10000)
            report["runs"].append(run)
        accuracy = 0.5 + (gain if name != "standard" else 0)
        report["summary"][name] = {"ideal_accuracy_mean": 0.8, "sweep_accuracy_mean": [accuracy]*8,
                                    "sweep_accuracy_min": [accuracy]*8, "sweep_accuracy_max": [accuracy]*8}
    return report, anchor


def test_prediction_failure_is_still_a_valid_experiment():
    report, anchor = synthetic(gain=-0.05)
    result = validator.validate(report, anchor)
    assert result["mechanical_verdict"] == "pass"
    assert result["P1"] == "not kept"


def test_positive_gain_and_registered_t_interval():
    report, anchor = synthetic()
    assert validator.validate(report, anchor)["P1"] == "kept"
    result = validator.contrast([0.1, 0.2, 0.3])
    assert result["mean"] == pytest.approx(0.2)
    assert result["sample_sd"] == pytest.approx(0.1)
    assert result["ci95_t_df2"] == pytest.approx([-0.0484137711719546, 0.4484137711719546])


@pytest.mark.parametrize("problem", ["missing_seed", "duplicate", "nonfinite", "anchor", "summary", "wilson"])
def test_corrupt_or_incomplete_evidence_is_rejected(problem):
    report, anchor = synthetic()
    if problem == "missing_seed":
        report["runs"].pop()
    elif problem == "duplicate":
        report["runs"][-1] = copy.deepcopy(report["runs"][-2])
    elif problem == "nonfinite":
        report["runs"][0]["ideal_accuracy"] = float("nan")
    elif problem == "anchor":
        report["base_contract"]["phase_sigma_rad"] = 0
    elif problem == "summary":
        report["summary"]["standard"]["sweep_accuracy_mean"][0] = 0.9
    elif problem == "wilson":
        report["runs"][0]["sweep"][0]["ci95"][0] = 0
    with pytest.raises(ValueError):
        validator.validate(report, anchor)
