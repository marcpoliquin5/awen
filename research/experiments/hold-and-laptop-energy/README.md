# E-044 / E-045 implementation

The preregistrations and `registration.json` are immutable inputs. Registration
commit `c973c474c3b973cde181104f3b5c6ae1456744bc` precedes implementation and outcomes.
`protocol.py` verifies committed input bytes and clean relevant source; the worker
also verifies the installed algorithm/checkpoint bytes. A fresh output directory
is required for E-045. Raw samples are flushed continuously; failures are retained.

## Windows + Linux setup

Use a separate clean checkout at the recorded implementation commit. Docker Desktop
must expose one CUDA GPU. The CUDA worker uses Python 3.12 with the hash-locked
`requirements/cu129-py312.txt`; install `awen-models` and
`awen-ecosystem/python_awen` from that same checkout using `--no-deps`, then run
`python -m pip check`. No privileged host driver, clock or power-limit changes.

The persistent container used for this run is `awen-energy-worker`, limited to four
CPUs, 10 GiB RAM and 1 GiB shared memory, with `--gpus all`. Its checkout is
`/work/awen`. Set these environment variables when creating it:

```text
CUDA_VISIBLE_DEVICES=0
OMP_NUM_THREADS=2
MKL_NUM_THREADS=2
OPENBLAS_NUM_THREADS=2
NVIDIA_TF32_OVERRIDE=0
CUBLAS_WORKSPACE_CONFIG=:4096:8
```

The Windows supervisor uses only Python's standard library and loads NVML from the
absolute Windows System32 path. It records library hash/version, hashed GPU UUID,
driver, PyTorch/CUDA, checkpoint, data, source and dependency identities. NDJSON
IPC carries only registered conditions and synchronized completed-operation counts.
Warnings are preserved in `worker-stderr.log`.

Run E-044 and all local tests first, using a separate Python 3.12 container with
the CPU lockfile. The two experiment commands are given in the preregistrations.
Stop other agent-generated heavy local work before E-045; ordinary display/user
activity is uncontrolled and remains in the GPU-device readings. Expected E-045
duration is approximately 28 minutes plus preparation and chunk overshoot.

## Checks and artifacts

```bash
python -m pytest awen-models/tests/test_heater_hold.py research/tests/test_laptop_energy.py -q
python research/experiments/hold-and-laptop-energy/protocol.py
python research/experiments/hold-and-laptop-energy/validate.py --heater awen-models/results/continuous-heater-hold --laptop benchmarks/results/laptop-energy-e045
```

The validator independently recomputes each heater contribution/bound and every
GPU window/denominator/summary, matches the raw streaming samples, and generates
SHA256SUMS. Counter resets, missing statuses, incomplete grids and malformed
operation counts fail; negative idle-subtracted values remain. The sensor-cadence
pilot is diagnostic, not calibration. Power integration uses the same vendor
telemetry and is not an independent instrument.

CPU RAPL and on-AC battery discharge measurements are unavailable on this setup.
A calibrated external meter is needed for whole-laptop/wall energy. Physical
photonic heater count, topology, phase distribution, residency, achieved rate,
thermal coupling and cooling remain unmeasured. E-044 and E-045 have different
boundaries and must not be used for a photonic/electronic efficiency comparison.

## Corrected-source replication (E-046)

E-044 inherited a unit error in its frozen legacy baselines: Harris2014 Table I
reports 66.9 mW*us = 66.9 nJ, not 66.9 pJ. D-053 / #334 fixes the data; E-046 /
D-054 / #335 separately registers the identical grid with directly recomputed
corrected baselines. Its delta anchor is independent of the production engine.
Keep E-044 with a source-error notice. E-045 uses GPU counters and is unaffected.

The pure heater API now delays repository discovery until CLI execution, so it
can be imported from an installed wheel outside a checkout. E-046 reuses the
same grid arithmetic, while its own source verifier checks the corrected pins.
Reproduction must use each result's recorded implementation commit, rather than
silently applying changed main-branch assumptions to historical registrations.

The E-046 arithmetic tests passed on Windows using the actual pure modules with
pytest's conftest disabled (the host has no Torch). An initial normal pytest
invocation could not import Torch and a checkpoint commit was created before
that test passed. This development-order deviation produced no grid outcomes;
normal locked-CPU package tests subsequently passed (615 cases, 27 conditional
skips), and the final verification record was committed before the full corrected run.

The final read-only telemetry audit also checks cumulative-counter continuity
across gaps between named windows. This supplements the precommitted within-window
checks; the actual E-045 sampler/workload source remains frozen at its recorded commit.
