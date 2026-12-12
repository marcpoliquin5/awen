"""awen-spec/hardware_assumptions.yaml: structure, sources and the derived estimates."""

from pathlib import Path
import re

import pytest
import yaml  # required: CI pins pyyaml==6.0.3; a missing yaml must fail, not skip

PATH = Path(__file__).resolve().parents[2] / "awen-spec" / "hardware_assumptions.yaml"
DATA = yaml.safe_load(PATH.read_text(encoding="utf-8"))


def leaves(node, prefix=""):
    for key, value in node.items():
        if isinstance(value, dict) and "unit" in value:
            yield prefix + key, value
        elif isinstance(value, dict):
            yield from leaves(value, prefix + key + ".")


ALL_PARAMS = list(leaves(DATA["parameters"]))
PARAMS = [(n, p) for n, p in ALL_PARAMS if "kind" not in p]  # low/typical/high entries


def test_version_and_sources():
    assert DATA["version"] == "awen.hardware-assumptions.v0"
    for name, src in DATA["sources"].items():
        assert src["type"] in {"measured", "vendor", "estimate"}, name
        if "doi" in src:
            assert src["doi"].startswith("10."), name
        else:
            # MLCommons source records must resolve to a fixed repository revision.
            match = re.fullmatch(
                r"https://github\.com/mlcommons/inference_results_v(\d+\.\d+)/tree/([0-9a-f]{40})/.+",
                src["url"],
            )
            assert match and match[2] == src["commit"], name
            assert re.fullmatch(re.escape(match[1]) + r"-\d{4}", src["result_id"]), name
            assert src["type"] == "measured", name


@pytest.mark.parametrize("name,p", PARAMS, ids=[n for n, _ in PARAMS])
def test_parameter_has_range_unit_and_source(name, p):
    assert {"low", "typical", "high", "unit", "source"} <= set(p), name
    values = [p[k] for k in ("low", "typical", "high") if p[k] is not None]
    assert values == sorted(values), f"{name}: low <= typical <= high"
    sources = p["source"] if isinstance(p["source"], list) else [p["source"]]
    if values:  # a number needs a checked source or an estimate formula
        assert p.get("source_type") == "estimate" or all(s in DATA["sources"] for s in sources), name
    for s in sources:
        assert s is None or s in DATA["sources"], f"{name}: unknown source {s}"
    assert isinstance(p.get("notes"), str) and p["notes"].strip(), f"{name}: every parameter needs notes"


def test_channel_counts_are_not_assumed():
    ch = DATA["parameters"]["channels"]
    assert ch["wavelengths"] is None and ch["modes"] is None and ch["polarizations"] is None


def test_shot_noise_is_a_per_detection_sweep_by_bit_depth():
    h, c = 6.62607015e-34, 299792458.0
    photon = h * c / 1550e-9
    p = DATA["parameters"]["shot_noise"]["shot_noise_energy_per_detection_J"]
    assert p["notes"].strip() and p["source_type"] == "estimate"
    assert p["kind"] == "sweep" and p["sweep_over"] == "effective_bits" and p["unit"] == "J"
    assert not {"low", "typical", "high"} & set(p), "a sweep is not an uncertainty range"
    assert set(p["values"]) == {4, 6, 8}
    for bits, energy in p["values"].items():
        assert energy == pytest.approx(photon * 4 ** bits, rel=2e-3)
    assert "/ N" in p["per_mac_formula"]
    assert "optical_energy_per_mac" not in DATA["parameters"]


def test_system_enob_is_not_an_adc_spec():
    assert DATA["parameters"]["system"]["pace_enob"]["typical"] == 7.61
    assert DATA["parameters"]["system"]["pace_enob"]["source"] == "hua2025"
    adc = DATA["parameters"]["adc"]["published_designs"]["points"]
    assert 7.61 not in [pt["enob_bits"] for pt in adc]
    assert {pt["source"] for pt in adc} == {"ramkaj2020", "lagos2021"}


def test_adc_designs_are_separate_points_matching_formulas():
    p = DATA["parameters"]["adc"]["published_designs"]
    assert p["kind"] == "points" and not {"low", "typical", "high"} & set(p)
    by = {pt["source"]: pt for pt in p["points"]}
    assert by["lagos2021"]["energy_per_conversion_pJ"] == pytest.approx(6.2e-15 * 2 ** 10.0 * 1e12, rel=1e-3)
    assert by["ramkaj2020"]["energy_per_conversion_pJ"] == pytest.approx(158.6e-3 / 5e9 * 1e12, rel=1e-3)
    for pt in p["points"]:
        assert {"enob_bits", "sample_rate_GSps", "energy_per_conversion_pJ"} <= set(pt)


def test_dac_designs_are_separate_points_matching_formulas():
    dac = DATA["parameters"]["dac"]
    assert dac["energy_per_conversion"]["typical"] is None, "no single DAC value; designs stay separate"
    p = dac["published_designs"]
    assert p["kind"] == "points" and not {"low", "typical", "high"} & set(p)
    assert p["source_type"] == "estimate" and set(p["source"]) == {pt["source"] for pt in p["points"]}
    for pt in p["points"]:
        assert DATA["sources"][pt["source"]]["type"] == "measured"
        assert "enob_bits" not in pt, "nominal DAC resolution is not an effective-bits figure"
        assert pt["energy_per_conversion_pJ"] == pytest.approx(pt["power_mW"] / pt["sample_rate_GSps"], rel=1e-3)
        assert f"{pt['power_mW']:g} mW / {pt['sample_rate_GSps']:g} GS/s" in pt["derivation"]


@pytest.mark.parametrize("name,p", ALL_PARAMS, ids=[n for n, _ in ALL_PARAMS])
def test_every_parameter_has_unit_source_and_notes(name, p):
    assert p.get("unit") and "source" in p, name
    assert isinstance(p.get("notes"), str) and p["notes"].strip(), f"{name}: every parameter needs notes"
    assert p.get("kind") in (None, "sweep", "by_device_length_mm", "points"), name


MODULATOR_TYPES = {"tfln_mzm", "silicon_ring", "silicon_mzm", "silicon_unspecified", "unspecified"}


def test_parameter_count():
    assert len(ALL_PARAMS) == 97


def test_modulator_entries_have_device_type_and_separate_bandwidth():
    mod = DATA["parameters"]["modulator"]
    for name, p in mod.items():
        assert p.get("type") in MODULATOR_TYPES, name
    bw = mod["tfln_electro_optic_bandwidth_3dB"]
    assert bw["unit"] == "GHz" and bw["source"] == "wang2018"
    assert bw["kind"] == "by_device_length_mm" and bw["values"] == {5: 100.0, 10: 80.0, 20: None}
    vpi = mod["tfln_half_wave_voltage"]
    assert vpi["kind"] == "by_device_length_mm" and vpi["values"] == {5: 4.4, 10: 2.3, 20: 1.4}
    assert mod["tfln_data_rate"]["unit"] == "Gbit/s"  # a data rate is not a bandwidth


def test_modulator_points_are_measured_and_energy_per_symbol_stays_null():
    mod = DATA["parameters"]["modulator"]
    assert mod["energy_per_symbol"]["typical"] is None, "no single modulator value; points stay separate"
    p = mod["published_designs"]
    assert p["kind"] == "points" and not {"low", "typical", "high"} & set(p) and p["unit"] == "fJ"
    assert set(p["source"]) == {pt["source"] for pt in p["points"]} == {"timurdogan2014"}
    by = {pt["basis"]: pt for pt in p["points"]}
    assert by["per_full_swing_transition"]["energy_per_symbol_fJ"] == 3.65
    # The paper's per-bit figure is switching energy / 4 (equiprobable NRZ transitions).
    assert by["per_bit_nrz_ook"]["energy_per_symbol_fJ"] == pytest.approx(3.65 / 4, abs=0.005)
    assert "not an analog" in p["notes"]


def test_memory_hbm2_point_matches_oconnor2017_quote():
    mem = DATA["parameters"]["memory"]
    assert mem["access_energy_per_bit"]["typical"] is None, "no single memory value; points stay separate"
    p = mem["published_designs"]
    assert p["kind"] == "points" and not {"low", "typical", "high"} & set(p) and p["unit"] == "pJ/bit"
    assert p["source_type"] == "measured" and set(p["source"]) == {pt["source"] for pt in p["points"]} == {"oconnor2017"}
    pt = p["points"][0]
    assert pt["technology"] == "HBM2" and pt["basis"] == "access_per_bit"
    assert pt["energy_per_bit_pJ"] == 3.97
    assert "3.97 pJ/bit" in pt["derivation"]
    assert DATA["sources"]["oconnor2017"]["doi"] == "10.1145/3123939.3124545"
    assert DATA["parameters"]["system"]["host_transfer_energy"]["typical"] is None


def test_phase_shifter_harris2014_values_and_published_pi_energy():
    ps = DATA["parameters"]["phase_shifter"]
    power = ps["thermo_optic_power_per_pi"]
    assert power["typical"] == 24.77 and power["low"] == 24.34 and power["high"] == 25.20
    assert power["source"] == "harris2014" and power["unit"] == "mW"
    time = ps["thermo_optic_reconfiguration_time"]
    assert time["typical"] == 2.69 and time["source"] == "harris2014" and time["unit"] == "us"
    p = ps["published_designs"]
    assert p["kind"] == "points" and not {"low", "typical", "high"} & set(p) and p["unit"] == "pJ"
    assert p["source_type"] == "estimate" and set(p["source"]) == {pt["source"] for pt in p["points"]} == {"harris2014"}
    pt = p["points"][0]
    assert pt["basis"] == "pi_reconfiguration_P_times_tau"
    assert pt["power_per_pi_mW"] == 24.77 and pt["reconfiguration_time_us"] == 2.69
    # Table I's product is mW*us: milli * micro = nano, not pico.
    assert pt["energy_per_pi_pJ"] == 66.9 * 1e-3 * 1e-6 / 1e-12
    assert pt["energy_per_pi_pJ"] == pytest.approx(
        pt["power_per_pi_mW"] * pt["reconfiguration_time_us"] * 1000, rel=.01)
    assert "Table I" in pt["derivation"] and "66.9" in pt["derivation"]
    assert DATA["sources"]["harris2014"]["doi"] == "10.1364/OE.22.010487"
    assert "24.77" in DATA["sources"]["harris2014"]["note"]


def test_phase_shifter_harris2014_insertion_loss_is_per_device_not_mzi_or_path():
    loss = DATA["parameters"]["phase_shifter"]["thermo_optic_insertion_loss"]
    assert (loss["low"], loss["typical"], loss["high"]) == (0.10, 0.23, 0.36)
    assert loss["low"] == pytest.approx(0.23 - 0.13) and loss["high"] == pytest.approx(0.23 + 0.13)
    assert loss["source"] == "harris2014" and loss["unit"] == "dB" and "source_type" not in loss
    assert "21 devices" in loss["notes"] and "not an MZI insertion loss" in loss["notes"]
    assert "0.23 ± 0.13 dB" in DATA["sources"]["harris2014"]["note"]
    # a per-heater loss is not the MZI loss nor the contract's total laser-to-detector loss
    assert DATA["parameters"]["mzi"]["insertion_loss"]["source"] == "bandyopadhyay2024"


def test_mzi_demarinis2021_extinction_ratio_is_not_a_crosstalk():
    mzi = DATA["parameters"]["mzi"]
    er = mzi["extinction_ratio"]
    assert (er["low"], er["typical"], er["high"]) == (22.9, 26.8, 42.5)
    assert er["low"] < er["typical"] < er["high"]
    assert er["unit"] == "dB" and er["source"] == "demarinis2021" and "source_type" not in er
    assert "not mean ± sigma" in er["notes"] and "not a crosstalk" in er["notes"]
    src = DATA["sources"]["demarinis2021"]
    assert src["doi"] == "10.3390/app11136232" and src["type"] == "measured"
    assert "Applied Sciences 11(13), 6232 (2021)" in src["citation"]
    for quoted in ("26.8 dB", "42.5 dB", "22.9 dB", "sigma = 4.2 dB", "approximately 0.7 dB"):
        assert quoted in src["note"], quoted
    # the contract's tile-level crosstalk stays unsourced (D-043); the MZI loss is bandyopadhyay2024 (D-056)
    assert (mzi["crosstalk"]["low"], mzi["crosstalk"]["typical"], mzi["crosstalk"]["high"]) == (None, None, None)
    assert "D-043" in mzi["crosstalk"]["notes"]


def test_laser_vaskasi2022_rin_bound_and_linewidth_points():
    laser = DATA["parameters"]["laser"]
    rin, lw = laser["rin"], laser["linewidth"]
    # a stated upper bound, not a level: only the high (noisiest) corner is filled (D-044)
    assert (rin["low"], rin["typical"], rin["high"]) == (None, None, -150.0)
    assert rin["unit"] == "dB/Hz" and rin["source"] == "vaskasi2022" and "source_type" not in rin
    assert "up to 6 GHz" in rin["notes"] and "extrapolation" in rin["notes"] and "D-044" in rin["notes"]
    assert (lw["low"], lw["typical"], lw["high"]) == (28000.0, None, 440000.0)
    assert lw["unit"] == "Hz" and lw["source"] == "vaskasi2022" and "not a spread" in lw["notes"]
    src = DATA["sources"]["vaskasi2022"]
    assert src["doi"] == "10.1364/OE.462051" and src["type"] == "measured"
    assert "Optics Express 30(15), 27983 (2022)" in src["citation"]
    for quoted in ("below -150 dB/Hz up to 6 GHz", "440 kHz", "28 kHz", "8870 Hz^2/Hz", "140 x 10^3 Hz^2/Hz"):
        assert quoted in src["note"], quoted
    # the wall-plug efficiency entry keeps its earlier source
    assert laser["wall_plug_efficiency"]["source"] == "diamantopoulos2021"


def test_photodetector_chen2016_bandwidth_and_dark_current():
    pd = DATA["parameters"]["photodetector"]
    bw, dark = pd["bandwidth"], pd["dark_current"]
    assert (bw["low"], bw["typical"], bw["high"]) == (None, 67.0, None)
    assert bw["unit"] == "GHz" and bw["source"] == "chen2016" and "source_type" not in bw
    assert "-1 V, 1550 nm" in bw["notes"] and "not a whole-receiver" in bw["notes"]
    assert (dark["low"], dark["typical"], dark["high"]) == (2.0, 2.4, 2.8)
    assert dark["low"] == pytest.approx(2.4 - 0.4) and dark["high"] == pytest.approx(2.4 + 0.4)
    assert dark["unit"] == "nA" and dark["source"] == "chen2016" and "source_type" not in dark
    src = DATA["sources"]["chen2016"]
    assert src["doi"] == "10.1364/OE.24.004622" and src["type"] == "measured"
    assert "Optics Express 24(5), 4622 (2016)" in src["citation"]
    assert "2.4 nA (sd 0.4 nA)" in src["note"] and "~67 GHz at -1 V, 1550 nm" in src["note"]
    # responsivity keeps its hua2025 value; chen2016 responsivity is noted in the source only
    assert pd["responsivity"]["source"] == "hua2025"


def test_laser_diamantopoulos2021_wpe_and_published_energy_per_bit():
    laser = DATA["parameters"]["laser"]
    wpe = laser["wall_plug_efficiency"]
    assert wpe["typical"] == 0.0644 and wpe["source"] == "diamantopoulos2021" and wpe["unit"] == "fraction"
    p = laser["published_designs"]
    assert p["kind"] == "points" and not {"low", "typical", "high"} & set(p) and p["unit"] == "pJ/bit"
    assert p["source_type"] == "estimate" and set(p["source"]) == {pt["source"] for pt in p["points"]} == {"diamantopoulos2021"}
    assert len(p["points"]) == 2
    by = {pt["basis"]: pt for pt in p["points"]}
    assert by["dc_energy_per_bit_25C"]["energy_per_bit_pJ"] == 0.17
    assert by["dc_energy_per_bit_50C"]["energy_per_bit_pJ"] == 0.34
    assert by["dc_energy_per_bit_25C"]["dc_power_mW"] == 19.565
    assert by["dc_energy_per_bit_50C"]["dc_power_mW"] == 38.656
    assert "0.17" in by["dc_energy_per_bit_25C"]["derivation"]
    assert DATA["sources"]["diamantopoulos2021"]["doi"] == "10.3390/photonics8020031"
    assert "19.565" in DATA["sources"]["diamantopoulos2021"]["note"]

def test_thermal_zortman2012_heater_efficiency_and_published_energy_per_bit():
    thermal = DATA["parameters"]["thermal"]
    eff = thermal["heater_efficiency"]
    assert eff["typical"] == 7.0 and eff["source"] == "zortman2012" and eff["unit"] == "uW/GHz"
    p = thermal["published_designs"]
    assert p["kind"] == "points" and p["type"] == "silicon_microdisk_heater" and p["unit"] == "fJ/bit"
    assert p["source_type"] == "estimate" and set(p["source"]) == {pt["source"] for pt in p["points"]} == {"zortman2012"}
    assert len(p["points"]) == 1
    pt = p["points"][0]
    assert pt["basis"] == "realistic_trim_plus_thermal_10Gbps"
    assert pt["energy_per_bit_fJ"] == 180.0
    assert pt["heater_efficiency_uW_per_GHz"] == 7.0
    assert pt["data_rate_Gbps"] == 10.0
    assert "180" in pt["derivation"] and "7" in pt["derivation"]
    assert DATA["sources"]["zortman2012"]["doi"] == "10.1364/ofc.2012.ow4i.5"
    assert "7" in DATA["sources"]["zortman2012"]["note"] and "180" in DATA["sources"]["zortman2012"]["note"]
    # Continuous Watt field stays null; e032-style power readers stay not-sourced without a time model.
    assert DATA["parameters"]["system"]["thermal_stabilization_power"]["typical"] is None


def test_control_sun2016_tuner_logic_power_and_published_energy_per_bit():
    control = DATA["parameters"]["control"]
    logic = control["tuner_logic_power"]
    assert logic["typical"] == 0.74 and logic["source"] == "sun2016" and logic["unit"] == "mW"
    p = control["published_designs"]
    assert p["kind"] == "points" and p["type"] == "microring_tuner_logic" and p["unit"] == "fJ/bit"
    assert p["source_type"] == "estimate" and set(p["source"]) == {pt["source"] for pt in p["points"]} == {"sun2016"}
    assert len(p["points"]) == 1
    pt = p["points"][0]
    assert pt["basis"] == "tuner_logic_power_over_5Gbps"
    assert pt["energy_per_bit_fJ"] == 148.0
    # The point is the stated formula: logic power / data rate.
    assert pt["logic_power_mW"] * 1e-3 / (pt["data_rate_Gbps"] * 1e9) * 1e15 == pytest.approx(pt["energy_per_bit_fJ"])
    assert "0.74" in pt["derivation"] and "148" in pt["derivation"]
    src = DATA["sources"]["sun2016"]
    assert src["doi"] == "10.1109/JSSC.2016.2519390" and src["type"] == "measured"
    assert "0.74 mW" in src["note"] and "1721.1/99784" in src["note"]
    # Continuous Watt field stays null; e033-style power readers stay not-sourced without a time model.
    assert DATA["parameters"]["system"]["control_electronics_power"]["typical"] is None



def test_host_link_li2018_published_energy_per_bit():
    assert DATA["parameters"]["system"]["host_transfer_energy"]["typical"] is None, (
        "scalar stays null so e028-e034 keep host energy not sourced; points are separate"
    )
    p = DATA["parameters"]["host_link"]["published_designs"]
    assert p["kind"] == "points" and p["type"] == "pcie_gen4_phy_transceiver" and p["unit"] == "pJ/bit"
    assert p["source_type"] == "measured" and set(p["source"]) == {pt["source"] for pt in p["points"]} == {"li2018"}
    assert len(p["points"]) == 1
    pt = p["points"][0]
    assert pt["basis"] == "phy_transceiver_tx_rx"
    assert pt["energy_per_bit_pJ"] == 7.5
    assert pt["energy_per_byte_pJ"] == 60.0
    assert pt["energy_per_bit_pJ"] * 8 == pt["energy_per_byte_pJ"]
    assert "7.5" in pt["derivation"] and "60" in pt["derivation"]
    src = DATA["sources"]["li2018"]
    assert src["doi"] == "10.1109/ASSCC.2018.8579314" and src["type"] == "measured"
    assert "7.5" in src["note"] and "transceiver" in src["note"].lower()
    notes = DATA["parameters"]["system"]["host_transfer_energy"]["notes"]
    assert "li2018" in notes and "1.93" in notes and "167.9" in notes


def test_drift_elmas2025_published_phase_random_walk_points():
    p = DATA["parameters"]["drift"]["published_designs"]
    assert p["kind"] == "points" and p["type"] == "input_fiber_relative_phase_random_walk"
    assert p["unit"] == "rad/sqrt(s)" and p["source_type"] == "measured"
    assert set(p["source"]) == {pt["source"] for pt in p["points"]} == {"elmas2025"}
    assert sorted(pt["sigma_rad_per_sqrt_s"] for pt in p["points"]) == [0.15, 0.25]
    for pt in p["points"]:
        assert pt["basis"].startswith("brownian_fit_to_") and "Fig." in pt["evidence"]
    src = DATA["sources"]["elmas2025"]
    assert src["doi"] == "10.1364/AO.560370" and src["type"] == "measured"
    assert "2606.25196" in src["note"] and "not a directly reported measured statistic" in src["note"]
    # A proxy for the E-023 time axis only: not on-chip weight drift.
    assert "not drift of programmed" in p["notes"]


def test_photodetector_quantum_efficiency_is_an_estimate_from_chen2016_responsivity():
    h, c, q = 6.62607015e-34, 299792458.0, 1.602176634e-19
    k = h * c / (q * 1550e-9)  # W/A, about 0.79990
    pd = DATA["parameters"]["photodetector"]
    qe = pd["quantum_efficiency"]
    assert qe["unit"] == "fraction" and qe["source"] == "chen2016" and qe["source_type"] == "estimate"
    for corner, responsivity in (("low", 0.69), ("typical", 0.74), ("high", 0.79)):
        assert qe[corner] == round(k * responsivity, 3), corner
        assert 0.0 < qe[corner] <= 1.0
    assert "0.79990" in qe["notes"] and "D-045" in qe["notes"] and "not a reported value" in qe["notes"]
    note = DATA["sources"]["chen2016"]["note"]
    assert "mean 0.74 A/W (1550 nm)" in note and "sd 0.05 A/W" in note
    # the measured responsivity entry and its source are untouched
    assert pd["responsivity"]["typical"] == 1.0 and pd["responsivity"]["source"] == "hua2025"



def test_d056_sourced_values():
    p = DATA["parameters"]
    corners = lambda e: (e["low"], e["typical"], e["high"])
    loss = p["mzi"]["insertion_loss"]
    assert corners(loss) == (0.17, 0.22, 0.27) and loss["unit"] == "dB" and loss["source"] == "bandyopadhyay2024"
    assert loss["low"] == pytest.approx(0.22 - 0.05) and loss["high"] == pytest.approx(0.22 + 0.05)
    assert "Per MZI, not a total path loss" in loss["notes"]
    assert corners(p["host_link"]["gpu_kernel_launch_overhead"]) == (1063.0, 1081.0, 1258.0)
    assert corners(p["host_link"]["pcie_small_read_latency"]) == (520.0, 547.0, 947.0)
    assert corners(p["receiver"]["tia_input_noise_current"]) == (None, 2.83, None)
    assert p["receiver"]["tia_power_per_channel"]["typical"] == pytest.approx(85.0 / 4)
    spd = p["single_photon_detector"]
    assert (spd["system_detection_efficiency"]["typical"], spd["dark_count_rate"]["typical"],
            spd["timing_jitter"]["typical"], spd["max_count_rate"]["typical"]) == (0.98, 0.01, 150.0, 1.5e6)
    assert spd["max_count_rate"]["unit"] == "kHz"
    dndt = p["thermal"]["silicon_thermo_optic_coefficient"]
    assert dndt["typical"] == 1.87e-4 and dndt["unit"] == "1/K" and dndt["source"] == "frey2006"
    for name, doi in (("bandyopadhyay2024", "10.1038/s41566-024-01567-z"), ("takahashi2023", "10.1587/elex.20.20230339"),
                      ("zhang2020", "10.1109/IPDPS47924.2020.00057"), ("neugebauer2018", "10.1145/3230543.3230560"),
                      ("reddy2020", "10.1364/OPTICA.400751"), ("marsili2013", "10.1038/nphoton.2013.13"),
                      ("craiciu2023", "10.1364/OPTICA.478960"), ("frey2006", "10.1117/12.672850")):
        src = DATA["sources"][name]
        assert src["doi"] == doi and src["type"] == "measured" and "checked 2026-12-11" in src["note"], name
    for name in ("insertion_loss", "gpu_kernel_launch_overhead", "pcie_small_read_latency", "tia_input_noise_current",
                 "tia_power_per_channel", "silicon_thermo_optic_coefficient"):
        entry = next(e for group in p.values() if isinstance(group, dict) for k, e in group.items() if k == name)
        assert "D-056" in entry["notes"], name



def test_d057_values_and_estimates():
    import math
    p = DATA["parameters"]
    pe = p["mzi"]["phase_error_after_calibration"]
    assert (pe["typical"], pe["high"]) == (0.00942, 0.0471) and pe["unit"] == "rad"
    assert pe["typical"] == pytest.approx(0.003 * math.pi, abs=1e-5) and pe["high"] == pytest.approx(0.015 * math.pi, abs=1e-4)
    assert p["phase_shifter"]["thermal_crosstalk_nearest"]["typical"] == 0.00735
    tk = p["phase_shifter"]["thermo_optic_phase_per_kelvin"]
    assert tk["source_type"] == "estimate" and tk["high"] == pytest.approx(2 * math.pi * 61.6e-6 * 1.87e-4 / 1.55e-6, abs=1e-4)
    ct = p["laser"]["coherence_time"]
    assert ct["source_type"] == "estimate"
    assert ct["low"] == pytest.approx(1e6 / (math.pi * 440e3), abs=1e-3) and ct["high"] == pytest.approx(1e6 / (math.pi * 28e3), abs=1e-2)
    assert p["system"]["end_to_end_optical_loss"]["typical"] == 10.0
    assert p["receiver"]["tia_energy_per_bit"]["typical"] == pytest.approx(85.0 / 4 / 25)
    d = p["digital"]
    assert (d["int8_add_energy"]["typical"], d["int32_add_energy"]["typical"], d["int8_mult_energy"]["typical"],
            d["fp16_add_energy"]["typical"], d["fp16_mult_energy"]["typical"], d["cpu_instruction_energy"]["typical"]) == (
        0.03, 0.1, 0.2, 0.4, 1.1, 70.0)
    assert (d["dram_access_energy_64bit"]["low"], d["dram_access_energy_64bit"]["high"]) == (1300.0, 2600.0)
    assert all(e["source"] == "horowitz2014" and e["source_type"] == "estimate" for e in d.values())
    src = DATA["sources"]["horowitz2014"]
    assert src["doi"] == "10.1109/ISSCC.2014.6757323" and src["type"] == "estimate" and "not measurements" in src["note"]



def test_d058_pace_and_ring_values():
    p = DATA["parameters"]
    lat = p["system"]["pace_loop_latency"]
    assert (lat["typical"], lat["high"], lat["source"]) == (5.0, 26.0, "hua2025") and "3 ns" in lat["notes"]
    bound = p["laser"]["pace_total_power_bound"]
    assert bound["high"] == 4 * 30.0 and bound["source_type"] == "estimate"
    q = p["microring"]["quality_factor"]
    assert (q["typical"], q["source"]) == (6000.0, "huang2020")
    lw = p["microring"]["resonance_linewidth"]
    assert lw["source_type"] == "estimate" and lw["typical"] == pytest.approx(299792458 / 1.55e-6 / 6000 / 1e9, abs=0.05)
    assert DATA["sources"]["huang2020"]["doi"] == "10.1063/1.5144121"



def test_d060_adc_bits_and_power_limit_inputs():
    p = DATA["parameters"]
    adc = p["adc"]["pace_comparator_resolution"]
    assert (adc["typical"], adc["unit"], adc["source"]) == (8, "bits", "hua2025")
    assert "8-bit analog-to-digital converter" in DATA["sources"]["hua2025"]["note"]
    assert p["photodetector"]["saturation_power"]["typical"] == 6.0
    assert p["thermal"]["silicon_tpa_coefficient"]["typical"] == 0.8
    assert DATA["sources"]["byrd2017"]["doi"] == "10.1364/OL.42.000851"
    assert DATA["sources"]["dinu2003"]["doi"] == "10.1063/1.1571665"


def test_d061_noise_mapping_entries_equal_the_stored_e047_result():
    import json
    result = json.loads((PATH.parents[1] / "awen-models/results/noise-mapping/results.json").read_text(encoding="utf-8"))
    assert result["verdict"] == "pass" and result["registration"] == "e047"
    c = result["central"]
    nm = DATA["parameters"]["noise_mapping"]
    assert nm["thermal_noise_electrons"]["typical"] == round(c["contract.thermal_noise_electrons"]["typical"], 1)
    for corner in ("low", "typical", "high"):
        assert nm["adjacent_crosstalk"][corner] == round(c["contract.crosstalk_db"][corner], 2)
    for name in ("shot", "thermal", "detector"):
        assert nm[f"pace_like_{name}_noise_fraction"]["typical"] == pytest.approx(
            c[f"descriptor.{name}_noise_fraction"]["typical"], rel=1e-3)
    assert all(e["source_type"] == "estimate" and "E-047" in e["notes"] for e in nm.values())


def test_d065_waveguide_hysteresis_and_dispatch():
    p = DATA["parameters"]
    w = p["waveguide"]
    assert (w["strip_propagation_loss"]["typical"], w["strip_effective_area"]["typical"],
            w["strip_tpa_coefficient"]["typical"], w["free_carrier_lifetime"]["typical"]) == (1.4, 0.11, 1.5, 0.8)
    assert all(e["source"] == "gilmolina2018" for e in w.values())
    h = p["phase_shifter"]["hysteresis_bound"]
    assert h["high"] == pytest.approx(4e-6 * 32.10 / 5.18e-3, abs=5e-4) and h["source_type"] == "estimate"
    g = p["host_link"]["gpu_kernel_launch_latency_a100"]
    assert (g["low"], g["high"], g["source"]) == (1770.0, 1830.0, "siefert2023")
    for name, doi in (("gilmolina2018", "10.1063/1.5023589"), ("xue2025", "10.1364/OE.570940"),
                      ("siefert2023", "10.1145/3624062.3624203")):
        assert DATA["sources"][name]["doi"] == doi and DATA["sources"][name]["type"] == "measured"


def test_d069_limits_mapping_entries_equal_the_stored_e050_result():
    import json
    result = json.loads((PATH.parents[1] / "awen-models/results/limits-mapping/results.json").read_text(encoding="utf-8"))
    assert result["verdict"] == "pass" and result["registration"] == "e050"
    lm = DATA["parameters"]["limits_mapping"]
    assert lm["device_optical_power_limit"]["typical"] == round(result["central"]["hal.power_handling_mw"], 1)
    assert lm["per_sample_phase_noise"]["typical"] == pytest.approx(result["central"]["descriptor.phase_noise_radians"], rel=1e-3)
    assert all(e["source_type"] == "estimate" and "E-050" in e["notes"] for e in lm.values())


def test_d071_gsps_adc_points_are_separate_and_match_their_derivations():
    adc = DATA["parameters"]["adc"]
    g = adc["gsps_low_resolution_designs"]
    assert g["kind"] == "points" and not {"low", "typical", "high"} & set(g)
    by = {(pt["source"], pt["sample_rate_GSps"]): pt for pt in g["points"]}
    assert by[("yonar2023", 1.25)]["energy_per_conversion_pJ"] == pytest.approx(1.9 / 1.25, rel=1e-3)
    assert by[("lyu2020", 4.0)]["energy_per_conversion_pJ"] == pytest.approx(11.7 / 4.0, rel=1e-3)
    assert by[("tao2026", 4.8)]["energy_per_conversion_pJ"] == pytest.approx(10.4 / 4.8, rel=2e-3)  # 2.17, D-072
    assert (by[("kull2018", 48.0)]["energy_per_conversion_pJ"], by[("kull2018", 72.0)]["energy_per_conversion_pJ"]) == (2.0, 3.3)
    for pt in g["points"]:
        assert 7 <= pt["nominal_bits"] <= 8 and pt["sample_rate_GSps"] >= 1.0
    # the energy accounting reads published_designs only; it keeps its two original points
    assert {pt["source"] for pt in adc["published_designs"]["points"]} == {"ramkaj2020", "lagos2021"}


def test_electronic_baseline_mlperf_v50_power_point():
    p = DATA["parameters"]["electronic_baseline"]["published_designs"]
    assert p["kind"] == "points" and p["type"] == "mlperf_inference_power_system" and p["unit"] == "J/token"
    assert p["source_type"] == "measured" and set(p["source"]) == {pt["source"] for pt in p["points"]} == {"mlperf_v50_0023"}
    assert len(p["points"]) == 1
    pt = p["points"][0]
    assert (pt["benchmark"], pt["scenario"], pt["division"]) == ("llama2-70b-99", "Offline", "closed")
    assert pt["wall_power_W"] == 4952.0463662791 and pt["tokens_per_s"] == 18084.9 and pt["samples_per_s"] == 62.5134
    assert pt["energy_per_token_J"] == pytest.approx(pt["wall_power_W"] / pt["tokens_per_s"], rel=1e-7)
    assert pt["energy_per_sample_J"] == pytest.approx(pt["wall_power_W"] / pt["samples_per_s"], rel=1e-7)
    src = DATA["sources"]["mlperf_v50_0023"]
    assert src["result_id"] == "5.0-0023" and src["type"] == "measured"
    assert "4952.0464" in src["note"] and "2,752" in src["note"]
    notes = p["notes"].lower()
    assert "wall power" in notes and "not a per-mac" in notes
