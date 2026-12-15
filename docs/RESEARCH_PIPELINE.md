# Research-to-code pipeline

How an idea moves from the research ledger into AWEN code without losing the
evidence trail. Each stage has an exit test; an idea that cannot pass one
stays at that stage. A proposed computational advantage (accumulation, reuse,
wavelength multiplexing, holding weights, optical transforms, and so on) is a
hypothesis until it passes these stages; software decisions rest on the physics
of light that passed them, not on assumed photonic gains (Marc's
physics-to-software direction, 2026-12-11).

| stage | artefact | exit test |
|---|---|---|
| 1. Ledger | entry in `research/ledger/ledger.json` | schema-valid; `verified` only with a checked citation |
| 2. Hypothesis | for frontier ideas, `research/frontier-physics/H*.md`; for experiments, a row in `EXPERIMENTS.md` and a preregistration | states the governing equations and their physical and mathematical limits, assumptions, observables, **falsification conditions** and acceptance criteria; the registration PR merges before the run PR |
| 3. Baseline check | function in `frontier_checks.py` or a notebook in `awen-physics` | reproduces the analytic solution or the established result it builds on, in CI |
| 4. Prototype | module behind an explicit fidelity label (`math_reference`, `photonic_sim`, …) | unit tests against an analytic or reference oracle, and a cross-check against an independent tool (for example SAX, gdsfactory or Meep), a published measurement or an independently written reference model |
| 5. Measured study | script plus committed results JSON (multi-seed; `awen-bench` evidence for timing) | results reproduce from the committed command and seed; enough seeds, convergence checks, parameter sweeps, sensitivity and uncertainty intervals; the physically realistic operating region is named; electronic and alternative photonic baselines are compared at equal workload quality, precision and constraints |
| 6. Integration | compiler, runtime, ISA, HAL or simulator change via issue-linked PR | required gate green; regression test and evidence artifact added; tracker row updated; device-specific values enter through calibration or a noise contract, so the code stays hardware-independent |
| 7. Hardware validation | comparison with measured device data | names the physical experiment (device, measurement, acceptance criterion) that would establish the result; asserted only with real lab data, never from simulation |

## Rules

1. **Provenance travels with the code.** A module that implements a ledger
   direction names the ledger `id` in its docstring, and the ledger entry's
   `awen_mapping.modules` names the module.
2. **Fidelity labels never move up without evidence.** Simulation results
   are labeled simulated; energy and speed derived from models are labeled
   estimated.
3. **Negative results are kept.** A falsified hypothesis keeps its file, and
   the result goes into it with the data that falsified it.
4. **Frontier stays separate.** `research/` is never imported by `awen-*`
   packages. Promoting an idea means re-implementing it in core with tests
   (stage 4), not importing the research check.
5. **No unverified citations.** Imports that lack a checked citation land as
   `citation pending` (see `research/ledger/import_ledger.py`).
6. **A kept hypothesis gets pushed, a failed one gets explained.** When a
   hypothesis is kept, find its physical limits, reproduce it independently
   and name its next implementation step. When it fails, keep the result,
   name the cause and move effort to a stronger alternative.
7. **Keep everything a rerun needs.** Raw results, failed and stopped runs,
   environment specifications, exact commands, source references and input
   hashes are committed with the result.

## Evidence levels

L0 mathematical reference, L1 photonic simulation, L2 hardware-lowerable
(device commands generated, no device), L3 measured on physical photonic
hardware. A result moves up a level only with the evidence that level needs.
Registration is not execution, simulation is not hardware, simulator
wall-clock time is not device latency, and optical-only energy is not total
system energy.

## Efficiency accounting

A study that claims an efficiency gain reports, each with its evidence level:
energy per useful operation and per correctly completed workload; accuracy and
effective numerical precision; useful throughput and end-to-end latency;
optical loss and noise; electronic conversion overhead; thermal stabilization
and calibration costs; memory and data movement; and area, complexity and
scalability where they are known. Alternatives are compared at equal workload
quality, precision and operating constraints. Results are reported as a
multidimensional Pareto frontier rather than one optimized metric, and a gain
in one dimension is reported with what it costs in the others.

## Advantage hypotheses and where they stand

The program view of the directions above. Rows are updated in the PR that
changes their state; the experiment registry and `DECISIONS.md` hold the
details.

| hypothesis | evidence on `main` | level | state |
|---|---|---|---|
| Noise-aware training keeps accuracy under shot noise | E-005, E-041 (three seeds, +46.17 pp at 300 photons/MAC) | L1 | kept |
| Accuracy under thermal noise and crosstalk from stored device values | E-047 mapping, E-048 accuracy, E-049 retraining | L0, L1 | E-048 kept 2 of 4 predictions, E-049 kept 3 of 4; standard networks need far more photons per MAC under these values |
| System energy per lowered MAC versus width, accumulation length and reuse | E-040 | L0, L1 | P1 kept for the historical input set. E-046 corrects the heater term for selected baselines. A matched-workload crossover remains open. |
| A measured electronic system baseline (MLPerf Inference: Power) | [D-050, MLPerf v5.0 result 5.0-0023](https://github.com/marcpoliquin5/awen/pull/331) | measured system power and throughput | 0.27382216 J per generated token for Fujitsu’s Llama 2 70B Offline submission. Duet owns the matched-workload comparison. |
| Continuous heater holding versus reprogramming | [E-046 corrected grid](../awen-models/results/continuous-heater-hold-corrected/README.md) | L0, L1 | 1,620 scenarios passed the checks. Holding exceeds the corrected upper bound in 36 of the 54 tested pairs at the registered operating point. |
| GPU-device energy telemetry for laptop workloads | [E-045 recorded 36 trials](../benchmarks/results/laptop-energy-e045/README.md) | electronic telemetry | The cumulative counter and integrated power disagree. Absolute energy remains unvalidated. |
| Structured meshes, structured weights and stacked multiplexing (H1-H4) | registrations on `main`; full runs on draft PRs | L0, L1 | drafts: H1 and H2 killed, H3 not kept, H4 kept |
| Wavelength multiplexing capacity (spacing, crosstalk, insertion loss, useful channels) | E-051 registered: ring drop-port crosstalk versus spacing from the stored huang2020 ring; channel count and insertion loss need more stored values | L0 | registered, not run |
| Calibration-aware mixed precision and dynamic optical power | none | none | not started |
| Native optical Fourier transforms, convolution and structured matrices | see H1-H4 | none | not started beyond H1-H4 |
| Independent physics cross-validation with outside tools | `awen-physics` L0 references only; no adapters | L0 | not started |

## Example: an idea that went through the pipeline

`photoelectric-multiplication` (ledger) → shot-noise term in the AEP-0022
noise contract (stage 4, `awen-runtime` noise model) → AWEN-Photon
noise-injection training curves (stage 5,
`awen-models/results/photon-training/`) → `Runtime(device="photonic-sim")`
(stage 6). Stage 7 is open: there is no hardware data.
