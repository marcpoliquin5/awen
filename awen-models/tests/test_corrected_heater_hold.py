"""Synthetic correction anchors; no registered grid is executed by tests."""
import copy

from awen_models.corrected_heater_hold import correction_failures


def synthetic():
    return dict(d=7, positions=2, tile_k=3, adc_rule="synthetic", call_counts={"dac_weight": 10},
                per_token_counts={"dac_weight": 5}, lowered_macs_per_token=10,
                by_transmitter={"synthetic": dict(min_J_per_token=1e-9, max_J_per_token=2e-9,
                    min_J_per_mac=1e-10, max_J_per_mac=2e-10)})


def test_unit_correction_delta_and_reject_unchanged_baseline():
    old = synthetic()
    new = copy.deepcopy(old)
    assert correction_failures([old], [new], old_pJ=2., new_pJ=2000.)
    for bound in ("min", "max"):
        new["by_transmitter"]["synthetic"][bound + "_J_per_token"] += 1998e-12 * 5
        new["by_transmitter"]["synthetic"][bound + "_J_per_mac"] += 1998e-12 * .5
    assert correction_failures([old], [new], old_pJ=2., new_pJ=2000.) == []
    new["call_counts"]["dac_weight"] = 11
    assert any("count mismatch" in f for f in correction_failures([old], [new], old_pJ=2., new_pJ=2000.))


def test_missing_baseline_fails():
    assert correction_failures([synthetic()], [], old_pJ=2., new_pJ=2000.)
