"""E-048 driver tests on synthetic inputs: contracts, paired statistics, anchor and prediction logic."""

import math

import pytest

from awen_models import noise_mapping_accuracy as nma

REGIMES = ["standard", "noise-aware-100", "noise-aware-1000"]
POINTS = [10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 100000.0]


def synthetic_doc():
    return {"parameters": {"noise_mapping": {
        "thermal_noise_electrons": {"low": None, "typical": 700.0, "high": 2800.0},
        "adjacent_crosstalk": {"low": -40.0, "typical": -25.0, "high": -2.0},
    }}}


def test_contracts_change_only_the_two_registered_fields():
    c = nma.contract_values(synthetic_doc(), {"thermal_noise_electrons": 100.0, "crosstalk_db": -35.0})
    assert c["C0"] == {"thermal_noise_electrons": 100.0, "crosstalk_db": -35.0}
    assert c["C1"] == {"thermal_noise_electrons": 700.0, "crosstalk_db": -35.0}
    assert c["C2"] == {"thermal_noise_electrons": 100.0, "crosstalk_db": -25.0}
    assert c["C3"] == {"thermal_noise_electrons": 700.0, "crosstalk_db": -25.0}
    assert c["C4"] == {"thermal_noise_electrons": 2800.0, "crosstalk_db": -2.0}
    assert c["C5"] == {"thermal_noise_electrons": 700.0, "crosstalk_db": -40.0}


def test_paired_t_interval_matches_a_hand_calculation():
    out = nma.paired([-0.10, -0.12, -0.08])
    assert out["mean"] == pytest.approx(-0.10)
    assert out["sd"] == pytest.approx(0.02)
    half = 4.302652729911275 * 0.02 / math.sqrt(3)
    assert out["ci95"] == pytest.approx([-0.10 - half, -0.10 + half])


def synthetic_acc(drop_thermal=0.2, drop_xt=0.01, stress=0.5):
    """Accuracies where thermal noise hurts at low photon counts and fades at high ones."""
    acc = {}
    for r_i, r in enumerate(REGIMES):
        for s in nma.SEEDS:
            for p in POINTS:
                base = 0.9 - 0.01 * r_i + 0.001 * s
                fade = 1.0 / (1.0 + p / 300.0)
                acc[(r, s, "C0", p)] = base
                acc[(r, s, "C1", p)] = base - drop_thermal * fade - 0.001 * s
                acc[(r, s, "C2", p)] = base - drop_xt * fade * 0.1
                acc[(r, s, "C3", p)] = base - drop_thermal * fade - drop_xt * fade * 0.1 - 0.001 * s
                acc[(r, s, "C4", p)] = base - stress
                acc[(r, s, "C5", p)] = base - drop_thermal * fade
    return acc


def test_predictions_kept_on_a_consistent_synthetic_pattern():
    pred = nma.predictions(synthetic_acc(), REGIMES, POINTS)
    assert {k: v["kept"] for k, v in pred.items()} == {"P1": True, "P2": True, "P3": True, "P4": True}


def test_predictions_not_kept_when_the_pattern_reverses():
    acc = synthetic_acc(drop_thermal=0.0, drop_xt=-0.5, stress=-0.05)
    pred = nma.predictions(acc, REGIMES, POINTS)
    assert pred["P1"]["kept"] is False and pred["P4"]["kept"] is False


def test_anchor_reports_mismatches_beyond_tolerance():
    acc = synthetic_acc()
    ideal = {(r, s): 0.95 for r in REGIMES for s in nma.SEEDS}
    e041 = {"runs": [{"regime": {"name": r}, "seed": s, "ideal_accuracy": 0.95,
                      "sweep": [{"photons_per_mac": p, "accuracy": acc[(r, s, "C0", p)]} for p in POINTS]}
                     for r in REGIMES for s in nma.SEEDS]}
    assert nma.anchor(acc, ideal, e041, POINTS) == []
    e041["runs"][0]["sweep"][3]["accuracy"] += 0.002
    bad = nma.anchor(acc, ideal, e041, POINTS)
    assert len(bad) == 1 and bad[0]["point"] == 300.0


def test_summary_has_every_regime_contract_and_point():
    summ = nma.summarize(synthetic_acc(), REGIMES, POINTS)
    assert set(summ) == set(REGIMES)
    for r in REGIMES:
        assert set(summ[r]) == set(nma.CONTRACT_NAMES)
        assert all(len(summ[r][c]) == len(POINTS) for c in nma.CONTRACT_NAMES)
        assert "change_vs_C0" not in summ[r]["C0"]["300.0"]
