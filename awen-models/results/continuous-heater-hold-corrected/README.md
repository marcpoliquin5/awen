# E-046: heater holding with the corrected source units

**Mechanical pass: 1,620 scenarios over 27 baselines. P1 and P3 kept; P2 not kept.**
This corrects the source input used by the original E-044 comparison. Harris2014
Table I reports 66.9 mW*us = **66.9 nJ = 66,900 pJ**, not the old 66.9 pJ.
The data-only correction merged in #334; the corrected run was separately
registered in #335 at `d83afe0e9cc8ffd26c1b189d5c3d626489f90b2e` before its driver
or outcomes existed. The original E-044 outcome is [preserved](../continuous-heater-hold/README.md).

The full corrected grid ran from
`b79696465f2d0d9200831276fbd4366940c79aea`, after **615 CPU model/research/script
tests passed with 27 conditional skips**, including normal package imports and
synthetic unit/correction/telemetry checks. E-045 GPU capture had finished before
these CPU jobs. Exact source/input hashes and environment are in `results.json`.
The disclosed initial host-test/development-order deviation is in
[the pre-run record](../../../research/experiments/hold-and-laptop-energy/E046-PRE-RUN-VERIFICATION.md).
No input, equation or prediction was changed after this run began.

## Results

All baselines were recomputed through the original `width_scaling.point` and
`energy_accounting` engines using corrected data. Counts match the old E-040
anchors exactly. Each corrected min/max bound equals its old bound plus
`(66900-66.9)*1e-12*H/P` J/position, or that amount divided by M for J/MAC.
All independent correction anchors passed (P3).

The continuous holding component is unchanged: at mean phase 0.5 pi, typical
P_pi=24.77 mW, q=1e6 positions/s and duty 1 it is **12.385 nJ/MAC**. H=M makes
this value invariant across width, reuse and tile under the fixed-rate schedule
(P1 kept). Fixed residence still gives a 1/P dependence.

P2 retained the original all-points dominance predicate. It is **not kept** with
corrected source data: holding is below the corrected legacy upper bound for all
18 P=1 point/transmitter pairs; it exceeds the other 36 selected bounds. Every
failing pair is recorded. This reversal was expected from algebra disclosed in
the correction registration; it is not an independent confirmatory discovery.

Zero-phase and zero-residence anchors reproduce corrected baseline bounds exactly.
All energies/counts/augmented bounds recompute. The independent unitary128 power
calculator again prints 201.3 W versus the formula's 201.33056 W, within the
registered 0.1% formatted tolerance. `validation.json` records the checks.

## Boundary and reproduction

This is **L0 component accounting over L1 operation counts**, for a hypothetical
all-resident bank with one heater per programmed scalar slot. It is not a
fabricated SVD mesh or achieved rate. Terminal phases, topology/mapping, actual
phase distribution, sharing/residency, duty, offsets, crosstalk, drivers/control
and cooling remain unmeasured. The transient is a sourced figure-of-merit estimate,
separate from steady holding after programming/settling. No old file or default
is rewritten, and no GPU comparison, crossover or energy saving is claimed.

Check out the recorded implementation commit and install the pinned CPU lock:

```bash
python -m awen_models.corrected_heater_hold --registration e046 --out awen-models/results/continuous-heater-hold-corrected
```

Source and fixed inputs: [preregistration](../../../research/experiments/hold-and-laptop-energy/E046-PREREGISTRATION.md),
[source correction](../../../docs/harris2014-energy-unit-correction.md),
[Harris2014 Table I](https://arxiv.org/pdf/1410.3616), doi:10.1364/OE.22.010487.

![Corrected continuous-hold scenarios](hold-scenarios.png)
