# AWEN experiment ledger (condensed, 2026-12-10)

All L0/L1 on a CPU build box. "pass" = the registered verdict rule held, not "photonics wins".
Full rows: `EXPERIMENTS.md` on main.

## Models and noise

| ID | Question | Outcome |
| --- | --- | --- |
| E-001/002 | 1M-param char model on CPU; int8 | val 1.4795 nats; int8 equal quality |
| E-003/008 | nonlinear FFN variants; efficiency variants (MoE, TT, QAT, sparse, low-rank, recursive) | gated/recursive beat GELU; low-rank worse; 2 seeds only (needs 3) |
| E-004/014/016 | AWEN-Mini on photonic-sim | ideal contract = CPU; default contract degrades badly (NLL 4.17 vs 1.29) |
| E-005 | noise-aware training under shot noise (MNIST MLP) | at 300 photons/MAC: standard 0.357, noise-aware 0.809; 2 seeds |
| E-006/007 | LoRA / KD from SmolLM2-135M | LoRA 3.59 -> 3.35; KD beats CE-only |
| E-009 | photonic quantum kernel vs RBF | no advantage (worse) |
| E-010/011 | optical vs electrical fabric; KV-cache placement | modeled only |
| E-015 | validation notebooks | slab modes, Clements mesh, shot-noise 3.999x photons per bit vs theory 3.999x |
| E-017-021 | torch.compile capability (awen-mini, tiny Llama, tiny Qwen3) | ~92-94% of contraction MACs lowerable; attention cores stay on host |
| E-022 | does E-005 noise-aware advantage transfer to independent noise model B? | **reverses** at the sourced point (ENOB 7.61): -0.09 accuracy. Key open problem |
| E-023 | tolerable random-walk weight drift between recalibrations | budgets 0.05 / 0.1 / 0.05 (normalized units) |
| E-038 | accuracy axis for AWEN-Mini | NLL ideal 1.43, bits8 4.26, bits6 4.60, bits4 7.14 under the UNSOURCED default contract |
| E-039 | recalibration interval in seconds | 0.04 s to 1.78 s, using an input-fiber phase proxy (elmas2025), not on-chip drift |

## Energy accounting chain (E-024 to E-037)

| ID | Added | Outcome |
| --- | --- | --- |
| E-024 | conversion counts per token vs tile (8-128) and positions (1-128) | all 40 points equal the closed form |
| E-025 | 11-term accounting rule | 9 of 11 terms unsourced |
| E-026 | DAC from sedighi2012, palmers2010, kim2016 | per design |
| E-027 | modulator from timurdogan2014 (0.91 / 3.65 fJ) | per basis |
| E-028/029 | host bytes; memory bytes (streamed vs resident) | counts |
| E-030 | HBM2 3.97 pJ/bit (oconnor2017) | streamed 97.6 nJ-3.25 uJ/token |
| E-031 | weight hold harris2014 P_pi*tau, recorded as 66.9 pJ (a 1000x unit error; 66,900 pJ after D-053, #334) | 47 nJ-6.0 uJ/token, source-error notice; corrected grid is E-046 |
| E-032 | laser diamantopoulos2021 0.17/0.34 pJ/bit | 0.19-0.37 nJ/token |
| E-033 | thermal zortman2012 180 fJ/bit | 0.196 nJ/token |
| E-034 | control sun2016 148 fJ/bit | 0.161 nJ/token |
| E-035 | host link li2018 7.5 pJ/bit | 0.18-12.3 uJ/token; 0 of 11 terms unsourced |
| E-036 | scenario_envelope_v1 totals | dml_laser 0.32-26.7 uJ/token (288 scenarios) |
| E-037 | system energy per lowered MAC | 3.6-297 pJ/MAC; optical floor 0.47 aJ-1.05 fJ/MAC |

Takeaway: at tiny-model scale, converters, weight hold, memory and host transfer dominate by 3-6 orders of
magnitude over the light. That gap is AWEN's central research target.

## Run since 2026-12-10 (stored results on main unless noted)

- **E-040** (D-046; engine #313, run in Docker on Linux, CPU): pass, all 240 points and 12 compiler captures; P1 kept
  (d=8192 within 10% of the width asymptote in all 60 cases, max ratio 1.0700); repeat byte-identical.
  `awen-models/results/energy-per-mac-width/`. No electronic baseline yet (MLPerf Inference: Power in draft #331).
- **E-041** (D-047): three-seed MNIST noise-training replication: P1 kept, +46.17 pp primary gain
  (paired t 95% CI [40.41, 51.92] pp). L1 under the illustrative contract, not hardware transfer.
- **E-042 / E-043** (D-048 / D-049): three-seed GPU replications of E-003 / E-008: gated +0.09145 nats/char
  (CI [0.07102, 0.11189]); recursive +0.10505 (CI [0.09800, 0.11210]) at 3.699x the baseline MACs. Closes the
  third-seed gap for E-003/E-005/E-008.
- **D-053**: harris2014 P_pi*tau is 66.9 mW*us = 66,900 pJ, not 66.9 pJ. E-031 to E-040 used the wrong
  heater point; their heater terms carry a source-error notice.
- **E-044 / E-045 / E-046** (D-051 / D-052 / D-054): continuous heater hold, laptop GPU telemetry, corrected
  heater grid. Run in PR #336 (not merged when written): E-046 P1/P3 kept, P2 not kept; E-045 GPU energy
  flagged unvalidated (counter vs integrated power disagree).
- **D-055 / D-056** (#337, #338): `design_choice` status for 70 defaults AWEN sets; eight measured sources
  (MZI loss 0.22 dB, GPU launch overhead, PCIe latency, TIA noise, SNSPD values, silicon dn/dT).

## Multiplexing / fractal track (drafts, not on main)

| H | Idea | Verdict |
| --- | --- | --- |
| H1 | butterfly meshes vs Clements | **killed** (loses on Haar; wins only on DFT) |
| H2 | kron3 / tensor-train FFNs | **killed** by the conversions rule |
| H3 | Cantor/Fibonacci stacks | not kept (weak comparator) |
| H4 | Fourier neural operator layers vs dense at matched FLOPs | **kept**: wins on all 3 tasks (CPU). Strongest optical-native lead (a lens does the FFT passively) |

## Open gaps and waiting items

- Unsourced in the default noise contract: total path loss, phase sigma, thermal noise, crosstalk, ADC bits.
- Not in the energy accounting at all: continuous thermo-optic hold power (only per-write P_pi*tau is charged),
  on-package SRAM/accumulator energy, die-to-die link energy. Each would be a data PR plus a registration.
- No verified on-chip phase-shifter drift rate (lead: Chaboyer et al. OE 25(26) 33056 (2017), full text unread).
- 3 seeds needed for E-003/005/008. Reproduce >=3 published photonic results (none yet).
- Waiting on Marc: D-007 to D-012, agent decisions D-018 to D-046, base-model choice (rec. Qwen3-0.6B), PACE
  defaults draft #138, landing H1-H4 drafts, release signing key, P1-7 laptop CUDA run, 72-paper ledger export.
- CI: main was red 2026-12-07 to 2026-12-10 (serde_json RUSTSEC-2026-0649/0650/0659); fixed by #311, merged
  2026-12-10 as `930a967`, gate green.
