# Proposal for Marc: the photonic noise defaults after E-047, E-048 and E-049

Status: **proposal, awaiting Marc's decision.** Nothing in this file changes code, defaults or results. Once Marc
decides, the chosen option is recorded as a `DECISIONS.md` entry (draft text at the end) and implemented in a
separate PR.

## The decision

Should `PhotonicNoiseContract::default()` (Rust `awen-compiler/src/noise.rs`; Python `awen_native.default_contract()`)
keep its current receiver thermal noise of **100 electrons** and crosstalk of **-35 dB**, or move to values built
from stored measurements, and how should results made under either be labelled? The same question applies to
the HAL crosstalk default (-20 dB) and the PACE-like descriptor's noise fractions (5e-5, 2e-5, 2e-5).

## Evidence (all merged on `main`)

| Experiment | What it showed | Level |
| --- | --- | --- |
| E-047 (#342, #344) | From measured receiver, MZI and PACE values: thermal noise 706.5 electrons (default 100); crosstalk -26.73 dB, range -42.43 to -1.83 (defaults -35 and -20); PACE-like shot and thermal fractions 18x and 120x the descriptor's; these imply 7.81 ENOB against PACE's measured 7.61 | L0 |
| E-048 (#345, #346) | With 706.5 electrons, MNIST accuracy of the E-041 networks at 300 photons/MAC falls 24.5 to 61.5 pp; crosstalk at -26.73 dB changes nothing measurable; accuracy curves shift to about 10x more photons/MAC | L1 |
| E-049 (#347, #348) | Retraining for the 706.5-electron noise recovers +38.7 pp at 1000 photons/MAC and about 88% at 3000; 94% or more still needs about 10,000 photons/MAC, against 91% at 1000 under the defaults | L1 |

Plain reading: the default thermal noise is about 7 times below what the stored measurements imply, and that is
the term that matters. Results made under the default contract are optimistic about how little light a given
accuracy needs, by roughly 3 to 10 times in photons per MAC for this model. Crosstalk at the measured typical
value is not the issue.

Caveats Marc should weigh: the 706.5 figure combines a 25 Gb/s CMOS TIA (post-layout bandwidth) with a
white-noise rescaling rule; the PACE values are near 1310 nm and the detector at 1550 nm; all evidence is MNIST
with a small MLP; none of it is hardware.

## What depends on the default today

About 30 files call `default_contract()` or `PhotonicNoiseContract::default()`: the photon-training, sim-to-real
and recalibration drivers, the compile-capability and Studio paths, the native tests, and the E-041/E-048/E-049
validators. Stored results built on it include E-005, E-022, E-023, E-041 and the E-048/E-049 anchors. Changing the
default changes what those commands compute from current code, so their stored numbers would no longer reproduce
without pinning an older commit.

The opt-in path already exists: `PhotonicNoiseContract::with_assumptions` maps four fields from
`hardware_assumptions.yaml` (DAC bits, RIN, detector bandwidth, `mzi.crosstalk`) and leaves the defaults alone.

## Options

**A. Change the defaults to the E-047 values** (thermal 706.5 electrons, crosstalk -26.73 dB; HAL crosstalk -26.73;
descriptor fractions to the E-047 R3 values).
- For: every new result is realistic by default; no one can forget to opt in.
- Against: stored results stop reproducing from current code; demos and Studio lose accuracy at their current
  photon settings; it promotes an L0 estimate from mixed sources to a default.

**B. Keep the defaults, make the measured values a first-class opt-in, and label results** (recommended).
- Extend `with_assumptions` to map `noise_mapping.thermal_noise_electrons` and `noise_mapping.adjacent_crosstalk`, and
  add a Python `awen_native.measured_contract()` that returns the default contract with those values applied.
- Rule for new registrations: state which contract they use; any accuracy, photon-budget or energy figure made under
  `default_contract()` is labelled "default contract (thermal noise 7x below E-047)".
- For: nothing stored breaks; realism is one call away and visible in every report.
- Against: the optimistic default remains the path of least resistance.

**C. Bump the contract version** (`awen.photonic-noise-contract.v2` with the E-047 values as its default, v1 kept
for reproducing stored results).
- For: realistic default and full reproducibility.
- Against: the most code: a version switch in Rust, the binding and every driver, plus migration of tests.

**D. Change nothing.**
- Against: every future accuracy-per-photon or energy-per-MAC figure inherits the 7x optimism with no warning.

## Recommendation

B now, and C once a measured receiver at the PACE operating rate is sourced (follow-up (b) of E-047), so the
version-2 default rests on one consistent source rather than a mixed estimate.

## What Marc needs to say

One of: "A", "B", "B then C", "C" or "D", plus whether the HAL crosstalk and the PACE-like descriptor fractions
follow the same choice.

## Draft decision entry (filled in after Marc decides)

```
## D-0NN · Photonic noise defaults after E-047 to E-049
Decided by: Marc, <date>. Option <letter>: <one line>.
Evidence: E-047 (thermal noise 706.5 vs 100 electrons; implied ENOB 7.81 vs PACE 7.61), E-048 (-24.5 to -61.5 pp
at 300 photons/MAC; crosstalk inert), E-049 (retraining recovers +38.7 pp at 1000 photons/MAC; 94% needs about
10,000). Applies to: <noise contract / HAL crosstalk / PACE-like descriptor>.
Consequences: <stored results that change or stay; labelling rule>.
Rejected: <the other options and why>. Reversible: <yes, by ...>.
```
