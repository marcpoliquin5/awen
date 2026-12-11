"""Unit tests for the E-040 width-scaling engine on synthetic inputs (the registered run is not run here).

The assumption document is the repository file with every published energy value scaled by 3, so no registered
E-040 figure is computed by these tests; stored E-024/E-036 inputs are built synthetically from the engine.
"""
import copy
import json
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

from awen_models import energy_accounting as ea  # noqa: E402
from awen_models import width_scaling as ws  # noqa: E402

ASSUMPTIONS = Path(__file__).resolve().parents[2] / "awen-spec" / "hardware_assumptions.yaml"
SCALE = 3.0
VALUE_KEYS = ("energy_per_conversion_pJ", "energy_per_symbol_fJ", "energy_per_pi_pJ", "energy_per_bit_pJ",
              "energy_per_bit_fJ")
SMALL = {"widths": (64, 128), "tile_ks": (16, 64, 128), "positions": (1, 128)}


@pytest.fixture(scope="module")
def doc():
    real = yaml.safe_load(ASSUMPTIONS.read_text(encoding="utf-8"))
    synthetic = copy.deepcopy(real)
    for group in synthetic["parameters"].values():
        for entry in group.values() if isinstance(group, dict) else ():
            if isinstance(entry, dict) and entry.get("kind") == "points":
                for point in entry["points"]:
                    for key in VALUE_KEYS:
                        if key in point:
                            point[key] = point[key] * SCALE
            if isinstance(entry, dict) and entry.get("kind") == "sweep":
                entry["values"] = {k: v * SCALE for k, v in entry["values"].items()}
    synthetic["version"] = "synthetic (repository values x3)"
    return synthetic


def _stored(doc, widths=(64,), tile_ks=ws.ANCHOR_TILE_KS, positions=ws.ANCHOR_POSITIONS):
    """Synthetic stand-ins for the E-024 and E-036 results at the anchor points."""
    counts = {"curve": ws.COUNTS_CURVE, "verdict": "pass", "points": []}
    totals = {"accounting": ws.TOTALS_ACCOUNTING, "verdict": "pass", "points": []}
    for t in tile_ks:
        for n in positions:
            p = ws.point(doc, ws.ANCHOR_WIDTH, t, n, "host_partial_sums")
            counts["points"].append({"arch": "llama", "tile_k": t, "positions": n,
                                     "per_token": dict(p["per_token_counts"])})
            totals["points"].append({"arch": "llama", "tile_k": t, "positions": n, "total_J": {
                "rule": ws.TOTAL_RULE, "by_transmitter": {
                    name: {"min_J": env["min_J_per_token"], "max_J": env["max_J_per_token"]}
                    for name, env in p["by_transmitter"].items()}}})
    return counts, totals


def _closed_form_capture(d, tile_k, positions):
    return ws.call_counts(d, tile_k, positions)


def test_family_at_64_is_the_e020_tiny_llama():
    cfg = ws.family_config(64)
    assert cfg == {"vocab_size": 256, "hidden_size": 64, "intermediate_size": 128, "num_hidden_layers": 2,
                   "num_attention_heads": 4, "num_key_value_heads": 2, "max_position_embeddings": 128,
                   "tie_word_embeddings": False}
    assert ws.projections(ws.family_config(256))[:7] == [(256, 256), (256, 128), (256, 128), (256, 256),
                                                         (256, 512), (256, 512), (512, 256)]
    with pytest.raises(ValueError):
        ws.family_config(48)


def test_family_matches_the_compile_llama_and_conversions_curve_rules():
    pytest.importorskip("torch")
    from awen.compile_llama import TINY_LLAMA
    from awen.conversions_curve import expected_counts

    assert ws.family_config(64) == TINY_LLAMA
    for t in (16, 64, 128):
        for n in (1, 8, 128):
            assert ws.call_counts(64, t, n) == expected_counts(TINY_LLAMA, n, t)


def test_counting_rules_and_per_mac_ratios():
    shapes = ws.projections(ws.family_config(128))
    c = ws.call_counts(128, 64, 3)
    assert c["dac_input"] == sum(3 * i for i, _ in shapes)
    assert c["dac_weight"] == sum(i * o for i, o in shapes)
    assert c["adc"] == sum(3 * o * -(-i // 64) for i, o in shapes)
    assert c["lowered_macs"] == sum(3 * i * o for i, o in shapes)
    single = ws.call_counts(128, 64, 3, "single_readout")
    assert single["adc"] == sum(3 * o for _, o in shapes) and single["dac_input"] == c["dac_input"]
    per = ws.per_token_counts(c, 3)
    assert per["total"] == per["dac_input"] + per["dac_weight"] + per["adc"]
    with pytest.raises(ValueError):
        ws.call_counts(128, 64, 3, "nope")


def test_point_envelopes_shares_and_floor(doc):
    p = ws.point(doc, 128, 64, 128, "host_partial_sums")
    assert ws.check_point(p) == []
    assert p["not_sourced"] == []
    macs = p["lowered_macs_per_token"]
    assert p["conversions_per_mac"]["weight"] == pytest.approx(1 / 128, rel=1e-12)
    for name, env in p["by_transmitter"].items():
        assert env["min_J_per_mac"] <= env["max_J_per_mac"]
        for end in ("min", "max"):
            data = env["ends"][end]
            assert sum(data["share_by_class"].values()) == pytest.approx(1.0, abs=1e-12)
            total = sum(data["J_per_mac_by_class"].values()) * macs
            assert total == pytest.approx(env[f"{end}_J_per_token"], rel=1e-12)
    assert set(p["optical_detection_floor_J_per_mac"]["by_effective_bits"]) == {"4", "6", "8"}
    assert "hypothetical" in ws.point(doc, 64, 256, 1, "host_partial_sums")["tile_k_label"]
    assert "L0" in ws.point(doc, 64, 16, 1, "single_readout")["count_level"]


def test_asymptote_rules_and_saturation(doc):
    per_event = {"input": 4.0, "weight": 10.0, "readout": 6.0}
    assert ws.asymptote(per_event, 16, 2, "host_partial_sums") == pytest.approx(5.0 + 6.0 / 16)
    assert ws.asymptote(per_event, 16, 2, "single_readout") == pytest.approx(5.0)
    points = [ws.point(doc, d, 64, 128, "host_partial_sums") for d in (64, 512, 4096)]
    rows, failures = ws.series(points)
    assert failures == []
    for row in rows:
        values = [row["J_per_mac_by_d"][str(d)] for d in (64, 512, 4096)]
        assert values[0] >= values[1] >= values[2] >= row["asymptote_J_per_mac"] * (1 - 1e-12)
        assert row["ratio_largest_d_to_asymptote"] >= 1 - 1e-12


def test_prediction_p1_is_reported_not_judged():
    rows = [{"adc_rule": "host_partial_sums", "tile_k": 16, "positions": 1, "transmitter": "dml_laser",
             "end": "min", "ratio_largest_d_to_asymptote": 1.05},
            {"adc_rule": "single_readout", "tile_k": 16, "positions": 1, "transmitter": "dml_laser",
             "end": "min", "ratio_largest_d_to_asymptote": 9.0}]
    assert ws.prediction_p1(rows)["outcome"] == "kept"
    rows[0]["ratio_largest_d_to_asymptote"] = 1.2
    out = ws.prediction_p1(rows)
    assert out["outcome"] == "not kept" and out["cases_above_bound"] == ["tile16/P1/dml_laser/min"]


def test_run_passes_on_a_small_synthetic_grid(doc):
    counts, totals = _stored(doc)
    out = ws.run(doc, counts, totals, capture=_closed_form_capture, adc_rules=ws.ADC_RULES, **SMALL)
    assert out["verdict"] == "pass", out["failures"]
    assert len(out["points"]) == 2 * 3 * 2 * 2 and len(out["captures"]) == 12
    assert out["curve"] == ws.CURVE and "no device" in out["claims"]
    json.dumps(out)  # serializable


def test_run_fails_on_tampered_anchor_inputs_and_captures(doc):
    counts, totals = _stored(doc)
    bad_counts = copy.deepcopy(counts)
    bad_counts["points"][0]["per_token"]["adc"] += 1.0
    out = ws.run(doc, bad_counts, totals, capture=_closed_form_capture, **SMALL)
    assert out["verdict"] == "fail" and any("E-024" in f for f in out["failures"]["anchors"])
    bad_totals = copy.deepcopy(totals)
    bad_totals["points"][1]["total_J"]["by_transmitter"]["dml_laser"]["max_J"] *= 1.001
    out = ws.run(doc, counts, bad_totals, capture=_closed_form_capture, **SMALL)
    assert any("E-036" in f for f in out["failures"]["anchors"])
    out = ws.run(doc, counts, totals, input_sha256={"assumptions": "0", "counts": "0", "totals": "0"},
                 capture=_closed_form_capture, **SMALL)
    assert "inputs" in out["failures"]

    def wrong(d, t, n):
        c = ws.call_counts(d, t, n)
        c["adc"] += 1
        return c

    def broken(d, t, n):
        raise ImportError("awen_native missing")

    assert "captures" in ws.run(doc, counts, totals, capture=wrong, **SMALL)["failures"]
    assert len(ws.run(doc, counts, totals, capture=broken, **SMALL)["failures"]["captures"]) == 12
    assert ws.run(doc, counts, totals, capture=None, **SMALL)["failures"]["captures"]


def test_check_point_catches_tampering(doc):
    p = ws.point(doc, 64, 16, 1, "host_partial_sums")
    bad = copy.deepcopy(p)
    bad["by_transmitter"]["dml_laser"]["min_J_per_mac"] *= 2
    assert any("recompute" in f for f in ws.check_point(bad))
    bad = copy.deepcopy(p)
    bad["by_transmitter"]["modulator_eo"]["ends"]["max"]["share_by_class"]["input"] += 0.1
    assert any("shares" in f for f in ws.check_point(bad))


def test_registered_inputs_match_the_preregistration():
    text = (Path(__file__).resolve().parents[2] / "research" / "experiments" / "awen-photon-width-scaling"
            / "PREREGISTRATION.md").read_text(encoding="utf-8")
    for sha in ws.REGISTERED_INPUTS["e040"].values():
        assert sha in text
    assert ws.TOTAL_RULE == ea.TOTAL_RULE_E036 and ws.TRANSMITTERS == tuple(ea.TRANSMITTER_MODELS)


def test_bundled_core_lookup_from_installed_package_uses_checkout(tmp_path, monkeypatch):
    installed = tmp_path / "site-packages" / "awen_models" / "width_scaling.py"
    monkeypatch.setattr(ws, "__file__", str(installed))
    monkeypatch.chdir(ASSUMPTIONS.parents[1])
    expected = json.loads((ASSUMPTIONS.parents[1] / ws.BUNDLED_CAPABILITY).read_text())["matrix_core"]["k"]
    ws.bundled_core_k.cache_clear()
    try:
        assert ws.bundled_core_k() == expected
    finally:
        ws.bundled_core_k.cache_clear()
