# AWEN-Photon <short title> (E-0NN): pre-registration

Registered <YYYY-MM-DD> (commit of this file) under AWEN Master Prompt v2. Status: **registered, not run.**
A change after the run starts is a new registration with its own date, and the change and its reason go in this file.

## Question

<What earlier results (E-0xx, #PR) established, and the one question this experiment answers. Numbered
sub-questions only if they are axes of the same grid.>

## Why this question (disclosure of motivation)

<Who asked and when; the reasoning that led here; what outcome the design can show either way.>

## Disclosure

- <Results seen before registration.>
- <Anything computed while writing: algebra only, hashing only. State that no figure was computed and no driver
  code for this experiment was written, or exactly what was.>
- <New device points or terms: none, or the data PR / D-entry that added them.>
- <What the figures are not: not one device, not measured, not a savings or speedup figure.>
- <Comparisons deliberately excluded (e.g. electronic baseline) and why.>

## Definitions

<Model family and shapes; counting rule; where each term is charged; transmitter models; metrics and units;
seeds and data.>

## Grid

<Every axis and value; total number of points.>

## Inputs (pinned)

SHA-256 of the committed blob (line endings as stored in git), base commit `<sha>`:

| Input | Path | SHA-256 |
| --- | --- | --- |
| <name> | `<path>` | `<sha256>` |

The command hashes every input and records the hashes. A mismatch is a failure (`inputs`).

## Design

Command (from `awen-models/`, CPU):

```
python -m awen_models.<module> --registration e0NN --out results/<dir>/results.json
```

<Output schema name (e.g. `awen.<curve>.v1`), what each record contains, cross-checks (e.g. capture vs closed form).>

## Registered prediction (reported as run, kept or not kept)

**P1 (<name>).** <Falsifiable statement with a number.>

## Verdict rule

**Pass** when all of this holds:

- the input SHA-256s equal the pins
- all <N> points are present <with 0 of 11 terms not sourced, if accounting>
- <internal recomputation checks with tolerances>
- **anchor:** <where this grid overlaps a stored result, it reproduces it exactly / within tolerance>

Otherwise **fail**, with the failures listed.

Figures are <L0/L1> <counts / simulated metrics> <times labelled published points>. No speedup, savings,
crossover or hardware claim follows. This PR registers only; it does not run E-0NN.

## Limitations (stated before the run)

- <What is not modeled.>
- <Where the inputs do not scale with the swept variables.>

Planned follow-ups, each its own registration: <(a) ..., (b) ...>
