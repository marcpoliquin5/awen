---
name: awen-preregister
description: Designs and registers a new AWEN experiment the way the repo requires - a PREREGISTRATION.md with question, motivation disclosure, definitions, grid, inputs pinned by SHA-256, registered predictions, verdict rule and limitations, plus the EXPERIMENTS.md row and DECISIONS.md entry - committed before any result exists. Use this skill whenever someone wants to test a hypothesis in awen, run a new E-0xx experiment, turn an idea card into an experiment, add a sourced device value and use it, register a follow-up (crossover, accuracy companion, third seed), or asks "how do we prove this" for photonic AI work, even if they say "just run it" - in awen, registering comes first.
---

# Registering an AWEN experiment

AWEN's credibility rests on one habit: the question, the rule for judging the answer and the exact inputs are
committed **before** anything is computed. That is what lets a reviewer trust a pass, and it is why negative
results (E-022, H1, H2) count as findings rather than embarrassments. This skill produces a registration PR that
matches the existing ones (E-022 to E-040) so it can merge without rework.

Load context first from `awen-research-core` (`references/experiment-ledger.md` for the next free E-number and
related experiments; `references/repo-map.md` for drivers and paths). Check `EXPERIMENTS.md` and `DECISIONS.md`
on `main` for the latest E-number and D-number; never reuse one.

## Steps

1. **Pin down the question.** One question, answerable by a computation awen can do (counts, accounting,
   simulation, training). If it needs a value that is not in `hardware_assumptions.yaml`, the first PR is a
   data-only PR adding that sourced value (its own D-entry); the experiment that uses it is a separate
   registration. Ask Marc only for decisions reserved to him (base model, downloads, changing defaults, spending).
2. **Write the disclosure honestly.** What results the author has already seen, any algebra done while writing,
   what was computed (nothing beyond hashing) and why the question was chosen. Say who asked for it.
3. **Define everything a reader could dispute**: model family and shapes, counting rule, which terms are charged
   where, transmitter models, seeds, metrics, units.
4. **Grid**: list every point; give the total count.
5. **Pin inputs** with `scripts/pin_inputs.py` (hashes the committed blobs, not the working tree - on Windows
   autocrlf makes working-tree hashes wrong). Record the base commit.
6. **Registered predictions**: falsifiable, with numbers where possible; reported as kept or not kept after the
   run, never edited.
7. **Verdict rule**: mechanical checks (input hashes match, all points present, no unsourced term, internal
   recomputation tolerances) plus an **anchor** to a previous stored result where the setups overlap. Pass/fail
   is about the experiment being run correctly, not about photonics looking good.
8. **Limitations**, written before the run, and planned follow-ups as their own registrations.
9. **Ledger entries**: a row in `EXPERIMENTS.md` (status `registered`), a dated line at the bottom ("... registered
   E-0NN (D-0NN) without running it"), and a `DECISIONS.md` entry ("Decided by: agent, <date> (registered before
   any run)" or "Marc"), with the rejected alternatives and "Reversible: a new registration."
10. **PR**: branch `research/<slug>-registration`, one commit, title "Register E-0NN: <question> (not run)". The body
    states evidence level, that nothing was run, and what Marc needs to ratify. Commit/push/PR only when the user
    has asked for it.

The run is a **separate later PR** using exactly the registered command; any change after the run starts is a
new dated registration noted in the file.

## Template

Copy `assets/PREREGISTRATION.template.md` to `research/experiments/<slug>/PREREGISTRATION.md` and fill every
section. Keep the house style: plain sentences, numbers with units and sources, "not run" until it is.

## Wording rules
- Evidence level per figure (L0 closed form, L1 simulated). Envelopes are "sums of labelled published points",
  never one device, never savings or speedup.
- No electronic comparison without a sourced, measured baseline already in the assumption set.
- No accuracy claim from an energy experiment, and no energy claim from an accuracy experiment.
- Seeds: at least 3 for anything stochastic.

## Before you finish
Run through the checklist in `references/checklist.md`.
