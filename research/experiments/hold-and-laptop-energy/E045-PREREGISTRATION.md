# E-045: laptop GPU-device energy telemetry - preregistration

Registered 2026-12-11 ET before implementation or workload-energy measurements.
Status at registration: **registered, not run**. Changes after full execution starts
need a new dated registration and every prior trial must be retained.

## Question and boundary

What GPU-device energy does the laptop's NVML cumulative counter report for fixed
resident-input GEMMs, bundled-fixture forward passes and greedy generation?
Can a large FP32 GEMM's incremental average power be resolved above bracketed idle?
This is an electronic telemetry measurement, not photonic evidence or wall energy.

Primary instrument: Windows `nvmlDeviceGetTotalEnergyConsumption`, unsigned 64-bit
mJ since driver reload, documented by NVIDIA:
https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html .
It reports GPU-device energy with a vendor-defined sensor boundary/calibration;
no independent absolute error bound is asserted. Power readings include associated
GPU circuitry and are averaged over a one-second interval on this generation per
the API documentation. Power integration is a secondary consistency observation,
not an independent calibration of the energy counter.

CPU, system RAM, motherboard/display as a whole, adapter losses and wall input are
not measured. Other activity using this GPU contributes to the counter; no per-
process attribution or full-system energy number will be invented. On-AC battery
rates of zero are unavailable evidence, not zero laptop power. RAPL access is
currently absent; record that as blocked. Do not install a privileged driver,
change clocks/power limits, unplug power or request paid hardware/cloud resources.

## Hardware, data and exact workloads

Use the existing RTX 5070 Ti with the pinned cu129 lock, the current NVIDIA driver
(record versions, library identity/hash and GPU identifier hash), and a persistent
Docker Python worker. Only one NVIDIA GPU in both host and worker is supported;
verify count/name identity and compare hashed UUIDs if exposed. CPU thread limit 2.
FP32 highest matmul precision; `NVIDIA_TF32_OVERRIDE=0`, no autocast; disable reduced-
precision FP16/BF16 reductions. Prefer deterministic algorithms with warn_only=True
and preserve any warnings. Input/output precision stays explicit per condition.

Twelve fixed conditions, each repeated 3 times (IDs 1,2,3):

1. Nine square resident-input GEMMs: N in {64,512,2048}, dtype in
   {float32,float16,bfloat16}, ordered N ascending then dtype in that order.
   A/B are seeded CPU float32 standard-normal matrices, cast to the specified GPU
   dtype, C preallocated, `torch.mm(A,B,out=C)` in inference mode. Count N^3 MACs per
   completed call (one multiply-accumulate, not two FLOPs); chunk 32 calls per sync.
2. Bundled `awen-mini` fixture forward passes, FP32, B in {1,32}, context 128,
   logits at every input position; chunk 8 calls per sync. Inputs are the first
   B*128 encoded characters of the existing pinned Tiny Shakespeare corpus.
   Report J/forward and J/input-position, not J/generated token.
3. Bundled fixture greedy decoding: first 32 encoded corpus tokens as prompt,
   batch 1, 64 new tokens, temperature 0, no KV-cache extension; chunk 1 completed
   generation per sync. Report J/generation and J/new token, including prefill and
   the existing decoding implementation inside the GPU-energy measurement interval.

Use the already committed safetensors checkpoint/tokenizer/config/metadata, not a
new pretrained teacher/base. The character fixture is not selected as a production
base model. This energy study makes no domain/model-quality claim.

Repeat IDs seed GEMM inputs (1,2,3); forward/decode inputs and weights stay fixed.
They are **three time-window repetitions**, not three training seeds. For each
repeat cycle the 12-condition list by offsets 0,4,8 respectively, balancing order
without choosing it after results. Exactly **36 trials**, no outlier/seed deletion.

## Timing and telemetry protocol

After source/device/data preflight, capture a 10-second idle sensor-cadence pilot at
0.1 s requested sampling period with the worker context resident. It is a device
capability diagnostic, not externally calibrated sensor resolution. Keep all raw
readings, repeats/stale values, API statuses, call start/end times and observed steps.

Per trial, prepare resident tensors/fixture and check numerical output before energy
measurement. For GEMM, compare a 16x16 output corner against CPU float64 multiplication
of the same quantized inputs; relative Frobenius tolerances 1e-4 / 0.002 / 0.02 for
FP32/FP16/BF16, respectively. Forward logits must have correct shape and be finite;
generation must preserve prompt/length/vocabulary bounds. These are sanity checks,
not a quality evaluation. No measured data-transfer setup energy is claimed.

Then perform: idle-before 10 s; warmup at least 5 s; measured work at least 20 s;
idle-after 10 s. Sync after every registered chunk and at completion. Count every
completed operation, including final-chunk overshoot; never infer operations from
peak specifications. Never use TDP/peak-FLOPS to calculate joules.

A Windows supervisor reads the counter before sending GO to the already running
worker, and after receiving a GPU-synchronized DONE. Thus energy includes command /
completion communication gaps and GPU background activity; record both host counter-
window duration and worker duration. Worker initialization, input transfers and
warmup are outside the primary interval. No heavyweight agent-generated local jobs
run concurrently with these trials. Ordinary display/user activity is uncontrolled.

Poll counter/power/utilization/temperature/clocks during idle and work at requested
0.1 s, retaining actual call timestamps and unsupported fields as null with statuses.
Use endpoint counter difference / 1000 as **gross J**, and divide by actual completed
MACs / forwards / generated tokens as appropriate. Do not mix their denominators.
Secondary power integral uses trapezoids at actual power-read timestamps and is
labelled telemetry integration; no meter-accuracy claim from agreement.

Let idle_W be the mean of counter-derived before/after idle rates. Report derived
incremental_J = gross_J - idle_W * host_energy_window_s, alongside both idle rates
and drift. Retain negative incremental values without clamping or dropping trials.
This subtraction assumes the bracketed idle estimate represents the loaded window;
it is not measured process-only energy. Flag background utilization >10% in any idle
sample without rejecting or hiding that trial. API resets/decreases are failures.

## Registered prediction and verdict

**P1:** For `gemm-2048-float32`, all three counter-derived incremental average powers
(gross_J/window_s - idle_W) are positive and their mean's paired t 95% lower bound
is >0, using mean +/- 4.302652729911275*sample_SD/sqrt(3), df=2. Report kept/not kept,
separately from correctness. Other conditions/metrics are descriptive; no winner
selection, multiplicity claim, photonic comparison or performance/energy-savings claim.
Intervals describe time-window variability and exclude unknown sensor calibration error.

Mechanical pass requires fixed source/data/checkpoint/lock hashes, clean experiment
source, correct host/worker GPU identity, all 36 unique registered trials with
numerical sanity, status-0 monotonic cumulative counters and positive gross deltas,
work and host windows >=20 s, nonzero integer operation counts divisible by the
registered chunk, and finite correctly recomputed energies/denominators/summaries.
All raw samples and failed trials remain. First/last endpoint values must match the
recorded primary difference exactly within floating conversion tolerance (1e-12
relative / 1e-12 J absolute). Every telemetry window must include its endpoints.
Report all three values, mean/SD and descriptive t intervals per condition. Keep the
primary prediction even if negative; unsupported counter => blocked primary, not
substitution with a guessed or peak-spec energy. Secondary valid power data may be
reported with its different method explicitly labelled. Incomplete grids fail.

Synthetic tests before full measurement must cover units, resets/stale counters,
missing/error statuses, true GPU completion/operation accounting, protocol framing,
negative incremental energy and numerical/dtype checks. No full workload energy
result is generated before implementation is committed.

## Command and outputs

On the Windows host, with the documented persistent CUDA worker prepared from the
same clean implementation commit (container limits 4 CPUs / 10 GiB, GPU exposed):

```powershell
python research/experiments/hold-and-laptop-energy/laptop_energy.py --registration e045 --container awen-energy-worker --out benchmarks/results/laptop-energy-e045
```

The later run PR supplies the worker/bootstrap recipe, host sampler, validator and
plots. Record host/worker fingerprints, every window/sample, actual operations,
primary/secondary estimates, prediction and mechanical verdict, blocked CPU/battery/
wall measurement boundaries and SHA256SUMS. No old result or default is changed.

## Shared provenance and disclosure

Marc explicitly requested heater hold-power accounting and any feasible laptop
energy measurements on 2026-12-11, with merging after green checks. The author has
seen E-031/E-036/E-040 and E-041 to E-043, including their limitations. The prior
research skill's illustrative hold-power examples have been read. During this
registration only committed-byte hashing, source inspection and algebra were done;
no E-044 grid or E-045 workload energy result has been computed and no new driver
has been written. No model choice, new device value, paid resource or default change.

Instrument discovery before registration: a previous Windows NVML call returned
success and 14,217,121 mJ; a single fresh call returned success and 283,153,517 mJ
at 2026-12-11 19:23:31 UTC. Those are capability observations, not workload energies;
their difference is not an experiment result. Windows reports AC online, no charge /
discharge, and zero reported battery rates. Docker/WSL exposes an empty powercap
class and no `energy_uj` files. No new interval measurement or workload-energy
pilot was performed before this commit. These known limitations are not predictions.

## Fixed inputs

Base commit `e0634bd2a7ef91223aee2b24b23e2715597c9ad5`. Pins are in [registration.json](registration.json):

| Input | SHA-256 of committed bytes |
| --- | --- |
| `awen-spec/hardware_assumptions.yaml` | `cbe352199cf219c07457e686c3155e28e35cf3f44ef4912a77b4f5a834a0b8c2` |
| `awen-models/results/energy-per-mac-width/results.json` | `e7c9d9b674c9b090fb8ddb1e04bb56f5a66eb97a4a210225274a2f25109452a3` |
| `awen-models/results/energy-per-token-total/results.json` | `0f78b7a14dc76f870c0ea7d4108053034a12abd0d3b81a23fcd57bee7f7b7e4b` |
| `awen-models/awen_models/energy_accounting.py` | `0862a3dfe3ac9e457524a13b6618a4794a4c66cdbfb955cfb8e93e8522a3c64a` |
| `awen-models/awen_models/width_scaling.py` | `62e7c8489288c3c7a06c93e80480645b449e04999034f1d7f4f9c664eb8b070c` |
| `.claude/skills/awen-research-core/scripts/energy_budget.py` | `a15d4fb4c183c8ba005a62e6fbad201f63eb42ded742c41bf505f030abfb6df4` |
| `requirements/cpu-py312.txt` | `b29fc80b944aa6b09efca437168fb0ec702d36f0995014fd1adf23bc092207bc` |
| `requirements/cu129-py312.txt` | `05e1e78e8196936d9fbf9a5ef6d3da8ae35f213466efc80fabf1e546384602eb` |
| `awen-models/awen_models/model.py` | `c1fa4f659ca2868a9027f702bcc8abd3b29455c55c8b2c6994f201058ce2e1b9` |
| `awen-models/awen_models/config.py` | `ec1e565bfdae05609e7406ad4c73cc6bf4872b1fc273d52ef748a0801be5db22` |
| `awen-models/awen_models/checkpoint.py` | `b16fa8684ce636247ebb7990fab65a8c1cc9b5d0a068c4fcf8f8d6e92933eb74` |
| `awen-models/awen_models/tokenizer.py` | `18e5e35bc7a5f454eaa0564d2d9bb65b003ee6782642232474e649119303f918` |
| `awen-models/awen_models/data.py` | `4686eb3a42a2b102e3dbc0d12a741307a17bd9c882829e6d2860a119a337d122` |
| `awen-models/awen_models/checkpoints/awen-mini/model.safetensors` | `3a4e2158c139e86a0905cfc40d063001f09565f09af3e04253840f063a04b003` |
| `awen-models/awen_models/checkpoints/awen-mini/config.json` | `486493eecad7bdb0ce381f58da83ae58d2bb2b867b35e99c2e667e06e74824b1` |
| `awen-models/awen_models/checkpoints/awen-mini/tokenizer.json` | `b4d3b8e097a874fa60df3e02855946aa972e6c8cc681abfb9da6663e3a835890` |
| `awen-models/awen_models/checkpoints/awen-mini/metadata.json` | `113ca6acf198efcb5205fad6e35053a6543447048455892f6dc05a6055b939af` |

Pin the committed bytes (not Windows CRLF transformations). Before a full run,
verify committed inputs against these hashes, require clean relevant source, and
record the registration and implementation commits plus new driver/validator hashes.
The later run PR may add new modules, workers, telemetry wrappers and synthetic
unit tests. It must not change the pinned algorithms, assumptions, checkpoints,
legacy results or lockfiles. Preserve all failed points/trials and negative predictions.
This commit registers only; implementation and full runs are a separate later PR.

## Administrative note before implementation

2026-12-11: reserve D-050 for the earlier MLPerf data PR #331; these experiments
use D-051 (E-044) and D-052 (E-045). No protocol, input, prediction or result changed.
