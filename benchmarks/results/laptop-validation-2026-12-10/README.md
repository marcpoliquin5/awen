# Laptop validation: CPU, CUDA and Phase 2 software checks

Date: 2026-12-10 ET. Hardware: Intel Core Ultra 9 275HX, approximately 32 GiB host RAM,
NVIDIA GeForce RTX 5070 Ti Laptop GPU (12 GB), Windows with Docker Desktop/WSL 2.
Python 3.12.16; CPU torch 2.14.1+cpu; CUDA torch 2.13.0+cu129; transformers 5.21.0.

## Result

**837 distinct Python test cases and 459 Rust tests passed** across the applicable environments.
Repeated executions are not added to the distinct count. All collected Python cases have a passing
execution: conditional skips in one environment are covered by a passing execution in another, including
original-input replays, the missing-native branch, the built CLI and CUDA availability.
The final CPU and CUDA model/integration reruns have no failed tests.
This is software validation; it does not complete the Phase 2 research or establish photonic hardware results.

| Area | Result |
| --- | --- |
| Python integrations | 60 distinct tests passed |
| Python native binding | 23 passed |
| Models | 316 distinct cases covered across CPU, CUDA and original-input/absence checks |
| Physics | 67 passed |
| Quantum simulators | 61 passed |
| System models | 26 passed |
| Simulation-only Lab Agent | 11 passed |
| Studio API/HTTP, with built frontend | 14 passed |
| Research checks | 28 passed |
| Repository scripts | 231 passed |
| Rust compiler / runtime | 145 / 314 passed, no failures or ignored tests |
| Minimum frameworks | torch 2.10.0+cpu / JAX 0.9.0: 38 passed; 4 native-dependent modules/cases skipped as expected before native installation |
| Rust minimum supported version | 1.88.0 checks passed for all three crates |
| C11 / C++20 examples | both compiled and executed successfully |
| LLVM/MLIR 20 | formatting, build, CTest conformance and direct compiler-to-runtime execution passed |
| Physics notebooks | all 3 passed |
| Python examples on CPU | all 6 passed |
| Fresh-clone hashed CPU install | passed, including its documented suites, examples and device checks |

## GPU execution

The pinned CUDA 12.9 lockfile installed with hashes and passed `pip check`. PyTorch detected sm_120 and
executed kernels. FP32, FP16 and BF16 matrix checks and autograd passed. Bundled `Runtime` generation
passed for cpu, auto, cuda and photonic-sim; auto selected CUDA. The ideal photonic simulator reproduced
CPU generated text. The default noisy simulator still degrades output; no quality improvement is claimed.

A tiny AWEN-Mini training run, LoRA and 4-bit NF4 QLoRA executed on the GPU using synthetic text and a
locally initialized tiny Llama. No pretrained model was chosen or downloaded. These are execution smoke
tests, not domain-quality evaluations. The distillation helper was checked on CPU; it currently uses CPU.

All 17 supported backend/workload rows of the five-run benchmark completed, and its evidence seal verifies.
Because other validation work ran concurrently, this is an execution check, not a controlled performance
comparison. No GPU or photonic energy measurement was made.

E-040 also passed under the cu129 environment: all 240 points and 12 captures, with points and captures
identical to the earlier CPU result. P1 remains kept, maximum ratio 1.0699653746510076.
The canonical E-040 stored result was not modified.

## Findings fixed

- E-040's installed wheel searched only near `site-packages` for the checkout capability. It now also
  searches from the working directory. An installed-wheel regression test passes. This fix landed in #313.
- Torch 2.13 captures the tied-head transpose as `builtins.getattr(..., 'T')`. This view now counts zero
  contraction MACs, matching the independent runtime count. Unknown attributes remain uncounted.
- Two synthetic drift/sim-to-real fixtures needed more than 18 optimizer updates on torch 2.13. They now
  train for six epochs, keeping the same accuracy and drift assertions. Registered experiment settings
  and production defaults are unchanged. The original failures also reproduced with CUDA hidden.
- E-029's original-input replay differed only in explanatory wording. The original explanation is
  restored when its assumption set has no memory-energy points; all 13 historical replays now pass.
  No stored result or numeric energy calculation changed.

One concurrent GPU rerun hit its 6 GiB host-memory container limit. The final complete rerun passed
alone at 10 GiB; this was host/container RAM, not GPU VRAM. Earlier failures and the resource kill remain
in the local diagnostic logs rather than being counted as passing runs.

## Security and policy

Repository policy, JSON/schema validation, safe-loading and hard-coded-default inventory checks passed.
Rust dependency audit and license/source checks passed; SBOMs were generated. npm reports zero
vulnerabilities. Gitleaks scanned 453 commits / approximately 26.28 MB of text and found no secrets.

**Security is not fully clear:** both pinned Python lockfiles contain `filelock==4.2.4`; the audit reports
30 advisory records for that package. Normalized, exact-version audits cover torch's local CPU/CUDA
version suffixes as upstream versions; their result files are included. The old container bootstrap pip
also had findings; upgrading that test-environment tool removed those findings. The repository lockfiles
were not silently edited. A separate lockfile regeneration and verification is still needed.

## Still missing

- A selected/authorized pretrained AWEN-Mini base, its training/evaluation data and the domain evaluation.
- Physical photonic hardware, vendor SDK/driver, and measured on-chip calibration/drift data. No L3
  photonic result or measured photonic energy/latency is established here.
- Sourced noise defaults, continuous thermo-optic weight-hold power, a measured electronic energy baseline,
  and the associated experiment registrations. The default noisy model's accuracy remains poor.
- Three-seed extensions of E-003/E-005/E-008 and at least three published photonic reproductions remain
  research work. This session did not rerun every historical full training grid or pending research draft.
- The pinned Python dependency refresh noted above.

## Provenance and files

Initial broad validation: `42e6fc9`. Installed-wheel fix: `add9189` (merged as #313, `b3a0401`, after
required gate run 48709092877 passed). Historical replay fix: `9592f61`. Final compatibility candidate:
`90c8f13c92d46a15e242d0eed25e71b7ed516c0e`. Rust/MLIR sources were unchanged across these revisions.
The fresh-clone run is at `9592f61`; affected CPU/CUDA suites were rerun at `90c8f13` from installed wheels.

[summary.json](summary.json) records counts, revisions, environment, limits and unresolved items.
JUnit XML files retain passing results and conditional skips. GPU device/training records, the sealed
execution benchmark, audit JSON, historical-input commit map and SHA256SUMS accompany this report.
The full raw command logs and runner scripts are retained locally for inspection.
