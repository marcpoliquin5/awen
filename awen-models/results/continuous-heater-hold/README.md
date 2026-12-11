# E-044: continuous heater holding

**Mechanical pass: 1,620 / 1,620 registered scenarios. Legacy comparison has a source-unit error.**
This is an L0 linear estimate applied to stored L1 operation counts. It is not a
fabricated photonic device, an achieved rate or a whole-system prediction.

**Correction found after this run:** the frozen E-040 baselines used 66.9 pJ for
Harris2014's reported 66.9 mW*us product. The correct conversion is 66.9 nJ =
66,900 pJ. Both original predicates evaluated true against those historical inputs,
but P2 cannot establish dominance over correctly sourced totals. This first outcome
is preserved, not silently relabeled. See [source correction](../../../docs/harris2014-energy-unit-correction.md)
and the separately preregistered [E-046](../../../research/experiments/hold-and-laptop-energy/E046-PREREGISTRATION.md).
P_pi and the continuous-hold component are unaffected by the conversion error.

Registration was committed as `c973c474c3b973cde181104f3b5c6ae1456744bc` before
implementation. This grid ran from implementation
`29b153d66cf596b7c3cf616b8be45f97f10a2484` in Python 3.12 with the hash-locked CPU
requirements. All 17 registered input hashes matched. See
[preregistration](../../../research/experiments/hold-and-laptop-energy/E044-PREREGISTRATION.md)
and `results.json` for exact code hashes, inputs and environment.

## What the scenarios say

The hypothetical architecture assigns one heater to each counted programmed
scalar slot, holds every bank concurrently, and assumes mean phase 0 or 0.5 pi.
There is no bank sharing, weight deduplication or topology-specific chip mapping.
The stored anchors satisfy H=M and call_MAC=P*M. With fixed position rate q and
duty u, residence is P/(q*u), so the holding cost per MAC is f*P_pi/(q*u).
Width, position reuse and tile size cancel under these explicit assumptions.
All 36 fixed-rate phase/power/schedule groups satisfy P1 within relative 1e-12.
With fixed residence instead, holding joules per MAC decrease as 1/P.

At typical P_pi, mean phase 0.5 pi, q=1e6 positions/s and duty 1, continuous holding
is **12.385 nJ/MAC** for all 27 selected baselines. It exceeds each of the 54 legacy
transmitter upper bounds (P2 kept), by factors ranging from 43.7363 to 34,043.4.
Those ratios compare the new holding component with legacy component scenarios;
they do not compare photonic and electronic machines. The concurrent heater-bank
power spans 1,116.04 W to 14.9866 MW across the selected widths. This large demand
exposes the cost of the hypothetical residency/mapping choice; no implementation
at these powers or rates is claimed.

Every zero-phase or zero-residence anchor reproduces the legacy bounds exactly.
The new `residency_hold_v1` API and output add steady holding after programming /
settling. The incorrect legacy 66.9 pJ pi-reconfiguration input and historical files remain
unchanged. Legacy picks/exclusions/metadata are stored once per baseline; each
augmented point references that baseline and replaces only the four energy bounds.

## Source and cross-check

P_pi = 24.77 +/- 0.43 mW is the existing Harris et al. (2014) parameter, Table I
and Fig. 3(b), [DOI](https://doi.org/10.1364/OE.22.010487),
[author reprint](https://arxiv.org/pdf/1410.3616). Low/typical/high are existing
reported values, not a heater-bank confidence interval. The new continuous term
is an **estimate**: sourced device power multiplied by design assumptions.

The existing independent calculator, for one 128x128 unitary's 16,256 internal
shifters at mean phase 0.5 pi, prints 201.3 W. The new formula gives 201.33056 W;
the formatted values agree within the registered 0.1% tolerance. Terminal phases
are excluded; an SVD mapping would need two unitaries plus its diagonal.
See `calculator-anchor.json` and `validation.json`.

## Reproduce and remaining limits

```bash
python -m awen_models.heater_hold --registration e044 --out awen-models/results/continuous-heater-hold
python .claude/skills/awen-research-core/scripts/energy_budget.py --json hold --mesh-n 128 --shifters-per-mzi 2 --p-pi-mw 24.77
```

Physical heater count/topology, phase distribution, sharing, residency, achieved
position rate, duty, offsets, crosstalk, drivers and cooling remain unmeasured.
None of the residence times come from simulator wall-clock timing. Neither an
electronic comparison nor an energy-saving/crossover claim follows from this grid.

![Continuous hold under fixed-time and fixed-rate scenarios](hold-scenarios.png)
