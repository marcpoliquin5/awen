# AWEN-Photon system energy per lowered MAC versus model width, core size and reuse (E-040): pre-registration

Registered 2026-12-09 (commit of this file) under AWEN Master Prompt v2. Status: **registered, not run.**
A change after the run starts is a new registration with its own date, and the change and its reason go in this file.

## Question

E-037 (#274) and E-038 (#278) stored system energy per lowered MAC for graphs of hidden width 64 (tiny Llama and
Qwen3) and for AWEN-Mini. Hidden width 64 is the worst case for amortizing conversions over MACs. Under the
same accounting (`awen.energy-per-token-accounting.v12`, `scenario_envelope_v1`, the same 11 terms and the same
published points), how does system energy per lowered MAC change with:

1. model width (hidden size 64 to 8192),
2. the photonic core's accumulation length `tile_k` (16 to 1024), and
3. weight reuse (positions per compiled call `P`, 1 to 2048),

and which count class (input side, weight side or readout side) dominates as width grows? The class is set by
where each term is charged, listed under Definitions.

## Why this question (disclosure of motivation)

Marc asked for this experiment on 2026-12-09 after an outside audit of the repository. The audit argued that
photonic energy per MAC should improve with width, because conversions scale with vector length while MACs scale
with matrix area. Reading the simulator counting rule (E-024) while writing this file showed that this holds for
the input-DAC and weight-DAC terms. It does not hold for the ADC readout under the simulator's rule. Every tile's
partial sum is read out and accumulated on the host, so ADC reads per MAC tend to `1 / tile_k`, not `1 / width`.
The experiment is designed so that it can show either outcome. It also adds one labelled alternative readout rule, so
the readout limit can be seen next to a hypothetical device that does not have it.

## Disclosure

- E-024 counts, E-036 envelopes, E-037 and E-038 per-MAC figures were seen before this registration.
- While writing this file the agent derived the per-MAC count ratios below by algebra from
  `awen.conversions_curve.expected_counts`. It hashed the three pinned inputs from the committed blobs
  (`git show HEAD:<path> | sha256sum`). It computed no energy figure, ran no capture and wrote no code for E-040.
  The module `awen_models.width_scaling` does not exist yet. It is written in the run PR, and before the run it is
  exercised only in unit tests on synthetic inputs.
- No new device points and no new terms. The per-event energies are exactly the E-036 published points in the
  pinned assumption set.
- The bounds are sums of labelled published points within one transmitter model. They are not one physical
  device, not a measured energy and not a speedup or savings figure.
- **No electronic baseline is compared, and no crossover width is reported.** The assumption set has no sourced,
  measured electronic energy per MAC; vendor datasheet throughput and TDP figures are not accepted (README,
  benchmark-claims rule). A crossover needs a sourced electronic reference added to the assumption set first. That
  changes the pinned assumption-set hash, so the crossover is a separate later registration, not a change to this one.
- There is no accuracy axis. Longer analog accumulation (`tile_k`) and wider dot products change noise, dynamic
  range and effective bits. Those effects are not modeled here, and every figure is energy only. An accuracy
  companion is later work (see Limitations).

## Definitions

Model family `llama-width` (closed form only, except for the capture check): the E-020 tiny Llama shape scaled with
width `d`. `hidden_size = d`, `intermediate_size = 2d`, `head_dim = 16`, `num_attention_heads = d / 16`,
`num_key_value_heads = d / 32`, `num_hidden_layers = 2`, `vocab_size = 256`, untied output head. At `d = 64` this is
exactly `awen.compile_llama.TINY_LLAMA`. Lowered projections per layer, as `(inner, outputs)`:
`(d, d), (d, d/2), (d, d/2), (d, d), (d, 2d), (d, 2d), (2d, d)`, plus the head `(d, 256)`. These are the projections
`awen.conversions_curve.projections` returns for that config. Attention cores, norms and embeddings stay on the host
and are not counted, as in E-024.

Counts per compiled call over `P` positions (prefill, no KV cache), summed over lowered projections:

- input DAC conversions: `P * inner`. Charged: modulator, input DAC, laser, thermal stabilization, control electronics.
- weight DAC conversions: `inner * outputs`, once per call. Charged: weight DAC and weight hold.
- ADC reads, two labelled rules:
  - `host_partial_sums` (the simulator's rule, E-024): `P * outputs * ceil(inner / tile_k)`.
  - `single_readout` (**hypothetical device rule, not simulated by AWEN**): `P * outputs`, as if every output's
    partial sums were accumulated before one conversion. It is a counting rule only (L0 count). No device is
    claimed to realize it, and its dynamic-range and noise cost is not modeled.
  - Charged to ADC reads: ADC and the optical detection floor.
- Host-transfer bytes: every input DAC code, weight DAC code and ADC read crosses the host boundary once, at 1 and
  2 bytes per code, as in E-028 and E-035. The ADC rule therefore also changes the host-transfer term.
- lowered MACs: `P * inner * outputs`.

Per lowered MAC, for one projection: input DAC `1 / outputs`, weight DAC `1 / P`, ADC `ceil(inner / tile_k) / inner`
(`host_partial_sums`, equal to `1 / tile_k` when `tile_k` divides `inner`) or `1 / inner` (`single_readout`).

Per token means the call total divided by `P`, as in E-024.

## Grid

- `d`: 64, 128, 256, 512, 1024, 2048, 4096, 8192
- `tile_k`: 16, 64, 128, 256, 1024 (values above 128 exceed the bundled `pace_like_128` capability; they are
  hypothetical core sizes, labelled as such in the output)
- `P`: 1, 128, 2048
- ADC rule: `host_partial_sums`, `single_readout`
- Full grid, 240 points, no point dropped. Transmitter models `dml_laser` and `modulator_eo` at every point, as
  in E-036.

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git):

| Input | Path | SHA-256 |
| --- | --- | --- |
| Assumption set | `awen-spec/hardware_assumptions.yaml` | `cbe352199cf219c07457e686c3155e28e35cf3f44ef4912a77b4f5a834a0b8c2` |
| E-024 counts (anchor) | `awen-models/results/conversions-per-token/results.json` | `6cec0563175b6c0b5fb07bb068a7eb06338b19a3a7a3f67dd98f869da8432267` |
| E-036 totals (anchor) | `awen-models/results/energy-per-token-total/results.json` | `0f78b7a14dc76f870c0ea7d4108053034a12abd0d3b81a23fcd57bee7f7b7e4b` |

The command hashes all three and records the hashes. A mismatch is a failure (`inputs`).

## Design

Module `awen_models.width_scaling`, curve `awen.energy-per-mac-width-curve.v1`. Counts come from the closed form.
Per-token terms come from `awen_models.energy_accounting.account` with the E-036 term set and
`scenario_envelope_v1`, called unchanged. The per-MAC division is the E-037 rule. Per point (`d`, `tile_k`, `P`,
ADC rule):

- per-token counts, lowered MACs per token, and conversions per MAC split into input, weight and readout ratios
- per transmitter: `min_J_per_mac`, `max_J_per_mac`, `n_scenarios`, min/max picks
- per transmitter and envelope end: the share of energy per MAC charged to each count class (input side, weight
  side, readout side, host transfer split by the class of the code it carries)
- optical detection floor per MAC at effective bits 4, 6, 8, labelled optics only

Per (`tile_k`, `P`, ADC rule, transmitter, envelope end), the **width asymptote**: the limit of energy per MAC as `d`
grows with the family's shape ratios fixed. Under `host_partial_sums` this is the weight-side energy per conversion
divided by `P`, plus the readout-side energy per read divided by `tile_k`. Under `single_readout` it is the weight-side
term only. Each asymptote is computed from the same per-event picks as the envelope end it belongs to, and is stored
with the ratio of the `d = 8192` value to it.

**Capture cross-check** (needs `awen_native`): for `d` in {64, 128, 256}, `tile_k` in {16, 64} and `P` in {1, 32},
build the `llama-width` model with seeded random weights (init seed 0, built locally, nothing downloaded). Run it
once through `torch.compile(backend=awen)` under the ideal contract, as `awen.conversions_curve.point` does. Its
report counts must equal the `host_partial_sums` closed form exactly. That is 12 captures.

Command (from `awen-models/`, CPU):

    python -m awen_models.width_scaling --registration e040 --out results/energy-per-mac-width/results.json

Output stored with its SHA-256, commit and environment.

## Registered prediction (reported as run, kept or not kept)

**P1 (width saturates under the simulator rule).** Under `host_partial_sums`, at every `tile_k` and `P` and for both
transmitters and both envelope ends, the `d = 8192` energy per MAC lies within 10% above its width asymptote. So
past some width, a wider model does not lower energy per MAC; only a longer accumulation (`tile_k`) or more reuse
(`P`) does. Not kept if any such point is more than 10% above its asymptote. Each case is reported with its ratio.

P1 is a prediction about the accounting's structure, not about a device. Kept or not, the verdict below is
unaffected.

## Verdict rule

**Pass** when all of this holds:

- the three input SHA-256s equal the pins
- all 240 points are present with 0 of 11 terms not sourced
- at every point, for both transmitters, `0 < min_J_per_mac <= max_J_per_mac` (finite) and `n_scenarios >= 1`
- per-MAC bounds times lowered MACs per token recompute the per-token bounds (relative tolerance 1e-12)
- count-class shares sum to 1 (absolute tolerance 1e-9)
- every width asymptote recomputes from its picks
- the largest detection floor per MAC does not exceed either `max_J_per_mac`
- **anchor:** at `d = 64`, `host_partial_sums`, and the six (`tile_k`, `P`) pairs shared with E-024 (`tile_k` 16, 64,
  128; `P` 1, 128), per-token counts equal the stored E-024 counts exactly, and per-token envelopes equal the stored
  E-036 envelopes (relative tolerance 1e-12)
- all 12 capture cross-check counts equal the closed form

Otherwise **fail**, with the failures listed.

Figures are L1 counts (L0 for `single_readout`) times labelled published points. No speedup, savings, crossover or
hardware claim follows. This PR registers only; it does not run E-040.

## Clarifications before the run (2026-12-10)

Recorded with the engine (`awen_models.width_scaling`) before any registered figure was computed. They fill gaps
in the text above. They do not change the grid, the inputs, the prediction or the verdict rule.

- **C1, memory movement class.** The Definitions list where host transfer is charged, but not memory movement
  (an E-036 term). The engine splits it the way host transfer is split, by the class of the element it moves under
  the envelope end's picked placement. Input elements go to the input side. Weight elements go to the weight side
  (only under `weights_streamed`). ADC writes go to the readout side. The split changes only the class shares, not
  any envelope.
- **C2, asymptote picks.** Each width asymptote uses the per-event picks of its envelope end at the largest width
  (`d = 8192`). The output records whether those picks are identical at every `d` in the series.
- **C3, capture builder.** `awen.compile_llama.build` and `tiny_model` take an optional `overrides` config
  (default unchanged) so that the capture cross-check can build the `llama-width` family.
- **C4, core-size label.** The `tile_k` label reads `matrix_core.k` from
  `awen-compiler/capabilities/pace_like_128.json` instead of a literal.

## Limitations (stated before the run)

- Energy only, no accuracy, latency or area. A longer `tile_k` accumulates more analog terms before readout, and
  `single_readout` needs dynamic range the published ADC points may not have.
- The published DAC and ADC points are fixed designs at their own resolution and rate. They do not scale with
  `tile_k`, width or contract bits.
- The weight DAC rule programs every weight once per call regardless of core size. The number of physical cores,
  reprogramming passes and their time are not modeled.
- Prefill only, no KV cache. Decode (`P = 1` per step with resident weights) is approximated only by the `P = 1`
  column.
- The family keeps the E-020 shape ratios (MLP 2d, GQA ratio 2, 2 layers, vocab 256). Other ratios move the
  input-side share but not the readout limit.

Planned follow-ups, each its own registration: (a) a sourced, measured electronic reference energy per MAC in the
assumption set (data PR), then the crossover registration; (b) an accuracy companion: effective bits and NLL versus
`tile_k` under a sourced noise contract.
