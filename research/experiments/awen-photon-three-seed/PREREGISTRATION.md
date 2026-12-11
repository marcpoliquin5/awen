# AWEN-Photon three-seed replication (E-041): pre-registration

Registered 2026-12-11 ET (commit of this file) under AWEN Master Prompt v2.
Status: **registered, not run.** Changes after the run starts require a new dated registration.

## Question

Does the E-005 noise-aware-100 training advantage over standard training at
300 photons per MAC remain positive across three matched seeds in the same compact
noise model, when all three seeds are rerun together in one pinned environment?
This closes E-005's two-seed limitation; it does not test transfer to real hardware.

## Motivation and disclosure

Marc asked on 2026-12-11 to continue every feasible Phase 2 task on his laptop after
fixing the lockfile security finding. This is an existing small model and dataset;
no pretrained base model, new dataset choice, paid resource or device default is selected.

Before registration the author read E-005's stored two-seed results (the standard
and noise-aware-100 mean accuracies at the primary point were about 0.357 and 0.809)
and knows E-022 reversed that advantage under independently parameterized model B.
The original-input replays and synthetic software tests from laptop validation have
also been seen. No E-041 training, new accuracy figure or new experiment driver has
been run or written. Work while registering is source inspection and committed-byte
hashing only. Negative or inconsistent seed results will be retained.

No new device value is added. The pinned historical default noise contract contains
illustrative, partly unsourced device parameters (including QE 0.8, path loss 6 dB,
phase sigma 0.002 rad, thermal noise 100 electrons and crosstalk -35 dB). They are
fixed replication inputs, not literature measurements or a calibrated device.
Tile size and training settings are design choices. No setting or production default changes.

## Definitions and grid

- Model: existing `PhotonicMLP`, input 784, hidden 128, output 10, ReLU between
  two biased linear layers. Same surrogate during noise-aware training and authoritative
  Rust compact-noise evaluation as E-005; phase and crosstalk occur only at evaluation.
- MNIST: all 60,000 training examples and 10,000 test examples; flatten grayscale
  28 by 28 pixels, float32 divided by 255, int64 labels. No tuning on the test set.
- Training: Adam lr 0.002, three epochs, batch size 128, tile_k 64, no train/test
  limits. No early stopping, seed removal, parameter adjustment or retraining on the result.
- Matched initialization/training seed IDs: 1, 2, 3. All rerun, rather than appending
  one seed computed with a different library version. Matching is by seed ID; noisy
  training consumes extra random draws, so minibatch orders need not stay identical.
- Three regimes: `standard` (noise-free training), `noise-aware-100` and
  `noise-aware-1000` (training at the indicated photons per MAC).
- Evaluation sweep: 10, 30, 100, 300, 1,000, 3,000, 10,000, 100,000 photons per MAC.
  Use the existing driver's evaluation seed policy: 10,000 + training seed at each
  noisy point, plus twice the chunk index internally; ideal uses the training seed.
- Total: nine trained networks, 72 noisy accuracies and nine ideal accuracies.
  Each accuracy is correct predictions / 10,000 test examples, L1 simulation.
- Primary metric: for each seed, noise-aware-100 minus standard accuracy at
  300 photons/MAC, in accuracy fractions (multiply by 100 for percentage points).
- Across seeds report mean, sample SD and two-sided Student t 95% interval
  `mean +/- 4.302652729911275 * sample_SD / sqrt(3)` (df=2). Also report the
  analogous noise-aware-1000 contrast as descriptive secondary output; no multiplicity claim.
  The driver's within-test-set Wilson intervals and seed min-max plot band are
  distinct from this between-seed interval and must be labelled separately.

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git), base commit `22b5660`:

| Input | Path | SHA-256 |
| --- | --- | --- |
| committed input | `awen-models/awen_models/photon_training.py` | `02732a1e03f38cd6945b97fc02cde7a0f5a228a75b5af870c0cb5acbcdcdf047` |
| committed input | `awen-models/awen_models/data.py` | `4686eb3a42a2b102e3dbc0d12a741307a17bd9c882829e6d2860a119a337d122` |
| committed input | `awen-models/awen_models/train.py` | `6cf6bd0cce8d5ebd6bd984311ac70104a4be8e21a511a2ebb3971d9dc9c51f90` |
| committed input | `awen-compiler/src/noise.rs` | `ae43608e5a7e9e5c4648b179e6cb549271843158b693066a7740bb68873ab7b7` |
| committed input | `awen-native/src/lib.rs` | `b71fc39de4b93b4b6cfb88b3c3d47d6a9b0b1af629c2e234984c21ba90e15017` |
| committed input | `awen-native/Cargo.lock` | `66ed3929aac32c4f6799bde2d8b7d8a4cb96d5cef556df4bc903519c64c98369` |
| committed input | `awen-spec/fixtures/photonic_noise_contract.default.json` | `83c462e71173e373984db4a56c83021211514359431e42a1ba349816c52ee33d` |
| committed input | `awen-models/results/photon-training/results.json` | `f229ca4b3b0a813e87597afb67b609ca18fe85389a31a70a5956512154a361b3` |
| committed input | `requirements/cpu-py312.txt` | `b29fc80b944aa6b09efca437168fb0ec702d36f0995014fd1adf23bc092207bc` |
| committed input | `requirements/cu129-py312.txt` | `05e1e78e8196936d9fbf9a5ef6d3da8ae35f213466efc80fabf1e546384602eb` |

Base commit: `22b5660ecc8ab121853772d7bc56af26818e7daa`. Hash committed bytes, not Windows CRLF working copies.
Before training, verify the current source bytes against these pins and record the
registration commit, run commit, Python/Torch/native versions, hardware and thread limit.
CPU and CUDA lockfiles are both pinned for provenance; this experiment uses the CPU lock only.

The loader verifies these compressed dataset SHA-256s on every read, using the
existing mirror `https://ossci-datasets.s3.amazonaws.com/mnist/`:

| File | SHA-256 |
| --- | --- |
| train-images-idx3-ubyte.gz | `440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609` |
| train-labels-idx1-ubyte.gz | `3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c` |
| t10k-images-idx3-ubyte.gz | `8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6` |
| t10k-labels-idx1-ubyte.gz | `f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6` |

Dataset attribution is retained from the existing E-005 loader and report.

## Command and outputs

In a Linux CPython 3.12 environment installed from the pinned CPU lock, with
`awen-native` built from the pinned source and local AWEN wheels installed:

```bash
cd awen-models
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 \
  python -m awen_models.photon_training --seeds 1 2 3 --epochs 3 --hidden 128 \
  --out results/photon-three-seed
```

Keep existing `awen.photon-noise-training.v1` results and plot. A later run PR may
add a separate validator for pins, coverage, the historical anchor and the paired
contrasts, plus a JSON verdict/environment and README. Test that validator on synthetic
inputs before applying it. It must not alter the training or evaluation functions.

## Registered prediction

**P1 (same-model advantage).** All three primary paired gains are strictly positive,
and the lower bound of their registered two-sided t 95% interval is strictly above zero.
Report kept/not kept regardless of the mechanical verdict. This is a descriptive
small-seed replication prediction, not a hardware or independent-model guarantee.

## Mechanical verdict

Pass only when:

1. All ten input pins and all four dataset hashes match before training; provenance
   identifies the committed preregistration and no relevant dirty source.
2. The nine unique (regime, seed) runs and all eight ordered points per run are present,
   with exactly 10,000 test examples, settings as above, and finite losses/accuracies.
   Accuracies lie in [0,1] on the 1/10,000 grid; no seed or point is omitted.
3. Means, min/max and Wilson intervals recompute from the recorded accuracies within
   absolute 1e-12; the paired contrasts and t interval recompute by the rule above.
4. **Historical anchor:** the settings, regimes, dataset file hashes, base contract,
   wavelength and grid match pinned E-005 exactly; analytic point values (tile effective
   bits and optical photon energy) match E-005 within relative 1e-12 and absolute 1e-15.
   Historical accuracies are compared descriptively, not required to be bit-identical
   across the older and newer library environments. The three current seeds must use
   one environment. Do not blend the old two seeds with the new third seed.

Otherwise fail with explicit reasons, retaining all outputs. P1 may fail while the
mechanical verdict passes. Report the result either way; no post-hoc threshold changes.

## Limitations and follow-ups

L1 only: same illustrative compact noise model for training and evaluation, no real
photonic device or sourced noise-contract calibration. E-022 already demonstrates why
same-model robustness cannot establish transfer. Three seeds give a very imprecise
variance estimate. MNIST and this MLP do not establish pretrained language-model
quality, domain-task quality, scalability, speed or energy savings. Driver wall-clock
is simulator time; modeled optical photon energy excludes laser wall-plug losses,
converters, control, continuous heater hold power, memory and host execution.

The existing plot shows a seed min-max band; it is not a confidence band. Do not treat
within-test-set Wilson intervals as between-training-seed uncertainty. No measured
CPU/GPU energy comparison is made. Source-calibrated noise, additional seeds, E-003 /
E-008 replication and model-B extensions require their own registrations.
