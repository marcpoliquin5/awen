# Session 2026-12-10 — Laptop and Phase 2 validation

Marc requested every available test that Docker and the local laptop could run, plus an account of what
remains. Validation covered the active repository and E-040, on CPU and the RTX 5070 Ti, using pinned
Linux Python dependencies. No new pretrained model or device-physics default was selected.

## Done

- 837 distinct Python cases and 459 Rust tests passed across applicable environments, with original-input,
  missing-native and GPU checks covering the conditional skips.
- C/C++ ABI examples, MLIR conformance and runtime execution, three notebooks, six CPU Python examples,
  minimum Rust/framework checks and a fresh-clone install passed.
- GPU generation, FP32/FP16/BF16, autograd, tiny-model training, LoRA, NF4 QLoRA and 17 supported execution
  benchmark rows passed. E-040's cu129 points/captures match the CPU run.
- Fixed the wheel checkout lookup (#313), older-Torch transpose accounting, short synthetic fixtures and
  the word-only E-029 replay mismatch. Scientific thresholds and recorded results remain unchanged.
- #313 merged after its exact-head required gate passed: `b3a0401`, run 48709092877.

## Evidence

[Full report and machine-readable results](../../benchmarks/results/laptop-validation-2026-12-10/README.md).
Sources and limits are recorded there. Results describe CPU/GPU software execution and L1 photonic simulation.

## Remaining

Python lockfiles still pin vulnerable filelock 4.2.4; bootstrap pip was repaired only in the test container.
Pretrained-model selection/domain evaluation, physical photonic hardware and calibration, sourced noise
values, continuous hold-power accounting, measured electronic energy, three-seed extensions and published
photonic reproductions remain. Passing software tests does not complete the Phase 2 research.
