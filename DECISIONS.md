# AWEN decisions

Numbered, dated log. Each entry says who decided: **Marc** (Marc Poliquin) or **agent**
(the coding agent, acting under a broader instruction from Marc). Agent decisions that fall
under Master Prompt v2 section 16 are marked **pending Marc's ratification**. Times are ET.

## D-001 · License stays MIT
Decided by: Marc, 2026-10-18 ~11:07 AM ET (group chat).
The code and the bundled model weights stay under the MIT license, deliberately. v2's default
suggestion (Apache-2.0) was considered and not taken. Reversing this needs Marc.

## D-002 · Agent may squash-merge its own PRs after required checks pass
Decided by: Marc, 2026-10-18 ~11:07 AM ET (group chat).
The agent squash-merges its own pull requests once the required quality gate is green. No admin
bypass, no skipped checks, and no `--delete-branch` on a branch that other PRs are stacked on.
Marc does not review every merge; an audit bot reviews each PR after it merges.

## D-003 · Build AWEN in public through PRs with the required gate green
Decided by: Marc, 2026-10-18 (onboarding).
AWEN is built in public in `marcpoliquin5/awen`, through pull requests with the
required quality gate green and no admin bypass.

## D-004 · Truthfulness rule
Decided by: Marc, 2026-10-18 (onboarding).
Truthfulness rule: remove unverified claims (benchmarks, downloads, metrics); keep the
long-range vision of a photonic compute platform (virtual ISA plus a kernel programming
model), described as a goal, not a result.

## D-005 · Master Prompt v2 governs
Decided by: Marc, 2026-10-18 ~11:04 AM ET.
Master Prompt v2 overrides the earlier directive where they conflict. D-002 sets the merge policy.

## D-006 · Merged #51-#122 without human review
Decided by: agent, 2026-10-18 (under Marc's earlier directive); consistent with D-002.
Branch protection required only the quality gate, and Marc had asked for the whole earlier directive to be
carried out. D-002 now makes this the standing policy.

## D-007 · v0.1.0 tag and release
Decided by: agent, 2026-10-18 · pending Marc's ratification.
Tagged and published **v0.1.0** (2026-10-18 09:27 ET; 18 assets, checksums and build
provenance) after a release candidate `v0.1.0-rc.1`. Under v2 section 16 a release tag
needs Marc's approval. Options: (a) ratify as an experimental pre-1.0 release (recommended:
release notes already say simulator-only); (b) mark it pre-release; (c) withdraw it.
No further tags until Marc decides.

## D-008 · AWEN-Mini trained from scratch
Decided by: agent, 2026-10-18 · pending Marc's ratification.
AWEN-Mini was designed and trained **from scratch** (1,016,320 parameters, character level,
Tiny Shakespeare, CPU, PR #83). v2 section 7 says AWEN-Mini should start from a fine-tuned
permissively licensed open model (Qwen3-0.6B/1.7B or SmolLM2-360M/1.7B). Recommendation:
rename the existing model to a test fixture (for example `awen-tiny-char`) and pick an open
base model for AWEN-Mini v0. Base-model choice is Marc's (section 16).

## D-009 · SmolLM2-135M as LoRA/distillation base
Decided by: agent, 2026-10-18 · pending Marc's ratification.
SmolLM2-135M (Apache-2.0) was used as the base for the CPU LoRA and distillation demos
(#91). This is a base-model and teacher choice under section 16.

## D-010 · Own reference physics solvers
Decided by: agent, 2026-10-18 · pending Marc's ratification.
AWEN wrote its own small reference solvers in `awen-physics` (TMM, S-matrix, 1-D FDTD,
BPM, SHG, adjoint) instead of integrating Meep, SAX or gdsfactory. v2 section 8 says not to
write FDTD/BPM/RCWA without a documented gap. Recommendation: keep them as analytic
validation references and add adapters to Meep/SAX before any new solver work.

## D-011 · Studio location
Decided by: agent, 2026-10-18 · pending Marc's ratification.
AWEN Studio was built as a local web app in `awen-studio/` in the main repository (#118).
v2 section 11 places the Studio UI in `awen-labs` after a CLI exists. Options: keep it as a
developer tool here, or move the UI later. Not changed without Marc.

## D-012 · Frontier hypotheses directory
Decided by: agent, 2026-10-18 · pending Marc's ratification.
Frontier hypotheses live in `research/frontier-physics/` (#112). v2 section 12 names
`research/frontier/`. Moving it is a reversal, so it stays until Marc agrees.

## D-013 · 72-paper ledger absent; agent-sourced list kept separate
Decided by: agent, 2026-10-18.
The 72-paper ledger is not available to the agent. Its 15 agent-written, Crossref-checked
entries moved to `research/reference/agent-sourced.json`; `research/ledger/ledger.json` is an empty
index for Marc's export. No entry is invented. `research/ledger/schema.yaml` records the v2 entry fields.

## D-014 · Multiplexing/fractal work location
Decided by: agent, 2026-10-18.
New multiplexing/fractal work goes under `research/experiments/multiplexing-fractal/`
(v2 section 10) and is opened as draft pull requests only, with pilots labeled as pilots
until the hypotheses are pre-registered.

## D-015 · v0.1.0 GitHub release marked pre-release with an experimental notice
Decided by: Marc, 2026-10-18 11:27 AM ET (approved; change made outside this repository's PRs).
The v0.1.0 release page is marked pre-release and carries an experimental notice. The tag
itself (D-007) still needs Marc's ratification, and it is unsigned (see STATUS.md blockers).

## D-016 · awen-labs roadmap copy (awen-labs PR #21)
Decided by: Marc, 2026-10-18 11:27 AM ET (approved; merged in `awen-labs`).

## D-017 · awen-labs site copy and design
Decided by: Marc, 2026-10-18 (his requests, earlier in the session).
The awen-labs site is an interactive 3D storefront, and it uses the "Why we build with light"
mission copy, which Marc approved. Marc declined an investor one-pager.

## D-022 · CUDA lockfile targets cu129, not cu128
Decided by: agent, 2026-10-29 (within the brief's "cu128 or newer" requirement).
The first CUDA lockfile (cu128 index, torch 2.11.0+cu128) failed the required gate's dependency review:
torch 2.11.0 requires `setuptools<82`, and advisory GHSA-h35f-9h28-mq5c is fixed only in setuptools 83.
The cu129 index offers torch 2.13.0+cu129, which allows setuptools 84.2.1, so `requirements/cu129-py312.txt`
replaces the cu128 plan (#183). Rejected: overriding torch's setuptools metadata on cu128 (a pin that
contradicts torch's declared requirement), and cu130 (torch 2.14.1, but needs a CUDA 13 driver). The laptop
driver must support CUDA 12.9. Reversible: regenerate with another backend in `scripts/lock_cu129.sh`.

## D-023 · AWEN-Photon sim-to-real control: model B definition (E-022)
Decided by: agent, 2026-11-01 (registered before any run).
The second, independent noise model for E-005 uses only sourced values from `hardware_assumptions.yaml` v0
(system ENOB 7.61 and weight DAC 8 bits from hua2025, TFLN extinction ratio 30 dB from wang2018), a lumped
output-referred Gaussian term instead of photon counting, per-tile weight scaling and NumPy's PCG64 RNG; see
`research/experiments/awen-photon-sim2real/PREREGISTRATION.md`. Rejected: re-parameterizing the Rust model
(shares code and noise structure with the training model), and using unsourced values such as RIN or MZI
crosstalk. Reversible: a new registration.

## D-024 · AWEN-Photon recalibration-interval curve: drift model (E-023)
Decided by: agent, 2026-11-02 (registered before any run).
Weight drift between calibrations is an independent Gaussian random walk on the programmed weights in normalized
units, reset by each recalibration, with the rms offset per interval (drift budget) swept as a free parameter;
results are reported against the budget, not hours, because the assumption set has no sourced drift rate. Evaluated
under model B (D-023) at its sourced point; see `research/experiments/awen-photon-recalibration/PREREGISTRATION.md`.
Rejected: picking a drift rate in rad/h without a source (would make the hours axis an invented number), and drifting
model A (it is the training model, so the result would not be independent). Reversible: a new registration.


## D-025 · AWEN-Photon conversions-per-token curve: counting rule and per-token definition (E-024)
Decided by: agent, 2026-11-02 (registered before any run).
Conversions per token are the capability report's totals for one no-cache call over P positions divided by P, under
the simulator's counting rule (input DAC per row and inner element, weights programmed once per call, one ADC read per
row, output and tile), swept over tile size and P for the tiny Llama and Qwen3 models; the registered check is exact
agreement with a closed form from the model config. See `research/experiments/awen-photon-conversions/PREREGISTRATION.md`.
Rejected: a weight-stationary device rule that amortizes weight programming across calls (no sourced reprogramming
model), and adding energy now (needs full system accounting). Reversible: a new registration.

## D-026 · AWEN-Photon energy-per-token accounting: terms and rules (E-025)
Decided by: agent, 2026-11-03 (registered before any run).
The E-024 per-token counts are paired only with sourced per-event values from `awen-spec/hardware_assumptions.yaml`;
null or unsourced values, power terms (no time model) and terms with no parameter stay "not sourced", and no total is
emitted while any term is not sourced. ADC uses each published design separately; the shot-noise floor is optics only.
See `research/experiments/awen-photon-energy-accounting/PREREGISTRATION.md`.
Rejected: deriving per-MAC energy from the PACE whole-system TOPS/W (another device, not composable with these
counts), and interpolating ADC energy between designs (the assumption set forbids it). Reversible: a new registration.

## D-027 · AWEN-Photon energy-per-token accounting with published DAC designs (E-026)
Decided by: agent, 2026-11-03 (registered before any run).
`dac.energy_per_conversion` stays null; three measured standalone DACs (sedighi2012, palmers2010, kim2016) are added as
separate points in `dac.published_designs` (power / sample rate from the title or abstract), and E-026 reads them for
the input and weight DAC terms, one contribution per design. E-025 stays reproducible as the default registration.
See `research/experiments/awen-photon-energy-accounting-dac/PREREGISTRATION.md`.
Rejected: a single low/typical/high DAC value (the designs differ in bits, rate, process and load, so a range would
imply an interpolation the data does not support), and DAC figures from vendor datasheets (vendor claims, lower
evidence than measured peer-reviewed chips). Reversible: a new registration.

## D-028 · AWEN-Photon energy-per-token accounting with a published measured modulator (E-027)
Decided by: agent, 2026-11-04 (registered before any run).
`modulator.energy_per_symbol` stays null; one measured peer-reviewed silicon microdisk modulator (timurdogan2014) is
added as two separate points in `modulator.published_designs` (0.91 fJ per NRZ bit and 3.65 fJ per full-swing
transition, both from the paper's TDR measurement), and E-027 reads them for the modulator term, driven once per input
DAC conversion, one contribution per point. E-025 and E-026 stay reproducible as their registrations.
See `research/experiments/awen-photon-energy-accounting-modulator/PREREGISTRATION.md`.
Rejected: a thin-film lithium niobate MZM figure from the existing `wang2018` source (it reports drive voltage and
bandwidth, not a measured energy per symbol, so an energy would be an AWEN derivation with an assumed load), a single
low/typical/high modulator value (one device, two bases, binary only), and including driver energy from other papers
(a different device and setup). Reversible: a new registration.

## D-029 · Host-transfer bytes per token counted from the conversion counts (E-028)
Decided by: agent, 2026-11-04 (registered before any run).
The host-transfer term now counts bytes per token: one code per input DAC conversion, weight DAC conversion and ADC
read crosses the host boundary once, packed at 1 or 2 bytes per code, reported separately. `system.host_transfer_energy`
stays null, so the term stays "not sourced" for energy and there is still no total. E-025 to E-027 stay reproducible
as their registrations. See `research/experiments/awen-photon-host-transfer-bytes/PREREGISTRATION.md`.
Rejected: filling a host-link energy per byte without a checked source; counting the simulator's float64 NumPy
buffers (an artifact of the simulator, not a device interface); counting memory movement in the same step (needs a
memory model of where weights and activations live, a separate concern). Reversible: a new registration.

## D-030 · Memory-movement bytes per token counted under two placements (E-029)
Decided by: agent, 2026-11-05 (registered before any run).
The memory-movement term now counts host-memory bytes per token for the lowered GEMMs under two placements reported
side by side: weights streamed from host memory every compiled call, and weights resident on the device after
programming. Inputs are read once and ADC reads written once in both, at 1 or 2 bytes per element. The assumption
set gets no memory parameter, so the term stays "not sourced" for energy and there is still no total. E-025 to E-028
stay reproducible as their registrations. See `research/experiments/awen-photon-memory-movement-bytes/PREREGISTRATION.md`.
Rejected: picking one placement as the default (a design choice with hardware consequences, not settled by the
simulator); counting host-side ops, KV cache or accumulator re-reads (needs a model of the host graph, a separate
concern); filling a DRAM energy per byte without a checked source. Reversible: a new registration.


## D-031 · Memory-movement energy from a published HBM2 access point (E-030)
Decided by: agent, 2026-11-05 (registered before any run).
`memory.published_designs` adds one peer-reviewed HBM2 access-energy point (O'Connor et al., MICRO-50 2017,
doi:10.1145/3123939.3124545: approximately 3.97 pJ/bit, Section 1 / Fig. 1b), and E-030 reads it for the
memory-movement term on top of the E-029 byte counts: energy = bytes x 8 bits/byte x energy_per_bit, reported per
published point, per placement and per byte width. `system.host_transfer_energy` stays null (no fitted host-link-only
source). E-025 to E-029 stay reproducible as their registrations; e029 still does not apply memory energy. See
`research/experiments/awen-photon-memory-energy/PREREGISTRATION.md`.
Rejected: filling host-transfer energy from a PCIe PHY-only or mixed host+device figure; treating the HBM2 number as
a host-link or photonic-memory claim; inventing low/typical/high without a source; running E-030 in the same slice as
registration. Reversible: a new registration.

## D-032 · Weight-hold energy from harris2014 Pπ·τ (E-031)
Decided by: agent, 2026-11-06 (registered before any run).
`phase_shifter.thermo_optic_power_per_pi` and `thermo_optic_reconfiguration_time` are filled from Harris et al.,
Optics Express 22, 10487 (2014) / arXiv:1410.3616 (Pπ 24.77 ± 0.43 mW measured; τ 2.69 µs from measured
130.0 kHz bandwidth via the paper's τ = 0.35/f_3dB). `phase_shifter.published_designs` adds one estimate point
(Table I Pπ·τ = 66.9 pJ), and E-031 reads it for the weight-hold term: energy = weight DAC conversions ×
energy_per_pi, one contribution per published point. Continuous hold during compute is not included. E-025 to
E-030 stay reproducible as their registrations; e030 still reports weight_hold as not sourced (power term). See
`research/experiments/awen-photon-weight-hold-energy/PREREGISTRATION.md`.
Rejected: inventing a hold-duration per token without a source; treating Pπ alone as composable energy; filling
low/typical/high for a single energy without the published-designs separation used for DAC/modulator/memory;
running E-031 in the same slice as registration. Reversible: a new registration.

## D-033 · Laser energy from diamantopoulos2021 DML DC energy-per-bit (E-032)
Decided by: agent, 2026-11-06 (registered before any run).
`laser.wall_plug_efficiency` is filled from Diamantopoulos et al., Photonics 8, 31 (2021) /
doi:10.3390/photonics8020031 (measured 6.44% at 25 °C / 9.1 mA). `laser.published_designs` adds two estimate
points (DC energy-per-bit 0.17 pJ/bit at 25 °C and 0.34 pJ/bit at 50 °C, from measured DC power / net rate;
RF driver excluded), and E-032 reads them for the laser term: energy = input DAC conversions × energy_per_bit,
one contribution per published point, under a binary optical-input proxy (one bit per input DAC conversion).
This is an interconnect-style DML point, not a CW external-laser power model; it must not be summed with
`modulator.published_designs` in one architecture total. E-025 to E-031 stay reproducible as their registrations;
e031 still reports laser as not sourced (power term). See
`research/experiments/awen-photon-laser-energy/PREREGISTRATION.md`.
Rejected: deriving laser watts from PACE including-vs-excluding-lasers system SoA; inventing a CW hold-duration
per token; mixing vaskasi2022 WPE with hua2025 optical power as one operating point; running E-032 in the same
slice as registration. Reversible: a new registration.

## D-034 · Thermal-stabilization energy from zortman2012 heater energy-per-bit (E-033)
Decided by: agent, 2026-11-06 (registered before any run).
`thermal.heater_efficiency` is filled from Zortman et al., OFC/NFOEC 2012 paper OW4I.5 /
doi:10.1364/ofc.2012.ow4i.5 (measured 7 µW/GHz). `thermal.published_designs` adds one estimate point
(180 fJ/bit at 10 Gbps for a stated manufacturing-plus-thermal budget; heater only), and E-033 reads it for
the thermal_stabilization term: energy = input DAC conversions × energy_per_bit, one contribution per
published point, under a binary optical-input proxy. `system.thermal_stabilization_power` stays null (no
continuous Watt / time model). This is on-chip resonant-heater trimming, not a package TEC and not
control-ASIC logic; it must not be summed with `modulator.published_designs` athermal EO compensation in one
architecture total. E-025 to E-032 stay reproducible as their registrations; e032 still reports
thermal_stabilization as not sourced (power term). See
`research/experiments/awen-photon-thermal-energy/PREREGISTRATION.md`.
Rejected: inventing a continuous TEC hold-duration per token; treating Sun et al. JSSC 2016 0.74 mW tuner
logic as this slice's thermal term (control electronics, deferred); filling thermal_stabilization_power in
Watts without a time model; running E-033 in the same slice as registration. Reversible: a new registration.

## D-035 · Control-electronics energy from sun2016 microring tuner-logic energy-per-bit (E-034)
Decided by: agent, 2026-11-07 (registered before any run).
`control.tuner_logic_power` is filled from Sun et al., IEEE JSSC 51(4), 893-907 (2016) /
doi:10.1109/JSSC.2016.2519390 (measured 0.74 mW tuner logic, from the abstract). `control.published_designs`
adds one estimate point (0.74 mW / 5 Gb/s = 148 fJ/bit; logic only), and E-034 reads it for the
control_electronics term: energy = input DAC conversions × energy_per_bit, one contribution per published
point, under a binary optical-input proxy. `system.control_electronics_power` stays null (no whole-system
Watt / time model). The first author's open MIT thesis (hdl:1721.1/99784, Fig. 6-16: backend 152 fJ/bit,
frontend 39 fJ/bit at 5 Gb/s) is recorded as a cross-check only. This is per-ring wavelength-lock logic, not a
system controller, sequencer, clocking or host interface; the heater stays the thermal term (zortman2012).
E-025 to E-033 stay reproducible as their registrations; e033 still reports control_electronics as not sourced
(power term). See `research/experiments/awen-photon-control-energy/PREREGISTRATION.md`.
Rejected: using the thesis per-bit values as the point (doctoral thesis, not peer-reviewed; no DOI); using the
VLSI 2015 abstract's 275 fJ/bit (no breakdown, basis unclear); adding the Sun heater 290 fJ/bit (would double
the thermal term); filling control_electronics_power in Watts without a time model; running E-034 in the same
slice as registration. Reversible: a new registration.

## D-036 · Host-transfer energy from li2018 PCIe Gen4 PHY transceiver energy-per-bit (E-035)
Decided by: agent, 2026-11-07 (registered before any run).
`host_link.published_designs` adds one measured point from Li et al., 2018 IEEE A-SSCC pp. 5-8 /
doi:10.1109/ASSCC.2018.8579314 (abstract: Gen4 PCIe transceiver with 3-tap Tx EQ and 8-tap Rx DFE in 10 nm
FinFET; power efficiency 7.5 pJ/b). Packing conversion 7.5 × 8 = 60.0 pJ/byte is stored on the point and
labelled. E-035 reads it for the host_transfer term: energy = counted host bytes × 8 × energy_per_bit, one
contribution per published point and packing width (1 or 2 bytes per code). `system.host_transfer_energy` stays
null so e028–e034 stay reproducible. This is one-end host-side PHY TX+RX, not TX-only, not device DRAM, not a
whole-system host+device mix. E-025 to E-034 stay reproducible as their registrations; e034 still reports
host_transfer as not sourced. See `research/experiments/awen-photon-host-transfer-energy/PREREGISTRATION.md`.
Rejected: Bae 2021 TX-only 1.93 pJ/bit; CICC 2020 11.4 pJ/bit SerDes (prior non-fit); Zhao Perlmutter 167.9
pJ/bit (host+device interfaces); Jalali ISSCC 2018 6 pJ/b multi-standard (not PCIe-labelled); Zhao NIC+PCIe
4.1 pJ/bit; Analog Bits SemiWiki vendor 6 pJ/bit; running E-035 in the same slice as registration; filling the
scalar (would change e028–e034). Reversible: a new registration.

## D-037 · Scenario-envelope energy-per-token total (E-036)
Decided by: agent, 2026-11-07 (registered before any run).
E-035 sourced all 11 terms but left `total_J = "not defined by this registration"`. E-036 uses the same term set
(`TERMS_E036 = TERMS_E035`) and accounting version `awen.energy-per-token-accounting.v12`. When any term is not
sourced the total stays unset (`None`), as today. When every term is sourced under e036 only, `total_J` is a
structured `scenario_envelope_v1` object: min/max labelled sums within one transmitter model, with a disclosure
that this is not one physical device and not a speedup or savings claim.
Two transmitter models keep the laser caveat: `dml_laser` includes laser and excludes modulator;
`modulator_eo` includes modulator and excludes laser. Thermal stabilization is included in both, because the
registered modulator points are EO switching energy, not athermal EO compensation (the thermal caveat forbids
only the latter pairing). Each scenario uses one published DAC source id for both input and weight DACs, then
the cartesian product of published ADC designs, detection-floor effective-bits keys, weight-hold, control,
thermal, memory placement×width, host packing width, and the transmitter-specific laser or modulator point.
e025–e035 stay reproducible as their registrations (string total or `None`). See
`research/experiments/awen-photon-energy-total/PREREGISTRATION.md`.
Rejected: a single bare-float architecture total (would mix laser with modulator against D-033); omitting
thermal from `modulator_eo` (the registered modulator points are not athermal compensation); mixing DAC
source ids across input and weight in one scenario; changing e025–e035 totals; running E-036 in the same
slice as registration. Reversible: a new registration.

## D-038 · System energy per lowered MAC from the E-036 envelopes (E-037)
Decided by: agent, 2026-11-08 (registered before any run).
The energy-per-MAC curve (Master Prompt v2 section 7) is defined as the E-036 `scenario_envelope_v1` bounds per
transmitter model divided by E-024 lowered MACs per token (`counts.lowered_macs / positions`, exact integer).
The numerator is unchanged (same 11 terms and published points); the optical detection floor is reported per
MAC beside it as a labelled optics-only component. Inputs are pinned by SHA-256. No accuracy axis: the E-024
graphs are random-init. Module `awen_models.energy_per_mac`, curve `awen.energy-per-mac-curve.v1`. See
`research/experiments/awen-photon-energy-per-mac/PREREGISTRATION.md`.
Rejected: dividing by model MACs including host fallbacks (the numerator has no host-compute term, so the
ratio would understate energy per computed MAC); reporting the detection floor as "optical energy per MAC"
alone (optics-only figures may not stand in for system numbers, section 9); a single bare-float per-MAC figure
(would undo the D-037 transmitter split); running E-037 in the same slice as registration. Reversible: a new
registration.

## D-039 · Accuracy axis for the energy-per-MAC curve on AWEN-Mini (E-038)
Decided by: agent, 2026-11-08 (registered before any run).
The accuracy axis uses the bundled, trained AWEN-Mini character model (E-001) because it is a trained language model whose
runtime capability report gives both an accuracy metric and simulator lowering counts. Accuracy is held-out next-character NLL
from the capability report on 16 validation windows (seed 2024), under `ideal` and the simulator default
contract with `dac_bits = adc_bits` of 4, 6 and 8, 3 noise seeds. Energy reuses the E-036 accounting
(`scenario_envelope_v1`) on AWEN-Mini counts and the E-037 per-lowered-MAC division, unchanged. Checkpoint,
assumption set and corpus are pinned by SHA-256. Module `awen_models.accuracy_energy_mac`, curve
`awen.accuracy-energy-per-mac-curve.v1`. See `research/experiments/awen-photon-accuracy-energy-per-mac/PREREGISTRATION.md`.
Rejected: the MNIST photon-training MLP (its stored curves pair accuracy with modeled photon energy only, and it
is not a language model with per-token counts); the random-init E-024 graphs (no meaningful accuracy); downloading an open model with real
weights (waits on Marc); scaling DAC/ADC energy with the bits key (the published points are fixed designs and
there is no sourced scaling law in the assumption set); charging host-fallback MACs (no host-compute term);
running E-038 in the same slice as registration. Reversible: a new registration.

## D-040 · Recalibration time axis for E-023 from a published phase random-walk rate (E-039)
Decided by: agent, 2026-11-09 (registered before any run).
The E-023 drift budgets get a time axis from the two Brownian phase rates of Elmas et al., Applied Optics 64(14) 3995
(2025), doi:10.1364/AO.560370 (sigma 0.25 and 0.15 rad/sqrt(s), the authors' model values matched to measured
input-fiber relative phase; kept as separate points in `drift.published_designs`). Interval `T = (s / (k * sigma))^2`
with two registered first-order phase-to-weight bounds, k = 1.0 and k = 0.5. The source measures input-path phase,
not programmed-weight drift, so using it for E-023's weight drift is a stated proxy; every interval is an estimate
under it. The stored E-023 result is pinned by SHA-256 and not rerun. Module `awen_models.recalibration_time_axis`,
curve `awen.recalibration-time-axis.v1`. See `research/experiments/awen-photon-recalibration-time/PREREGISTRATION.md`.
Rejected: a drift rate without a source (invented number); averaging the two published points (they come from
different runs); one preferred k (no sourced mesh-mapping model); rerunning E-023 with a time-based grid (a new
training run is not needed to convert the axis); running E-039 in the same slice as registration. Reversible: a new
registration.


## D-041 · Phase-shifter insertion loss stored as a per-device value, not an MZI or path loss
Decided by: agent, 2026-11-10 (data only; no experiment registered or run).
`phase_shifter.thermo_optic_insertion_loss` holds the measured 0.23 ± 0.13 dB of Harris et al., Optics Express 22(9)
10487 (2014), doi:10.1364/OE.22.010487 (Crossref re-checked; arXiv:1410.3616 full text read): 21 devices on one 8-inch
SOI wafer, one 61.6-um heater section, low/high = mean ± the reported spread (same convention as the Pπ entry). It is
not an MZI insertion loss (the two MMIs are excluded) and not the noise contract's total laser-to-detector
`insertion_loss_db`, so `mzi.insertion_loss` stays null and no default changes.
Rejected: filling `mzi.insertion_loss` or the contract default from this value (different quantity); multiplying it by a
mesh depth to get a path loss (no registered composition rule; a future registration can add one). Reversible.

## D-042 · Measured Ge photodetector bandwidth and dark current (chen2016); the opt-in contract applies the bandwidth
Decided by: agent, 2026-11-10 (data only; no experiment registered or run; no default changed).
`photodetector.bandwidth` = typical 67 GHz (low/high null) and `photodetector.dark_current` = {2.0, 2.4, 2.8} nA come from
Chen et al., Optics Express 24(5) 4622 (2016), doi:10.1364/OE.24.004622 (Crossref checked; author manuscript in the Ghent
University repository read in full; abstract matches the published one). The bandwidth is one device at -1 V and 1550 nm on a
67 GHz VNA (~67 GHz, at the instrument range); the dark current is the wafer-scale mean ± one standard deviation at -1 V.
The 1550 nm point is kept because the shot-noise entry already uses 1550 nm; the 1310 nm wafer-scale 44 ± 2.2 GHz is noted only.
`PhotonicNoiseContract::default()` and the PACE-like descriptor keep 10 GHz and 20 GHz. The existing opt-in mapping
(`with_assumptions`, #135) now applies 67 GHz to `detection_bandwidth_hz` at the typical corner only (labelled chen2016,
measured); low/high keep the built-in 10 GHz. A detector 3-dB bandwidth is an upper bound on, not the same as, a whole
receiver's noise bandwidth (TIA and ADC are not in it); a registered receiver model can replace this mapping later.
Rejected: low/high from the 1550 nm wafer data (">50 GHz" is a VNA limit, not a spread); the 1310 nm wafer mean (different
wavelength from the rest of the set); changing the default or the descriptor (no registered run); linking the runtime
`dark_count_hz` defaults (a current is not a count rate without a registered conversion); removing the opt-in mapping for
this field (it is the #135 design, and opt-in callers get a labelled value). Reversible.

## D-043 · Measured per-MZI extinction ratio (demarinis2021) as a new data entry; `mzi.crosstalk` stays null
Decided by: agent, 2026-11-10 (data only; no experiment registered or run; no default and no opt-in output changed).
New `mzi.extinction_ratio` = {22.9, 26.8, 42.5} dB from De Marinis et al., Applied Sciences 11(13) 6232 (2021),
doi:10.3390/app11136232 (Crossref checked; published PDF read in full): the average extinction ratio of the MZIs in one
thermally tuned 4x4 silicon-on-insulator processor near 1550 nm (typical), with the worst (22.9 dB) and best (42.5 dB) MZIs
the paper reports at 1550 nm as low/high (Table 1 gives sigma 4.2 dB). The noise contract's `crosstalk_db` (-35 dB) is a
tile-level adjacent-output-channel power coupling; a per-MZI bar/cross contrast is a different quantity, and how per-MZI
leakage adds up over mesh depth and programmed phases needs a registered rule, so `mzi.crosstalk` stays null and the
opt-in `with_assumptions` mapping (`mzi.crosstalk` to `crosstalk_db`) still applies nothing. The paper's per-MZI loss
(~0.7 dB, "approximately") is kept in the source note only: the inventory maps `mzi.insertion_loss` to the contract's total
path loss (6 dB), the lossless cost fallback and the runtime device default, so filling it would need those links fixed first.
Rejected: copying -ER into `mzi.crosstalk` (unregistered composition rule; it would change opt-in outputs); low/high as
mean ± sigma (our arithmetic, when the paper reports the extremes); the silicon nitride chip's 12.8 dB (different platform
from the rest of the set; noted in the source only); filling `mzi.insertion_loss` now (see above). Reversible.

## D-044 · Measured laser RIN upper bound and linewidth points (vaskasi2022); RIN stored at the high corner only
Decided by: agent, 2026-11-10 (data only; no experiment registered or run; no default and no noisy output changed).
`laser.rin` = high -150 dB/Hz (low/typical null) and `laser.linewidth` = {28000, null, 440000} Hz come from Rahimi Vaskasi
et al., Optics Express 30(15) 27983 (2022), doi:10.1364/OE.462051 (Crossref checked; published PDF read in full). One
III-V-on-silicon C-band DFB laser: RIN "below -150 dB/Hz up to 6 GHz" at 50 and 60 mA, 20 °C, is a stated upper bound, so
it fills only the high (noisiest) corner; the paper states no level, so typical stays null. The linewidth points are the
intrinsic linewidths at 60 mA at 20 °C (440 kHz) and 22 °C (28 kHz, external-feedback phase tuned), two operating points of
one device, not a spread. The bound equals the noise contract's illustrative -150 dB/Hz, so the inventory entry becomes
`matches_assumption` (unsourced 152 -> 151) and the opt-in `with_assumptions` at the high corner applies the same number
with the vaskasi2022 label; the default contract is unchanged. The contract integrates RIN flat over
`detection_bandwidth_hz` (10 GHz built-in, 67 GHz at the opt-in typical corner); the bound covers 0-6 GHz only, so its use
over a wider band is an extrapolation, stated in the notes.
Rejected: typical = -150 (a bound is not a level); reading a level off Fig. 6 (not stated in the text); other RIN values
found in the same search (an IEEE conference abstract, <-140 dB/Hz, full text not read; a review's Intel O-band "below -150"
statement, secondary); storing the 16% wall-plug efficiency (laser.wall_plug_efficiency keeps diamantopoulos2021; a
different laser and a separate change). Reversible.

## D-045 · Photodetector quantum efficiency as an AWEN estimate from the chen2016 responsivity; not mapped
Decided by: agent, 2026-11-12 (data only; no experiment registered or run; no default and no opt-in output changed).
New `photodetector.quantum_efficiency` = {0.552, 0.592, 0.632} (fraction, `source_type: estimate`) is derived by AWEN with
eta = R * h * c / (q * lambda) at lambda = 1550 nm (h c / (q lambda) = 0.79990 W/A, exact SI constants) from the chen2016
measured wafer-scale responsivity at -1 V, 1550 nm: mean 0.74 A/W, standard deviation 0.05 A/W (Optics Express 24(5) 4622,
Section 3.1; the author manuscript already read for D-042). Low/high are eta at mean ± one standard deviation, the same
convention as `photodetector.dark_current`. The responsivity is referred to the received optical power; the text does not
state how grating-coupler loss was removed, so this is a detector-side efficiency that excludes coupler and path loss.
The two inventoried 0.8 defaults (`PhotonicNoiseContract::default()` and the runtime HAL detector calibration) now point
at this entry as `differs_from_assumption` (unsourced 151 -> 149). The opt-in `with_assumptions` does not read it.
Rejected: mapping it into `with_assumptions` now (it would change opt-in noisy outputs without a registered use; a later
registration can add it); replacing `photodetector.responsivity` (hua2025's ~1 A/W is a separate, rounded statement);
using the single-device 0.72 A/W (the wafer-scale mean is the better-supported number); a 1310 nm value (the rest of the
set is at 1550 nm). Reversible.

## D-046 · Width, core-size and reuse sweep of system energy per lowered MAC (E-040)
Decided by: Marc asked for the experiment, 2026-12-09; the design below is the agent's, registered before any run,
pending Marc's ratification.
E-037/E-038 measured energy per lowered MAC only at hidden width 64, the worst case for amortizing conversions.
E-040 sweeps a `llama-width` family (the E-020 shape scaled, d = 64 to 8192) against `tile_k` (16 to 1024) and
`P` (1 to 2048). Counts come from the E-024 closed form (verified exactly at 40 points), with a 12-capture cross-check.
Energy comes from the E-036 accounting called unchanged, divided per E-037. Two readout rules are reported side by
side: the simulator's `host_partial_sums` (ADC per MAC tends to `1 / tile_k`) and a labelled hypothetical
`single_readout` (ADC per MAC `1 / inner`, L0 count, no device claimed). The width asymptote per case and the
count-class shares show which side limits energy per MAC. Prediction P1 (width saturates under the simulator rule)
is registered and reported either way. Module `awen_models.width_scaling`, curve `awen.energy-per-mac-width-curve.v1`.
See `research/experiments/awen-photon-width-scaling/PREREGISTRATION.md`.
Rejected: comparing against a GPU now (no sourced, measured electronic energy per MAC is in the assumption set, and
vendor TDP/throughput figures are refused by the benchmark-claims rule; the crossover is a later registration after
a data PR); building full-width models for every point (8192-wide captures do not fit the build box, and the closed
form is already verified exactly); width alone without `tile_k` (the simulator readout rule makes `tile_k`, not
width, set the ADC term); adding an accuracy axis in the same registration (it needs a sourced noise contract);
running E-040 in the same slice as registration. Reversible: a new registration.

## D-047 · Three-seed same-model replication of E-005 (E-041)
Decided by: agent, 2026-12-11 ET (registered before any run), under Marc's explicit
request to continue feasible Phase 2 work on the available laptop.
Rerun the existing MNIST MLP study with seeds 1, 2, 3 together in the newly secured
CPU environment. Primary paired contrast is noise-aware-100 minus standard accuracy
at 300 photons/MAC, with the registered three-seed t interval. The historical E-005
settings, illustrative default contract and source bytes are pinned; defaults do not change.
See `research/experiments/awen-photon-three-seed/PREREGISTRATION.md` for disclosure,
coverage, anchor, prediction and limitations. L1 simulation only; E-022's independent-model
reversal remains relevant. No pretrained model, sourced device value or paid resource is selected.
Rejected: adding only a third seed to old results (mixes environments); tuning after
seeing the new test results; treating same-model robustness as hardware transfer;
waiting for a pretrained-model decision to run an already defined small experiment.
Registration and run are separate PRs. Reversible: a new registration.

## D-048 · Three-seed CUDA nonlinear ablation replication (E-042)
Decided by: agent, 2026-12-11 ET, registered before any full run, under Marc's explicit
request for every feasible hardware test and continued Phase 2 work.
Rerun all historical nonlinear variants with seeds 1, 2, 3 in one secured cu129
GPU environment, retaining the original optimizer, step count, data and parameter
budget. Optional CUDA placement/timing is an implementation extension; CPU stays
the default. E-042 also selects the final checkpoint after training so its loss and
latency describe one checkpoint. Existing results and production defaults stay unchanged.
See `research/experiments/three-seed-ablations/E042-PREREGISTRATION.md`.
Rejected: appending one new seed to older-environment results; adding the later `kron3`
variant to the E-008 replication; selecting an external teacher or pretrained base;
interpreting MAC counts/fake quantization as measured energy or GPU-kernel savings.
Registration and full run are separate PRs. Reversible: a new registration.


## D-049 · Three-seed CUDA efficiency ablation replication (E-043)
Decided by: agent, 2026-12-11 ET, registered before any full run, under Marc's explicit
request for every feasible hardware test and continued Phase 2 work.
Rerun all historical efficiency variants with seeds 1, 2, 3 in one secured cu129
GPU environment, retaining the original optimizer, step count, data and parameter
budget. Optional CUDA placement/timing is an implementation extension; CPU stays
the default. E-042 also selects the final checkpoint after training so its loss and
latency describe one checkpoint. Existing results and production defaults stay unchanged.
See `research/experiments/three-seed-ablations/E043-PREREGISTRATION.md`.
Rejected: appending one new seed to older-environment results; adding the later `kron3`
variant to the E-008 replication; selecting an external teacher or pretrained base;
interpreting MAC counts/fake quantization as measured energy or GPU-kernel savings.
Registration and full run are separate PRs. Reversible: a new registration.

## D-050 · Measured electronic system baseline from MLPerf Inference v5.0 Power (data only)
Decided by: agent (Duet coordinator), 2026-12-11 ET (data only; no experiment registered or run; no default changed).
Path item "measured electronic baseline (MLPerf Inference: Power, not TDP or peak FLOPS)" from Marc's
coordinator brief. Adds `electronic_baseline.published_designs` with one point: MLPerf Inference v5.0
result 5.0-0023 (Fujitsu, 8x H100-NVL, llama2-70b-99 Offline, closed), 4952.0464 W mean wall power recomputed
from the raw analyzer log at the pinned results commit, 18084.9 tokens/s, 0.27382 J/token. It is the only
closed-division v5.0 result with power. Sources gain one documented form: a benchmark results record with a
pinned MLCommons commit and result ID instead of a DOI (the source test checks both forms).
Marc approved this source form and the inclusion of result 5.0-0023 in #331 on 2026-12-12 ET.
Rejected: TDP, peak FLOPS or vendor efficiency claims (benchmark-claims rule); converting to energy per MAC
here (needs a registered MACs-per-token rule; that is the E-040 crossover registration); results without
power or from the open division. Reversible: remove the entry.

## D-051 · Continuous heater holding with explicit residency (E-044)
Decided by: agent, 2026-12-11 ET, before implementation or run, under Marc's explicit request.
Use the existing harris2014 P_pi measurement in an opt-in continuous-hold component,
with a declared one-heater-per-programmed-scalar bank scenario and fixed-time / fixed-rate
residence models over 27 stored E-040 anchors. Preserve legacy reconfiguration and all
old default outputs; do not use simulator time as photonic time. Predictions and mechanical
rules are separate. See `research/experiments/hold-and-laptop-energy/E044-PREREGISTRATION.md`.
Rejected: charging P_pi*tau as continuous hold; assuming a measured photonic rate; silently
replacing old totals; presenting the hypothetical bank as a fabricated SVD mesh/device.
Registration and run are separate PRs. Reversible: a new registration.

## D-052 · Direct laptop GPU-device energy telemetry (E-045)
Decided by: agent, 2026-12-11 ET, before implementation or workload measurements,
under Marc's explicit request for any feasible laptop energy measurements.
Use the available Windows NVML cumulative counter around GPU-synchronized Docker
workloads: nine GEMM shapes/dtypes, two fixture forward batches and one greedy decode,
three time-window repetitions each, with idle brackets and raw samples. Whole-laptop /
CPU energy is unavailable from the currently exposed AC battery / WSL interfaces;
record null/blocked boundaries rather than guesses. No external base/teacher choice.
See `research/experiments/hold-and-laptop-energy/E045-PREREGISTRATION.md`.
Rejected: TDP/peak-FLOPS estimates; interpreting GPU counters as wall energy; pooling
precisions; silently clipping negative idle-subtracted values; changing power limits,
installing a privileged sensor driver or assuming telemetry is externally calibrated.
Registration and run are separate PRs. Reversible: a new registration.

## D-053 · Correct Harris2014 reconfiguration-energy units
Decided by: agent, 2026-12-11 ET, under Marc's heater-accounting request.
Re-reading Table I of doi:10.1364/OE.22.010487 shows 66.9 mW*us, which is
66.9 nJ = 66,900 pJ. Correct only the published data point and its derivation;
the old 66.9 pJ value was a factor-of-1000 conversion error. Preserve the paper's
reported product instead of recomputing rounded P_pi and tau columns. No source
power, timing, algorithm, software default or historical result is rewritten.
Historical E-031 through E-040 and E-044's comparisons against their legacy bounds
are not corrected physical energy estimates. A separate registration will repeat
the continuous-hold grid with corrected baselines, retaining the original E-044
outcome. E-045 GPU telemetry does not use the heater point and is unaffected.
Rejected: silently rewriting old results, retaining a known source-unit error,
or treating mW*us as pJ. Reversible: source correction with an explicit audit trail.

## D-054 · Repeat continuous holding with the corrected source point (E-046)
Decided by: agent, 2026-12-11 ET, before corrected implementation/run, under Marc's request.
After D-053 fixes 66.9 mW*us to 66,900 pJ, recompute E-044's identical 1,620-point
grid using directly recomputed corrected legacy envelopes. Anchor every corrected
bound to the old bound plus the independent unit-conversion delta. Preserve E-044
and older records with explicit invalid-source notices; keep its original P2
predicate, expected not kept for corrected P=1 inputs. The original outcomes and
that algebra are disclosed before this correction/replication. No new physical
mapping, rate, default, photonic/electronic comparison or model choice.
See research/experiments/hold-and-laptop-energy/E046-PREREGISTRATION.md.
Rejected: relabeling the old outcome as corrected, hiding a reversed comparison,
or rerunning a changed input without a new registration. Registration and run
are separate PRs. Reversible: a new dated registration.

## D-055 · A `design_choice` status for defaults that no paper can source
Decided by: agent, 2026-12-11 ET, under Marc's request that every device default get an applicable source.
70 of the 149 `unsourced` entries in `awen-spec/hardcoded_device_defaults.yaml` are set by AWEN, not
measured on any device: tile sizes (12), the photon operating point and the C-band carrier (2), budgets
and acceptance thresholds (8), Lab Agent policy bounds (3), a dataset jitter (1), uncertainty heuristics
and floors (6), initial values reported before any measurement (10), the open-PDK reference
operating temperature (1), modeling fallbacks for missing inputs (5)
and the synthetic `reference-room-temperature-v1` calibration fixture (22). Citing a paper for them would
be a false source. They get status `design_choice`; the checker rejects a `design_choice` that names an
assumption and requires notes starting `design choice (<kind>):`. No code value, default or result
changes. The 79 that remain `unsourced` are device values (loss, phase error, noise, drift, converter,
modulator, detector and transfer energies, latencies, quantum-track values) and need sourced entries.
Rejected: citing literature for configuration values; relabeling a device value to avoid sourcing it.
Reversible: any entry can go back to `unsourced` with a note.

## D-056 · Eight measured sources for MZI loss, host latency, receiver noise, SNSPDs and silicon dn/dT
Decided by: agent, 2026-12-11 ET, under Marc's request that every device default get an applicable source.
Data only. New sources, each DOI checked on Crossref and each value read in the paper (full text or
abstract, named in the source note): bandyopadhyay2024 (MZI insertion loss 0.22 ± 0.05 dB, fills
`mzi.insertion_loss`), zhang2020 (GPU launch overhead 1063/1081/1258 ns) and neugebauer2018 (64 B PCIe
read latency 520/547/947 ns) under `host_link`, takahashi2023 (TIA input noise 2.83 µA rms; 21.25 mW per
channel) in a new `receiver` group, reddy2020, marsili2013 and craiciu2023 (SNSPD efficiency 0.98, dark
count 0.01 Hz, jitter 150 ps, maximum count rate 1.5e9 /s) in a new `single_photon_detector` group for
the quantum track, and frey2006 (bulk silicon dn/dT 1.87e-4 /K at 1.5 µm, 295 K) under `thermal`.
Seven inventory entries now compare against them and are `differs_from_assumption` (HAL device-level
insertion loss 1.5 dB, two GPU launch latencies of 5000 ns, two transfer latencies of 100 ns, the HAL
dark count 100 Hz and saturation 10 kHz); the noise contract's 6 dB total path loss is unlinked from the
per-MZI entry. No mapping, default, code value or result changes: the opt-in compiler mapping reads none
of these entries. Not stored: values read only as simulation inputs (splitter imbalance, phase noise),
figure readings with lost units (phase repeatability), non-1550-nm modulators and survey-row ADC values.
Rejected: deriving electrons per sample, phase per kelvin or per-mesh loss without a registered rule.
Reversible: data entries with source notes.

## D-057 · Source or relabel 49 more defaults (72 unsourced to 23)
Decided by: agent, 2026-12-11 ET, under Marc's request to source the remaining 72 defaults.
Relabeled, with the kind in each note: 29 `design_choice` (noise and drift terms off by default, so a real
device is not modeled until a contract sets them; fallbacks when a node or device lacks an input; a fixed
simulator dark count; an initial fidelity; the 16-bit digital number format and the 8-bit simulator
precision; three cost-model constructs to be composed from sourced terms; the 100 GHz DWDM grid; the
phase-driver voltage range; an illustrative link power) and one `definitional` (f64 CPU reference).
New data: bandyopadhyay2024 Supp. Fig. S4 (phase spread after calibration 0.003 pi, thermal crosstalk
7.35 mrad/rad, read from the rendered figure) and its 10 dB end-to-end loss; horowitz2014 Fig. 1.1.9
(45 nm rough estimates, stored as source type estimate: adds, multiplies, ~70 pJ per instruction, DRAM);
wang2021omp (OpenMP parallel-region overhead 1.8 µs, ARMv8); saglamyurek2015 and jiang2023 (telecom
quantum memories). AWEN estimates with formulas: TIA 0.85 pJ/bit (85.0 mW / 4 / 25 Gb/s), laser
coherence time 1/(pi linewidth) from vaskasi2022, and an upper bound on thermo-optic phase per kelvin
2 pi L (dn/dT) / lambda. 19 inventory entries now compare against stored values (`differs`).
No mapping, default, code value or result changes. The 23 left `unsourced` need either the PACE paper
details (ADC bits, latencies, total laser power), a measured ring Q or waveguide power limit, or a
registered rule that maps a stored value to the code's quantity (per-MZI or per-mesh crosstalk, noise
fractions, electrons per sample); DAC and modulator energy stay null pending Marc's decision on #138.
Rejected: storing values read only as simulation inputs; citing a standard with no DOI as a measured source.
Reversible: data and status edits with notes.

## D-058 · PACE loop latency and laser bound, silicon ring Q (23 unsourced to 19)
Decided by: agent, 2026-12-11 ET, under Marc's request to source the remaining defaults.
Data only. From hua2025 (Europe PMC full text, checked 2026-12-11): measured lowest Ising-loop latency
5 ns at a 1 GHz clock, configurable 1-26 ns (the abstract's 3 ns per cycle is a stated future figure and
is not stored as measured); total optical laser power bounded by 4 x about 30 mW = 120 mW (AWEN
arithmetic). From huang2020: silicon weight-bank ring Q about 6000 (fills `microring.quality_factor`)
and an estimated 32.2 GHz linewidth. The PACE descriptor's boundary latency, the HAL readout latency, the
descriptor's 500 mW laser power and the resonator-store bandwidth now compare against these. Not stored:
ADC resolution (hua2025 gives only an ADC bias of 128 and TIA noise of about 2 LSB; 8 bits is an
inference) and waveguide power handling (only a special low-TPA waveguide and a qualitative ring limit
were found). Reversible: data entries with notes.

## D-059 · Register noise-model mapping rules before computing them in code (E-047)
Decided by: agent, 2026-12-11 ET (registered before any run), at Marc's request ("Yes, register it").
Six noise defaults (contract thermal electrons and crosstalk, HAL crosstalk, three PACE-like descriptor noise
fractions) cannot be compared with stored values without a rule. Register three closed-form rules: R1 electrons
per sample = i_n(B) * T / q with white-noise rescaling from takahashi2023; R2 adjacent crosstalk bounded by
N * L / (N - 1) and N * L with L = 10^(-ER/10) from demarinis2021; R3 PACE-like fractions from responsivity,
laser bound, loss, clock and dark current. 26 points, deterministic, L0. Inputs read at `a74ddc9` (head of
#341). The central values were computed by hand while writing and are disclosed, so P1 to P4 are disclosed
algebra checked by an independent implementation. The run PR stores estimates and links the six entries;
no code default changes. See research/experiments/noise-mapping-rules/PREREGISTRATION.md.
Rejected: tuning a rule after seeing which value matches a default; citing per-MZI extinction as tile
crosstalk directly (D-043); deriving the descriptor phase noise without a stored phase-noise value.
Registration and run are separate PRs. Reversible: a new registration.

## D-060 · PACE 8-bit readout, detector saturation and silicon TPA (19 unsourced to 17)
Decided by: agent, 2026-12-11 ET, under Marc's request to keep sourcing the remaining defaults.
Data only. hua2025 Supplementary Information Section A (Europe PMC, read 2026-12-11): the readout comparator
is adjustable with 8-bit precision and can run as an 8-bit ADC at lower speed; stored as
`adc.pace_comparator_resolution` = 8 bits. The noise contract's `adc_bits` 8 now matches it; the PACE-like
descriptor's 10 bits differs. Stored without a mapping: Ge-on-Si detector DC saturation above 6 mW
(byrd2017) and bulk silicon TPA 0.8 cm/GW (dinu2003); the HAL's 50 mW power limits need a registered rule
over fan-out, path loss, waveguide area and carrier lifetime before they can be compared. Searched without
a peer-reviewed measured value: thermo-optic hysteresis, thermo-optic phase noise at fixed drive, SNSPD
readout latency, time-tagger latency and host-to-accelerator dispatch overhead. Arafa et al. 2020 GPU
instruction energies were read from the rendered Table I but are not stored: they are microjoules per
instruction with no per-operation normalization, so they cannot give energy per MAC.
Reversible: data entries with notes.

## D-061 · Store the E-047 noise-mapping results and compare six defaults
Decided by: agent, 2026-12-11 ET, after the registered E-047 run (pass, P1 to P4 kept), at Marc's request.
E-047 ran with the registered command after #342 merged; verdict pass, byte-identical on repeat. Its central
values are stored as `noise_mapping.*` L0 estimates (thermal noise 706.5 electrons, adjacent crosstalk
-42.43 / -26.73 / -1.83 dB, PACE-like shot 9.244e-4, thermal 2.411e-3, detector 3.307e-6), and the six
defaults now compare against them (`differs_from_assumption`). No code default changes; replacing the
defaults with these values is a separate decision for Marc (accuracy effects first, follow-up (a) of the
registration). Disclosed: the driver was executed once on the pinned inputs, stdout only, before the
registration merged; its numbers equal the hand algebra already in the preregistration.
Reversible: data entries with notes.

## D-062 · Register the accuracy effect of the E-047 noise values (E-048)
Decided by: agent, 2026-12-11 ET (registered before any run), at Marc's request ("Yes, register it").
E-047 follow-up (a): retrain the nine E-041 networks with the E-041 command in the E-041 environment and evaluate
them under six contracts (C0 default; C1 thermal 706.5 electrons; C2 crosstalk -26.73 dB; C3 both, primary;
C4 stress 2821 electrons and -1.83 dB; C5 706.5 electrons and -42.43 dB) at the eight E-041 photon points.
432 noisy plus 9 ideal accuracies; seeds 1-3. Anchor: C0 must reproduce the stored E-041 accuracies within 0.001,
or the run is reported as not comparable. Predictions P1 to P4 are forecasts; only sigma algebra was done while
writing. Training stays under the defaults; no default changes. Inputs read at `5bfc956` (head of #344).
See research/experiments/noise-mapping-accuracy/PREREGISTRATION.md.
Rejected: retraining under the new contract in the same experiment (a different question); changing a default
before its accuracy effect is known; using the PACE-like descriptor fractions, which this harness does not read.
Registration and run are separate PRs. Reversible: a new registration.

## D-063 · Register noise-aware retraining under the E-047 contract (E-049)
Decided by: agent, 2026-12-12 ET (registered before any run), at Marc's request ("Yes, register it").
Follow-up (a) of E-047 and E-048. Train three new regimes noise-aware under C3 (thermal 706.5 electrons,
crosstalk -26.73 dB) at 300, 1000 and 3000 photons/MAC, retrain the three E-041 regimes as anchors, and evaluate
all 18 networks under C0 and C3 at the eight E-041 photon points (288 noisy plus 18 ideal accuracies, seeds 1-3).
Primary contrast: under C3 at 1000 photons/MAC, e047-aware-1000 minus noise-aware-1000. Anchor: the E-041-protocol
regimes reproduce the stored E-048 accuracies within 0.001. Predictions P1 to P4 are forecasts; only the
training-noise algebra was done while writing. No default changes. Inputs read at `440869d`.
See research/experiments/noise-mapping-retrain/PREREGISTRATION.md.
Rejected: searching training points after seeing results; modeling crosstalk in the training surrogate in the same
experiment (a code change, and E-048 found it inert); changing a default before this result.
Registration and run are separate PRs. Reversible: a new registration.

## D-064 · Noise defaults after E-047 to E-049: keep the defaults, sourced values opt-in, label results
Decided by: Marc, 2026-12-12 ("B now, C later"), on the proposal in docs/proposals/2026-12-12-noise-contract-defaults.md.
Option B now: `PhotonicNoiseContract::default()` keeps thermal noise 100 electrons and crosstalk -35 dB, so stored
results keep reproducing. The E-047 values become a one-call opt-in: `PhotonicNoiseContract::with_noise_mapping`
(maps `noise_mapping.thermal_noise_electrons` and `noise_mapping.adjacent_crosstalk` at a corner, with an assumption
report) and `awen_native.sourced_contract()`; `with_assumptions` is unchanged. New registrations state which contract
they use, and any accuracy, photon-budget or energy figure made under the default contract is labelled as using it
(thermal noise about 7 times below E-047; docs/EVIDENCE.md). Named `sourced_contract` rather than the proposal's
`measured_contract` because the values are L0 estimates from published points of different chips, not a measured
device. Option C later: a version-2 contract with sourced defaults once a measured receiver at the PACE operating
rate is sourced (E-047 follow-up (b)), keeping version 1 for stored results. Marc's answer did not separate the HAL
crosstalk (-20 dB) and the PACE-like descriptor fractions; they keep their defaults under the same labelling rule,
with no opt-in API yet. Evidence: E-047, E-048, E-049.
Rejected: A (stored results stop reproducing; promotes a mixed-source L0 estimate to a default); D (inherits the
optimism without warning). Reversible: a new decision.

## D-065 · Waveguide nonlinearity inputs, a hysteresis bound and A100 dispatch latency (11 unsourced to 9)
Decided by: agent, 2026-12-12 ET, under Marc's request to keep going on the remaining defaults.
Data only. gilmolina2018 (full text, checked): a 450 x 220 nm SOI strip at 1550 nm with 1.4 dB/cm loss, A_eff about
0.11 um2 (computed by the authors), measured TPA (1.5 +/- 0.1) cm/GW and an 800 ps carrier lifetime (from Aldaya
et al. 2017), stored as `waveguide.*` inputs for a registered power-limit rule. xue2025: thermo-optic index
stability |delta n_eff| < 4e-6 after a long hold, converted with the paper's own ratio to an upper bound of 0.025 rad
(`phase_shifter.hysteresis_bound`, an AWEN estimate; a hold, not an up/down sweep). siefert2023: A100 empty-kernel
launch latency 1.77-1.83 us (`host_link.gpu_kernel_launch_latency_a100`). The HAL hysteresis default (0.01 rad) and
the cost model's scheduling latency (250 ns) now compare against them. Not stored: a thermo-optic phase-noise value
from a preprint with unstated units; SNSPD absolute latency (not yet characterized, per Allmaras et al. 2019) and
time-tagger latency (no readable source). Reversible: data entries with notes.

## D-066 · Register power-limit and per-sample phase-noise rules (E-050)
Decided by: agent, 2026-12-12 ET (registered before any run), under Marc's request to keep going on the remaining
defaults. R4a: the input power where silicon strip TPA loss equals linear loss (P = alpha_lin A_eff / beta, from the
gilmolina2018 inputs, free carriers excluded, an upper bound); R4b: detector saturation times 64-way fan-out and path
loss; the device limit is their minimum, compared with the HAL's 50 mW power defaults. R5: sigma_rw * sqrt(T) from the
elmas2025 random-walk rates at the PACE clock and the descriptor's 20 GS/s, compared with its 1e-5 rad phase noise.
15 L0 values; inputs read at `d633f28` (head of #352). Central values computed by hand while writing and disclosed.
See research/experiments/limits-mapping-rules/PREREGISTRATION.md.
Rejected: including free-carrier absorption without a stored cross section; treating the input-fiber random walk as a
measured on-chip phase noise. Registration and run are separate PRs. Reversible: a new registration.

## D-067 · PACE reference descriptor precision: DAC 8, ADC 8, effective 7 bits; ADC energy later
Decided by: Marc, 2026-12-12 ("Bits now, energy later"), on the #138 proposal.
`DeviceCapabilities::pace_like_128()` takes the PACE precisions: `dac_bits` 10 to 8 (hua2025 weight DAC,
`dac.weight_dac_bits`), `adc_bits` 10 to 8 (hua2025 8-bit readout, `adc.pace_comparator_resolution`, D-060) and
`effective_bits` 8 to 7 (floor of the measured 7.61-bit system ENOB; the field holds whole bits). Consequences: on this
reference descriptor the cost model's estimated error rises and the accuracy autotune selects three bit slices for F16
instead of two (the one test expectation changed). `adc_energy_pj_per_sample` stays 4.0 pJ (`differs_from_assumption`)
until a measured 6-8 bit, multi-GS/s ADC is read in its paper and stored; #138's 6.35 pJ came from a 10-bit, 0.5 GS/s
design. The JSON descriptor `awen-compiler/capabilities/pace_like_128.json` still states 10/10/8 and is updated in a
follow-up with its integrity fields. #138 is closed as superseded.
Rejected: C (fractional effective bits, a public API change); taking 6.35 pJ as an ADC floor for a lower-resolution,
faster converter. Reversible: a new decision.

## D-068 · Compare the DAC and modulator energy defaults with the stored published designs (9 unsourced to 7)
Decided by: agent, 2026-12-12 ET. Corrects D-057, which said these two waited on Marc's decision on #138; #138 never
covered them. `dac.energy_per_conversion` and `modulator.energy_per_symbol` stay null on purpose (the stored designs
are separate points, not a curve), but the measured points are stored: DAC 5.2, 5.71 and 16.875 pJ per conversion
(sedighi2012, kim2016, palmers2010) and silicon ring modulator 0.91 and 3.65 fJ per symbol (timurdogan2014). The PACE
descriptor's DAC energy (2.0 pJ) and the cost model's modulator energy (1.0 pJ) now compare against those points
(`differs_from_assumption`), as the host-transfer energy already does. No value or mapping changes.
Reversible: inventory edits with notes.

## D-069 · Store the E-050 limits and compare three defaults (7 unsourced to 4)
Decided by: agent, 2026-12-12 ET, after the registered E-050 run (pass, P1 to P4 kept, byte-identical on repeat).
Stored as `limits_mapping.*` L0 estimates: device optical power limit 236.4 mW (221.6-253.3), waveguide-limited
(detector saturation allows 2.2-3.8 W), and per-sample phase noise 1.77e-6 rad (1.06e-6 to 7.91e-6). The HAL power
handling and maximum sustained power (50 mW) and the PACE descriptor's phase noise (1e-5 rad) now compare against them.
No code default changes. The four still unsourced are GPU energy per MAC (two entries; needs #331's measured MLPerf
baseline and a registered MACs-per-token rule) and the quantum simulator's detection and electronics latencies (no
measured value found; SNSPD absolute latency is not yet characterized). Reversible: data entries with notes.

## D-070 · The PACE descriptor JSON follows D-067 (DAC 8, ADC 8, effective 7 bits)
Decided by: agent, 2026-12-12 ET, at Marc's request ("Yes, update JSON"), completing D-067.
`awen-compiler/capabilities/pace_like_128.json` takes the same precisions as `DeviceCapabilities::pace_like_128()`.
No integrity field changes: the topology fingerprint covers backend id, core size, channels, wavelengths and physical
design, and the calibration fingerprint is a fixed profile identifier; no stored result pins the file's hash.
Consequence: the Python capability negotiation (`awen_py.capabilities`), which does not consider bit slicing, now
rejects a request for 8 effective bits on this descriptor with `precision_insufficient`; the Rust negotiation, which
allows bit slicing, is unchanged in outcome. The reference-eligibility test now requests 7 bits, and a new test checks
the 8-bit rejection. Reversible: a new decision.

## D-071 · Store measured 7-8 bit, multi-GS/s ADC points for the descriptor's ADC energy
Decided by: agent, 2026-12-12 ET, at Marc's request to keep going on the ADC energy (D-067 left it for later).
Data only. New `adc.gsps_low_resolution_designs` points, each checked on Crossref with its title and abstract:
yonar2023 (8 b, 1.25 GS/s, 5 nm, 1.52 pJ), lyu2020 (7 b, 4 GS/s, 28 nm, 2.93 pJ), tao2026 (8 b, 4.8 GS/s, 28 nm,
2.17 pJ, power including input buffer and calibration) and kull2018 (8 b, 48 and 72 GS/s, 14 nm, 2.0 and 3.3 pJ, the
authors' figures). The PACE descriptor's ADC energy (4.0 pJ) now compares against these instead of the two
10-bit designs. Kept separate from `adc.published_designs` on purpose: the E-036 to E-040 energy accounting reads
that group, and adding these would lower its ADC envelope from 6.35 pJ to about 1.5 pJ without a registration. The
descriptor value itself is Marc's choice (D-067). Not stored: designs read from their titles only (Wang & Kuo 2023,
Kull 2013 and 2014) and a value derived from a figure of merit (Liu 2022).
Reversible: data entries with notes.

## D-072 · PACE reference descriptor ADC energy: 2.17 pJ per sample (tao2026)
Decided by: Marc, 2026-12-12 ("2.17 pJ (Tao 2026)"), completing D-067's "energy later".
`DeviceCapabilities::pace_like_128()` and `capabilities/pace_like_128.json` take `adc_energy_pj_per_sample` 2.17 pJ
(was 4.0): the tao2026 8-bit, 4.8 GS/s, 28 nm ADC, 10.4 mW / 4.8 GS/s, the one stored design whose measured power
includes its input buffer and calibration. The stored point is rounded to the same 2.17 pJ, so the inventory entry is
`matches_assumption`. Not at the descriptor's 20 GS/s; the stored 7-8 bit designs span 1.52-3.3 pJ (D-071), and no
TIA or driver is included. Consequence: the descriptor's cost estimates use a lower ADC energy. The energy
accounting (E-036 to E-040) is unaffected: it reads `adc.published_designs`, not this descriptor.
Rejected: kull2018 2.0 pJ (faster, but about 4.7 effective bits at Nyquist); keeping 4.0 pJ. Reversible: a new decision.

## D-073 · Register wavelength-channel crosstalk of a ring filter bank (E-051)
Decided by: agent (Duet coordinator), 2026-12-13 ET (registered before any run), under Marc's 2026-12-11 direction
to treat wavelength multiplexing as a hypothesis. R6: single-pole Lorentzian drop-port transmission
T(d) = 1 / (1 + (2 d / F)^2) with F the stored huang2020 linewidth (32.2 GHz, D-058) over a labelled Q sweep
(x0.5 to x4), summed incoherently over neighbouring channels for N = 2 to 32 and an infinite-array closed form;
spacings include the runtime scheduler's built-in 1550/1551 nm pair (124.70 GHz). Compared with the E-047 crosstalk
(-26.73 dB) and the two crosstalk defaults. 176 L0 values; inputs read at `427ec1f`. Nearest-neighbour and
infinite-array values computed by hand while writing and disclosed.
See research/experiments/wdm-ring-crosstalk/PREREGISTRATION.md.
Rejected: a channel count or throughput figure without a stored group index (free spectral range); insertion loss
from a Q not labelled loaded or intrinsic; reading the scheduler's 100 GHz bandwidth field as its channel spacing.
Registration and run are separate PRs. Reversible: a new registration.
