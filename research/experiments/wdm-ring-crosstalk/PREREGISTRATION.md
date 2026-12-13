# AWEN wavelength-channel crosstalk of a ring filter bank from stored device values (E-051): pre-registration

Registered 2026-12-13 (commit of this file) under AWEN Master Prompt v2 and Marc's physics-to-software direction
(2026-12-11, folded into `docs/RESEARCH_PIPELINE.md` by #349). Status: **registered, not run.**
A change after the run starts is a new registration with its own date, and the change and its reason go in this file.

## Question

AWEN has no wavelength-multiplexing (WDM) model. The runtime's static scheduler has a built-in list of two channels
at 1550 and 1551 nm, each declared with a 100 GHz bandwidth (`awen-runtime/src/scheduler/mod.rs`; the bandwidth is
inventoried as a `design_choice` and described there as a DWDM grid spacing, but the two channels are 1 nm apart,
about 124.70 GHz at 1550 nm). `channels.inter_channel_crosstalk` in the
assumption set is null ("no checked source yet"), and the only stored ring is the huang2020 silicon add-drop weight
bank (Q about 6000; linewidth estimate 32.2 GHz, D-058). Separately, E-047 mapped the MZI-mesh adjacent-output
crosstalk to -26.73 dB (typical), and E-048/E-049 measured the accuracy effect of that value.

With the closed-form rule R6 below, how much power leaks from neighbouring wavelength channels into one ring's drop
port, as a function of channel spacing, array size and ring linewidth, and what spacing does a stored ring need to
stay within the crosstalk values AWEN already uses?

## Why this question (disclosure of motivation)

Marc's 2026-12-11 directive lists wavelength multiplexing (channel spacing, crosstalk, insertion loss, useful
throughput) as a hypothesis to test, not an assumed advantage. The Duet coordinator mapped it to this L0 study in the
Phase tracker (#321) on 2026-12-12 and registers it here. The outcome can go either way: if the stored ring already
meets the crosstalk the accuracy studies used at the scheduler's spacing or a 100 GHz grid, WDM costs nothing extra in noise; if not, the
spacing it needs limits how many channels share one ring's free spectral range, which a later registration measures.

## Disclosure

- Seen before registration: the stored values listed below, the scheduler's two channels, the inventory entries for
  their 100 GHz bandwidth and the two
  crosstalk defaults (-35 dB noise contract, -20 dB HAL), and the E-047/E-048/E-049 results.
- Computed while writing (algebra in a scratch calculator, no AWEN code, nothing stored): the nearest-neighbour value
  and the infinite-array closed form at 4 linewidths x 6 spacings, and the two minimum spacings at each linewidth. At
  the stored linewidth, nearest-neighbour crosstalk is -15.975 dB at 100 GHz; the infinite-array aggregate is
  -10.765 dB at 100 GHz; S_min is 349.03 GHz for -26.73 dB and 905.23 GHz for -35 dB. The predictions below are this
  disclosed algebra. At the scheduler's spacing (124.70 GHz), X_nn is -17.853 dB and X_inf is -12.656 dB. The
  finite-N sums for N > 2 were not computed. No driver code for E-051 was written.
- New device values: none. The linewidth sensitivity factors (x0.5, x2, x4 on Q) are a labelled sweep, not device
  values; only the x1 row is sourced.
- L0 closed-form estimates from one published ring; not a designed or measured filter bank, no throughput, savings or
  hardware claim.
- Excluded: insertion loss at resonance (the stored Q is not labelled loaded or intrinsic, so the drop loss cannot be
  derived), the free spectral range and channel count (no stored group index), coherent crosstalk, higher-order
  filters and thermal detuning. Each is a follow-up below.

## Definitions

**R6, single-ring drop-port leakage.** An add-drop ring is modelled as a single-pole (Lorentzian) filter: the
drop-port power transmission at detuning d from resonance, normalised to its on-resonance value, is
T(d) = 1 / (1 + (2 d / F)^2), with F the full width at half maximum. F = `microring.resonance_linewidth` (32.2 GHz,
huang2020 estimate) divided by the Q scale factor q.

**Crosstalk of channel j in an N-channel array** on a uniform grid of spacing S: X_N(j) = sum over k != j of
T((k - j) S), incoherent power addition, equal channel powers, one ring per channel tuned to its own channel. The
reported value is the worst channel (the centre one), X_N = max over j, in dB (10 log10). Nearest-neighbour value:
X_nn = T(S); two-sided nearest: 2 T(S).

**Infinite-array bound.** X_inf = sum over k != 0 of T(k S) = (pi / a) coth(pi / a) - 1 with a = 2 S / F; an upper
bound on X_N for every N.

**Minimum spacing for a budget B (single neighbour).** S_min(B) = (F / 2) sqrt(1 / B - 1), B in linear power units,
for B = -26.73 dB (E-047 typical, `noise_mapping.adjacent_crosstalk`) and -35 dB (noise-contract default in the
inventory).

Comparisons: each X value is compared with the two budgets and with the HAL default (-20 dB). These budgets describe a
different mechanism (MZI-mesh leakage); the two add, so meeting a budget alone does not make a channel clean.

Deterministic: no seeds.

## Grid

Q scale q in {0.5, 1, 2, 4} (only 1 is sourced); spacing S in {25, 50, 100, S_sched, 200, 400, 800} GHz, where
S_sched = c / 1550 nm - c / 1551 nm = 124.703 GHz is the scheduler's built-in pair, read from the pinned source (the
others are ITU-style grid values); array size N in {2, 4, 8, 16, 32} plus the infinite bound.
X values: 4 x 7 x 6 = 168. S_min values: 4 x 2 = 8. Total: 176 values.

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git), base commit `427ec1f`
(`427ec1f9ed82e9c0e0ceff36a32ce039ff966b9c`):

| Input | Path | SHA-256 |
| --- | --- | --- |
| assumption set | `awen-spec/hardware_assumptions.yaml` | `b6d7a9353d2d8c73a9f248d43c27f56fa2ea59451bf9e2efa5cbd7169ee46528` |
| defaults inventory | `awen-spec/hardcoded_device_defaults.yaml` | `32f02ae12856432fa1af1b1b033663d72cf2a5d7d2c784f93e67335aaa7a064f` |
| static scheduler (built-in channels) | `awen-runtime/src/scheduler/mod.rs` | `1fed6def74fec370851baa935a59acc6d2608289dd3e91a2e78b54c49aacfef9` |

The driver reads every input with `git show 427ec1f:<path>`, hashes it and records the hashes; a mismatch is a
failure (`inputs`).

## Design

Command (from `awen-models/`, CPU):

```
python -m awen_models.wdm_crosstalk --registration e051 --out results/wdm-ring-crosstalk/results.json
```

Schema `awen.wdm-ring-crosstalk.v1`: every value with its inputs, assumption paths and formula; the scheduler's channels
and the three crosstalk values read from the pinned files; predictions; input hashes; environment. An independent
implementation in the test module recomputes every value. The run PR may store the stored-Q values as
`source_type: estimate` entries (for example filling `channels.inter_channel_crosstalk` at the scheduler's spacing), with its
own D-entry. No code default changes.

## Registered predictions (disclosed algebra)

**P1.** At the stored linewidth (q = 1), X_nn = -15.975 +/- 0.005 dB at S = 100 GHz and -17.853 +/- 0.005 dB at the
scheduler's spacing: both more than 8 dB above the E-047 budget (-26.73 dB), far above the noise-contract default
(-35 dB), and above the HAL default (-20 dB). So the stored ring meets none of the three at the scheduler's channels.

**P2.** At q = 1, S_min = 349.03 +/- 0.05 GHz for -26.73 dB and 905.23 +/- 0.05 GHz for -35 dB.

**P3.** For every point with S >= 100 GHz, X_inf exceeds the two-sided nearest-neighbour value 2 T(S) by between
2.0 and 2.4 dB (Lorentzian tails decay as 1/k^2, so the large-spacing limit is 10 log10(pi^2 / 6) = 2.16 dB).

**P4.** X_N rises with N at every (q, S), and X_32 is within 0.5 dB of X_inf for every point with S >= 100 GHz.

## Verdict rule

**Pass** when all of this holds:

- the input SHA-256s equal the pins and every input was read at `427ec1f`
- all 176 values are present, each naming its assumption paths, with no input outside the pinned set except the grid
  choices above and exact constants
- the driver and the independent test implementation agree to 1e-12 relative at every value
- the values read from the pinned files equal the inventory and assumption entries (100 GHz bandwidth, 1550 and 1551 nm; 32.2 GHz;
  -26.73, -35 and -20 dB)
- **anchors:** X_inf from the closed form equals a direct sum over |k| <= 10^6 to 1e-6 relative at every (q, S); and
  X_2 equals X_nn exactly

Otherwise **fail**, with the failures listed. L0 estimates; no throughput, channel-count, savings or hardware claim.
This PR registers only; it does not run E-051.

## Limitations (stated before the run)

- A single-pole Lorentzian is the first-order ring response; real drop ports have extra background, coupling and
  coherent (interferometric) crosstalk, which can be larger.
- One ring from one chip, with Q not labelled loaded or intrinsic; the q sweep is a sensitivity range, not devices.
- Equal channel powers, perfect tuning and no thermal detuning; drift moves rings off resonance (E-023/E-039 territory).
- No free spectral range, so no channel count per ring and no useful-throughput figure; no insertion loss.
- The crosstalk budgets come from MZI-mesh leakage and an accuracy study at one model; a WDM crosstalk budget for
  accuracy needs its own accuracy run.

Planned follow-ups, each its own registration: (a) store a sourced group index (data-only PR) and register channels
per free spectral range at each budget; (b) store an intrinsic Q or drop loss and add insertion loss; (c) an accuracy
study of the E-049 networks with WDM crosstalk added to the E-047 contract; (d) cross-check R6 against SAX's ring model
once the adapter decision (DIR-2 in #330) is made.
