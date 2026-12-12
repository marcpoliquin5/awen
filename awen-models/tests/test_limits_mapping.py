"""E-050 driver tests: an independent closed-form recomputation on synthetic inputs and the parsing checks."""

import math

import pytest

from awen_models import limits_mapping as lm


def synthetic_doc(loss=2.0, area=0.2, tpa=(1.0, 1.2, 1.4), p_sat=5.0, il=8.0, rates=(0.1, 0.25)):
    return {"parameters": {
        "waveguide": {"strip_propagation_loss": {"typical": loss}, "strip_effective_area": {"typical": area},
                      "strip_tpa_coefficient": {"low": tpa[0], "typical": tpa[1], "high": tpa[2]}},
        "photodetector": {"saturation_power": {"typical": p_sat}},
        "system": {"end_to_end_optical_loss": {"typical": il}},
        "drift": {"published_designs": {"points": [{"sigma_rad_per_sqrt_s": r} for r in rates]}},
    }}


def independent(doc):
    p = doc["parameters"]
    alpha_per_m = p["waveguide"]["strip_propagation_loss"]["typical"] * math.log(10) / 10 * 100
    area_m2 = p["waveguide"]["strip_effective_area"]["typical"] / 1e12
    r4a = {c: alpha_per_m * area_m2 / (p["waveguide"]["strip_tpa_coefficient"][c] / 1e11) for c in ("low", "typical", "high")}
    il = p["system"]["end_to_end_optical_loss"]["typical"]
    r4b = {x: p["photodetector"]["saturation_power"]["typical"] / 1000 * 64 * math.pow(10, x / 10) for x in (il - 2.5, il)}
    r5 = {(pt["sigma_rad_per_sqrt_s"], t): pt["sigma_rad_per_sqrt_s"] * t ** 0.5
          for pt in p["drift"]["published_designs"]["points"] for t in (1e-9, 5e-11)}
    return r4a, r4b, r5


def test_driver_matches_independent_implementation():
    doc = synthetic_doc()
    res = lm.compute(doc)
    r4a, r4b, r5 = independent(doc)
    assert len(res["values"]) == 15
    for c in r4a:
        assert res["r4a"][c] == pytest.approx(r4a[c], rel=1e-12)
    for x in r4b:
        assert res["r4b"][x] == pytest.approx(r4b[x], rel=1e-12)
    for k in r5:
        assert res["r5"][k] == pytest.approx(r5[k], rel=1e-12)
    for v in res["values"]:
        if v["rule"] == "device_limit":
            assert v["value_w"] == min(r4a[v["tpa_corner"]], r4b[v["loss_db"]])


def test_central_values_follow_the_registration():
    res = lm.compute(synthetic_doc(rates=(0.15, 0.25)))
    assert res["central"]["descriptor.phase_noise_radians"] == pytest.approx(0.25 * math.sqrt(5e-11))
    assert res["central"]["hal.power_handling_mw"] == pytest.approx(min(res["r4a"]["typical"], res["r4b"][8.0]) * 1e3)


def test_code_defaults_are_read_from_the_named_blocks():
    hal = "impl Default for DeviceCapabilities { fn default() -> Self { Self { power_handling_mw: 50.0, max_sustained_power_mw: 50.0, } } }"
    cap = "pub fn pace_like_128() -> Self { AnalogNoiseModel { phase_noise_radians: 0.000_01, } }"
    assert lm.code_defaults(hal, cap) == lm.EXPECTED_DEFAULTS


def test_predictions_follow_the_values():
    doc = synthetic_doc(loss=1.4, area=0.11, tpa=(1.4, 1.5, 1.6), p_sat=6.0, il=10.0, rates=(0.15, 0.25))
    pred = lm.predictions(lm.compute(doc), lm.EXPECTED_DEFAULTS)
    assert {k: v["kept"] for k, v in pred.items()} == {"P1": True, "P2": True, "P3": True, "P4": True}
    bad = lm.predictions(lm.compute(synthetic_doc()), lm.EXPECTED_DEFAULTS)
    assert bad["P1"]["kept"] is False
