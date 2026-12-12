"""E-049 driver tests on synthetic accuracies: recovery point, primary contrast, anchor and predictions."""

import math

import pytest

from awen_models import noise_mapping_retrain as nr

POINTS = [10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 100000.0]


def synthetic(new_gain=0.3, new_ideal=0.93):
    """Old regimes recover at 10,000 photons under C3; new ones earlier and higher at low light."""
    acc, ideal = {}, {}
    for r in nr.regime_names():
        is_new = r.startswith("e047")
        for s in nr.SEEDS:
            ideal[(r, s)] = (new_ideal if is_new else 0.97) + 0.001 * s
            for p in POINTS:
                acc[(r, s, "C0", p)] = 0.1 + 0.87 * min(1.0, p / 1000.0)
                if is_new:
                    c3 = 0.1 + 0.87 * min(1.0, p / 3000.0) + (new_gain if p >= 300 else 0.0)
                else:
                    c3 = 0.1 + 0.87 * min(1.0, p / 10000.0)
                acc[(r, s, "C3", p)] = min(ideal[(r, s)], c3) + 0.002 * s
    return acc, ideal


def test_recovery_point_is_the_lowest_point_within_the_margin():
    acc, ideal = synthetic()
    assert nr.recovery_point(acc, ideal, "noise-aware-1000", POINTS) == 10000.0
    assert nr.recovery_point(acc, ideal, "e047-aware-1000", POINTS) == 3000.0


def test_primary_contrast_is_paired_by_seed():
    acc, ideal = synthetic()
    summ = nr.summarize(acc, ideal, POINTS)
    pc = summ["primary_contrast"]
    diffs = [acc[("e047-aware-1000", s, "C3", 1000.0)] - acc[("noise-aware-1000", s, "C3", 1000.0)] for s in nr.SEEDS]
    assert pc["mean"] == pytest.approx(sum(diffs) / 3)
    assert pc["n"] == 3 and pc["ci95"][0] <= pc["mean"] <= pc["ci95"][1]


def test_predictions_on_a_recovery_pattern_and_a_null_pattern():
    acc, ideal = synthetic()
    pred = nr.predictions(acc, ideal, POINTS)
    assert {k: v["kept"] for k, v in pred.items()} == {"P1": True, "P2": True, "P3": True, "P4": True}
    acc0, ideal0 = synthetic(new_gain=0.0, new_ideal=0.99)
    pred0 = nr.predictions(acc0, ideal0, POINTS)
    assert pred0["P3"]["kept"] is False and pred0["P4"]["kept"] is False


def test_anchor_compares_only_the_e041_regimes_and_the_two_contracts():
    acc, ideal = synthetic()
    records = []
    for r in nr.ANCHOR_REGIMES:
        for s in nr.SEEDS:
            records.append({"regime": r, "seed": s, "contract": "ideal", "accuracy": ideal[(r, s)]})
            for c in ("C0", "C1", "C3"):
                for p in POINTS:
                    records.append({"regime": r, "seed": s, "contract": c, "photons_per_mac": p,
                                    "accuracy": acc.get((r, s, c, p), 0.5)})
    assert nr.anchor(acc, ideal, {"records": records}) == []
    records[1]["accuracy"] += 0.01
    assert len(nr.anchor(acc, ideal, {"records": records})) == 1


def test_grid_constants_match_the_registration():
    assert [n for n, _, _ in nr.NEW_REGIMES] == ["e047-aware-300", "e047-aware-1000", "e047-aware-3000"]
    assert all(c == "C3" for _, c, _ in nr.NEW_REGIMES)
    assert len(nr.regime_names()) * len(nr.SEEDS) == 18
    assert 18 * len(nr.EVAL_CONTRACTS) * 8 == 288
    assert nr.PRIMARY == ("e047-aware-1000", "noise-aware-1000", "C3", 1000.0)
    assert math.isclose(nr.RECOVERY_MARGIN, 0.05)
