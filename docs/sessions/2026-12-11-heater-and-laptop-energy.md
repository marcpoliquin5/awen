# Phase 2: continuous heaters and laptop energy, 2026-12-11 ET

Marc requested heater hold-power accounting, feasible laptop energy measurements,
and self-merging after green checks. Docker Desktop / Linux CUDA works. No new
privileged driver, clock/power-limit change, paid resource, model/base choice or
physics default was introduced. The original dirty OneDrive checkout was preserved.

## Completed

- E-044 / E-045 protocols were public before implementation/outcomes (#332,
  original registration `c973c47`); #332 passed its full gate and merged `d28242d`.
- E-044 mechanically passed 1,620 scenarios, but the subsequent source review
  found an inherited factor-of-1,000 error: Harris2014 Table I's 66.9 mW*us is
  66.9 nJ, not pJ. Data-only #334 / D-053 corrected the point and passed its full
  gate before merging `d0ad8b8`. Old results/registrations remain unchanged with
  explicit notices. The initial write-up had repeated the bad pJ label.
- E-046 was separately registered before its corrected implementation/run (#335,
  original commit `d83afe0`, D-054). All 1,620 corrected scenarios and the independent
  old-plus-unit-delta anchors pass. P1/P3 kept; P2 not kept: holding is below the
  corrected upper bound for all 18 P=1 point/transmitter pairs. This expected
  reversal is retained, not hidden. Source: `b796964`; L0 accounting over L1 counts.
- E-045 completed all 36 timed GPU trials, 109 windows and 14,625 raw samples from
  frozen clean source `1cceab8`. Nine resident GEMMs, two fixture forward batches,
  and greedy decoding, three repetitions each. Numerical and operation-count checks
  pass; counters return status0 and remain monotonic; Linux reproduces the Windows
  summaries exactly. The registered API-readout P1 predicate is kept.
- **Instrument limitation:** cumulative-counter energy and integrated power
  telemetry disagree materially (work-window ratio 0.13747--1.02792). First idle
  counter rate is 814.762 W versus power integration 5.622 W. No guessed correction
  or trial deletion: absolute GPU energy is unvalidated. All six negative idle-
  subtracted estimates and all 36 idle-utilization flags remain. Sensor accuracy
  is separate from mechanical correctness.
- CPU model/research/script suite: **615 passed, 27 conditional skips**, 74.45 s,
  using the hash-locked CPU environment and source `7bb0ac3`. CUDA preflight: 46
  cases passed; later UUID canonicalization / telemetry tests also pass. The pure
  heater API imports from an installed wheel outside a checkout.

The provisional draft #333 was closed in favor of the later consolidated run PR
#336, keeping the data correction (#334), corrected registration (#335), and
implementation/results (#336) separate. Frozen branches/commits were not deleted.
All merges require the current head's complete required quality gate; no bypass.
The first #336 secret scan flagged 116 numerical energy values and two verified
file digests as API keys. A default-rule-preserving path/value exception passed
the same history scan and real-binary controls detecting five credential-like
cases; see [scanner validation](../gitleaks-research-data.md).
Final gate/merge commit identities are recorded in GitHub, avoiding a new post-gate
documentation change just to insert the merge's own hash.

## Evidence and reproducibility

[Corrected heater result](../../awen-models/results/continuous-heater-hold-corrected/README.md),
[original E-044](../../awen-models/results/continuous-heater-hold/README.md),
[E-045 raw measurements and quality limits](../../benchmarks/results/laptop-energy-e045/README.md),
[source-unit correction](../harris2014-energy-unit-correction.md).
Each result has exact pins, source commits, independent validation and checksums.
Use the recorded implementation checkout; current main may contain corrected
data that intentionally fails a historical registration's old input hashes.

The initial E-046 development checkpoint preceded successful host pytest because
Torch is not installed on Windows. This order deviation is disclosed. Synthetic
and normal locked-CPU tests passed, then the final pre-run record was committed,
before any corrected grid outcome. No experiment input/protocol was changed.

## Still blocked or outside this evidence

1. Calibrated absolute GPU energy: investigate the driver/counter disagreement
   and validate with an independent instrument. The reported power-limit setting
   is a capability check, never a TDP/peak-spec energy baseline. Similar NVML API
   inconsistencies have been [user-reported](https://forums.developer.nvidia.com/t/value-from-nvmldevicegettotalenergyconsumption-seems-to-be-off-by-a-factor/336318), but this trace does not establish cause.
2. CPU / whole-laptop energy: no exposed RAPL `energy_uj`; on-AC battery data has
   no usable power rate. A calibrated wall meter or suitable validated interface
   is needed. GPU counters exclude CPU/system/wall boundaries.
3. Physical photonic validation: no heater bank, chip, phase/residency mapping,
   achieved rate, crosstalk/offset/driver/control/cooling calibration. E-046's
   hypothetical scalar-heater bank is not a fabricated SVD topology.
4. Remaining Phase 2 noise and domain work: Claude's E-047 through E-050 supply
   reference mappings, MNIST evaluation, retraining and limits. Physical calibration
   and independent-model validation remain open. Larger-model and domain evaluation
   still need Marc's base and data decisions. Historical energy grids beyond E-046's
   27 selected anchors require the corrected transient before quantitative reuse.

## December 12 handoff

The [phase tracker](https://github.com/marcpoliquin5/awen/issues/321) is the shared
ownership record. Claude's merged work covers the design-choice labels, the new
source values, E-047 through E-050, and the PACE descriptor precision and ADC
energy changes through PR #359. There are four remaining unsourced inventory
entries, two GPU energy assumptions and two quantum simulator timing assumptions.
The ADC descriptor's 2.17 pJ point is measured at 4.8 GS/s and does not close
readout-chain energy at the descriptor's 20 GS/s. Its source entry is separate
from the historical ADC points used by E-036 through E-040.

PR #336 carries the heater and laptop evidence. Duet owns the measured server
baseline and matched-workload crossover, starting with PR #331 and its open
source-format decision. The framework workstream owns tickets #322 through #325.
Check the tracker, open PRs and new registrations before taking another slice.

No photonic/electronic crossover, energy-saving, wall-energy, physical photonic
performance or model-quality claim follows from these measurements.
