# E-042: three-seed nonlinear ablation replication

**Mechanical verdict: pass. Registered prediction P1: kept.**
Measured electronic GPU training/validation on the RTX 5070 Ti laptop; no photonic
hardware, photonic simulation, system-energy or cross-device speed comparison here.

All 12 registered (variant, seed) runs completed 1,500 updates, batch 32,
context 128, on the full pinned Tiny Shakespeare corpus. All seeds 1, 2, 3 were
rerun together in one environment. No old and new seeds were blended or selected.
The 17 input checks, dataset/teacher checks and historical parameter/MAC anchors pass.

[Preregistration](../../../research/experiments/three-seed-ablations/E042-PREREGISTRATION.md)
commit `f73334587c2832b1856c4bf25dba383bd387c826` preceded implementation and all full
training. Full-run source commit: `5fff49cb3c81a544c25d6db186db2d7b8d7cd25c`.
The allowed changes add optional CUDA placement/completed-work timing and preserve
hardware metadata when merging saved records. CPU remains the default. Architecture,
optimizer, schedule, data, loss and step count stay as registered.

## Loss results

Lower validation loss is better. Paired gain is baseline minus variant loss, in
nats/character. Mean/SD columns follow the legacy four-decimal summary; paired
contrasts use the raw saved rows. Intervals are registered Student t 95%, df=2.
Only `gated-multiplicative` is the registered primary; other contrasts are descriptive.

| Variant | Budgeted parameters | Mean loss | Seed SD | Paired gain | Paired interval |
| --- | --- | --- | --- | --- | --- |
| baseline-gelu-mlp | 818,048 | 1.7128 | 0.0095 | reference | - |
| gated-multiplicative | 818,216 | 1.6213 | 0.0089 | +0.09145 | [+0.07102, +0.11189] |
| low-rank-wide-mlp | 811,904 | 1.9783 | 0.0077 | -0.26552 | [-0.30807, -0.22297] |
| recursive-shared-block | 839,680 | 1.6077 | 0.0074 | +0.10505 | [+0.09798, +0.11211] |

Primary mean paired gain: **0.09145 nats/character**, interval
**[0.07102, 0.11189]**. All three primary gains
are positive; P1 is kept. Unfavorable variants remain in the table and raw record.

![All registered paired contrasts, including unfavorable results](paired_loss.png)

The original driver's `pareto.png` is retained as raw supplemental output. The
primary figure above shows the registered loss contrasts without an energy axis.
Latency is recorded with CUDA synchronization and includes host dispatch; laptop
thermal/boost state is uncontrolled, so it is not a CPU/GPU speed claim.

E-042 selects the final checkpoint after training (`keep_best=False`) so its
profiled weights and reported final-step loss refer to one checkpoint. The old
harness restored a best checkpoint after training while reporting final-step loss;
changing post-training selection does not change the training trajectory or final loss.
The low-rank-wide variant is worse than baseline in this fixed study; that result is retained.

## Reproduce and audit

The run used Python 3.12.16 / Torch 2.13.0+cu129 installed from the secured hashed
cu129 lock, filelock 4.5.0, Docker/WSL 2, a four-CPU / 10 GiB container and two
Torch/OMP/MKL/OpenBLAS threads. FP32 matmul precision is `highest`, TF32 disabled,
no autocast. Full source, precision flags, GPU capability, start/end UTC and fixed /
historical-reference / current-source hashes are in `preflight.json` and `verdict.json`.

```bash
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 \
NVIDIA_TF32_OVERRIDE=0 CUBLAS_WORKSPACE_CONFIG=:4096:8 \
python research/experiments/three-seed-ablations/run.py --registration e042 \
  --out awen-models/results/nonlinear-three-seed-cuda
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
