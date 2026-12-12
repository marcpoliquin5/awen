# AWEN Photonics — Master Execution Plan v4 (proposed)
Baseline: December 3, 2026 ET. Repository: https://github.com/marcpoliquin5/awen

## Mandate for the personal Dot
Act as AWEN's chief program coordinator. Delegate bounded work to engineering, verification, AI systems, hardware integration, research, product and commercial workstreams using available Work/Codex tasks. Keep a single shared ledger of gates, owners, dependencies, issue/PR links, evidence, decisions and blockers. Do not duplicate the scheduled AWEN Engineering Lead, Benchmark Lab, Commercial Readiness or existing Research Radar. Consume their deliverables when accessible. Start with repository audit, not speculative hardware claims. Obtain founder approval for reserved decisions, costs, external outreach, legal filings, licensing changes and release tags. Do not expose private corporate information in public GitHub.

## Authority and current baseline
Master Prompt v2 and DECISIONS.md govern; this proposed v4 plan is subordinate to them. Preserve MIT, public PR workflow, mandatory quality gate and truthfulness rule. No direct-to-main or bypass. Current README describes v0.1.0 as simulator-only; GPU and physical photonic results are not established. October 18 EVIDENCE.md records 434 Rust and 345 Python passing tests, not a fresh rerun. STATUS.md records unresolved founder decisions D-007–D-012 and evidence levels L0 mathematical reference, L1 simulation, L2 hardware-lowerable, L3 actual hardware measurement. Initial GitHub read succeeded; create issue returned HTTP 403. Do not infer write permissions from read access. Fix app permissions before attempting write actions again.

## Work breakdown and crosswalk
| Program chapter | Engineering gate | Accountable role | Deliverables and pass criteria |
|---|---|---|---|
| 0 integrity | C0 | Engineering lead | Pinned main SHA and CI run; disposition open PRs #205–#210, #294, #297–#300; audit rand migration and CSPRNG; founder packet D-007–D-012; no critical unexplained failures |
| 1 software | C1 | Compiler/runtime | Clean clone on supported OS; SDK, CLI, Studio smoke tests; security checks, SBOM and hashes; all required gates pass, skipped cases explained |
| 2 physics | C2/C3 | Verification lead | Freeze 100 unique test cases with thresholds; external Meep/SAX cross-checks; parameter provenance, uncertainty, sensitivity, reproducibility; no unsupported device claims |
| 3 AI | C4 | AI systems | End-to-end matched-quality CPU/GPU/photonic-sim benchmark; account for fallbacks, transfers, memory, calibration and full-system energy; report errors and negative results |
| 4 hardware | C5 | Hardware lead | Versioned device capability and driver interface, lab protocol, traceable actual HIL data; no L3 without physical measurement |
| 5 product | C6 | Product/independent QA | Independent clean run, developer onboarding and packaging, threat model, security and license review; external pilot feedback; founder approves any release |
| 6 corporate | parallel commercial track | Founder/commercial lead | Jurisdiction decision, name/IP clearance, entity filing only with approval, equity/accounting/contracts/insurance planning, data room, paid-pilot hypotheses |
| 7 reassessment | all gates | Program coordinator | Independent evidence audit, customer evidence, costs, revised priorities and explicitly unresolved gates; no launch declaration without evidence |

## Proposed 100-case test registry (not executed)
Each category contains 10 distinct initial candidate test cases. Freeze fixtures, thresholds and versions before runs; a proposed case is not a passing test. Adapt to actual repository capabilities and do not count duplicated parameter sweeps as independent tests. For each record: ID, hypothesis, evidence level, input fixture hash, comparator, tolerance, seed, repetitions, environment, commit, exact command, result artifacts/checksum, uncertainty, verdict and reviewer.

1. OPT-01–10: scalar interference; MZI transfer; phase periodicity; unitary mesh; passive energy conservation; lossy mesh; wavelength response; reciprocity where applicable; ring resonance; group delay.
2. FDTD-01–10: mesh convergence; time-step convergence; PML reflection; straight waveguide mode; directional coupler; bend loss; crossing crosstalk; taper transmission; ring spectrum; dispersion sensitivity. Meep or equivalent documented external solver; use analytic references where possible.
3. SAX-01–10: cascaded two-port; splitter balance; MZI network; ring add/drop; 2x2 mesh; 4x4 mesh; insertion loss; reflection; fabrication variation; cross-solver circuit agreement.
4. CAL-01–10: phase calibration; detector gain; offset; thermal drift; phase drift; wavelength drift; failed-cell remapping; calibration expiry; calibration replay; recalibration overhead.
5. NOISE-01–10: shot noise; thermal noise; laser RIN; quantization; saturation; phase error; detector dark current; crosstalk; independent random streams; held-out joint-noise validation.
6. CORE-01–10: IR round trip; shape validation; precision contracts; GEMM tiling; batched GEMM; signed weights; region partition; CPU fallback; device command validation; scheduling/replay correctness.
7. SYS-01–10: host-device transfers; residency; buffer reuse; memory capacity; queue contention; interconnect bandwidth; synchronization; calibration interruption; device failure recovery; multi-device mapping simulation.
8. AI-01–10: tiny character model; dense MLP; attention; normalization; activation; transformer prefill; autoregressive decode; batched inference; noise-aware training; held-out task quality.
9. PERF-01–10: warmup stability; p50 latency; p95/p99 latency; throughput; matched precision; matched accuracy; peak memory; wall-energy instrumentation; calibration-inclusive timing; transfer-inclusive end-to-end timing.
10. REP-01–10: clean CPU rebuild; clean GPU run when available; dependency lock reproduction; seed reproduction; independent machine rerun; artifact integrity; failure injection; regression detection; unsupported hardware refusal; independent review of claims.

## Benchmark reporting
Use optimized legitimate CPU/GPU baselines with identical fixtures, quality targets, precision where applicable, batch size and sequence lengths. Separate measured electronic time/energy, measured optical device time/energy, simulation predictions and analytic estimates. Never compare simulator execution wall time against a GPU as if it were physical photonic performance. Include lasers, electrical/optical conversion, memory, host, calibration, idle power and transfers in system-level claims; specify boundary and instrument. Report attempted, passed, failed, skipped, blocked, uncertainty and raw evidence. Do not hide negative results. Physical hardware, GPU and independent lab tests remain blocked until access is verified.

## Commercial deliverables
Evaluate open-source SDK plus paid support/integration, hosted orchestration, hardware vendor integration and enterprise tooling as hypotheses; do not assume a business model is proven. Research Florida vs Delaware incorporation using current official sources and counsel; do not file without founder approval. Inventory contributors and licenses; check trademark, patentability and trade-secret strategy before publication, recognizing MIT rights already granted. Prepare private financial model, cap table, customer interviews, lab access proposals, pilot contract, security policy, technical whitepaper and investor data room. Real independent users and reproducible experiments, not registration alone, establish commercial credibility.

## Recurring cadence
Engineering daily ~8 AM ET; Benchmark Lab daily ~11 AM ET; existing Research Radar Fridays 9 AM ET; Commercial Readiness Fridays ~3 PM ET. These are scheduled ChatGPT tasks, not provisioned personal Dots. On each run pick one bounded unblocked task, execute when tools allow, otherwise produce runnable patch/protocol and explicit blocker. A task may not call a chapter complete without evidence. Keep cross-workstream references where accessible. For the Dot: maintain the gate ledger and reconcile findings, request founder decisions, assign independent review and reassess when milestones pass. Do not claim continuous execution or GitHub writes when unavailable.

## Initial founder decision packet
Review D-007 release tag ratification; D-008 role of existing ~1M parameter character model and open model choice; D-009 base/teacher choice; D-010 internal solvers vs external integration; D-011 Studio location; D-012 frontier directory. Do not ratify automatically. Confirm hardware access and repair GitHub integration issue-write permission. Avoid additional commitments until these decisions and costs are reviewed.
