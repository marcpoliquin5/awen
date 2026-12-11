"""Synthetic evidence failures must not masquerade as successful replications."""
import copy
import importlib.util
import json
import statistics
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ablation_validator", ROOT / "research/experiments/three-seed-ablations/validate.py")
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def synthetic(registration, gain=0.1):
    study = validator.SPEC["experiments"][registration]
    anchor = json.loads((ROOT / study["anchor"]).read_text())
    report = copy.deepcopy(anchor)
    report["seeds"] = [1, 2, 3]
    report["hardware"]["device"] = "cuda"
    if registration == "e042":
        report["checkpoint_rule"] = "last"
    report["runs"] = []
    for name in study["variants"]:
        template = next(r for r in anchor["runs"] if r["variant"] == name)
        loss = 2.0 if name == study["baseline"] else 2.0 - gain
        for seed in [1, 2, 3]:
            row = copy.deepcopy(template)
            row.update(seed=seed, val_loss=loss)
            report["runs"].append(row)
        report["summary"][name].update(val_loss_mean=loss, val_loss_stdev=0.0,
                                       forward_latency_ms_b1_mean=template["forward_latency_ms_b1"])
    return report, anchor


@pytest.mark.parametrize("registration", ["e042", "e043"])
def test_negative_prediction_is_retained_as_mechanically_valid(registration):
    report, anchor = synthetic(registration, gain=-0.1)
    result = validator.validate(report, anchor, registration)
    assert result["mechanical_verdict"] == "pass"
    assert result["P1"] == "not kept"


@pytest.mark.parametrize("registration", ["e042", "e043"])
@pytest.mark.parametrize("problem", ["missing_seed", "duplicate", "nonfinite", "parameters", "summary", "cpu"])
def test_evidence_corruption_fails(registration, problem):
    report, anchor = synthetic(registration)
    if problem == "missing_seed":
        report["runs"].pop()
    elif problem == "duplicate":
        report["runs"][-1] = copy.deepcopy(report["runs"][-2])
    elif problem == "nonfinite":
        report["runs"][0]["val_loss"] = float("nan")
    elif problem == "parameters":
        key = "parameters" if registration == "e042" else "stored_parameters"
        report["runs"][0][key] += 1
    elif problem == "summary":
        report["summary"][validator.SPEC["experiments"][registration]["primary"]]["val_loss_mean"] = 0
    elif problem == "cpu":
        report["hardware"]["device"] = "cpu"
    with pytest.raises(ValueError):
        validator.validate(report, anchor, registration)


def test_registered_paired_interval():
    result = validator.contrast([0.1, 0.2, 0.3])
    assert result["sample_sd"] == pytest.approx(statistics.stdev([0.1, 0.2, 0.3]))
    assert result["ci95_t_df2"] == pytest.approx([-0.0484137711719546, 0.4484137711719546])
