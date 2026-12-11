# E-046: corrected-source continuous heater grid

Registered 2026-12-11 ET before corrected-baseline implementation or grid execution.
Status: **registered, not run**. A separate later run PR will implement and execute
this protocol. Keep E-044 and every historical result unchanged.

## Why this correction is needed, and prior knowledge

Marc requested continuous heater accounting and feasible laptop energy measurements.
E-044 completed its original 1,620-point grid mechanically correctly using its
pinned E-040 legacy envelopes. Both original predicates evaluated true. During
the later source/claims audit, the author noticed that Harris2014 Table I labels
66.9 as mW*us, not pJ. The rendered page 2 table was visually rechecked. The old
assumption's explicit equality "66.9 mW*us = 66.9 pJ" is wrong by 1,000:
1 mW*us = 1e-9 J = 1000 pJ. The paper's reported product is 66.9 nJ = 66,900 pJ.

Data-only PR #334 / D-053 corrects that source point, without rewriting historical
results. P_pi itself and the continuous holding formula are unaffected. The
original E-044 comparison cannot establish dominance over correctly sourced
totals. Its registration and raw first outcome remain immutable and will be
published with the source-error notice. E-045 GPU capture is ongoing and does not
use the heater estimate; it is independent of this correction.

The author has seen the entire original E-044 outcome: 12.385 nJ/MAC for the
typical fixed-rate condition, the original P1/P2 evaluations, old envelopes and
unitary-calculator anchor. Before this registration only source reading, unit
conversion, algebra and committed-input hashing were done for the corrected run.
No corrected baseline, grid or driver has been computed/written. Algebra already
shows the corrected transient alone is 66.9 nJ/MAC at P=1, exceeding the registered
12.385 nJ/MAC holding component. This is a disclosed correction/replication, not
an unseen confirmatory test or an independently chosen new hypothesis.

Source: Harris et al. 2014, doi:10.1364/OE.22.010487,
https://arxiv.org/pdf/1410.3616, page 2 Table I, Fig. 3(b) for P_pi vs power.
Keep the table's reported product rather than multiplying its rounded columns.
P_pi*tau remains a figure-of-merit estimate, not calorimetry or continuous holding.

## Fixed computation

Use precisely E-044's architecture, equations, 27 selected E-040 count anchors,
10 schedules, two mean phases and three P_pi corners: **1,620 points**. The original
E-044 protocol defines every value. One heater per programmed scalar slot, all
banks concurrently resident, no sharing/deduplication, no physical topology claim.
No simulator wall-clock becomes photonic time. Legacy transient and new steady
residence remain separate; residence starts after programming/settling.

For each selected d={64,1024,8192}, P={1,128,2048}, tile_k={16,64,1024},
adc_rule=host_partial_sums, recompute its baseline with the existing
`width_scaling.point` / `energy_accounting` engine and the corrected assumption
file. Do not edit those engines. Require all new counts to equal the old E-040
counts exactly. Keep both transmitter envelopes, picks and exclusions. Emit old
legacy bounds, corrected legacy bounds and corrected-plus-continuous-hold bounds
in separate namespaces; never replace old files.

Independent correction anchor for each bound:

```text
delta_J_per_position = (66900 - 66.9) * 1e-12 * H / P
delta_J_per_MAC = delta_J_per_position / M
corrected_bound = original_E040_bound + delta
```

The one published heater design is included in every scenario; changing its value
therefore adds the same delta to min/max bounds. This identity must agree with
the direct engine recomputation. It is not a substitute for recomputing the engine.

All other E-044 equations and units are unchanged:
W=H*f*Ppi_mW/1000; hold_call_J=W*T; per-position=call/P; per-MAC=call/(P*M).
The new driver may reuse the pure continuous-hold API from #333. Record all new
driver/validator/API hashes and their implementation commit before a full run.

## Predictions and mechanical verdict

- **P1:** fixed-rate holding J/MAC remains invariant across width, reuse and tile
  for each phase/power/rate/duty group (relative 1e-12 / absolute 1e-30 J/MAC).
- **P2:** retain the original predicate for audit: at f=0.5, typical P_pi,
  q=1e6/s and duty 1, hold/MAC exceeds the corrected upper bound for every selected
  point/transmitter. **Expected not kept**, for the disclosed P=1 algebra above.
  Report the actual predicate and all failing points; do not redefine it to pass.
- **P3:** all corrected min/max baseline bounds equal old bounds plus the independent
  unit-correction delta within relative 1e-12 / absolute 1e-30 J.

Mechanical pass requires matching fixed input hashes and clean relevant source;
27 unique old/new baselines and 1,620 unique scenarios; exact count identities;
finite nonnegative energies; independently recomputed holding components and
augmented bounds; exact zero-phase/zero-residence equality with the **corrected**
baseline; and the direct-engine/correction-delta anchor. Predictions may fail
without making a mechanically valid run fail. Preserve all failures.

Run synthetic dimensional/zero/negative-input tests before committing the driver
and before full execution. Tiny synthetic data must not compute this registered
grid. Repeat the independent unitary128 power anchor using the existing calculator;
its formatted result must match within 0.1%, as in E-044.

## Command, outputs, boundaries

From a clean recorded implementation checkout with the locked Python 3.12 CPU
requirements (after E-045 finishes, so no competing heavy local work):

```bash
python -m awen_models.corrected_heater_hold --registration e046 --out awen-models/results/continuous-heater-hold-corrected
```

Store results, hashes/provenance, independent validation, a plot, every prediction
and a source-error explanation. The data correction and registration must precede
the corrected run; registration and run remain separate PRs. Do not edit E-044's
registration/results or E-031--E-040 historical files.

This is L0 accounting over L1 counts with a sourced single-device power parameter
and explicit design choices. No physical photonic measurement, feasible rate,
model-quality, GPU comparison, crossover or savings claim. Physical heater count,
topology, phase distribution, sharing/residency, achieved rate, duty, offsets,
thermal coupling, driver/control and cooling remain unmeasured. E-045 has a
different boundary and cannot supply a matched whole-system electronic comparison.

## Fixed inputs

Base: data-correction commit `7f1ca7d8fe546ee6cde34dfaef4c81098dbd0d65`.
SHA-256 of committed bytes are listed in `e046-registration.json`. The assumption
pin includes exactly the D-053 correction; no other literature/device input changes.
Future changes require a new dated registration retaining this protocol and results.
