# E-049: noise-aware retraining under the E-047 noise values (L1)

Registered run of [the preregistration](../../../research/experiments/noise-mapping-retrain/PREREGISTRATION.md)
(D-063, PR #347, merged 2026-12-12 01:02 UTC). Inputs were read at the pinned commit `440869d`.

Run 2026-12-12 01:04-01:12 UTC (492 s) at commit `d57d72f`, in the `awen-validation:cpu-installed` Linux container
on Windows/WSL 2: Python 3.12.16, Torch 2.14.1+cpu, Rust 1.99.1, native extension rebuilt from the run commit,
two threads, 6 CPUs and 6 GiB. Recipe: [run-e049.sh](run-e049.sh); log: [console.log](console.log); packages:
[pip-freeze.txt](pip-freeze.txt). Command, from `awen-models/`:

```bash
python -m awen_models.noise_mapping_retrain --registration e049 --out results/noise-mapping-retrain/results.json
```

## Registered verdict: pass

- The seven input SHA-256s equal the pins.
- All 288 noisy and 18 ideal accuracies are present.
- **Anchor held:** the three E-041-protocol regimes reproduce every stored E-048 C0, C3 and ideal accuracy within
  0.001.
- `failures` is empty.

## Results (mean test accuracy over seeds 1-3, %)

C0 = default contract; C3 = E-047 contract (thermal 706.5 electrons, crosstalk -26.73 dB).

| Regime (training) | Ideal | C3 @300 | C3 @1000 | C3 @3000 | C3 @10000 | Within 5 pp of ideal under C3 from |
| --- | --- | --- | --- | --- | --- | --- |
| standard (none) | 97.05 | 10.38 | 17.97 | 58.80 | 94.10 | 10,000 |
| noise-aware-100 (C0 @100) | 86.96 | 19.60 | 67.96 | 84.43 | 86.62 | 3,000 |
| noise-aware-1000 (C0 @1000) | 95.76 | 11.29 | 27.70 | 80.34 | 94.71 | 10,000 |
| e047-aware-300 (C3 @300) | 74.80 | 22.38 | 59.17 | 72.30 | 74.37 | 3,000 |
| e047-aware-1000 (C3 @1000) | 89.76 | 17.18 | 66.44 | 87.62 | 89.59 | 3,000 |
| e047-aware-3000 (C3 @3000) | 94.82 | 12.07 | 36.79 | 87.76 | 94.27 | 10,000 |

Primary contrast, under C3 at 1000 photons/MAC: e047-aware-1000 minus noise-aware-1000 = **+38.74 pp**
(paired t 95% [37.73, 39.75]).

## Predictions

- **P1 kept.** Training for the E-047 noise recovers +38.74 pp at 1000 photons/MAC over E-041's noise-aware-1000,
  interval entirely above zero.
- **P2 kept.** e047-aware-300 and e047-aware-1000 come within 5 pp of their own ideal under C3 at 3000 photons/MAC
  (E-041's standard and noise-aware-1000 need 10,000).
- **P3 not kept.** e047-aware-300 reaches 22.38% under C3 at 300 photons/MAC, not above 30%; it is 2.8 pp above the
  best E-041 regime there (19.60%).
- **P4 kept.** Every e047-aware regime's ideal accuracy (74.80, 89.76, 94.82%) is below the standard regime's 97.05%.

## Reading (L1 simulation only)

- Training for the realistic noise works, but it mostly recovers the middle of the curve: at 1000 photons/MAC
  the best networks under C3 reach about 66-68%, at 3000 about 88%, and only at 10,000 does any network exceed 94%.
  Under the default contract, E-041's noise-aware-1000 already reaches 91.16% at 1000 photons/MAC.
- What matters is the training noise level, not which contract produced it: E-041's noise-aware-100, trained under
  the default contract at a relative thermal sigma of 0.078, performs like e047-aware-1000 (sigma 0.055) under C3
  (67.96% versus 66.44% at 1000 photons/MAC, 84.43% versus 87.62% at 3000).
- "Within 5 pp of its own ideal" is easier for regimes whose ideal is lower; e047-aware-300 meets it at 3000
  photons/MAC while topping out at 74.80%.
- Noise-aware training costs noise-free accuracy (2 to 22 pp), as P4 expected.

So with the E-047 values and this model, about 88% accuracy needs about 3000 photons/MAC with retraining, and 94% or
more needs about 10,000 photons/MAC, against 91% at 1000 photons/MAC under the defaults. These are MNIST
results under the AWEN compact noise model with L0 noise values from different chips; not hardware, not one device,
and no energy, speedup or transfer claim. No default was changed.

## Files

`results.json` (`awen.noise-mapping-retrain.v1`), `console.log`, `pip-freeze.txt`, `run-metadata.json`,
`run-e049.sh`, and `SHA256SUMS` for all of them.
