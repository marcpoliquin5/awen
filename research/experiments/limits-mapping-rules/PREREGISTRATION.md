# AWEN optical power limit and per-sample phase noise from stored device values (E-050): pre-registration

Registered 2026-12-12 (commit of this file) under AWEN Master Prompt v2. Status: **registered, not run.**
A change after the run starts is a new registration with its own date, and the change and its reason go in this file.

## Question

After D-055 to D-065, three code defaults still cannot be compared with stored values without a rule:

| Code default | Value | Stored values it depends on |
| --- | --- | --- |
| HAL `DeviceCapabilities::default().power_handling_mw` (`awen-runtime/src/hal_v0.rs`) | 50 mW | strip-waveguide loss, effective area and TPA (gilmolina2018); detector saturation (byrd2017) |
| HAL `DeviceCapabilities::default().max_sustained_power_mw` | 50 mW | the same |
| PACE reference descriptor `phase_noise_radians` (`awen-compiler/src/capability.rs`) | 1e-5 rad | phase random-walk rates (elmas2025, `drift.published_designs`) |

With the closed-form rules R4 and R5 below, what values do these quantities take, and how do the defaults compare?

## Why this question (disclosure of motivation)

Marc asked on 2026-12-12 to keep going on the remaining unsourced defaults. The waveguide inputs were stored first in
a data-only PR (#352, D-065) so that this rule can be registered against stored values, as for E-047.

## Disclosure

- Seen before registration: every stored value used below and the three defaults.
- Computed while writing (algebra, scratch calculator, no AWEN code): R4a = 236.4 mW at the typical TPA coefficient
  (253.3 and 221.6 mW at the low and high ones); R4b = 2159 mW at 7.5 dB and 3840 mW at 10 dB; R5 = 1.06e-6 to
  7.91e-6 rad over the grid (1.77e-6 rad at the central point). The predictions below are this disclosed algebra.
  No driver code for E-050 was written.
- New device values: none; all inputs are in the pinned assumption set (D-056, D-057, D-060, D-065).
- L0 closed-form estimates from published points of different chips; not one device, not measured, no hardware claim.

## Definitions

**R4a, waveguide two-photon-absorption limit.** The input power at which TPA loss in a silicon strip waveguide equals
its linear loss: alpha_lin = beta * P / A_eff, so P = alpha_lin * A_eff / beta, with alpha_lin in 1/m =
(loss in dB/cm) * 100 / (10 log10 e). Inputs: `waveguide.strip_propagation_loss` (1.4 dB/cm),
`waveguide.strip_effective_area` (0.11 um2), `waveguide.strip_tpa_coefficient` (low, typical, high: 1.4, 1.5, 1.6
cm/GW). Free-carrier absorption is excluded, so R4a is an upper bound on the usable input power; with free carriers
(lifetime `waveguide.free_carrier_lifetime`, 0.8 ns) the limit is lower. The whole input power is taken to travel in
one waveguide before any split.

**R4b, detector-saturation limit for a PACE-like fan-out.** The device input power at which the detector at full scale
reaches its saturation power: P = P_sat * N_out * 10^(IL/10), with P_sat = `photodetector.saturation_power` (6 mW),
N_out = 64 detectors (hua2025 64 x 64 core) and IL from `system.end_to_end_optical_loss` (10 dB) and that value minus
its 2.5 dB coupling (7.5 dB).

**Device limit.** min(R4a, R4b) at each point. Both HAL defaults are compared with the device limit at the typical
TPA coefficient and IL 10 dB.

**R5, per-sample phase noise from a phase random walk.** sigma_phi = sigma_rw * sqrt(T) for a Brownian phase with
var(phi(t)) = sigma_rw^2 t (elmas2025, Eq. 2), with sigma_rw in {0.15, 0.25} rad/sqrt(s) (`drift.published_designs`)
and T in {1 ns (the PACE 1 GHz clock), 50 ps (the reference descriptor's own 20 GS/s sample rate)}. The central value
for the descriptor is sigma_rw = 0.25 rad/sqrt(s) (the paper's main fit) at its own 50 ps.

Deterministic: no seeds.

## Grid

R4a: 3 TPA corners; R4b: 2 losses; device limit: 6 combinations; R5: 2 rates x 2 sample periods = 4. Total: 15
values (3 + 2 + 6 + 4).

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git), base commit `d633f28`
(`d633f286c6652700156fb5d92bd98763d9cbd3b0`, the head of #352):

| Input | Path | SHA-256 |
| --- | --- | --- |
| assumption set | `awen-spec/hardware_assumptions.yaml` | `782c38b38cfa858464d840a9eefe353c2615720a0337a85c9cae55afa162edf6` |
| defaults inventory | `awen-spec/hardcoded_device_defaults.yaml` | `b016d565d1f23713cd27e7bc85df2a9c9cf2bb14a81741512a572964f5c64a46` |
| HAL defaults | `awen-runtime/src/hal_v0.rs` | `08e81a3e950e9ac7bb05decbe691cdc50a02cad6b1fef70fa581e6a56f3d0cb6` |
| PACE reference descriptor | `awen-compiler/src/capability.rs` | `d60ff9a27e69e249fe73959afd26055a84622259a9bf16d5b555bf1555744d68` |

The driver reads every input with `git show d633f28:<path>`, hashes it and records the hashes; a mismatch is a
failure (`inputs`).

## Design

Command (from `awen-models/`, CPU):

```
python -m awen_models.limits_mapping --registration e050 --out results/limits-mapping/results.json
```

Schema `awen.limits-mapping-rules.v1`: every value with its inputs, assumption paths and formula; the three code
defaults read from the pinned Rust sources; predictions; input hashes; environment. An independent closed-form
implementation in the test module recomputes every value. The run PR stores the central values as
`source_type: estimate` entries and links the three inventory entries, with its own D-entry. No code default changes.

## Registered predictions (disclosed algebra)

**P1.** R4a is 236.4 +/- 0.1 mW at the typical TPA coefficient, and between 220 and 255 mW over the three corners.

**P2.** R4b exceeds R4a at both losses, so the device limit equals R4a at every point (waveguide-limited).

**P3.** The HAL defaults (50 mW) are below the device limit at every point.

**P4.** R5 lies between 1.0e-6 and 8.0e-6 rad at every grid point, all below the descriptor's 1e-5 rad.

## Verdict rule

**Pass** when all of this holds:

- the input SHA-256s equal the pins and every input was read at `d633f28`
- all 15 values are present, each naming its assumption paths, with no input outside the pinned set except the grid
  choices above and exact constants
- the driver and the independent test implementation agree to 1e-12 relative at every value
- the three code defaults read from the pinned sources equal the inventory values (50, 50, 1e-5)
- **anchor:** R4a at the typical corner equals 1.4 * 100 / (10 log10 e) * 0.11e-12 / 1.5e-11 W to 1e-9 relative

Otherwise **fail**, with the failures listed. L0 estimates; no hardware claim. This PR registers only.

## Limitations (stated before the run)

- R4a ignores free-carrier absorption and thermal effects (an upper bound) and assumes one input waveguide carries
  the full power; R4b assumes even fan-out to 64 detectors and one chip's loss.
- The inputs come from different chips (an imec strip, a Ge detector, the PACE system near 1310 nm).
- R5 extrapolates a random walk fitted over 300 s windows down to one sample (ns or ps) and uses an input-fiber phase
  disturbance, not on-chip phase noise; it is a scale estimate, not a measured per-sample phase noise.

Planned follow-ups, each its own registration: (a) include free-carrier absorption once its cross section is stored;
(b) replace R5 with a measured on-chip phase noise at the sample rate when one is sourced.
