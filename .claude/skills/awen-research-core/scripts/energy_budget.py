#!/usr/bin/env python3
"""Photonic AI energy-budget calculator (stdlib only).

Every number this prints is an ESTIMATE computed from the inputs you give it.
It is never a device measurement. Label results "estimate (energy_budget.py)"
and name the source of every input when you use them.

Subcommands
-----------
  photon     energy of one photon at a wavelength
  shot       shot-noise photons and optical energy for a target precision
  laser      wall-plug laser energy per MAC including loss, QE and wall-plug efficiency
  db         convert dB <-> linear power ratio
  hold       continuous power to hold thermo-optic phases in a mesh
  convert    awen E-024 conversion counts and system energy per lowered MAC
  width      energy per MAC versus layer width (the E-040 question, closed form)
  adc        ADC energy per conversion from a Walden figure of merit
  radiator   radiator area to reject heat in space (Stefan-Boltzmann)
  solar      solar-array area for a power draw in orbit

Run any subcommand with -h for its inputs. Add --json for machine-readable output.
"""
from __future__ import annotations

import argparse
import json
import math
import sys

H = 6.62607015e-34        # Planck constant, J*s (exact, SI 2019)
C = 299_792_458.0         # speed of light, m/s (exact)
Q = 1.602176634e-19       # elementary charge, C (exact)
SIGMA = 5.670374419e-8    # Stefan-Boltzmann constant, W/(m^2 K^4)
SOLAR_CONSTANT = 1361.0   # W/m^2 at 1 AU (Kopp & Lean 2011)


def photon_energy(wavelength_nm: float) -> float:
    return H * C / (wavelength_nm * 1e-9)


def eng(x: float, unit: str) -> str:
    """Engineering notation with SI prefix."""
    if x == 0 or not math.isfinite(x):
        return f"{x} {unit}"
    prefixes = [(1e12, "T"), (1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"),
                (1e-6, "u"), (1e-9, "n"), (1e-12, "p"), (1e-15, "f"), (1e-18, "a"), (1e-21, "z")]
    for scale, p in prefixes:
        if abs(x) >= scale:
            return f"{x / scale:.4g} {p}{unit}"
    return f"{x:.4g} {unit}"


def emit(args, rows: dict, notes: list[str]) -> None:
    if getattr(args, "json", False):
        print(json.dumps({"label": "estimate (energy_budget.py)", "results": rows, "notes": notes}, indent=2))
        return
    width = max(len(k) for k in rows) if rows else 0
    for k, v in rows.items():
        print(f"{k.ljust(width)}  {v}")
    for n in notes:
        print(f"note: {n}")
    print("label: estimate (energy_budget.py); cite the source of every input")


# ---------------------------------------------------------------- subcommands

def cmd_photon(a):
    e = photon_energy(a.wavelength_nm)
    emit(a, {"wavelength": f"{a.wavelength_nm} nm", "photon_energy_J": f"{e:.6e}",
             "photon_energy_eV": f"{e / Q:.4f}"}, [])


def shot_photons(bits: float) -> float:
    # SNR = sqrt(n) for Poisson counts; one bit per factor 2 in SNR => n = 4^bits.
    return 4.0 ** bits


def cmd_shot(a):
    n = shot_photons(a.bits)
    e_det = n * photon_energy(a.wavelength_nm)
    rows = {"effective_bits": a.bits, "detected_photons_per_readout": f"{n:.6g}",
            "optical_energy_per_readout": eng(e_det, "J")}
    if a.tile_k:
        rows["optical_energy_per_MAC (shared over tile_k)"] = eng(e_det / a.tile_k, "J")
    emit(a, rows, ["optics only (detected light); not laser wall-plug, not a system energy",
                   "rule n = 4^bits matches awen shot_noise.shot_noise_energy_per_detection_J and E-015"])


def cmd_db(a):
    if a.db is not None:
        emit(a, {"dB": a.db, "linear_ratio": f"{10 ** (a.db / 10):.6g}"}, [])
    else:
        emit(a, {"linear_ratio": a.ratio, "dB": f"{10 * math.log10(a.ratio):.4f}"}, [])


def cmd_laser(a):
    n = a.photons if a.photons else shot_photons(a.bits)
    e_det = n * photon_energy(a.wavelength_nm)
    loss = 10 ** (a.loss_db / 10)
    e_optical_out = e_det * loss / a.qe            # light the laser must emit
    e_wall = e_optical_out / a.wpe                  # electricity into the laser
    rows = {"detected_photons_per_readout": f"{n:.6g}",
            "path_loss": f"{a.loss_db} dB (x{loss:.4g})",
            "detector_QE": a.qe, "laser_wall_plug_eff": a.wpe,
            "laser_electrical_energy_per_readout": eng(e_wall, "J"),
            "laser_electrical_energy_per_MAC": eng(e_wall / a.tile_k, "J")}
    emit(a, rows, ["per MAC = per readout / tile_k (one detection sums tile_k products)",
                   "excludes laser drivers, TEC and splitting to multiple channels unless folded into loss_db"])


def cmd_hold(a):
    if a.mesh_n:
        mzis = a.mesh_n * (a.mesh_n - 1) // 2          # Clements/Reck N x N unitary
        shifters = mzis * a.shifters_per_mzi
    else:
        mzis, shifters = None, a.shifters
    p = shifters * a.avg_phase_fraction * a.p_pi_mw * 1e-3
    rows = {"MZIs": mzis if mzis is not None else "n/a", "phase_shifters": shifters,
            "avg_phase / pi": a.avg_phase_fraction, "P_pi": f"{a.p_pi_mw} mW",
            "continuous_hold_power": eng(p, "W")}
    notes = ["thermo-optic hold power is continuous while the weights are held; non-volatile shifters avoid it",
             "one unitary only: an SVD weight matrix uses two meshes plus a diagonal"]
    if a.mac_rate:
        rows["hold_energy_per_MAC at mac_rate"] = eng(p / a.mac_rate, "J")
    emit(a, rows, notes)


def counts(P: int, inner: int, outputs: int, tile_k: int) -> dict:
    """awen E-024 counting rule for one lowered GEMM call (host partial sums)."""
    return {"dac_input": P * inner, "dac_weight": inner * outputs,
            "adc": P * outputs * math.ceil(inner / tile_k), "macs": P * inner * outputs}


def energy_per_mac(P, inner, outputs, tile_k, e_in, e_w, e_adc, adc_rule="host_partial_sums"):
    c = counts(P, inner, outputs, tile_k)
    if adc_rule == "single_readout":
        c["adc"] = P * outputs
    parts = {"input_side": c["dac_input"] * e_in / c["macs"],
             "weight_side": c["dac_weight"] * e_w / c["macs"],
             "readout_side": c["adc"] * e_adc / c["macs"]}
    return c, parts, sum(parts.values())


def cmd_convert(a):
    e_in, e_w, e_adc = a.e_in_pj * 1e-12, a.e_w_pj * 1e-12, a.e_adc_pj * 1e-12
    c, parts, total = energy_per_mac(a.P, a.inner, a.outputs, a.tile_k, e_in, e_w, e_adc, a.adc_rule)
    rows = {f"count_{k}": v for k, v in c.items()}
    rows.update({f"per_MAC_{k}": eng(v, "J") for k, v in parts.items()})
    rows["per_MAC_total"] = eng(total, "J")
    asym = e_in / a.outputs + e_w / a.P + e_adc / (a.tile_k if a.adc_rule == "host_partial_sums" else a.inner)
    rows["closed_form e_in/outputs + e_w/P + e_adc/tile_k"] = eng(asym, "J")
    dominant = max(parts, key=parts.get)
    rows["dominant_term"] = f"{dominant} ({100 * parts[dominant] / total:.1f}%)"
    emit(a, rows, [
        "e_in = energy charged per input DAC conversion (awen: DAC + modulator or laser + thermal + control)",
        "e_w = per weight DAC conversion (awen: DAC + weight hold); e_adc = per ADC readout (ADC + optical floor)",
        "host transfer and memory movement add per-code / per-byte terms; see awen_models.energy_accounting",
        "single_readout is a hypothetical analog-accumulation rule, not awen's registered rule"])


def cmd_width(a):
    e_in, e_w, e_adc = a.e_in_pj * 1e-12, a.e_w_pj * 1e-12, a.e_adc_pj * 1e-12
    rows = {}
    for d in a.widths:
        _, parts, total = energy_per_mac(a.P, d, d, a.tile_k, e_in, e_w, e_adc, a.adc_rule)
        dom = max(parts, key=parts.get)
        rows[f"width={d}"] = f"{eng(total, 'J')}/MAC  (dominant: {dom})"
    floor = e_w / a.P + (e_adc / a.tile_k if a.adc_rule == "host_partial_sums" else 0.0)
    rows["width->infinity asymptote"] = eng(floor, "J") + "/MAC"
    emit(a, rows, ["square layer (inner = outputs = width); width alone cannot beat e_w/P + e_adc/tile_k",
                   "this is the closed form, not the registered E-040 run"])


def cmd_adc(a):
    e = a.fom_fj * 1e-15 * 2 ** a.enob
    emit(a, {"Walden_FOM": f"{a.fom_fj} fJ/conv-step", "ENOB": a.enob,
             "energy_per_conversion": eng(e, "J")},
         ["E = FOM_W * 2^ENOB; source FOM values from the Murmann ADC survey or a measured design"])


def cmd_radiator(a):
    # net rejected flux per face: emitted minus absorbed environmental load (Earth IR, albedo, solar)
    flux = a.emissivity * SIGMA * (a.temp_k ** 4 - a.sink_k ** 4) - a.q_env  # W/m^2 per face
    if flux <= 0:
        emit(a, {"net_flux_per_face": f"{flux:.1f} W/m^2"},
             ["environmental load exceeds emission at this temperature: the radiator cannot reject heat"])
        return
    area = a.power_w / (flux * a.faces)
    rows = {"radiator_temp": f"{a.temp_k} K", "sink_temp": f"{a.sink_k} K", "emissivity": a.emissivity,
            "absorbed_env_load": f"{a.q_env} W/m^2", "net_flux_per_face": f"{flux:.1f} W/m^2",
            "faces": a.faces, "radiator_area": f"{area:.3f} m^2"}
    if a.margin:
        rows[f"radiator_area_with_{a.margin:.0%}_margin"] = f"{area * (1 + a.margin):.3f} m^2"
    notes = ["view factor 1; lower radiator temperature -> much larger area (T^4)"]
    if a.q_env == 0:
        notes.insert(0, "ideal minimum: no Earth IR, albedo or solar load (set --q-env; ~100 W/m^2 is a rough LEO "
                        "planning assumption for a non-sun-facing panel, not a sourced value)")
    emit(a, rows, notes)


def cmd_solar(a):
    per_m2 = SOLAR_CONSTANT * a.efficiency * a.packing
    emit(a, {"power_draw": f"{a.power_w} W", "cell_efficiency": a.efficiency, "packing_factor": a.packing,
             "array_output": f"{per_m2:.1f} W/m^2", "array_area_sunlit": f"{a.power_w / per_m2:.3f} m^2"},
         ["sunlit only: add eclipse fraction and battery for LEO; ignores degradation and pointing losses"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--json", action="store_true", help="print JSON")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("photon"); s.add_argument("--wavelength-nm", type=float, default=1550.0)
    s.set_defaults(fn=cmd_photon)

    s = sub.add_parser("shot"); s.add_argument("--bits", type=float, required=True)
    s.add_argument("--wavelength-nm", type=float, default=1550.0)
    s.add_argument("--tile-k", type=int, default=0, help="products summed into one detection")
    s.set_defaults(fn=cmd_shot)

    s = sub.add_parser("db"); g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--db", type=float); g.add_argument("--ratio", type=float)
    s.set_defaults(fn=cmd_db)

    s = sub.add_parser("laser"); g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--bits", type=float); g.add_argument("--photons", type=float)
    s.add_argument("--loss-db", type=float, required=True)
    s.add_argument("--qe", type=float, required=True, help="detector quantum efficiency (0-1)")
    s.add_argument("--wpe", type=float, required=True, help="laser wall-plug efficiency (0-1)")
    s.add_argument("--tile-k", type=int, required=True)
    s.add_argument("--wavelength-nm", type=float, default=1550.0)
    s.set_defaults(fn=cmd_laser)

    s = sub.add_parser("hold"); g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--mesh-n", type=int, help="N for an N x N Clements/Reck mesh")
    g.add_argument("--shifters", type=int, help="explicit phase-shifter count")
    s.add_argument("--shifters-per-mzi", type=int, default=2)
    s.add_argument("--p-pi-mw", type=float, required=True)
    s.add_argument("--avg-phase-fraction", type=float, default=0.5, help="mean phase / pi held (0-2)")
    s.add_argument("--mac-rate", type=float, default=0.0, help="MAC/s, to express hold power per MAC")
    s.set_defaults(fn=cmd_hold)

    for name, fn in (("convert", cmd_convert), ("width", cmd_width)):
        s = sub.add_parser(name)
        s.add_argument("--P", type=int, required=True, help="positions (tokens) per weight load")
        s.add_argument("--tile-k", type=int, required=True)
        s.add_argument("--e-in-pj", type=float, required=True)
        s.add_argument("--e-w-pj", type=float, required=True)
        s.add_argument("--e-adc-pj", type=float, required=True)
        s.add_argument("--adc-rule", choices=["host_partial_sums", "single_readout"], default="host_partial_sums")
        if name == "convert":
            s.add_argument("--inner", type=int, required=True)
            s.add_argument("--outputs", type=int, required=True)
        else:
            s.add_argument("--widths", type=int, nargs="+", default=[64, 128, 256, 512, 1024, 2048, 4096, 8192])
        s.set_defaults(fn=fn)

    s = sub.add_parser("adc"); s.add_argument("--fom-fj", type=float, required=True)
    s.add_argument("--enob", type=float, required=True); s.set_defaults(fn=cmd_adc)

    s = sub.add_parser("radiator"); s.add_argument("--power-w", type=float, required=True)
    s.add_argument("--temp-k", type=float, default=300.0); s.add_argument("--sink-k", type=float, default=3.0)
    s.add_argument("--emissivity", type=float, default=0.9); s.add_argument("--faces", type=int, default=1)
    s.add_argument("--q-env", type=float, default=0.0, help="absorbed environmental flux per face, W/m^2")
    s.add_argument("--margin", type=float, default=0.0, help="design margin fraction, e.g. 0.25")
    s.set_defaults(fn=cmd_radiator)

    s = sub.add_parser("solar"); s.add_argument("--power-w", type=float, required=True)
    s.add_argument("--efficiency", type=float, default=0.30); s.add_argument("--packing", type=float, default=0.85)
    s.set_defaults(fn=cmd_solar)

    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
