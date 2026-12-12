# AWEN scientific and engineering directive: first evidence audit
**December 10, 2026 ET | Private founder working report**

## Decision and focus
Treat Marc's Dec 10 directive as the project’s strategic priority order, not as a replacement for Master Prompt v2, repository governance, or the scheduled workstream operating contracts. Target capacity: **45% validation, 35% engineering, 15% applied photonics, 5% commercial and institutional readiness**. These are planning shares, not measured historic utilization.

**Main’s dependency audit is the immediate bottleneck. The scientific bottleneck is the missing matched-workload electronic comparison.** E-040 can answer how conversion overhead scales before that comparison exists. It cannot show where AWEN beats a GPU. Prioritize fixing the gate, locking and completing E-040, then a separate matched-quality electronic/photonic comparison. Research/source intake and audits can prepare those gates privately; the existing scheduled non-engineering lanes retain their red-main stop conditions.

## What this audit actually verified

| Area | Verified now | Still open |
|---|---|---|
| Current main | Exact `b6ebef7956738961a099a112a1f89ae42c8f9940`; [latest scheduled audit](https://github.com/marcpoliquin5/awen/actions/runs/47937775607/job/147042899942) failed; older successful push is historical. | Separate reviewed dependency fix and complete exact-main hosted CI. |
| CI repair | Version/checksum-only private patch for compiler, runtime and native locks. All unpatched locks failed the fresh RustSec audit and all three patched locks passed. Rust 1.88: 145 compiler and 314 runtime tests passed; native compiled, zero Rust unit tests. | Hosted Python/native bridge tests and required gate; no public change or merge. [PR #206](https://github.com/marcpoliquin5/awen/pull/206) targets already-affected 1.0.154. |
| E-040 | [PR #310](https://github.com/marcpoliquin5/awen/pull/310/files), exact head `5ea40e8ed3221f4d09582f44ae7ef7a4a1439048`, is registration-only. Independently checked all 3 input SHA-256 pins and matched 6 historic E-024/E-036 count anchors to an independent derivation. Audit verified 8 widths × 5 accumulation lengths × 3 reuse settings × 2 readout rules = 240 points. | [PR CI](https://github.com/marcpoliquin5/awen/actions/runs/48449900719/job/148823134958) failed on the same dependency. D-046 ratification, 12 capture replays, and actual energy sweep are pending. No current E-040 result. |
| Electronic baseline | Four actual third-party H100 server wall-power runs independently recomputed from per-second public samples and same-run valid throughput, below. | Missing matched AWEN workload and precision/accuracy/latency accounting. These data cannot be compared directly to E-040 pJ per lowered MAC. |
| Software and photonics | Chapter 2 ledger: 89 verified software/simulation, 10 blocked, 1 independent review not run. Historical clean CPU/Studio baseline and eight-token real-weight Qwen ideal prefill are valid at pinned scope. Meep/SAX independent modeling and third-party measured checks exist (e.g. Dong MZI reference). | Held-out multi-prompt real-weight/default-noise validation and independent-machine replay; no generalized accuracy, device performance or verified release readiness. |
| 3D reflection | The [complete reference](https://chatgpt.com/library?file_id=libfile_fde3_f-c79886791ad881918511e0df349f02ad_74824c22a9708191b8884c61bfa93c7f&account_id=personal) passed through t160, but corrected DUT drift remained up to 83% vs 3% cutoff. Bounded correction alone cannot rescue this. | Follow-up BN last result was not verified after interruption; no retry or new claim. Avoid indefinite absorber-only sweeps. |

### Electronic measurement intake
Source: released MLPerf Inference v4.0 Closed Llama2-70B-99.9, two 8× NVIDIA H100 MaxQ systems. The values below are our replay of documented **third-party measured AC power**, divided by LoadGen output tokens/s from each corresponding valid run. They are not AWEN measurements, and whole-system energy includes more than accelerator arithmetic. [Measurement rules and boundaries](https://mlcommons.org/benchmarks/inference-datacenter/) · [Pinned logs](https://github.com/mlcommons/inference_results_v4.0/tree/343c3d2cb03f2ae02b1023a44e4a45ba4b8422ef/closed).

| System | Scenario | Avg. system AC | Generated tokens/s | J per generated token |
|---|---|---:|---:|---:|
| Dell XE9680 | Offline | 5,722 W | 17,099 | 0.335 |
| NVIDIA DGX | Offline | 5,886 W | 17,562 | 0.335 |
| Dell XE9680 | Server | 5,740 W | 14,370 | 0.399 |
| NVIDIA DGX | Server | 5,908 W | 15,487 | 0.381 |

Each run contains 709–1,023 samples inside the LoadGen interval. Trapezoidal time-weighting and unweighted mean agree within 0.032% (numerical sensitivity, not calibration uncertainty). Accuracy score logs and settings are preserved. Candidate second source: [ML.ENERGY benchmark v3](https://ml.energy/data/guide/), with a different measurement boundary, gated raw data, and different models/configurations; do not silently combine them. No vendor TDP-based estimate admitted.

## Efficiency findings and resource policy
- **Highest verified leverage in this audit: Engineering repair plus independent negative control.** Three lock-only changes unlock every lane blocked by the current required audit. No implementation/test credit for checking an unchanged branch. The team has no normalized equivalent-task model/agent cost data, so there is no defensible fastest-model or best-agent ranking.
- **Best demonstrated scientific method: frozen analytical predictions, inexpensive raw-data replays, then just enough new compute to resolve the uncertainty.** The latest 3D reference took about 1,553 seconds for its initial solve and another 636 seconds for the restored late window. It resolved background but did not rescue the device. An independently checked field replay and a bounded-correction proof established why another reference cleanup by itself cannot pass this test. Prefer such discrimination before more long sweeps.
- **Do not trade accuracy for seeming progress.** Maintain completed/failed/blocked status separately. Report wall time and hardware class where known (not estimated OpenAI cost), failures/duplicates, useful verified outcomes, regression incidence, artifacts reused, and progress unlocked. Triage new features against which registered scientific gate they unlock. No external outreach, expenditure or config change.

## Next gates and founder decision
1. **Engineering Lead:** own the separate three-lock fix, run complete required hosted CI, and confirm fresh exact-main green. Validate native Python integration; never merge on local tests alone.
2. **E-040:** ratify D-046, correct wording (modeled energy, not measured; `P=1` reprograms once per call, not cached resident-weight decoding; selected-scenario asymptotes are not necessarily globally optimal), then capture/replay the registered 12 cases and run the frozen 240-point sweep. Preserve confirmed or rejected P1; no electronic or accuracy axis inside this registration. Cases above 128 are design-space sweeps, not bundled device capabilities.
3. **Benchmark / Radar / Commercial:** use the separate workstream handoff for owners and acceptance criteria. After green, freeze the next matched comparator with same model weights, workload, token accounting, precision and quality/latency acceptance and explicit AC/board/kernel scope. Then pick the proper normalization, before comparing with any optical estimate. Preserve mean, spread, saturation, outliers and energy by component. Prepare evidence-limited institutional packet privately; neither endorsement nor superiority is claimed.
4. **Evidence increases:** three peer-reviewed reproduction dossiers must show their actual device/data source and independent replay. Start from existing measured-reference work rather than rerunning proven synthetic fixtures; distinguish third-party actual device data from physical AWEN L3. Extend Meep/SAX and use gdsfactory only when the registered design needs layout verification; no CAD generation for its own sake.

**Decision needed:** approve D-046’s registered E-040 scope with the claim wording corrected before merge, or hold it. Advancement remains subject to normal required checks. This decision does not approve crossover claims, device/physical validation, a release, spending or contacting anyone.

## Founder explanation
For one matrix projection, per-MAC input conversions fall as 1/output width, weight programming as 1/reuse, and host ADC readouts scale as ceil(inner/accumulation length)/inner. If a 128-term core computes an 8192-term dot product, it delivers **64 partial reads per output**. A hypothetical device that accumulates all the partials before readout uses one, but swapping 64 ADC reads for one is not a 64× energy saving: laser/modulator, weight movement, conversion, accumulation, host fallback and accuracy still count. That is exactly why width, physical accumulation length and reuse must vary independently.
