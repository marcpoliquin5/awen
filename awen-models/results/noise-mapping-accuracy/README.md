# E-048: MNIST accuracy with the E-047 noise values in place of the defaults (L1)

Registered run of [the preregistration](../../../research/experiments/noise-mapping-accuracy/PREREGISTRATION.md)
(D-062, PR #345, merged 2026-12-11 23:44 UTC). Inputs were read at the pinned commit `5bfc956`.

Run 2026-12-11 23:47-23:57 UTC (617 s) at commit `7b2c8be`, in the `awen-validation:cpu-installed` Linux container
on Windows/WSL 2: Python 3.12.16, Torch 2.14.1+cpu, Rust 1.99.1, native extension rebuilt from the run commit,
two threads, 6 CPUs and 6 GiB. Recipe: [run-e048.sh](run-e048.sh); log: [console.log](console.log); packages:
[pip-freeze.txt](pip-freeze.txt). The first launch at 23:45 stopped before any computation (the image already
had a `/work/awen` repository, so `git remote add` failed); the script was changed to use `/work/e048` and run
again. Command, from `awen-models/`:

```bash
python -m awen_models.noise_mapping_accuracy --registration e048 --out results/noise-mapping-accuracy/results.json
```

## Registered verdict: pass

- The seven input SHA-256s equal the pins.
- All 432 noisy and 9 ideal accuracies are present, with each contract's values equal to the pinned entries.
- **Anchor held:** under C0 the retrained networks reproduce every stored E-041 ideal and sweep accuracy within
  0.001, so these are the E-041 networks and evaluation.
- `failures` is empty.

## Results (mean test accuracy over seeds 1-3, %)

Photon points: 10, 30, 100, 300, 1000, 3000, 10000, 100000 photons/MAC. C0 = defaults (100 e-, -35 dB);
C1 = thermal 706.5 e-; C2 = crosstalk -26.73 dB; C3 = both (primary); C4 = 2821 e- and -1.83 dB (stress).

| Regime | Contract | 100 | 300 | 1000 | 3000 | 10000 | 100000 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| standard | C0 | 13.3 | 34.9 | 82.1 | 94.4 | 96.3 | 96.8 |
| standard | C3 | 9.7 | 10.4 | 18.0 | 58.8 | 94.1 | 96.8 |
| noise-aware-100 | C0 | 50.6 | 81.1 | 85.9 | 86.7 | 86.9 | 86.9 |
| noise-aware-100 | C3 | 10.9 | 19.6 | 68.0 | 84.4 | 86.6 | 86.9 |
| noise-aware-1000 | C0 | 18.0 | 56.8 | 91.2 | 94.8 | 95.5 | 95.6 |
| noise-aware-1000 | C3 | 9.8 | 11.3 | 27.7 | 80.3 | 94.7 | 95.6 |

Paired change C3 minus C0 at 300 photons/MAC (paired t 95%, df 2): standard -24.53 pp [-28.72, -20.34];
noise-aware-100 -61.48 pp [-62.90, -60.07]; noise-aware-1000 -45.52 pp [-45.95, -45.08].

Crosstalk alone (C2 minus C0) changes no regime mean by more than 0.09 pp at any point; thermal noise alone
(C1) accounts for nearly all of C3. The C4 stress contract leaves every network near chance below
1000 photons/MAC and at 21-43% at 100,000.

## Predictions

- **P1 kept.** At 300 photons/MAC, C3 lowers accuracy in all three regimes, each interval entirely below zero.
- **P2 kept.** At 100,000 photons/MAC, every network's C3 - C0 change is within 1 pp (largest 0.09 pp).
- **P3 not kept.** Thermal noise moves accuracy more than crosstalk at 1000, 3000 and 10000 photons/MAC in every
  regime, but at 100,000 photons/MAC both changes are below 0.05 pp and the crosstalk-alone change is the larger
  one for the standard (-0.03 vs -0.02 pp) and noise-aware-100 (+0.04 vs +0.01 pp) regimes. The registered rule
  compared magnitudes at every point of at least 1000 photons/MAC, so it is not kept.
- **P4 not kept.** C4 is below C0 at 23 of the 24 regime-point pairs. The exception is the standard regime at
  10 photons/MAC, where C4 is 9.75% against 9.65% under C0; both are at chance (10%).

## Reading (L1 simulation only)

With the E-047 thermal-noise value, the accuracy-versus-photons curves of all nine networks shift to roughly
ten times more photons per MAC: under C0 the networks reach within a few points of their ideal accuracy by
1000-3000 photons/MAC, under C3 only by about 10,000. Networks trained noise-aware at 100 photons/MAC under the
default contract lose their advantage at 300 photons/MAC (19.6% versus 81.1%), because the realistic thermal
noise is about seven times what they were trained for. The crosstalk default is not what matters at this
operating point. These are MNIST results under the AWEN compact noise model with L0 noise values from
different chips; they are not hardware, not one device, and carry no energy, speedup or transfer claim. No
default was changed. Retraining under the E-047 contract and the decision on the defaults are follow-ups (a)
and (c) of the registration.

## Files

`results.json` (`awen.noise-mapping-accuracy.v1`), `console.log`, `pip-freeze.txt`, `run-metadata.json`,
`run-e048.sh`, and `SHA256SUMS` for all of them.
