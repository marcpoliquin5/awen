# E-045: laptop GPU-device telemetry

**36 / 36 trials completed; mechanical pass; absolute energy remains unvalidated.**
The Windows NVML cumulative counter and integrated power telemetry disagree,
especially in early/idle windows. All raw observations are preserved. These data
must not be used as a calibrated energy baseline or a whole-laptop/photonic
comparison. Passing the software checks does not establish sensor accuracy.
The final derived summary explicitly carries `verdict_scope` and
`absolute_gpu_energy_status`; its numerical fields and raw samples are unchanged.

## What ran and what passed

Nine resident square GEMMs (64/512/2048, FP32/FP16/BF16), two bundled-fixture
forward batches (1/32, context 128, FP32), and greedy generation of 64 new tokens
were each measured three times in the registered rotated order. These are time
windows, not training seeds. The existing 1,016,320-parameter character fixture
was used; no production base/teacher was selected or downloaded.

The implementation was committed and clean before the sensor pilot or workload
capture: `1cceab8d15223eb3ff0766a99e96cfa87fec6cfb`. Registration:
`c973c474c3b973cde181104f3b5c6ae1456744bc`, merged in #332. All 17 fixed inputs,
installed model/checkpoint bytes, corpus hash and host/worker GPU identity matched.
The heater data correction is independent; GPU workloads do not use that point.

Hardware: RTX 5070 Ti Laptop GPU, driver 621.47; persistent Docker/WSL 2 CUDA 12.9
worker with PyTorch 2.13.0+cu129; Windows Python 3.12.10 supervisor. Detailed
library/driver/dependency/device fingerprints and numeric flags are in
`environment.json`. No power-limit/clock changes or privileged drivers were used.

The read-only validator independently recomputed all 109 windows and 14,625 samples,
energies, completed denominators, summaries and the registered predicate. It
matched the streaming raw data and checked counter continuity across windows.
All numerical sanity checks passed, cumulative reads returned status 0 without
decreases, and all synchronized work windows lasted at least 20 seconds.
Linux independently reproduced the Windows summary exactly. See `validation.json`.

## Registered prediction and interpretation

For 2048 FP32, counter-derived incremental average powers were 48.5011, 84.6846 and
83.6980 W; mean 72.2946 W, sample SD 20.6116 W, paired t 95% interval
[21.0924, 123.4967] W, df 2. The registered P1 predicate is **kept for the API
readouts**. This is not a calibrated claim about physical incremental power.
Intervals describe time-window variability, not sensor calibration uncertainty.

Six idle-subtracted estimates are negative and remain unclamped: repeat 1's three
64 GEMMs and forward-B1; repeat 2's generation and 64-FP32. All 36 trials have at
least one idle utilization sample above 10%, as flagged by the registered rule.
NVML utilization covers a preceding sample period, so transition samples can
include preceding workload activity; these flags do not attribute a separate
background process. No trial or sample was discarded.

## Instrument-quality limitation

Across workload windows, integrated-power/counter-energy ratios range from
0.137470 to 1.027920. For the first 64-FP32 work window the counter implies 141.422 W
while power integration implies 19.441 W. Its preceding idle interval implies
814.762 W from the counter versus 5.622 W from integrated power telemetry.
A separate post-run capability query reports a 115 W
maximum power-limit setting (current enforced limit unavailable). The limit is
only a sanity observation; it is never used to calculate energy or a baseline.

The disagreement varies by time/condition, so applying a constant guessed
conversion factor is unjustified. The trace does not establish its cause.
Secondary power integration remains labelled as a different vendor-telemetry
method; it is not an independent calibration and does not replace the primary
record. `telemetry-quality.json` records every paired comparison and secondary
normalization. Absolute GPU-energy accuracy remains blocked on instrument
validation, a suitable driver/instrument investigation or an independent meter.

A [NVIDIA forum thread](https://forums.developer.nvidia.com/t/value-from-nvmldevicegettotalenergyconsumption-seems-to-be-off-by-a-factor/336318)
contains other users' reports of counter/power disagreement, including dependence
on power-query frequency. That is an unverified investigation lead on different
hardware/drivers, not a diagnosis, calibration or established fix for this laptop.

`metric-table.md` and the plot show **unvalidated cumulative-counter readouts**,
with each precision and denominator separate. JSON retains all three values,
sample SD and descriptive t intervals; no winner or energy-saving claim follows.

## Missing boundaries and reproduction

CPU RAPL energy counters are not exposed in this Docker/WSL setup. On AC, Windows
reports no charging/discharging and zero battery rates; these are unavailable
power data, not zero consumption. CPU/system RAM/display/adapter/wall energy is
not measured. A calibrated external meter is needed for whole-laptop energy.
See `postrun-capabilities.json`. Physical photonic hardware is absent.

Use the recorded source commit, hash-locked CUDA environment and documented
persistent container; a fresh output directory is required. The host command is:

```powershell
python research/experiments/hold-and-laptop-energy/laptop_energy.py --registration e045 --container awen-energy-worker --out benchmarks/results/laptop-energy-e045
```

[Preregistration](../../../research/experiments/hold-and-laptop-energy/E045-PREREGISTRATION.md),
[setup and validator](../../../research/experiments/hold-and-laptop-energy/README.md),
[NVML counter/power documentation](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html),
[NVML utilization sampling](https://docs.nvidia.com/deploy/nvml-api/latest/api/structnvmlUtilization__t.html).

![Unvalidated GPU counter readouts](gpu-device-energy.png)
