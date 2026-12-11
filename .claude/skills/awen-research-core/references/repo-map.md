# AWEN repo map (as of main 930a967, 2026-12-10)

Repo: `github.com/marcpoliquin5/awen` (public, MIT). Owner and decision-maker: Marc. Simulator-only.

## Top level

| Path | What it is |
| --- | --- |
| `STATUS.md` | current phase, truth table (capability, level, evidence), gap list vs Master Prompt v2, blockers, next 3 tasks |
| `EXPERIMENTS.md` | index of every experiment (E-001...), with command, seeds, status, result link; session log lines at the bottom |
| `DECISIONS.md` | D-001... decisions: who decided (Marc vs agent pending ratification), rationale, rejected alternatives |
| `docs/EVIDENCE.md` | how 0.1.0 was checked: commands, test counts, measured vs simulated vs blocked |
| `docs/RESEARCH_PIPELINE.md` | 7 stages: ledger -> hypothesis -> baseline check -> prototype -> measured study -> integration -> hardware validation |
| `docs/ROADMAP.md` | milestones M0-M19 with CI acceptance tests |
| `docs/sessions/` | one report per agent session since 2026-10-18 |
| `docs/history/` | archived STATUS sections (merge chains, per-experiment detail) |
| `research/` | kept separate from core (`awen-*` never imports it): `experiments/<slug>/PREREGISTRATION.md`, `frontier-physics/H1-H3` (Casimir, toroidal/fractal optics, information capacity), `ledger/` (schema + importer; Marc's 72-paper ledger is still missing), `reference/agent-sourced.json` (15 Crossref-checked directions) |
| `awen-spec/` | `hardware_assumptions.yaml` (every device value with source; nulls = unsourced), `hardcoded_device_defaults.yaml` (236 inventoried literals, CI-checked by `scripts/hardcoded_defaults.py --check`), `aeps/` (AEP-0001...0024 design proposals: noise contracts AEP-0022, cost model AEP-0013, virtual ISA AEP-0024), `specs/`, `schemas/` |

## Packages

| Package | Language | Role | Level |
| --- | --- | --- | --- |
| `awen-compiler` | Rust | tensor IR -> photonic GEMM plan, tiling, calibration-aware compile, noise model `src/noise.rs`, ops, awenBLAS (25 kernels), virtual ISA `src/isa`, `assumptions` loader | L1 / L2 (virtual ISA) |
| `awen-runtime` | Rust | runtime, HAL, scheduler, streams, fallback, replay, profiler, C ABI, `awenctl` | L1 |
| `awen-native` | Rust/PyO3 | Python binding | L1 |
| `awen-mlir` | C++/MLIR | StableHLO GEMM lowering, `awen-opt`, `awen-compile` | L1 |
| `awen-models` | Python | AWEN-Mini (1.0M-param char LM), photon training, energy accounting, experiment drivers (`awen_models/*.py`), `awen/` torch.compile capability/conversions drivers, results in `awen-models/results/` | L0-L1 |
| `awen-ecosystem` | Python | `awen_py` SDK, PyTorch PrivateUse1 device, `torch.compile(backend=awen)`, JAX `dot_general` path | L1 |
| `awen-physics` | Python | TMM, S-matrix, rings, 1-D FDTD, BPM, SHG, adjoint, slab modes, Clements; validation notebooks | L0 |
| `awen-qphotonic` | Python | Fock, boson sampling, Gaussian, kernel (no advantage claimed) | L0/L1 |
| `awen-systems` | Python | memory and fabric models | L1 (modeled) |
| `awen-lab` | Python | Lab Agent, simulation only, refuses hardware actions | L1 |
| `awen-studio` | Python + web | local app wrapping the simulators | L1 |

## Experiment drivers (run from `awen-models/`, CPU)

- Conversions per token (E-024): `python -m awen.conversions_curve --out results/conversions-per-token/results.json`
- Energy accounting (E-025...E-036): `python -m awen_models.energy_accounting --registration e0NN --counts results/conversions-per-token/results.json --out results/<dir>/results.json`
- Energy per MAC (E-037): `python -m awen_models.energy_per_mac --registration e037 ...`
- Accuracy axis (E-038): `python -m awen_models.accuracy_energy_mac --registration e038 ...`
- Sim-to-real (E-022): `python -m awen_models.sim2real --seeds 1 2 3`; recalibration (E-023): `python -m awen_models.recalibration`; time axis (E-039): `python -m awen_models.recalibration_time_axis`
- Capability reports: `python -m awen.capability`, `python -m awen.compile_capability`, `python -m awen.compile_llama [--arch qwen3]`
- E-040 (registered, not run; engine not written): `python -m awen_models.width_scaling --registration e040 --out results/energy-per-mac-width/results.json`

Energy-term to count mapping in `awen_models/energy_accounting.py`:
per `dac_input` conversion: dac_input, modulator (or laser), thermal_stabilization, control_electronics;
per `dac_weight`: dac_weight, weight_hold; per `adc`: adc, optical_detection_floor;
host transfer: (dac_input + dac_weight + adc codes) x bytes/code x J/byte; memory movement: placements
`weights_streamed` (input+weight elements) and `weights_resident` (input only) plus adc, x bytes x 8 x J/bit.

## Tests and gate

- Required check: GitHub workflow "AWEN Required Quality Gate" (`.github/workflows/observability-quality-gate.yml`): repo policy, JSON schemas, Rust tests (pinned 1.99.1; MSRV 1.88 `cargo +1.88.0 check --locked`), clippy, rustfmt, `cargo audit` on the three lockfiles, `cargo deny`, Python suites, MLIR ctest, fresh-clone install, examples on CPU, gitleaks, SBOM.
- Python suites: `python -m pytest <package>/tests -q`; on Windows set `PYTHONUTF8=1` (cp1252 decode errors otherwise).
- Rust: `cargo test --manifest-path awen-compiler/Cargo.toml --all-features`. Windows needs MSVC Build Tools (link.exe); Git Bash's `/usr/bin/link` shadows it, so run cargo from PowerShell.
- Red gate from a new RustSec advisory: lockfile-only bump in all three crates, e.g. `cargo update --manifest-path awen-compiler/Cargo.toml -p serde_json --precise 1.0.157` (PR #311 pattern).

## Conventions

- One PR per change, issue/registration-linked; agent self-merge only after the required gate is green (D-002).
- Branch prefixes seen: `research/`, `fix/`, `awen/`, `integration/`, `perf/`, `dependabot/`. The automation prompt proposes `lane-<N>/`.
- Commit/PR text states evidence level and source labels; never "faster", "saves", "efficient" without a measured comparison.
- Large repo (~1 GB): clone with `git clone --filter=blob:none -c core.longpaths=true`.
- Pinned-input hashes: `git show HEAD:<path> | sha256sum` (working-tree files may have CRLF on Windows).

## Automation lanes

Automated agents may work in lanes L1-L7 (CI health, E-040 engine, sourcing, conversion-minimizing compiler pass,
models under noise, optical Fourier layer, scribe); `awen-claims-audit` reviews their output against those lanes.
