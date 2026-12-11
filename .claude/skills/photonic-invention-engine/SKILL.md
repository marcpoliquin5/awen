---
name: photonic-invention-engine
description: Turns AWEN's physics and evidence into ranked, testable inventions and venture moves for photonic AI hardware/software. Use this skill whenever Marc (or anyone working on awen or photonic computing) asks what to work on next, wants new ideas, inventions, breakthroughs or patents, asks how to beat GPUs or electronics on energy, how to win DARPA/NASA/SBIR funding, how to make photonic AI work in space, how to get unstuck, whether an idea is worth pursuing, or wants a pitch, roadmap pivot or research strategy - even if they just say "what's next" or "how do we make this bigger". It forces bottleneck-first thinking, a broad idea search, a prior-art check, Heilmeier-style scoring and a cheapest decisive experiment, so ambition stays scientifically defensible.
---

# Photonic invention engine

Marc wants AWEN to be inventive and entrepreneurial **and** DARPA-grade: bold ideas that survive a skeptical
program manager. The way to get both is a disciplined funnel: aim at the cost that actually dominates, generate
widely, check what already exists, score honestly, and end every idea with the cheapest experiment that could
kill it. Ideas that skip the funnel are how photonic-computing projects end up with impressive slides and no
system-level win.

Before starting, load the ground truth from the `awen-research-core` skill (its SKILL.md, then
`references/experiment-ledger.md` and `references/physics-and-energy.md`). Use its calculator
(`.claude/skills/awen-research-core/scripts/energy_budget.py` from the repo root) for every number.

## The funnel

### 1. Frame the target
State, in one or two plain sentences: the objective metric (default: system joules per useful MAC at a stated
accuracy and precision; in space also watts per kilogram of panel + radiator), the workload (model, width,
batch/reuse P, precision), and the constraint that matters most (no fab access today; simulator-only evidence).
If the user's question is vague, pick a sensible default and say so rather than stalling.

### 2. Map the bottleneck
Compute the energy budget at the operating point with sourced inputs (`convert`, `width`, `hold`, `laser`).
Rank the terms. For each, note the gap to its physics floor (e.g. optical floor ~aJ/MAC vs converters ~pJ/MAC).
**Inventions aimed at a non-dominant term are low value no matter how clever** - say so explicitly when an idea
targets a minor term. In AWEN's current regime the weight side, readout side, hold power and host/memory
traffic dominate; light is 3-6 orders of magnitude below them.

### 3. Generate broadly
Produce at least 8 candidates before judging any. Use the operators in `references/idea-operators.md`
(amortize, accumulate before converting, stay in the domain, precision where needed, change the substrate,
change the math, exploit the physics, move the boundary, invert the problem, space-specific moves). Spread
candidates across tiers, because AWEN has no fab and software-side inventions can reach evidence fastest:

- **Compiler / runtime** (can reach L1-L2 in awen now)
- **Model co-design** (training and architectures shaped for optics; L1 now)
- **Architecture** (dataflow, accumulation, partitioning; L1 via the cost model)
- **Device / material** (needs partners for L3; L0-L1 via awen-physics and sourced values)
- **System / space / business** (who it serves, deployment, partnerships)

### 4. Check what already exists
For each promising candidate, do a quick prior-art pass before calling it new: search arXiv, Google Scholar,
Google Patents and Crossref (`verify_doi.py` for any DOI you will cite). For a big bet, use the `deep-research`
skill. Classify each: **known** (cite it), **known but unexploited in AWEN** (often the best near-term value),
**apparently new** (only after a search; state what you searched). Never assert novelty from memory.

### 5. Score and cut
Score with `references/scoring.md`: Heilmeier questions, likelihood x impact (Fischbach & Walsh), reachable
evidence level, space leverage, IP/venture value, and explicit kill criteria. Cut ruthlessly; keeping three
strong ideas beats presenting twelve.

### 6. Design the decisive experiment
For each surviving idea: the cheapest experiment that could falsify it, what result would kill it, what result
would justify the next stage, and whether it fits an existing awen driver. When the user wants to proceed, hand
off to the `awen-preregister` skill. Remember awen's rule: register before running.

### 7. Venture angle (when asked, or when an idea is strong)
Who would pay or partner, what the wedge product is, and the IP decision. Read
`references/venture-and-ip.md` - in particular, awen is a public repo, so **pushing an invention to GitHub is a
public disclosure**. Flag patent-worthy ideas to Marc before they are committed, and note this is not legal
advice.

## Output format

Lead with a short answer (the 1-3 ideas you recommend and why), then the cards:

```
### <Idea name>  [tier] [speculative | grounded]
What: one or two plain sentences, no jargon.
Targets: <dominant term> - expected effect: <estimate with inputs and sources, or "not yet estimable: needs X">
Prior art: <known/unexploited/apparently new> - <citations or what was searched>
Why it could work: <physics or evidence>
How it fails: <main risks>
Decisive experiment: <cheapest test, in awen if possible> - kill if <result>; advance if <result>
Evidence reachable now: L0 / L1 / L2 (L3 needs <partner/hardware>)
Space leverage: <how it changes W, kg or radiation exposure in orbit, or "none">
Venture/IP: <who cares; disclose-or-file note if relevant>
Score: likelihood <1-5> x impact <1-5>; Heilmeier gaps: <unanswered questions>
```

End with what you would do this week and which decisions belong to Marc.

## Guardrails that keep it credible

- Separate measured, sourced, estimated and speculative statements in every card.
- No savings or speed claims; give estimates as "estimate under inputs X (sources)", and envelopes over points.
- Respect killed results: H1 (butterfly meshes) and H2 (Kronecker/tensor-train) were killed by awen's own rules;
  a revival must say what is different. E-022 means noise-aware training is not yet a proven win.
- No free-energy, perpetual-motion or unsupported quantum-advantage claims (awen research rule).
- Ambition is fine; misattributed certainty is not. A bold idea labelled speculative with a kill test is exactly
  what a DARPA PM wants to see.
