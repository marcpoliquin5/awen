# Registration checklist

- [ ] E-number and D-number are the next free ones on current `main` (not from memory).
- [ ] One question; every term a reviewer could dispute is defined.
- [ ] Disclosure lists results already seen and everything computed while writing (hashing only, or the algebra).
- [ ] Every device value used is already in `hardware_assumptions.yaml` with a source; no new value is introduced
      in the same PR as its first use.
- [ ] Inputs pinned from committed blobs with `pin_inputs.py`; base commit recorded.
- [ ] Predictions are falsifiable and numeric where possible.
- [ ] Verdict rule is mechanical and includes an anchor to a stored result where setups overlap.
- [ ] Seeds >= 3 for stochastic runs; deterministic runs say so.
- [ ] Evidence level stated for each figure; no savings, speedup, crossover or hardware claim.
- [ ] No electronic baseline unless a measured, sourced one is in the assumption set.
- [ ] Limitations and follow-ups written before the run.
- [ ] `EXPERIMENTS.md` row (status registered) + dated bottom line; `DECISIONS.md` entry with rejected
      alternatives and "Reversible: a new registration."
- [ ] No driver code for the experiment in the registration PR (only in the run PR, tested on synthetic inputs).
- [ ] The noise contract is named: `default_contract()` (labelled optimistic, thermal noise about 7x below E-047,
      D-064) or `sourced_contract()` / `with_noise_mapping`.
- [ ] Decisions reserved for Marc are listed in the PR body, not made.
- [ ] Ideas marked patent-worthy were raised with Marc before pushing (public repo = public disclosure).
