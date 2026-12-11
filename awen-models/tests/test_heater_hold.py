"""Synthetic dimensional/zero cases, not alternative device assumptions."""
import copy
import math
import subprocess
import sys

import pytest

from awen_models.heater_hold import augment_envelopes, continuous_hold


def inputs(**overrides):
    return dict(heaters=10, phase_pi=.5, p_pi_mW=20., residence_s=2.,
                positions=4, macs_per_position=5) | overrides


def test_units_and_amortization():
    result = continuous_hold(**inputs())
    assert result == pytest.approx(dict(power_W=.1, call_J=.2, J_per_position=.05, J_per_MAC=.01))
    assert continuous_hold(**inputs(positions=8))["J_per_MAC"] == pytest.approx(.005)


@pytest.mark.parametrize("key", ["heaters", "phase_pi", "p_pi_mW", "residence_s"])
def test_zero_preserves_bounds_and_does_not_mutate(key):
    hold = continuous_hold(**inputs(**{key: 0}))
    old = {"synthetic": dict(min_J_per_token=1., max_J_per_token=2., min_J_per_mac=.2, max_J_per_mac=.4,
                             min_picks=["test"], excluded_terms=["test"])}
    saved = copy.deepcopy(old)
    new = augment_envelopes(old, hold)
    assert new["augmented_by_transmitter"] == old == saved
    new["augmented_by_transmitter"]["synthetic"]["min_picks"].append("isolated")
    assert old == saved


@pytest.mark.parametrize("key,value", [("heaters", -1), ("heaters", 1.5), ("positions", 0),
                                      ("macs_per_position", True), ("phase_pi", -1),
                                      ("p_pi_mW", math.inf), ("residence_s", math.nan)])
def test_invalid_inputs(key, value):
    with pytest.raises(ValueError):
        continuous_hold(**inputs(**{key: value}))


def test_installed_pure_api_imports_outside_checkout(tmp_path):
    code = "from awen_models.heater_hold import continuous_hold; print(continuous_hold(heaters=0,phase_pi=0,p_pi_mW=0,residence_s=0,positions=1,macs_per_position=1)['call_J'])"
    assert subprocess.check_output([sys.executable, "-c", code], cwd=tmp_path, text=True).strip() == "0.0"
