# E-044: continuous thermo-optic heater accounting - preregistration

Registered 2026-12-11 ET, before implementation or grid execution. Status at
registration: **registered, not run**. Amendments after execution starts require a
new dated registration, retaining every prior outcome.

## Question

How much does explicitly time-dependent continuous heater holding add to E-040's
legacy scenario envelopes, and does width/reuse amortize it under fixed residence
time versus a fixed position-processing rate?

## Source and measurement boundary

Use only the existing `phase_shifter.thermo_optic_power_per_pi` low/typical/high
values from harris2014 in the pinned assumption set. The paper reports P_pi
24.77 +/- 0.43 mW, Table I / Fig. 3(b), and its power/phase fit supports the stated
linear approximation. Re-read the arXiv reprint, especially pages 2 and 4, while
registering: https://arxiv.org/pdf/1410.3616 (doi:10.1364/OE.22.010487).
No new literature value is introduced. Low/high are the existing reported range,
not a confidence interval or independently sampled uncertainty per heater.

Historical `weight_hold` is the paper's 66.9 pJ pi-reconfiguration figure of merit,
not continuous holding. Keep that term and all historical values unchanged; do not
replace the reported product with a recalculation from rounded P_pi / tau. New
residence begins after programming/settling, so its steady holding interval is
separate from the legacy transient. Driver, crosstalk compensation, offsets and
package cooling are not supplied by this heater point.

## Architecture, schedules and grid

This is an explicit **design scenario**, not a mapping to a demonstrated chip:
one independent thermo-optic heater per programmed scalar weight slot, with all
banks resident simultaneously for the model call. There is no bank sharing, no
deduplication across separately counted GEMMs and no fabricated device claimed.
It is not a coherent SVD mesh, which needs a separate topology-specific mapping.

Select the 27 existing E-040 `host_partial_sums` points at d={64,1024,8192},
positions P={1,128,2048}, tile_k={16,64,1024}. For each:

- H = stored `call_counts.dac_weight` heaters, not an invented physical capacity.
- M = stored `lowered_macs_per_token`; total call MACs = P*M.
- Mean held phase f*pi, f in {0,0.5}; a design input, not inferred from weights.
- P_pi corner in {low,typical,high}, from the existing assumption set in mW.
- Four fixed residence times T in {0,1e-6,1e-3,1} seconds. T=0 is a mathematical
  accounting anchor, not a claim of instantaneous computation.
- Six fixed-rate schedules: q in {1e3,1e6,1e9} processed positions/s and duty u in
  {0.1,1}; T=P/(q*u). q/u are hypothetical scenario inputs, not measured throughput
  or an assertion that any large-width implementation is feasible.

27 baselines * 10 schedules * 2 phases * 3 power corners = **1,620 points**, each
retaining both legacy transmitter envelopes. All heaters remain powered during
idle gaps represented by u; programming time is outside T.

P_hold = H*f*P_pi*1e-3 W; E_hold_call = P_hold*T; E_hold_token = E_hold_call/P;
E_hold_MAC = E_hold_call/(P*M). Add the same corner-specific holding contribution
to each legacy min/max bound, with the original picks and exclusions preserved.
Use a new opt-in `residency_hold_v1` output/API. Legacy default accounting and
historical files remain unchanged. Every new total is a heterogeneous component
scenario sum, not a single-device measurement or complete system prediction.

## Predictions

**P1:** At a fixed q,u,f and power corner, E_hold_MAC is invariant across all selected
d/P/tile points within relative 1e-12 (absolute 1e-30 J/MAC). The algebra predicts
cancellation when the pinned count identity H=M holds. Registering this algebra is
not empirical evidence of physical throughput. Under fixed T the term instead
scales as 1/P, exposing the dependence on the residence-time model.

**P2:** At f=0.5, typical P_pi, q=1e6/s and u=1, continuous hold per MAC exceeds the
legacy upper energy/MAC bound for every selected point / transmitter. Report kept
or not kept; this intentionally tests a known missing term under the declared
architecture/rate scenario, not a photonic-vs-electronic comparison.

## Mechanical verdict and anchors

Pass when all fixed-input hashes match; exactly 27 baselines and 1,620 unique points
exist; all units/counts/finite nonnegative energies agree with the equations within
relative 1e-12 / absolute 1e-30 J; and all zero-T or zero-f points reproduce the
legacy transmitter bounds exactly. Recompute every augmented bound independently.
Check H=M and stored call_MAC=P*M; report an explicit failure rather than silently
changing the model if these anchors fail. No new term may be marked measured hardware.

Cross-check one additional topology-specific calculator anchor: the existing
`energy_budget.py hold --mesh-n 128 --shifters-per-mzi 2 --p-pi-mw <typical>`
uses H=128*127 internal shifters (terminal phases excluded). Match its formatted
hold-power result to within 0.1%; it is one unitary, not an SVD GEMM or an E-040 bank.
Also check exact dimensional invariants and zero cases on synthetic inputs before
the full run. Prediction failures do not make an otherwise correct run fail.

## Command, outputs and limits

From the repository root, in the locked CPU environment:

```bash
python -m awen_models.heater_hold --registration e044 --out awen-models/results/continuous-heater-hold
```

Write the new opt-in component/envelopes, equations, source/design labels, pins,
anchors, predictions, environment, plots and a verdict. Run the existing energy
calculator as an independent representative cross-check before publishing numbers.
No simulator wall-clock is used as photonic time. No new defaults, accuracy axis,
electronic comparison, crossover, measured speedup or energy-savings claim.
Physical residency, heater count/topology, phases, achieved rate, duty, offsets,
thermal coupling, programming waveform and calibration remain unmeasured.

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
