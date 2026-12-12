# AWEN-Photon MNIST accuracy with the E-047 noise values in place of the defaults (E-048): pre-registration

Registered 2026-12-11 (commit of this file) under AWEN Master Prompt v2. Status: **registered, not run.**
A change after the run starts is a new registration with its own date, and the change and its reason go in this file.

## Question

E-047 (#342, #344, D-059, D-061) mapped stored device values to the noise contract and found the contract's
thermal-noise default (100 electrons rms per sample) about 7 times below the derived 706.5 electrons, and its
crosstalk default (-35 dB) on the optimistic side of the derived -26.73 dB (range -42.43 to -1.83 dB).
E-041 (#316, #317, D-047) stored MNIST test accuracies of nine networks (three training regimes x seeds 1-3)
evaluated under the default contract.

With the same nine networks, retrained by the E-041 command in the same pinned environment, how does MNIST test
accuracy change at each of the eight E-041 photon points when only the evaluation contract's
`thermal_noise_electrons` and `crosstalk_db` are set to the E-047 values? Training is unchanged: this asks what
the more realistic noise does to networks trained under the current defaults, not how to retrain for it.

## Why this question (disclosure of motivation)

Marc asked for this experiment on 2026-12-11 ("Yes, register it") after E-047 showed the defaults are
optimistic. E-047 registered it as follow-up (a): the accuracy effect has to be known before anyone decides to
change a default. The design can show a large, small or no effect, and which of the two terms causes it.

## Disclosure

- Seen before registration: the E-041 stored accuracies (for example, at 300 photons/MAC the standard,
  noise-aware-100 and noise-aware-1000 means are 34.91%, 81.08% and 56.81%), the E-022 reversal, and all
  E-047 values.
- Computed while writing (algebra from the `noise.rs` equations, no AWEN code run): at 300 photons/MAC with
  tile k = 64, insertion loss 6 dB and quantum efficiency 0.8, the full-scale photoelectron count is
  N_fs = 300 * 64 * 10^-0.6 * 0.8 = 3858; the relative thermal sigma is 100 / 3858 = 0.026 at the default and
  706.5 / 3858 = 0.183 at the E-047 value, against a shot sigma of 0.016. At 100,000 photons/MAC, 706.5 / N_fs
  = 5.5e-4. The adjacent coupling is 3.2e-4 at -35 dB, 2.1e-3 at -26.73 dB and 0.66 at -1.83 dB. No accuracy was
  computed, nothing was trained, and no driver code for E-048 was written.
- New device values: none. The contract values come from the pinned `noise_mapping.*` entries (D-061).
- Every accuracy is an L1 simulation with the AWEN compact noise model on MNIST; not hardware, not a
  measured device, no energy or speedup claim.

## Definitions

- Networks: `awen_models.photon_training`, the E-041 settings (hidden 128, 3 epochs, batch 128, lr 0.002,
  tile_k 64, full MNIST train and 10,000-example test set), regimes standard, noise-aware-100 and
  noise-aware-1000, seeds 1, 2, 3. Training uses `awen_native.default_contract()` exactly as in E-041.
- Evaluation: `evaluate_rust` on the Rust compact noise model with evaluation seed 10,000 + training seed and
  tile_k 64, as in E-041, at the E-041 photon points {10, 30, 100, 300, 1000, 3000, 10000, 100000} photons/MAC.
- Contracts (all other fields from `default_contract()`; values read from the pinned assumption set):

| Contract | thermal_noise_electrons | crosstalk_db | Source |
| --- | --- | --- | --- |
| C0 | 100 (default) | -35 (default) | code default, the E-041 anchor |
| C1 | 706.5 | -35 | `noise_mapping.thermal_noise_electrons.typical` |
| C2 | 100 | -26.73 | `noise_mapping.adjacent_crosstalk.typical` |
| C3 (primary) | 706.5 | -26.73 | both typical values |
| C4 (stress) | 2821 | -1.83 | both `high` values |
| C5 | 706.5 | -42.43 | thermal typical, crosstalk `low` |

- Metric: test accuracy (fraction of 10,000), with the 95% Wilson interval E-041 uses. Primary contrast: the
  paired change C3 minus C0 at 300 photons/MAC per regime, mean over seeds with a paired Student t 95% interval
  (df = 2). Everything else is descriptive.

## Grid

9 networks x 6 contracts x 8 photon points = 432 noisy evaluations, plus 9 ideal evaluations. Seeds 1-3 for
training; one evaluation seed per network, as in E-041.

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git), base commit `5bfc956`
(`5bfc95626bccb8098360aa5b09fcf6b96db46916`, the head of #344):

| Input | Path | SHA-256 |
| --- | --- | --- |
| assumption set with `noise_mapping.*` | `awen-spec/hardware_assumptions.yaml` | `8e3e6e4799004244e380e1ec8fc802409a9f3568c763e19b459838122ce3f26e` |
| training and evaluation driver | `awen-models/awen_models/photon_training.py` | `02732a1e03f38cd6945b97fc02cde7a0f5a228a75b5af870c0cb5acbcdcdf047` |
| noise model | `awen-compiler/src/noise.rs` | `ae43608e5a7e9e5c4648b179e6cb549271843158b693066a7740bb68873ab7b7` |
| native binding | `awen-native/src/lib.rs` | `b71fc39de4b93b4b6cfb88b3c3d47d6a9b0b1af629c2e234984c21ba90e15017` |
| E-041 stored result (anchor) | `awen-models/results/photon-three-seed/results.json` | `f9096c4d97de0c4b909c67cd72a3285843793cef7ab50d30af7a362791dc3f41` |
| E-041 validator | `research/experiments/awen-photon-three-seed/validate.py` | `44b706c24b313b70ea239c556fdd0886291a26518e11cad4d8aaca80e20718ee` |
| CPU lockfile | `requirements/cpu-py312.txt` | `b29fc80b944aa6b09efca437168fb0ec702d36f0995014fd1adf23bc092207bc` |

The MNIST files are pinned by SHA-256 in `photon_training.py`. The run reads these inputs at `5bfc956`, hashes
them and records the hashes; a mismatch is a failure (`inputs`).

## Design

The run uses the E-041 environment: Linux container on WSL 2, CPU, Python 3.12, the pinned CPU lockfile
installed with `--require-hashes`, the native extension built from the pinned source, two threads for
Torch/OMP/MKL/OpenBLAS. Command (from `awen-models/`):

```
python -m awen_models.noise_mapping_accuracy --registration e048 --out results/noise-mapping-accuracy/results.json
```

The module (written in the run PR, tested on synthetic inputs before the run) trains the nine networks with
`train_mlp` exactly as E-041 does, evaluates each under C0 to C5 at the eight points and ideally, and writes
schema `awen.noise-mapping-accuracy.v1`: every accuracy with its Wilson interval, the contracts used, the
per-regime summaries and paired contrasts, the anchor comparison, input hashes, command and environment.

## Registered predictions (reported as run, kept or not kept)

No accuracy was computed before registration; these are forecasts.

**P1 (primary).** At 300 photons/MAC, for each of the three regimes, the mean paired change C3 minus C0 is
negative and its paired t 95% interval lies entirely below zero.

**P2 (high photon counts).** At 100,000 photons/MAC, C3 minus C0 is within 1 percentage point for every one of
the nine networks.

**P3 (which term).** At every photon point of at least 1000 photons/MAC, the regime-mean change C2 minus C0
(crosstalk alone) is smaller in magnitude than C1 minus C0 (thermal alone), for all three regimes.

**P4 (stress).** Under C4, every regime's mean accuracy is below its C0 mean at every photon point.

## Verdict rule

**Pass** when all of this holds:

- the input SHA-256s equal the pins and the environment matches the E-041 recipe (Python 3.12, the pinned
  lockfile, native extension built from the pinned source)
- all 432 noisy and 9 ideal accuracies are present, each with its contract and photon point, and each
  contract's two values equal the pinned assumption entries
- **anchor:** under C0 the nine networks reproduce the E-041 stored ideal and sweep accuracies to within
  0.001 absolute (10 test examples) at every point, which shows the networks and evaluation are the same
- every reported mean, interval and paired contrast recomputes from the stored per-network accuracies

Otherwise **fail**, with the failures listed. A failed anchor means the environment changed; the result is then
reported as not comparable with E-041 and no prediction is scored. Pass or fail is about the run being correct,
not about the size of the effect.

Accuracies are L1 simulations of MNIST under the AWEN compact noise model. No hardware, energy, speedup or
transfer claim follows. This PR registers only; it does not run E-048.

## Limitations (stated before the run)

- Only `thermal_noise_electrons` and `crosstalk_db` change. The PACE-like descriptor fractions from E-047 are
  used by the cost model, not by this harness, and are not tested here.
- The E-047 values are L0 estimates from different chips; the -1.83 dB stress value is a first-order upper
  bound, not a plausible device.
- Networks are trained under the defaults. Retraining under the E-047 contract is a separate question.
- One evaluation seed per network, as in E-041; three training seeds.
- MNIST and a small MLP; the effect on larger models (E-020, E-021 graphs) is not covered.

Planned follow-ups, each its own registration: (a) noise-aware retraining under the E-047 contract; (b) the
same contrast on the compiled tiny Llama and Qwen3 graphs; (c) a decision record for Marc on whether to change
the contract defaults, citing E-047 and E-048.
