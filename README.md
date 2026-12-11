<div align="center">

# AWEN

**An open, experimental compiler and runtime for computing with light.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![AWEN Required Quality Gate](https://github.com/marcpoliquin5/awen/actions/workflows/observability-quality-gate.yml/badge.svg?branch=main)](https://github.com/marcpoliquin5/awen/actions/workflows/observability-quality-gate.yml)

[Implementation status](docs/IMPLEMENTATION-STATUS.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

</div>

## Why AWEN

Neural networks spend most of their time multiplying matrices. Programmable
photonic circuits can perform matrix multiplication with interfering light, but
they are analog, finite in size, sensitive to calibration and drift, and must
share work with CPUs and GPUs. AWEN is the software layer that takes a tensor
program from a standard framework and decides, with explicit precision, error,
and calibration contracts, what can run on a photonic matrix core, how to tile
it, and how to verify the result against a CPU reference.

```mermaid
flowchart LR
    F["PyTorch / JAX / NumPy<br/>or StableHLO"] --> C["AWEN compiler<br/>validation, precision and<br/>calibration contracts,<br/>CPU/GPU/photonic partitioning,<br/>GEMM tiling"]
    C --> IR["Photonic IR<br/>to Device IR"]
    IR --> R["AWEN runtime<br/>HAL, scheduler,<br/>observability"]
    R --> S["Seeded analog-noise simulator<br/>with CPU comparison"]
    R -.-> H["External hardware or lab drivers<br/>(no verified hardware results yet)"]
```

> **Status:** AWEN 0.1.0 is an experimental, **simulator-only** release. The
> compiler, runtime, MLIR path, model tools and framework integrations are
> tested reference implementations that run on conventional CPUs. No photonic
> hardware was used: photonic results come from AWEN's noise-model simulator,
> and physical photonic accelerator performance is **not established**. CPU/CUDA
> software execution has [logged laptop validation](benchmarks/results/laptop-validation-2026-12-10/README.md). Commands, test counts and results are in
> [docs/EVIDENCE.md](docs/EVIDENCE.md); per-item status is in
> [docs/DIRECTIVE_TRACKER.md](docs/DIRECTIVE_TRACKER.md).

## Quickstart

Requires Rust 1.88 or newer (the minimum CI checks; `rust-toolchain.toml` pins 1.99.1, which rustup installs automatically) and Python 3.10 or newer.

```bash
git clone https://github.com/marcpoliquin5/awen.git
cd awen

# Compile a 256 x 256 GEMM for a 128 x 128 photonic matrix core
cargo run --manifest-path awen-runtime/Cargo.toml --bin awenctl -- \
  compile awen-compiler/examples/gemm_256.json \
  --capabilities awen-compiler/capabilities/pace_like_128.json \
  --health awen-compiler/capabilities/pace_like_128.health.json \
  --target photonic \
  --output awen_compilation.json
```

Or use AWEN as a `torch.compile` backend for matrix and linear regions:

```bash
python -m pip install -e "awen-ecosystem/python_awen[frameworks,test]"
```

```python
import torch
from awen_py import awen

model = torch.compile(model, backend=awen, dynamic=True)
```

The full build-and-verify procedure is in [Build and verify](#build-and-verify).

### Run the AWEN-Mini model

`awen-models` ships a small character-level language model (AWEN-Mini, 1.0M
parameters) that was trained on CPU, with its checkpoint bundled:

```bash
python -m pip install ./awen-native ./awen-models   # awen-native needs the Rust toolchain
python - <<'PY'
import awen
rt = awen.Runtime(device="auto")                # CPU/GPU, measured
print(rt.load_model("awen-mini").generate("ROMEO:", max_new_tokens=80))
sim = awen.Runtime(device="photonic-sim")       # every linear layer on the Rust noise model (simulated)
print(sim.load_model("awen-mini").generate("ROMEO:", max_new_tokens=80))
PY
```

At the default illustrative noise contract (1,000 photons per MAC, 8-bit
converters) the simulated output is visibly degraded. Validation loss
against simulated optical power is in `awen-models/results/photonic-sim-demo.json`.

### Open AWEN Studio (local web app)

`awen-studio` is a local browser UI over the same backends: projects, AWEN-Mini
generation on CPU or the photonic simulator, compiler placement and
diagnostics, the operator table, noise-contract editing, photonic-sim vs CPU
comparisons, Lab Agent experiment history and report export. It runs on
`127.0.0.1` only and is not hosted anywhere. See `awen-studio/README.md`.

```bash
python -m pip install ./awen-native ./awen-models ./awen-qphotonic ./awen-lab ./awen-studio
(cd awen-studio/frontend && npm ci && npm run build)
awen-studio --static awen-studio/frontend/dist  # http://127.0.0.1:8765
```

## Technical overview

AWEN is an experimental heterogeneous compiler/runtime for programmable physical linear algebra. The repository contains a Rust runtime, a typed tensor-to-photonic compiler slice, specifications, simulator and calibration components, Python integrations, MLIR lowering, and reference ecosystem metadata.

The implemented compiler paths are deliberately narrow:

```text
awen.tensor graph
  -> shape/layout/precision validation
  -> explicit storage, compute, accumulator, and output precision
  -> scaling, signed bit slicing, saturation, and error-contract validation
  -> calibration ID/fingerprint/topology/environment/health validation
  -> measured wavelength selection and disabled-cell-to-spare remapping
  -> whole-graph CPU, GPU, or photonic region placement
  -> residency-aware transfer, crossing, reuse, and memory optimization
  -> M/N/K tiling for a declared photonic matrix core
  -> classical Photonic IR
  -> Device IR command buffer
  -> seeded analog-noise/calibrated-transfer simulator and attributed CPU comparison

awen.blas kernel request
  -> exact kind/shape/layout/dtype/structure/phase validation
  -> capability, precision, calibration, and cost dispatch
  -> CPU reference or explicitly simulated GPU/photonic execution
  -> versioned result, plan, conformance timing, error, and fingerprint

awen.hil benchmark suite
  -> identical versioned fixture, warmup, repetitions, seed, and tolerances
  -> CPU/simulator runner or timeout-bounded external CUDA/lab/hardware driver
  -> raw full-system latency, energy, power, accuracy, calibration, and environment evidence
  -> recomputed p50/p95/p99 distributions and regression findings
  -> content-addressed artifact set and fail-closed verified claim generation

normalized rank-two or equal-batch rank-three stablehlo.dot_general
  -> registered MLIR awen_tensor dialect
  -> registered MLIR awen_photonic dialect
  -> registered MLIR awen_device dialect
  -> versioned AWENEXE binary
  -> direct Rust runtime command preparation

logical photonic mapping
  -> versioned operations, required ports, units, constraints, and candidate topology
  -> external gdsfactory PDK/component/layout/DRC/LVS workflow
  -> optional Circulax/JAX or EM simulation adapter
  -> immutable PDK, process-corner, topology, model, settings, and verification identities
  -> verified backend capability and compilation provenance
  -> PDK/process-corner-sensitive cache invalidation and safe recompilation

typed photonic runtime program
  -> awen.photonic calibrated classical signal/precision/noise contract
     | awen.qphotonic Fock/Gaussian gate/measurement/sampling contract
  -> explicit measurement-readout or classical-control interop only
  -> independent verifier and capability requirements
  -> dialect-specific signed plugin capability and typed artifact bundle

PyTorch / JAX / NumPy / C++
  -> live framework tensors or portable JAX StableHLO
  -> versioned in-process operation plan
  -> framework-resident reference execution
  -> versioned profiling and deterministic replay trace
```

The MLIR path currently accepts normalized rank-two and equal-batch rank-three
StableHLO `dot_general`. The Python integration separately provides a real
`torch.compile` backend for matrix/linear regions, JAX portable StableHLO
export/import, an in-process NumPy runtime, and analytic framework gradients.
The separate awenBLAS semantic library covers 25 executable kernel kinds (batched complex GEMM, fused scaled-dot-product attention and the GELU feed-forward block were added on top of the original 22, each checked against an independent oracle in `awen-compiler/tests/awenblas_oracles.rs`).
Framework execution is currently a semantic reference and dispatch boundary;
it does not yet connect every captured framework region to generated photonic
device commands or demonstrate validated hardware speedups.
Do not interpret reference capability values or simulator cost estimates as
measured product performance.

## Repository layout

- `awen-compiler`: typed Tensor IR, explicit mixed-precision/scaling/error contracts, immutable calibration and physical-design validation, measured channel/cell routing, fault remapping, PDK/process-corner/drift-triggered artifact refresh, validated capability/health negotiation, full-system cost/autotuning, crossing-aware whole-graph CPU/GPU/photonic partitioning, GEMM tiling, Photonic IR, Device IR, and an executable 25-kind `awenBLAS` reference/simulator/dispatch/conformance library.
- `awen-mlir`: MLIR 20 ODS/TableGen dialects, StableHLO GEMM import passes,
  Device IR bytecode, and the `AWENEXE` emitter.
- `awen-runtime`: CLI, engine, HAL, scheduler, calibration, observability, independent typed classical/quantum-photonic execution and V5 migration, content-addressed HIL benchmark evidence and claims, artifacts, plugins, legacy node IR, quantum experiments, and a compiled C/C++ framework ABI.
- `awen-models`: AWEN-Mini (trained checkpoint, int8, evaluation), the `awen.Runtime` facade with `device="photonic-sim"`, AWEN-Nonlinear ablations, AWEN-Photon noise-aware training, and a safe Hugging Face adapter with an AWEN capability report.
- `awen-native`: PyO3 binding to the Rust compiler and photonic GEMM noise model. It backs the `photonic` target of `awen_py` and the PrivateUse1 `awen` device.
- `awen-physics`: reference physics (slab modes, Clements meshes, ENOB, TMM/S-matrix, microrings, 1-D FDTD, BPM, χ⁽²⁾ SHG, adjoint gradient check) and CI-executed validation notebooks (AEP-0023).
- `awen-qphotonic`: quantum-photonic simulation (permanents, Fock and Gaussian states, boson sampling, detection, resource model, kernel vs classical baseline). Simulation only.
- `awen-systems`: modeled photonic memory and optical/electrical interconnect simulators with per-value provenance.
- `awen-lab`: simulation-only Lab Agent with content-addressed lab states and approval gates; hardware actions are refused.
- `awen-studio`: local web app (FastAPI + React/Vite) over the compiler, simulator, AWEN-Mini and the Lab Agent; localhost only.
- `research`: research ledger schema and importer, research-to-code pipeline, frontier-physics hypotheses with falsification criteria.
- `awen-runtime/include/awen/awen.h`: the C SDK header (kernel ABI `awen.kernel-c.v1`).
- `awen-spec`: schemas, specifications, and AWEN Enhancement Proposals.
- `awen-ecosystem`: in-process PyTorch/JAX/NumPy integration, a schema-valid open gdsfactory/Circulax physical-design reference, reference-only marketplace metadata, and plugin implementation guidance.

## Build and verify

For a pinned, hash-checked CPU install of the Python packages, see [docs/install.md](docs/install.md).

Install the current stable Rust toolchain with `rustfmt` and `clippy`, then run:

```bash
python -m pip install -e "awen-ecosystem/python_awen[frameworks,test]"
python scripts/validate_repository.py
python scripts/validate_json.py
python scripts/check_dependency_licenses.py

cargo fmt --manifest-path awen-compiler/Cargo.toml --all -- --check
cargo clippy --manifest-path awen-compiler/Cargo.toml --all-targets --all-features -- -D warnings
cargo test --manifest-path awen-compiler/Cargo.toml --all-features --no-fail-fast

cargo fmt --manifest-path awen-runtime/Cargo.toml --all -- --check
cargo clippy --manifest-path awen-runtime/Cargo.toml --all-targets --all-features -- -D warnings
cargo test --manifest-path awen-runtime/Cargo.toml --all-features --no-fail-fast

python -m pytest awen-ecosystem/python_awen/tests -q

cmake -S awen-mlir -B awen-mlir/build -G Ninja \
  -DMLIR_DIR=/usr/lib/llvm-20/lib/cmake/mlir \
  -DLLVM_DIR=/usr/lib/llvm-20/lib/cmake/llvm \
  -DCMAKE_C_COMPILER=clang-20 \
  -DCMAKE_CXX_COMPILER=clang++-20 \
  -DCMAKE_BUILD_TYPE=Release
cmake --build awen-mlir/build --target awen-opt awen-compile -j2
ctest --test-dir awen-mlir/build --output-on-failure
```

PyTorch usage is direct:

```python
import torch
from awen_py import awen

model = torch.compile(model, backend=awen, dynamic=True)
y = model(x)
```

## Compile a 256 by 256 GEMM

```bash
cargo run --manifest-path awen-runtime/Cargo.toml --bin awenctl -- \
  compile awen-compiler/examples/gemm_256.json \
  --capabilities awen-compiler/capabilities/pace_like_128.json \
  --health awen-compiler/capabilities/pace_like_128.health.json \
  --target photonic \
  --output awen_compilation.json
```

The example lowers to eight 128 by 128 by 128 optical GEMM tiles. The output contains
operation cost decisions, the complete graph partition trace, transfers,
crossings, regions, profiler events, typed classical Photonic IR, immutable
calibration identity/fingerprint/environment/lineage, measured channel choices,
cell remaps, capacity/error impacts, immutable PDK/process-corner/topology/model/
verification provenance, and the executable Device IR command stream.

## Compile and load StableHLO through MLIR

```bash
awen-mlir/build/tools/awen-compile/awen-compile \
  awen-mlir/test/stablehlo_gemm.mlir \
  -o stablehlo_gemm.awenx

cargo run --manifest-path awen-runtime/Cargo.toml --bin awenctl -- \
  execute stablehlo_gemm.awenx
```

The runtime reads the versioned binary command table directly. It does not
parse compiler JSON or launch an MLIR subprocess.

The same pipeline accepts normalized equal-batch rank-three operands
`[B,M,K]` and `[B,K,N]`, retains the result shape `[B,M,N]` in AWENEXE, and
rejects nonmatching batch or contracting dimensions before device lowering.

## Execute the calibrated reference benchmark

```bash
cargo run --manifest-path awen-runtime/Cargo.toml --bin awenctl -- \
  benchmark awen-compiler/examples/gemm_4x4.json \
  --capabilities awen-compiler/capabilities/reference_2x2.json \
  --health awen-compiler/capabilities/reference_2x2.health.json \
  --target photonic \
  --output awen_benchmark.json
```

This command applies the emitted tensor/channel/block quantization and signed
bit-slice plan, executes the tiles with the selected accumulator, injects
deterministically seeded shot/thermal/phase/detector noise, applies the measured
calibration transfer and emitted inverse rescale, converts to the declared
output dtype, and compares against the digital reference GEMM. Its
`awen.error-report.v1` output separates quantization, analog, calibration,
floating-point accumulation, overflow, clipping, and propagated-input error.
Compilation rejects forced photonic placement when the effective-bit or error
contract cannot be met; automatic placement records a digital fallback.

## Refresh a calibration-bound artifact

`refresh_for_backend` compares an existing compilation artifact with a current
backend snapshot before reuse. Exact source and backend-snapshot fingerprints
return the original artifact. Calibration, health, drift, temperature,
disabled-component, resource, backend, topology, PDK, process-corner, component,
model, adapter, constraint, simulation, or verification changes produce named
invalidation reasons and deterministic recompilation. If current photonic
hardware cannot satisfy the complete contract, refresh changes the old forced
target to automatic placement and emits a diagnosed digital fallback.

Physical design uses the `awen.physical-design.v1` boundary. AWEN exports
logical operations, explicit-unit ports, scalar layout constraints, and
candidate topologies to a gdsfactory adapter. It imports only verified logical
metadata and immutable artifact identities. gdsfactory remains responsible for
PDKs, components, geometry, routing, GDS, DRC/LVS, and foundry workflows;
Circulax or another signed adapter remains responsible for circuit equations,
JAX differentiation, calibration fitting, optimization, and raw simulation
results. Proprietary bindings contain only abstract external ports and opaque
digest references. See AEP-0021 and
`awen-spec/specs/physical-design-boundary.md`.

The calibration contract is specified by AEP-0018 and
`awen.calibration-snapshot.v1`. A snapshot carries its ID, exact fingerprint,
parent lineage, backend/topology binding, measured time and environment,
global/per-cell/per-spare/per-channel transfer data, and uncertainty. Health
must confirm both the snapshot ID and fingerprint. Photonic IR and Device IR
record the selected channel IDs, wavelengths, cell remaps, effective transfer,
inverse rescaling, capacity loss, and attributed calibration error.

## Run the comparable full-system benchmark suite

```bash
cargo run --manifest-path awen-runtime/Cargo.toml --bin awenctl -- \
  benchmark-suite benchmarks/reference_hil_suite.json \
  --output-dir awen_hil_artifacts \
  --commit-sha "$(git rev-parse HEAD)" \
  --runner-id local-reference
```

One command applies the same fixture, warmup, repetitions, seed, and accuracy
contract to every backend configured in the suite. It writes `suite.json`, a
content-addressed `benchmark-<sha256>.json`, and `SHA256SUMS`. Raw evidence
includes full-system component accounting, latency/throughput/energy/power/error
distributions, calibration duration, environment, versions, and output
checksums. The included reference suite measures host wall-clock time but tags
photonic execution as simulated and power/energy as estimated.

CUDA, lab, and accelerator adapters implement the versioned JSON driver
protocol. Physical runs use the manual self-hosted `Manual physical hardware
benchmark` workflow and cannot become noisy required pull-request checks.
`benchmark-claims` refuses mutable, simulated, estimated, vendor-specified,
inaccurate, uncalibrated, or non-accelerating evidence. See AEP-0019 and
`awen-spec/specs/hardware-benchmarking.md`.

## Migrate legacy mixed Photonic IR V5

```bash
cargo run --manifest-path awen-runtime/Cargo.toml --bin awenctl -- \
  migrate-photonic-v5 legacy-v5.json \
  --output migration-report.json
```

New execution does not accept the mixed V5 string operation space. Classical
programs use calibrated precision/noise/transfer contracts. Quantum programs
use explicit Fock or Gaussian CV state, gates, measurement, shots, seed,
feed-forward, coherence, statistical correctness, and replay identity. Only
typed measurement-readout and classical-control operations cross the boundary.
The migrator classifies allowlisted prefixed legacy operations, preserves a
machine-readable report, and rejects ambiguous or unknown strings without
inventing semantics. See AEP-0020 and
`awen-spec/specs/photonic-dialect-separation.md`.

## Status and evidence

The canonical required check is `AWEN required quality gate`. Public performance claims must be generated from verified immutable end-to-end artifacts that include host transfer, memory, scheduling, reconfiguration, lasers, DAC/ADC, calibration, digital post-processing, and support power. The repository currently ships no measured physical-accelerator artifact and makes no validated hardware-acceleration claim.

AWEN 0.1.0 is a simulator-only software release: its binaries, wheels and
AWEN-Mini checkpoint are attached to the GitHub Release built by
`.github/workflows/release.yml`, with checksums and build-provenance
attestations. It is not a hardware product and makes no hardware-performance
claim. The evidence for 0.1.0 is in `docs/EVIDENCE.md`, exact capability
classifications are in `docs/IMPLEMENTATION-STATUS.md` and
`docs/DIRECTIVE_TRACKER.md`, and release criteria are in `docs/RELEASING.md`. Project decisions and reporting paths are defined by
`GOVERNANCE.md`, `CONTRIBUTING.md`, `MAINTAINERS.md`, and `SECURITY.md`.
