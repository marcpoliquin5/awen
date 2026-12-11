# E-041: three-seed MNIST noise-training replication

**Mechanical verdict: pass. Registered prediction P1: kept.** L1 simulation under
the existing illustrative compact noise contract; no photonic hardware was used.

All three seeds were rerun in one fixed environment. Nine networks completed all
72 noisy evaluations and nine ideal evaluations on the 10,000-example MNIST test
set. All ten source/input pins and four compressed dataset hashes matched before
training. The native extension was rebuilt from the pinned source. The historical
settings, contract and analytic-point anchor pass; old accuracies were not required
to match across environments and were not mixed into the new three-seed results.

[Committed preregistration](../../../research/experiments/awen-photon-three-seed/PREREGISTRATION.md)
was created at `5228cefc1940fde867792f283b99fd1deaf3c8c2` before this run at
`f6ad5d0c75a9f8cdd5def1ff05a756a8f03dec42`. The existing training/evaluation driver
was unchanged. The later run PR adds only its validator, tests, result records and documentation.

At the primary evaluation point, **300 photons/MAC**:

| Seed | Standard | Noise-aware-100 | Noise-aware-1000 | Noise-aware-100 gain |
| --- | --- | --- | --- | --- |
| 1 | 34.71% | 81.38% | 57.14% | 46.67 pp |
| 2 | 36.93% | 80.57% | 56.59% | 43.64 pp |
| 3 | 33.10% | 81.29% | 56.69% | 48.19 pp |

The primary mean paired gain is **46.17 percentage points**, sample SD 2.32 pp,
registered paired Student t 95% interval **[40.41, 51.92] pp** (three seeds, df=2).
All three gains are positive. The secondary noise-aware-1000 contrast is +21.89 pp,
with descriptive t interval [16.88, 26.91] pp; no multiple-comparison inference is made.
Standard mean accuracy at this point is 34.91%, noise-aware-100 is 81.08%, and
noise-aware-1000 is 56.81%. The old two-seed E-005 means were 35.70%, 80.92% and 57.04%.

The tradeoff remains: ideal-contract mean accuracies are 97.05% standard,
86.96% noise-aware-100 and 95.76% noise-aware-1000. This result supports the registered
same-model robustness prediction, not uniformly better model quality. E-022's
independent-model reversal remains evidence against assuming transfer to hardware.

![L1 simulated curves; shaded region is seed min-max, not a confidence interval](accuracy_curves.png)

## Reproduce and validate

Linux Docker/WSL 2 on Core Ultra 9 275HX, Python 3.12.16, Torch 2.14.1+cpu,
filelock 4.5.0, container limits six CPUs / 6 GiB RAM, Torch/OMP/MKL/OpenBLAS two
threads. The source CPU lock was installed with `--require-hashes`; local packages
with `--no-deps`. See `preflight.json` for the before-training pins and native binary
hash; `verdict.json` records the same run/registration/validator fingerprints.

From the repository root, after installing the pinned environment:

```bash
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
python research/experiments/awen-photon-three-seed/validate.py --preflight
cd awen-models
python -m awen_models.photon_training --seeds 1 2 3 --epochs 3 --hidden 128 --out results/photon-three-seed
cd ..
python research/experiments/awen-photon-three-seed/validate.py
python -m pytest research/tests/test_photon_three_seed.py -q
```

Use a new output directory for another run to retain these original records. The
validator's eight synthetic tests cover negative predictions, the registered t rule,
missing/duplicate seeds, nonfinite data, anchor, summary and Wilson-interval corruption.
All 36 research tests passed. `SHA256SUMS` covers the raw JSON, figure and logs.
The plot's band is seed min-max; each raw point's Wilson interval describes finite
test-set sampling, separately from the paired between-training-seed interval above.

## Limits

The fixed contract is partly unsourced and illustrative, with no source-calibrated
device or model-B transfer test here. Three seeds leave large uncertainty in variance;
MNIST is a small classification task, not domain or language-model evaluation.
Photon energy on the x-axis is optical-only, excluding laser wall-plug loss,
converters, memory, continuous heater hold power, host and control. Simulator runtime
is not photonic speed; no system-energy baseline or savings claim follows.

E-005's seed gap is closed by this independent three-seed record. E-003 and E-008
still need their own registered three-seed extensions. No defaults or prior outputs
were changed.
