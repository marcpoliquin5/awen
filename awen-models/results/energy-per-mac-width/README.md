# E-040: energy per lowered MAC versus width, core size and reuse (L1 / L0)

Registered run of [the preregistration](../../../research/experiments/awen-photon-width-scaling/PREREGISTRATION.md),
including clarifications C1-C4 committed before the run. Source commit:
`698dcbffcb71716dfeb9b59091dd3447921d6682` (PR #313).

Run on 2026-12-10 at 22:18 ET in a Linux container on Windows/WSL 2, CPU only; about 7.52 s host wall-clock.
This duration describes the software run, not photonic device latency. Environment: [env.txt](env.txt).
Command, from `awen-models/`:

```bash
PYTHONPATH=. python -m awen_models.width_scaling --registration e040 --out results/energy-per-mac-width/results.json
```

## Registered verdict: pass

- All 240 grid points are present: 8 widths x 5 accumulation lengths x 3 reuse counts x 2 readout rules.
- The three input SHA-256s match their pins; all 11 E-036 accounting terms have sourced points at every point.
- Both transmitter envelopes have finite positive ordered bounds; per-token division, class-share sums,
  width asymptotes and optical-floor checks pass.
- All six width-64 anchors reproduce the stored E-024 counts and E-036 envelopes at the registered tolerances.
- All 12 real `torch.compile` captures match the closed-form counts exactly.
- `failures` is empty. Repeated runs produce byte-identical `results.json`, SHA-256 `e7c9d9b674c9b090fb8ddb1e04bb56f5a66eb97a4a210225274a2f25109452a3`.

The setup tests passed: 120 tests across the width-scaling engine, native binding, Python integrations and
research suite. Repository policy, JSON/schema validation and hard-coded-defaults inventory checks passed.
The reusable container launcher also completed the bundled CPU/photonic-simulator execution checks.

## Prediction P1: kept

Under `host_partial_sums`, all 60 combinations of accumulation length, reuse, transmitter and envelope end
at width 8192 are within the registered 10% bound above their width asymptote.
The largest ratio is **1.0699653746510076**, or 6.99654% above its limit; no case exceeds 1.10.
The per-event picks are identical across widths in every series. The outcome concerns the structure of
this accounting model and does not establish a device result.

Under the simulator rule, width reduces the input contribution while weight energy per MAC tends to its
per-conversion energy divided by reuse, and readout energy per MAC tends to its per-read energy divided by
`tile_k`. Thus width alone approaches a limit. Larger accumulation and reuse change that limit.

## Example envelopes (estimated energy, not hardware measurements)

At width 8192 and reuse 2048, under `host_partial_sums`, the `dml_laser` envelope is:

| tile_k | Capability label | Minimum pJ per lowered MAC | Maximum pJ per lowered MAC |
| --- | --- | --- | --- |
| 16 | within bundled capability | 6.207595 | 13.605430 |
| 64 | within bundled capability | 1.608688 | 3.516599 |
| 128 | within bundled capability | 0.842203 | 1.835127 |
| 256 | hypothetical core size | 0.458961 | 0.994391 |
| 1024 | hypothetical core size | 0.171529 | 0.363839 |

The `modulator_eo` envelopes, both readout rules, all points, picks and class shares are in
[results.json](results.json). For example, at `tile_k=128`, width 8192, reuse 2048, readout accounts for
about 91.01% of the lower `dml_laser` envelope. The `single_readout` alternative is a hypothetical counting
rule (L0), not a device implemented or measured by this run.

## Input fingerprints

| Input | SHA-256 |
| --- | --- |
| assumptions | `cbe352199cf219c07457e686c3155e28e35cf3f44ef4912a77b4f5a834a0b8c2` |
| counts | `6cec0563175b6c0b5fb07bb068a7eb06338b19a3a7a3f67dd98f869da8432267` |
| totals | `0f78b7a14dc76f870c0ea7d4108053034a12abd0d3b81a23fcd57bee7f7b7e4b` |

## Reproduce in Docker

From the repository root, build the recorded environment:

```bash
docker build -t awen-e040:698dcbf -f awen-models/results/energy-per-mac-width/Dockerfile .
```

Mount this result directory read-only at `/runner` and run `bash /runner/run-e040.sh` in a new container
with an 8-CPU quota, 4 GiB memory and 1 GiB shared memory. The script fetches the exact source commit
into Linux storage, runs checks, performs E-040 twice and compares the bytes. It fails on a failing
registered verdict, a mismatching repeat or a failed command. No model weights are downloaded.
Keep the container to export `/work/awen/awen-models/results/energy-per-mac-width/results.json` and the
additional environment/run records under `/work/`. The Dockerfile pins the base-image digest and uses
the repository's hashed CPU lockfile; OS packages and isolated Python build tools are not hash-pinned.

## Scope and limitations

These are E-036 scenario envelopes over labelled published points, with L1 counts for `host_partial_sums`
and L0 counts for `single_readout`. They combine points from different devices and are not the energy
of one physical device. The source labels and assumptions of the pinned E-036 accounting remain in force.

This run has no accuracy, latency or area axis and no electronic baseline or crossover. Continuous
thermo-optic weight-hold power is still absent: the existing `weight_hold` term charges reprogramming
energy per write. Host CPU computation, attention, norms and embeddings are excluded. Larger cores and
analog accumulation have unmodeled precision/dynamic-range costs. No savings, speedup or measured
photonic hardware claim follows from these figures.
