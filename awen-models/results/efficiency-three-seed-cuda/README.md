# E-043: three-seed efficiency ablation replication

**Mechanical verdict: pass. Registered prediction P1: kept.**
Measured electronic GPU training/validation on the RTX 5070 Ti laptop; no photonic
hardware, photonic simulation, system-energy or cross-device speed comparison here.

All 30 registered (variant, seed) runs completed 1,500 updates, batch 32,
context 128, on the full pinned Tiny Shakespeare corpus. All seeds 1, 2, 3 were
rerun together in one environment. No old and new seeds were blended or selected.
The 17 input checks, dataset/teacher checks and historical parameter/MAC anchors pass.

[Preregistration](../../../research/experiments/three-seed-ablations/E043-PREREGISTRATION.md)
commit `f73334587c2832b1856c4bf25dba383bd387c826` preceded implementation and all full
training. Full-run source commit: `5fff49cb3c81a544c25d6db186db2d7b8d7cd25c`.
The allowed changes add optional CUDA placement/completed-work timing and preserve
hardware metadata when merging saved records. CPU remains the default. Architecture,
optimizer, schedule, data, loss and step count stay as registered.

## Loss results

Lower validation loss is better. Paired gain is baseline minus variant loss, in
nats/character. Mean/SD columns follow the legacy four-decimal summary; paired
contrasts use the raw saved rows. Intervals are registered Student t 95%, df=2.
Only `recursive` is the registered primary; other contrasts are descriptive.

| Variant | Budgeted parameters | Mean loss | Seed SD | Paired gain | Paired interval |
| --- | --- | --- | --- | --- | --- |
| baseline | 818,048 | 1.7128 | 0.0095 | reference | - |
| untied-head | 818,144 | 1.7223 | 0.0042 | -0.00954 | [-0.02593, +0.00685] |
| low-rank | 811,904 | 1.9782 | 0.0075 | -0.26544 | [-0.30765, -0.22322] |
| tensor-train | 818,048 | 1.7065 | 0.0013 | +0.00632 | [-0.01859, +0.03123] |
| moe-top1 | 821,632 | 1.6937 | 0.0094 | +0.01906 | [-0.00358, +0.04170] |
| sparse-50 | 820,096 | 1.7402 | 0.0073 | -0.02746 | [-0.04899, -0.00593] |
| qat-int4 | 818,048 | 1.7253 | 0.0056 | -0.01255 | [-0.02224, -0.00286] |
| ptq-int4 | 818,048 | 1.7385 | 0.0101 | -0.02568 | [-0.02724, -0.02413] |
| distill | 818,048 | 1.6951 | 0.0241 | +0.01770 | [-0.02670, +0.06209] |
| recursive | 839,680 | 1.6077 | 0.0074 | +0.10505 | [+0.09800, +0.11210] |

Primary mean paired gain: **0.10505 nats/character**, interval
**[0.09800, 0.11210]**. All three primary gains
are positive; P1 is kept. Unfavorable variants remain in the table and raw record.

![All registered paired contrasts, including unfavorable results](paired_loss.png)

The original driver's `pareto.png` is retained as raw supplemental output. The
primary figure above shows the registered loss contrasts without an energy axis.
Latency is recorded with CUDA synchronization and includes host dispatch; laptop
thermal/boost state is uncontrolled, so it is not a CPU/GPU speed claim.

E-043 includes exactly the ten historical E-008 variants; the later `kron3` variant
is not part of this registered replication. Distillation uses only the bundled,
pinned char-model fixture, without selecting or downloading an external teacher.
The sparse budget counts nonzero values; tensors remain dense during training.
QAT/PTQ uses fake/constrained 4-bit weights with FP32 operations, not int4 GPU kernels.
The legacy `energy_per_token_estimate` field contains a MAC-count ratio only; it is
not measured energy or a quantitative energy estimate. Packed weight-value counts
exclude sparse indices and allocator overhead and are not measured GPU memory.

## Recorded implementation costs

These are the existing analytical contraction counts / packed-value budgets and
synchronized single-sequence latency samples, not system energy or GPU memory.
The recursive primary improves loss but uses **3.699 times** the baseline MAC count
(3,424,512 versus 925,824 per full-context token). Equal parameter budget is not equal compute.

| Variant | MACs/token (counted) | Packed-value KiB (computed) | Mean forward ms (observed) |
| --- | --- | --- | --- |
| baseline | 925,824 | 3195.5 | 1.025 |
| untied-head | 917,632 | 3195.9 | 0.998 |
| low-rank | 917,632 | 3171.5 | 1.181 |
| tensor-train | 1,450,112 | 3195.5 | 1.604 |
| moe-top1 | 534,656 | 3209.5 | 4.078 |
| sparse-50 | 1,450,112 | 3203.5 | 1.374 |
| qat-int4 | 925,824 | 507.5 | 0.922 |
| ptq-int4 | 925,824 | 507.5 | 1.100 |
| distill | 925,824 | 3195.5 | 1.246 |
| recursive | 3,424,512 | 3280.0 | 1.544 |

## Reproduce and audit

The run used Python 3.12.16 / Torch 2.13.0+cu129 installed from the secured hashed
cu129 lock, filelock 4.5.0, Docker/WSL 2, a four-CPU / 10 GiB container and two
Torch/OMP/MKL/OpenBLAS threads. FP32 matmul precision is `highest`, TF32 disabled,
no autocast. Full source, precision flags, GPU capability, start/end UTC and fixed /
historical-reference / current-source hashes are in `preflight.json` and `verdict.json`.

```bash
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 \
NVIDIA_TF32_OVERRIDE=0 CUBLAS_WORKSPACE_CONFIG=:4096:8 \
python research/experiments/three-seed-ablations/run.py --registration e043 \
  --out awen-models/results/efficiency-three-seed-cuda
```

The exact command above applies to a fresh checkout of the recorded `5fff49c`
source commit, before result files were committed. From the published final tree,
choose a fresh output directory: the runner refuses to overwrite existing results.
Fetch `5fff49c` if a shallow clone lacks the historical input-reference objects. The existing loader verifies the full corpus hash. The paired renderer was added with these published reports after training. In
the final tree, render saved contrasts without training using
`python research/experiments/three-seed-ablations/plot_results.py <result-directory>`.

[Implementation validation](../../../benchmarks/results/ablation-gpu-validation-2026-12-11/README.md):
26 existing harness tests, 14 device/profiling/metadata tests and 15 new synthetic
verdict checks passed. They include a mechanically valid negative prediction and
rejection of corrupt/missing seeds, false hardware, parameter counts and summaries.
`SHA256SUMS` preserves all raw JSON, plots and the complete run log.

## Limits

Three seeds provide a weak variance estimate. Both E-042 and E-043 share corpus,
seed IDs and some architectures; overlapping controls are not independent studies
to pool. Neither tiny character validation nor loss intervals demonstrate domain
quality, pretrained-model quality, photonic robustness or a final AWEN-Mini base choice.
No post-hoc hyperparameter changes, early stopping or favorable-seed retries occurred.

Best-effort determinism was registered with `warn_only=True`. PyTorch emitted its
memory-efficient-attention nondeterminism warning; it is preserved in `full-run.log`.
Bit-identical CUDA replay is not promised. All three new seeds still use the same
hardware/library environment. Parameter counts are within the historical +/-3%
budget, not exactly equal FLOPs. Memory estimates and MAC counts do not establish
energy savings or hardware efficiency. Existing two-seed records remain unchanged.
