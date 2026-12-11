# E-043: three-seed efficiency ablation replication - preregistration

Registered 2026-12-11 ET (commit of this file), before any full run. Status at
registration: **registered, not run**. A change after full training starts needs a
new dated registration, with its reason and all prior results retained.

## Question

Does the E-008 recursive weight-sharing variant retain its lower validation loss than the baseline across three matched seeds on the laptop GPU?

## Grid and prediction

Variants: `baseline`, `untied-head`, `low-rank`, `tensor-train`, `moe-top1`, `sparse-50`, `qat-int4`, `ptq-int4`, `distill`, `recursive`. Seeds 1, 2, 3: 30 full trained networks.
Primary contrast: `baseline` loss minus `recursive` loss.
**P1:** every seed's primary paired gain is >0 and the registered paired t interval's
lower bound is >0. Report kept/not kept, independently of mechanical correctness.

Exact full-run command from the repository root (runner added only in the later run PR):

```bash
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 \
NVIDIA_TF32_OVERRIDE=0 CUBLAS_WORKSPACE_CONFIG=:4096:8 \
python research/experiments/three-seed-ablations/run.py --registration e043 \
  --out awen-models/results/efficiency-three-seed-cuda
```

The runner must fail preflight before training on a pin/device/dataset mismatch.
It writes the existing `awen.efficiency-ablation.v1` report/plot plus preflight, environment,
registered contrasts and mechanical verdict. No hidden hyperparameter search.

## Disclosure and motivation

Marc requested every feasible hardware test and continued Phase 2 work on 2026-12-11.
The author read the original E-003 and E-008 two-seed reports, including all summary
losses (roughly 1.61 to 1.97 nats/char), and E-041's same-model noise-training result.
Historical favorable and unfavorable variants are known. No full E-042/E-043 run,
new loss figure, performance result or implementation for these experiments exists
at registration. Work so far is source inspection and committed-blob hashing only.

Use the existing bundled char-model fixture and Tiny Shakespeare, not a new
pretrained-model choice or external teacher download. E-043's distillation teacher
is the already committed 1,016,320-parameter fixture, whose four files are pinned.
The fixture is not ratified as a final product base model. No device-physics values
or defaults change. These are measured electronic GPU training runs, with model
counts computed; they are not photonic hardware measurements or energy experiments.

## Shared definitions

- Exact corpus: existing Tiny Shakespeare file, SHA-256
  `86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed`;
  1,115,394 characters, existing sorted-character tokenizer, contiguous first 90%
  train / last 10% validation split. No new corpus or test-set tuning.
- All three seeds 1, 2, 3 are rerun together, not appended to older-environment
  results. Each variant trains 1,500 optimizer updates, batch size 32, context 128,
  FP32 weights/activations. Architecture, learning rate, AdamW groups, clipping,
  evaluation windows and schedule stay as in the pinned historical algorithm.
- GPU execution is an explicit implementation extension. Add optional device
  placement and synchronized GPU timing to the existing harnesses; CPU remains
  their default. Training batches, teacher and profiling inputs follow the model
  device. Do not alter the loss, architecture, optimizer, pruning/quantization
  schedule, data split, step count or training-seed policy.
- E-042 reports the final-step loss and profiles the final checkpoint (`keep_best=False`),
  instead of the historical harness's best-checkpoint restoration. This selection
  occurs after training and does not affect its final-step loss. It aligns latency
  and loss to one checkpoint; it is registered before any new outcomes.
- E-043 preserves its original last-step evaluation and the existing bundled
  distillation teacher. The ten historical variants are explicit: do not include
  the later `kron3` variant in this E-008 replication.
- All parameter budgets use the historical +/-3% stored-parameter convention.
  Sparse nonzero count excludes index overhead; fake quantization is FP32 compute,
  not an int4 GPU kernel. Neither stored counts nor MAC counts measure energy.
- CPU thread limit two. CUDA on the exposed RTX 5070 Ti laptop, no CPU fallback in
  the registered full runs. Disable TF32 via `NVIDIA_TF32_OVERRIDE=0` and highest
  float32 matmul precision; no autocast/half precision. Set
  `CUBLAS_WORKSPACE_CONFIG=:4096:8`; prefer deterministic algorithms with
  `warn_only=True`, preserving warnings. No promise of bit-identical results across
  CUDA/library versions; no seed retry/selection on an unfavorable outcome.
- Primary metric is paired baseline validation loss minus primary-variant loss,
  in nats/char (positive means lower loss for the variant), for each of three seed IDs.
  Report mean, sample SD and mean +/- `4.302652729911275 * SD / sqrt(3)` (df=2).
  Secondary variants get descriptive contrasts, without multiplicity-adjusted claims.
  Seed-ID matching does not guarantee identical random draw consumption across architectures.

## Pinned inputs and implementation boundary

Base commit `41e4793c4cd36fce540f93c84c5b80bbdbd9fcaa`. Shared [machine-readable pins](registration-inputs.json):

| Role | Path | Committed-byte SHA-256 |
| --- | --- | --- |
| historical algorithm reference | `awen-models/awen_models/nonlinear.py` | `4e4252c445f0ae8fad215fc2bca139a556faf6352d5cb3e70ed3b2b0619cd135` |
| historical algorithm reference | `awen-models/awen_models/efficiency.py` | `c8b5c98489124eb40a6052872f99dae762246c1b17c526a690ef91af542b0a30` |
| fixed input | `awen-models/awen_models/train.py` | `6cf6bd0cce8d5ebd6bd984311ac70104a4be8e21a511a2ebb3971d9dc9c51f90` |
| fixed input | `awen-models/awen_models/model.py` | `c1fa4f659ca2868a9027f702bcc8abd3b29455c55c8b2c6994f201058ce2e1b9` |
| fixed input | `awen-models/awen_models/config.py` | `ec1e565bfdae05609e7406ad4c73cc6bf4872b1fc273d52ef748a0801be5db22` |
| fixed input | `awen-models/awen_models/data.py` | `4686eb3a42a2b102e3dbc0d12a741307a17bd9c882829e6d2860a119a337d122` |
| fixed input | `awen-models/awen_models/tokenizer.py` | `18e5e35bc7a5f454eaa0564d2d9bb65b003ee6782642232474e649119303f918` |
| fixed input | `awen-models/awen_models/checkpoint.py` | `b16fa8684ce636247ebb7990fab65a8c1cc9b5d0a068c4fcf8f8d6e92933eb74` |
| fixed input | `awen-models/awen_models/device.py` | `11265298011008e04697854cd3d18e70ecef41eeeb6c7dfd9a8a1213e4bc3b5e` |
| fixed input | `awen-models/awen_models/checkpoints/awen-mini/model.safetensors` | `3a4e2158c139e86a0905cfc40d063001f09565f09af3e04253840f063a04b003` |
| fixed input | `awen-models/awen_models/checkpoints/awen-mini/config.json` | `486493eecad7bdb0ce381f58da83ae58d2bb2b867b35e99c2e667e06e74824b1` |
| fixed input | `awen-models/awen_models/checkpoints/awen-mini/tokenizer.json` | `b4d3b8e097a874fa60df3e02855946aa972e6c8cc681abfb9da6663e3a835890` |
| fixed input | `awen-models/awen_models/checkpoints/awen-mini/metadata.json` | `113ca6acf198efcb5205fad6e35053a6543447048455892f6dc05a6055b939af` |
| fixed input | `awen-models/results/nonlinear/results.json` | `6ae3bb13c1df1bf45268e03d0116da81dc87636248f764892b818a834f71fff7` |
| fixed input | `awen-models/results/efficiency/results.json` | `a3f1c0bd1bfc3510eb08240ff48544fc9ac30ea854edd66f3530a9eeebe488e6` |
| fixed input | `requirements/cpu-py312.txt` | `b29fc80b944aa6b09efca437168fb0ec702d36f0995014fd1adf23bc092207bc` |
| fixed input | `requirements/cu129-py312.txt` | `05e1e78e8196936d9fbf9a5ef6d3da8ae35f213466efc80fabf1e546384602eb` |

Fixed-input current bytes must match before training. The two historical algorithm
references are verified from the committed base blobs; their future device extensions
are expressly allowed above. Record SHA-256s of their new current bytes, the new runner
and validator, the registration commit, the clean run commit, library/GPU versions,
precision/determinism flags and dataset hash. Their diff must stay within that declared
implementation boundary. Unrelated fixed-input changes fail preflight.

A later run PR implements the device extension, preflight, runner and validator.
Before full training, run CPU regression checks and synthetic CUDA training checks
(including teacher, QAT, sparse, tensor-train and MoE). Never use these synthetic
figures as experiment outcomes. Commit the implementation before the full runs.

## Mechanical verdict (independent of the prediction)

Pass only if all pins / dataset / teacher checks succeed before training; all
registered unique (variant, seed) pairs are present; hardware is CUDA and the same
pinned environment for all seeds; steps, batch and dataset match; every loss,
latency and duration is finite and nonnegative; and every stored parameter count
matches the corresponding historical anchor exactly and remains within its
historical budget. Report means/SDs and paired contrasts recompute from raw rows
(the legacy summary rounds means/SD to four decimals: allow 0.000051 absolute).
All latency means recompute within their rounding precision (0.00051 ms).

**Historical anchor:** dataset metadata, optimizer/schedule/configuration source,
variant identities, parameter counts and any reported integer MAC counts must
match the stored reference. Compare historical losses descriptively; they are
not required to be identical across CPU/older Torch and CUDA/current Torch.
No old/new seeds are blended. Record all failures; no silent seed or variant omission.
The registered prediction may be not kept while the mechanical verdict passes.

## Limits and follow-ups

Three seeds give weak variance estimates. This is tiny character-model validation,
not domain-task quality, a selected pretrained AWEN-Mini, or photonic inference.
Single-sequence GPU latency includes host dispatch with explicit synchronization
and is not a cross-device speed claim; sequential model runs avoid deliberate local
GPU contention but laptop thermal/boost state is not controlled. Saved-activation
memory is a computed lower bound, not allocator/RSS/VRAM peak. MAC ratios are a
work-count proxy, not measured energy. No supplied pJ/MAC, board/system-energy,
photonic speed or savings comparison. Retain the older two-seed records unchanged.
Further seeds, datasets, precision changes, energy or device comparisons need new
registrations. New pretrained-model decisions still belong to Marc.
