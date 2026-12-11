"""E-047 driver tests: an independent closed-form recomputation, synthetic inputs, and the verdict checks."""

import math

import pytest

from awen_models import noise_mapping as nm

Q = 1.602176634e-19


def synthetic_doc():
    """A minimal assumption set with the stored paths the rules read; values are not the real ones."""
    return {"parameters": {
        "receiver": {"tia_input_noise_current": {"typical": 3.0, "unit": "uA", "source": "s1"}},
        "mzi": {"extinction_ratio": {"low": 22.9, "typical": 26.8, "high": 42.5, "unit": "dB", "source": "s2"}},
        "photodetector": {"responsivity": {"typical": 0.8, "unit": "A/W", "source": "s3"},
                          "dark_current": {"typical": 5.0, "unit": "nA", "source": "s4"}},
        "laser": {"pace_total_power_bound": {"high": 200.0, "unit": "mW", "source": "s5"}},
        "system": {"end_to_end_optical_loss": {"typical": 12.0, "unit": "dB", "source": "s6"},
                   "pace_enob": {"typical": 7.0, "unit": "bits", "source": "s7"}},
    }}


def independent(doc):
    """Second implementation in log and ratio form, written apart from the driver."""
    p = doc["parameters"]
    i_meas = p["receiver"]["tia_input_noise_current"]["typical"] * 1e-6
    n25 = i_meas / 25e9 / Q
    density = i_meas / math.sqrt(19.6e9)
    n1 = density * math.sqrt(0.5e9) / 1e9 / Q
    xt = {}
    for er in (22.9, 26.8, 42.5):
        for n in (8, 64, 128):
            xt[(er, n, "spread")] = -er + 10 * (math.log10(n) - math.log10(n - 1))
            xt[(er, n, "adjacent")] = -er + 10 * math.log10(n)
    r3 = {}
    loss = p["system"]["end_to_end_optical_loss"]["typical"]
    for il in (loss - 2.5, loss):
        watts_per_detector = p["laser"]["pace_total_power_bound"]["high"] / 1000 / 64 / 10 ** (il / 10)
        nfs = p["photodetector"]["responsivity"]["typical"] * watts_per_detector * 1e-9 / Q
        dark = math.sqrt(p["photodetector"]["dark_current"]["typical"] * 1e-9 * 1e-9 / Q)
        r3[il] = {"shot_noise_fraction": nfs ** -0.5, "thermal_noise_fraction": n1 / nfs,
                  "detector_noise_fraction": dark / nfs}
        s2 = sum(v * v for v in r3[il].values())
        r3[il]["enob"] = (10 * math.log10(0.5 / s2) - 1.76) / 6.02
    return n25, n1, xt, r3


def test_driver_matches_independent_implementation_on_synthetic_inputs():
    doc = synthetic_doc()
    res = nm.compute(doc)
    n25, n1, xt, r3 = independent(doc)
    assert len(res["points"]) == 26 and len(res["enob_checks"]) == 2
    assert res["r1"][25.0] == pytest.approx(n25, rel=1e-12)
    assert res["r1"][1.0] == pytest.approx(n1, rel=1e-12)
    for pt in res["points"]:
        if pt["rule"] == "R2":
            assert pt["value"] == pytest.approx(xt[(pt["er_db"], pt["depth"], pt["bound"])], rel=1e-12)
        if pt["rule"] == "R3":
            assert pt["value"] == pytest.approx(r3[pt["loss_db"]][pt["quantity"]], rel=1e-12)
    for check in res["enob_checks"]:
        assert check["value"] == pytest.approx(r3[check["loss_db"]]["enob"], rel=1e-12)


def test_central_values_follow_the_registered_choices():
    res = nm.compute(synthetic_doc())
    c = res["central"]
    assert c["contract.thermal_noise_electrons"]["typical"] == res["r1"][25.0]
    assert c["contract.crosstalk_db"]["typical"] == pytest.approx(-26.8 + 10 * math.log10(64 / 63))
    assert c["contract.crosstalk_db"]["low"] == pytest.approx(-42.5 + 10 * math.log10(64 / 63))
    assert c["contract.crosstalk_db"]["high"] == pytest.approx(-22.9 + 10 * math.log10(128))
    assert c["hal.crosstalk_db"] == c["contract.crosstalk_db"]
    assert c["descriptor.shot_noise_fraction"]["typical"] == res["r3"][12.0]["shot_noise_fraction"]


def test_extinction_ratios_outside_the_registered_grid_are_rejected():
    doc = synthetic_doc()
    doc["parameters"]["mzi"]["extinction_ratio"]["typical"] = 25.0
    with pytest.raises(ValueError, match="registered grid"):
        nm.compute(doc)


def test_null_stored_value_is_an_error_not_a_guess():
    doc = synthetic_doc()
    doc["parameters"]["laser"]["pace_total_power_bound"]["high"] = None
    with pytest.raises(ValueError, match="null"):
        nm.compute(doc)


def test_code_defaults_are_read_from_the_named_blocks():
    noise = "impl Default for PhotonicNoiseContract {\n fn default() -> Self { Self { thermal_noise_electrons: 100.0,\n crosstalk_db: Some(-35.0), } } }\nimpl Other { crosstalk_db: Some(-1.0) }"
    cap = "pub fn pace_like_128() -> Self { AnalogNoiseModel { shot_noise_fraction: 0.000_05, thermal_noise_fraction: 0.000_02, phase_noise_radians: 0.000_01, detector_noise_fraction: 0.000_02, } }"
    hal = "impl Default for DeviceCapabilities { fn default() -> Self { Self { crosstalk_db: -20.0, } } }"
    assert nm.code_defaults(noise, cap, hal) == nm.EXPECTED_DEFAULTS


def _registered_commit_available():
    try:
        nm.git_show(nm.REGISTERED_REV["e047"], nm.INPUTS["assumptions"])
        return True
    except Exception:
        return False


@pytest.mark.skipif(not _registered_commit_available(), reason="registered commit not in this clone (shallow checkout)")
def test_changed_input_fails_the_inputs_check():
    real = nm.git_show
    def reader(rev, path):
        data = real(rev, path)
        return data + b"\n# edited\n" if path.endswith("hardware_assumptions.yaml") else data
    result = nm.run("e047", reader=reader)
    assert result["verdict"] == "fail" and any(f["check"] == "inputs" for f in result["failures"])


def test_predictions_logic_on_synthetic_defaults():
    res = nm.compute(synthetic_doc())
    defaults = dict(nm.EXPECTED_DEFAULTS)
    pred = nm.predictions(res, defaults, measured_enob=7.0)
    assert set(pred) == {"P1", "P2", "P3", "P4"}
    assert pred["P1"]["kept"] is False  # synthetic TIA noise moves R1 off the registered 706.5 electrons
    worse = dict(defaults, **{"contract.crosstalk_db": 0.0})
    assert nm.predictions(res, worse, 7.0)["P2"]["kept"] is False
