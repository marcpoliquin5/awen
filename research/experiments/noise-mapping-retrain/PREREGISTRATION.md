# AWEN-Photon noise-aware retraining under the E-047 noise values (E-049): pre-registration

Registered 2026-12-12 (commit of this file) under AWEN Master Prompt v2. Status: **registered, not run.**
A change after the run starts is a new registration with its own date, and the change and its reason go in this file.

## Question

E-048 (#345, #346, D-062) found that networks trained under the default contract lose 24.5 to 61.5 percentage
points of MNIST accuracy at 300 photons/MAC when evaluated with the E-047 thermal-noise value (706.5 electrons
instead of 100), and that crosstalk at -26.73 dB has no measurable effect. The E-041 noise-aware networks were
trained for noise about seven times smaller than that value.

If the networks are instead trained noise-aware under the E-047 contract, how much of that accuracy comes back
when they are evaluated under the same contract, and at how many photons/MAC do they come within 5 percentage
points of their own noise-free accuracy?

## Why this question (disclosure of motivation)

Marc asked for this experiment on 2026-12-12 ("Yes, register it"); it is follow-up (a) of E-047 and E-048. E-048
showed what the realistic noise does to the current networks; this asks whether training for it is the remedy,
before anyone decides whether to change the defaults. The design can show full, partial or no recovery.

## Disclosure

- Seen before registration: all E-041 and E-048 stored accuracies (for example, under the E-047 contract C3 at
  1000 photons/MAC the E-041 regimes reach 17.97% (standard), 67.96% (noise-aware-100) and 27.70%
  (noise-aware-1000); their noise-free accuracies are 97.05%, 86.96% and 95.76%), and all E-047 values.
- Computed while writing (algebra from the `noise.rs` equations with tile k = 64, insertion loss 6 dB, quantum
  efficiency 0.8): the relative thermal sigma at a training point of p photons/MAC is 706.5 / (12.86 p) under
  C3, so 0.183 at 300, 0.055 at 1000 and 0.018 at 3000; under the default contract the E-041 noise-aware-100 and
  noise-aware-1000 regimes trained at 0.078 and 0.0078. No accuracy was computed, nothing was trained, and no
  driver code for E-049 was written.
- The training-time surrogate in `photon_training.py` models shot, thermal, RIN, DAC and ADC noise; phase error
  and crosstalk are applied only at evaluation by the Rust simulator. So training under C3 differs from training
  under the defaults only in the thermal term; E-048 found crosstalk at -26.73 dB inert at evaluation.
- New device values: none. The C3 values come from the pinned `noise_mapping.*` entries (D-061).
- Every accuracy is an L1 simulation of MNIST under the AWEN compact noise model; not hardware, no energy,
  speedup or transfer claim.

## Definitions

- Contracts: C0 = `awen_native.default_contract()`; C3 = C0 with `thermal_noise_electrons` 706.5 and `crosstalk_db`
  -26.73 (`noise_mapping.thermal_noise_electrons.typical`, `noise_mapping.adjacent_crosstalk.typical`), as in E-048.
- Settings: the E-041 settings (hidden 128, 3 epochs, batch 128, lr 0.002, tile_k 64, full MNIST), seeds 1, 2, 3.
- Regimes, each trained with `train_mlp` (the training contract is the base contract passed to it):

| Regime | Training contract | Training photons/MAC | Role |
| --- | --- | --- | --- |
| standard | none (noise-free) | - | E-041/E-048 anchor |
| noise-aware-100 | C0 | 100 | E-041/E-048 anchor |
| noise-aware-1000 | C0 | 1000 | E-041/E-048 anchor; comparator for P1 |
| e047-aware-300 | C3 | 300 | new |
| e047-aware-1000 | C3 | 1000 | new; P1 |
| e047-aware-3000 | C3 | 3000 | new |

- Evaluation: `evaluate_rust` with evaluation seed 10,000 + training seed and tile_k 64, under C3 and C0, at the
  E-041 photon points {10, 30, 100, 300, 1000, 3000, 10000, 100000}, plus one noise-free (ideal) evaluation per
  network with seed = training seed, as in E-041.
- Metric: test accuracy (fraction of 10,000) with Wilson 95% intervals. Primary contrast: under C3 at 1000
  photons/MAC, the paired change e047-aware-1000 minus noise-aware-1000 (same seed), mean over seeds with a
  paired Student t 95% interval (df = 2, t = 4.302652729911275). Everything else is descriptive.
- "Within 5 pp of ideal": a regime's mean accuracy under C3 at a point is at least its mean ideal accuracy minus
  0.05.

## Grid

6 regimes x 3 seeds = 18 networks; each evaluated under 2 contracts x 8 points = 288 noisy evaluations, plus 18
ideal evaluations.

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git), base commit `440869d`
(`440869d89d949d71b137c954bb36e90f8ecd5439`, `main` after #346):

| Input | Path | SHA-256 |
| --- | --- | --- |
| assumption set with `noise_mapping.*` | `awen-spec/hardware_assumptions.yaml` | `8e3e6e4799004244e380e1ec8fc802409a9f3568c763e19b459838122ce3f26e` |
| training and evaluation driver | `awen-models/awen_models/photon_training.py` | `02732a1e03f38cd6945b97fc02cde7a0f5a228a75b5af870c0cb5acbcdcdf047` |
| E-048 driver (contract construction reused) | `awen-models/awen_models/noise_mapping_accuracy.py` | `9af665266c413a5dd2ca03e9b26c3552193d221107cf2f17f92b7b270823a794` |
| noise model | `awen-compiler/src/noise.rs` | `ae43608e5a7e9e5c4648b179e6cb549271843158b693066a7740bb68873ab7b7` |
| native binding | `awen-native/src/lib.rs` | `b71fc39de4b93b4b6cfb88b3c3d47d6a9b0b1af629c2e234984c21ba90e15017` |
| E-048 stored result (anchor) | `awen-models/results/noise-mapping-accuracy/results.json` | `9c1199b94eb2388a923250fd5a5e4d0ee5fd1dd58d1c289a2611dcc45688be45` |
| CPU lockfile | `requirements/cpu-py312.txt` | `b29fc80b944aa6b09efca437168fb0ec702d36f0995014fd1adf23bc092207bc` |

The MNIST files are pinned by SHA-256 in `photon_training.py`. The run reads these inputs at `440869d`, hashes them
and records the hashes; a mismatch is a failure (`inputs`).

## Design

The E-041/E-048 environment: the `awen-validation:cpu-installed` Linux container (Python 3.12.16, Torch 2.14.1+cpu,
Rust 1.99.1), native extension rebuilt from the run commit, two threads. Command (from `awen-models/`):

```
python -m awen_models.noise_mapping_retrain --registration e049 --out results/noise-mapping-retrain/results.json
```

Schema `awen.noise-mapping-retrain.v1`: every accuracy with its interval, contract and regime; training records;
per-regime summaries; the primary contrast; the photons/MAC at which each regime first comes within 5 pp of its
ideal under C3; anchor comparison; input hashes; command and environment. The module is written in the run PR and
tested on synthetic inputs before the run.

## Registered predictions (reported as run, kept or not kept)

No accuracy was computed before registration; these are forecasts.

**P1 (primary).** Under C3 at 1000 photons/MAC, e047-aware-1000 minus noise-aware-1000 is positive, with its paired
t 95% interval entirely above zero.

**P2 (recovery point).** Under C3, at least one e047-aware regime comes within 5 pp of its own ideal accuracy at
3000 photons/MAC or fewer. (The E-041 regimes under C3 need 10,000.)

**P3 (low-light).** Under C3 at 300 photons/MAC, e047-aware-300 has a mean accuracy above 30%. (The best E-041
regime under C3 at that point is 19.60%.)

**P4 (cost of noise-aware training).** Each e047-aware regime's mean ideal accuracy is below the standard regime's
mean ideal accuracy.

## Verdict rule

**Pass** when all of this holds:

- the input SHA-256s equal the pins and the environment is the E-041/E-048 container recipe
- all 288 noisy and 18 ideal accuracies are present, each with its regime, contract and point, and the C3 values
  equal the pinned assumption entries
- **anchor:** the three E-041-protocol regimes reproduce the stored E-048 C0 and C3 accuracies and ideal
  accuracies within 0.001 at every point (the same networks and evaluation)
- every reported mean, interval and contrast recomputes from the stored per-network accuracies

Otherwise **fail**, with the failures listed. If the anchor fails, the run is reported as not comparable and no
prediction is scored. Pass or fail is about the run being correct, not about the size of the effect.

Accuracies are L1 simulations of MNIST under the AWEN compact noise model. No hardware, energy, speedup or transfer
claim follows. This PR registers only; it does not run E-049.

## Limitations (stated before the run)

- The training surrogate does not model crosstalk or phase error, so training under C3 changes only the thermal
  term (E-048: crosstalk at -26.73 dB had no measurable effect at evaluation).
- Three training photon points; the best point for any target is not searched.
- MNIST and a small MLP with 3 epochs; three training seeds, one evaluation seed per network.
- The E-047 values are L0 estimates from different chips, not one device.

Planned follow-ups, each its own registration: (a) the same retraining on the compiled tiny Llama and Qwen3 graphs;
(b) a decision record for Marc on the contract defaults, citing E-047, E-048 and E-049.
