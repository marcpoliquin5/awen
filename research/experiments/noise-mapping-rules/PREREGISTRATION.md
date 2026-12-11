# AWEN noise-model mapping rules from stored device values (E-047): pre-registration

Registered 2026-12-11 (commit of this file) under AWEN Master Prompt v2. Status: **registered, not run.**
A change after the run starts is a new registration with its own date, and the change and its reason go in this file.

## Question

D-055 to D-058 (#337, #338, #340, #341) stored measured device values for the receiver, the MZI and the PACE
system, but six noise defaults still cannot be compared with them, because the stored quantity is not the
quantity the code uses:

| Code default | Value | Stored values it depends on |
| --- | --- | --- |
| noise contract `thermal_noise_electrons` (`awen-compiler/src/noise.rs`) | 100 electrons rms per sample | TIA input noise current (takahashi2023) |
| noise contract `crosstalk_db` | -35 dB | per-MZI extinction ratio (demarinis2021) |
| HAL `DeviceCapabilities::default().crosstalk_db` (`awen-runtime/src/hal_v0.rs`) | -20 dB | per-MZI extinction ratio (demarinis2021) |
| PACE reference descriptor `shot_noise_fraction` (`awen-compiler/src/capability.rs`) | 5e-5 | laser power bound, loss, responsivity, clock (hua2025, bandyopadhyay2024) |
| PACE reference descriptor `thermal_noise_fraction` | 2e-5 | the above plus TIA input noise |
| PACE reference descriptor `detector_noise_fraction` | 2e-5 | the above plus detector dark current (chen2016) |

With three registered closed-form rules (R1 to R3 below), what value does each of these six quantities take
from the stored values, over a stated range of the free choices, and how does each default compare?

## Why this question (disclosure of motivation)

Marc asked on 2026-12-11 to source the remaining unsourced defaults, and then approved registering this
experiment ("Yes, register it") when the agent reported that these six need a mapping rule rather than a
citation. A rule written after seeing a convenient number could be tuned toward it, so the rules, their free
choices and the central points are fixed here before any code is written. The experiment can show the
defaults to be optimistic, pessimistic or consistent; the agent's algebra (below) already suggests which.

## Disclosure

- Seen before registration: every value in the pinned `hardware_assumptions.yaml` (D-043 to D-058), the six
  code defaults, the noise contract equations in `noise.rs` (module docs, items 4 and 5), and the measured PACE
  system ENOB of 7.61 bits (hua2025, `system.pace_enob`).
- Computed while writing (algebra by hand and in a scratch calculator, not with AWEN code): the central values
  listed under Registered predictions, including R1 = 706.5 and 2821.2 electrons, the R2 bounds table and the
  R3 fractions with an implied ENOB of 7.81 bits at 10 dB loss. So the predictions below are disclosed
  algebra, not blind forecasts; the run is an independent implementation that checks them and stores the
  values with provenance. The input hashes were computed from committed blobs (`pin_inputs.py`). No driver code
  for E-047 exists; `awen_models.noise_mapping` is written in the run PR and tested on synthetic inputs first.
- New device values: none. Every input is already stored and sourced (D-045, D-043, D-056, D-057, D-058).
- The outputs are L0 closed-form estimates built from published points of different chips and papers (a
  1550 nm TIA, a 4x4 MZI processor, the PACE system near 1310 nm, a germanium detector). They describe no
  single device, are not measured, and imply no savings, speedup or hardware claim.
- Excluded: any electronic comparison, and any accuracy or energy figure.

## Definitions

Constants: elementary charge q = 1.602176634e-19 C (exact SI).

**R1, receiver thermal noise in electrons rms per sample.** The noise contract compares `thermal_noise_electrons`
with full-scale photoelectrons per sample (`noise.rs` item 5: thermal term n_th / N_fs). A receiver integrating
for one sample period T = 1 / f_s, with rms input-referred noise current i_n over a noise bandwidth B = f_s / 2,
has n_th = i_n(B) * T / q. The measured point is takahashi2023: i_n = 2.83 µA rms with the paper's simulated
bandwidth 19.6 GHz at 25 Gb/s, so n_th(25 GS/s) = 2.83e-6 * 40e-12 / q. For another rate, i_n is rescaled as
white input noise: i_n(B) = (2.83e-6 / sqrt(19.6e9)) * sqrt(B). The 19.6 GHz is a post-layout simulation in the
paper; this is stated in every output record.

**R2, adjacent-output crosstalk from the per-MZI extinction ratio.** `noise.rs` item 4 couples each output to its
two neighbours with power ratio c = 10^(crosstalk_db / 10). A light path through an N-deep mesh of MZIs leaks
L = 10^(-ER / 10) of its power at each MZI (ER = per-MZI extinction ratio in dB, demarinis2021: 22.9, 26.8,
42.5). Two bounds, first-order in L and incoherent:

- lower (spread): the total leakage N * L is shared evenly over the other N - 1 outputs, so c = N * L / (N - 1);
- upper (adjacent): all leakage of a path lands in one adjacent output, so c = N * L.

crosstalk_db = 10 * log10(c). Mesh depth N is taken equal to the mesh size (Clements depth for N x N).

**R3, PACE-like relative noise fractions.** Relative to full scale at one detector per sample:

- full-scale photoelectrons N_fs = R * P_det * T / q with P_det = P_laser * 10^(-IL / 10) / N_out;
- `shot_noise_fraction` = 1 / sqrt(N_fs) (Poisson, as `noise.rs` item 5);
- `thermal_noise_fraction` = n_th / N_fs with n_th from R1 at the same rate;
- `detector_noise_fraction` = sqrt(I_dark * T / q) / N_fs (dark-current shot noise).

Inputs: R = 1.0 A/W (`photodetector.responsivity`, hua2025); P_laser = 120 mW (`laser.pace_total_power_bound`, an
upper bound); N_out = 64 detectors (64 x 64 core, hua2025); T = 1 ns (1 GHz clock, hua2025); I_dark = 2.4 nA
(`photodetector.dark_current`, chen2016); IL from `system.end_to_end_optical_loss` (10 dB, bandyopadhyay2024) and
that value minus its stated 2.5 dB fiber coupling (7.5 dB on chip).

**ENOB check.** sigma^2 = shot^2 + thermal^2 + detector^2 (ADC and phase terms excluded), ENOB =
(10 * log10(0.5 / sigma^2) - 1.76) / 6.02, the IEEE 1241 relation `noise.rs` uses.

Deterministic: no seeds, no sampling.

## Grid

- R1: f_s in {25 GS/s (measured point), 1 GS/s (PACE clock)}: 2 points.
- R2: ER in {22.9, 26.8, 42.5} dB x N in {8, 64, 128} x bound in {spread, adjacent}: 18 points.
- R3: IL in {7.5, 10.0} dB x three fractions: 6 points, plus one ENOB value per IL.

Total: 26 points (plus 2 ENOB checks).

Central points (the values the run PR stores as estimates and compares with the defaults): noise contract
thermal = R1 at 25 GS/s (closest to the contract's 10 GHz detection bandwidth); both crosstalk defaults = R2
spread at ER 26.8 dB, N = 64, with the R2 range (spread at ER 42.5 dB to adjacent at ER 22.9 dB, N = 128) as
low and high; descriptor fractions = R3 at IL 10 dB.

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git), base commit `a74ddc9`
(`a74ddc9be9d32628db3cf14172f31ad8837d0146`, the head of #341):

| Input | Path | SHA-256 |
| --- | --- | --- |
| assumption set | `awen-spec/hardware_assumptions.yaml` | `13603675310f9e1d4ade3c5e2d82631ad26b91fe40d1ea7de3a41f7688877ff5` |
| defaults inventory | `awen-spec/hardcoded_device_defaults.yaml` | `db26db288ce6be341dec9f478699c311a571bf287912f30ddc6c053eaab9ee38` |
| noise contract | `awen-compiler/src/noise.rs` | `ae43608e5a7e9e5c4648b179e6cb549271843158b693066a7740bb68873ab7b7` |
| analog noise model | `awen-compiler/src/precision.rs` | `184895576355d23514d7cef0fb3fa3714c75e689de8e92f20bfae016b3a1cb5d` |
| PACE reference descriptor | `awen-compiler/src/capability.rs` | `d60ff9a27e69e249fe73959afd26055a84622259a9bf16d5b555bf1555744d68` |
| HAL defaults | `awen-runtime/src/hal_v0.rs` | `08e81a3e950e9ac7bb05decbe691cdc50a02cad6b1fef70fa581e6a56f3d0cb6` |

The driver reads every input with `git show a74ddc9:<path>`, so later edits to these files on `main` do not change
the run. It hashes what it read and records the hashes. A mismatch is a failure (`inputs`).

## Design

Command (from `awen-models/`, CPU):

```
python -m awen_models.noise_mapping --registration e047 --out results/noise-mapping/results.json
```

Output schema `awen.noise-mapping-rules.v1`: one record per grid point with rule, free choices, every input
value with its assumption path and source key, the formula, the result and its unit; the six code defaults
read from the pinned files (not typed in); the two ENOB checks; input hashes; command and environment. A
second, independent closed-form implementation in the test module recomputes every point.

The run PR also adds the central values to `hardware_assumptions.yaml` as `source_type: estimate` entries
naming E-047 and this rule, and links the six inventory entries to them (`differs_from_assumption` or
`matches_assumption` as the values fall), with its own D-entry. No code default changes.

## Registered predictions (reported as run, kept or not kept)

All four follow from the disclosed algebra; they are registered so the run reports them mechanically.

**P1 (thermal electrons).** R1 gives 706.5 +/- 0.5 electrons at 25 GS/s and 2821 +/- 2 at 1 GS/s; the default 100
is below both by at least a factor of 7.

**P2 (crosstalk).** At ER 22.9 and 26.8 dB, every R2 value (both bounds, all N) is above -35 dB (more coupling
than the noise-contract default); at ER 42.5 dB the spread bound is below -35 dB. The HAL default -20 dB lies
between the spread and adjacent bounds for ER 26.8 dB at N = 8 (-26.2 and -17.8 dB).

**P3 (descriptor fractions).** At both IL points, the R3 shot and thermal fractions are each at least 10 times the
descriptor defaults (5e-5, 2e-5), and the dark-current fraction is at least 5 times below the default 2e-5.

**P4 (ENOB consistency).** The ENOB implied by R3 at IL 10 dB is within 1.0 bit of the measured PACE system ENOB
7.61 (disclosed algebra: 7.81). At IL 7.5 dB it is higher (disclosed: 8.57).

## Verdict rule

**Pass** when all of this holds:

- the input SHA-256s equal the pins, and every input was read at `a74ddc9`
- all 26 points and 2 ENOB checks are present, each naming its assumption paths and sources, with no input
  outside the pinned assumption set except q and the grid choices above
- the driver and the independent test implementation agree to a relative difference below 1e-12 at every point
- the six code defaults read from the pinned sources equal the inventory values (100, -35, -20, 5e-5, 2e-5, 2e-5)
- **anchor:** R1 at 25 GS/s equals 2.83e-6 * 40e-12 / q to 1e-9 relative, and the R3 shot fraction at IL 10 dB equals
  1 / sqrt(1.0 * 0.12 * 0.1 / 64 * 1e-9 / q) to 1e-9 relative (both closed forms in this file)

Otherwise **fail**, with the failures listed. Pass or fail is about the computation being run as registered, not
about whether any default looks good.

Figures are L0 closed-form estimates from labelled published points. No speedup, savings, crossover or hardware
claim follows. This PR registers only; it does not run E-047.

## Limitations (stated before the run)

- R1 assumes white input noise and an integrate-over-one-period receiver with noise bandwidth f_s / 2; real
  receivers have shaped noise and filters. The TIA bandwidth used to derive the noise density is simulated.
- R2 is first-order and incoherent. Coherent interference, calibration that nulls leakage, and the PACE
  incoherent architecture (no MZI mesh on the output side) can make real crosstalk much lower or higher.
  The extinction ratios come from one 4x4 device.
- R3 mixes a 1310 nm system (PACE), a 1550 nm detector and TIA and a loss from another chip. The laser power is an
  upper bound, so the shot and thermal fractions are lower bounds on the noise for that budget. PACE's 7.61-bit
  ENOB was measured at 25 MHz, not at the 1 GHz used here.
- The descriptor's `phase_noise_radians` is not covered: no stored value maps to a per-sample phase noise.

Planned follow-ups, each its own registration: (a) noise-contract runs (E-022 style) with the E-047 central
values in place of the defaults, to see the accuracy effect; (b) replace R1 with a measured receiver at the
PACE rate once one is sourced; (c) a measured mesh-level crosstalk to replace R2.
