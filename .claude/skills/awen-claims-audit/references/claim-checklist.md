# Claim checklist

Run each claim through these. Most failures are in 1-4.

## Evidence and sourcing
1. **Level stated and true?** L0 math, L1 simulated, L2 lowerable, L3 measured. Nothing in AWEN is L3. Simulator
   wall-clock is not device speed; MAC counts are not energy or time.
2. **Every number sourced?** Committed result file, or a source in `hardware_assumptions.yaml` with table/figure.
   Source type: measured / vendor / estimate / example. Example and vendor numbers must say so.
3. **Citation real and correctly attributed?** `verify_doi.py <doi>` for metadata; the value must come from the full
   text, not an abstract paraphrase, when it enters the repo.
4. **Arithmetic recomputes?** Re-derive with `energy_budget.py` (photons 4^b, dB -> 10^(dB/10), hold power,
   conversions, radiator/solar). Watch prefixes (aJ vs fJ vs pJ) and per-readout vs per-MAC.

## Energy claims (McMahon 2023 pitfalls; understanding-ai "Reading energy claims critically")
5. **What is counted?** Detected light, laser wall-plug, or system (converters, memory, control, host link, hold)?
   Optics-only figures cannot stand in for system figures.
6. **At what precision?** Compare at the same effective bits (each bit = 4x photons; ADC 2^ENOB).
7. **At what size and reuse?** Per-MAC improves with width and P; check the quoted N, batch and tile match the workload.
8. **Where are the weights?** Reloads and continuous hold power set floors.
9. **Where is the nonlinearity?** Each return to electronics adds a full conversion set.
10. **Which baseline?** Measured electronic system data at the same precision (e.g. MLPerf Inference: Power), never
    vendor TDP / peak FLOPS, never a general CPU.
11. **Point or envelope?** awen reports envelopes per transmitter model (`dml_laser`, `modulator_eo`); a single
    number needs a single sourced device configuration.
12. **Savings / speedup / "beats GPU" wording?** Not allowed without a measured comparison. Rewrite as what was
    computed and at what level.

## Framing
13. **Vision vs result.** Goals worded as goals are fine ("designed to", "aims to"). Present tense + number =
    a result claim and needs evidence.
14. **Negative results acknowledged** where relevant (E-022 reversal; H1/H2 killed).
15. **Third-party claims labelled** (company claim, press report, preprint) rather than restated as fact.
16. **Disclosure risk.** Does the text publicly reveal a potentially patentable idea Marc has not decided on?
    (See photonic-invention-engine `references/venture-and-ip.md`.)

## Common rewrites
- "AWEN is 10x more energy efficient than GPUs" -> "AWEN models system energy per MAC with sourced device values;
  no measured comparison with an electronic accelerator exists yet (planned: MLPerf Power baseline)."
- "fJ per MAC" from the optical floor -> "optical detection floor (optics only): 0.47 aJ-1.05 fJ per MAC; system
  envelope 3.6-297 pJ per lowered MAC (E-037, L1)."
- "runs on photonic hardware" -> "runs on AWEN's photonic simulator (L1); hardware validation needs a partner device."
