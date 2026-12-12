# E-047: noise-model mapping rules from stored device values (L0)

Registered run of [the preregistration](../../../research/experiments/noise-mapping-rules/PREREGISTRATION.md)
(D-059, PR #342, merged 2026-12-11 22:54 UTC). Every input was read with `git show a74ddc9:<path>`, the pinned
commit, so later edits on `main` do not affect the result.

Run on 2026-12-11 after the registration merged, on Windows 11, CPU, Python 3.12.10, PyYAML 6.0.4, from commit
`aa776b3`. Command, from `awen-models/`:

```bash
python -m awen_models.noise_mapping --registration e047 --out results/noise-mapping/results.json
```

**Disclosure.** Before the registration merged, the driver was executed once on the pinned inputs (stdout
only, nothing stored) while it was being written; that is earlier than the register-before-run order the
repository uses. Its numbers equal the hand algebra already disclosed in the preregistration and this run.

## Registered verdict: pass

- The six input SHA-256s equal the pins.
- All 26 points (R1: 2, R2: 18, R3: 6) and both ENOB checks are present, each naming its assumption paths.
- The six code defaults read from the pinned Rust sources equal the inventory values (100, -35, -20, 5e-5, 2e-5,
  2e-5).
- Both anchors reproduce their closed forms to 1e-9 relative; the independent implementation in
  `tests/test_noise_mapping.py` agrees to 1e-12 relative on synthetic inputs.
- `failures` is empty. A repeated run produced a byte-identical `results.json` (SHA-256 in `SHA256SUMS`).

## Predictions: P1 to P4 kept (disclosed algebra)

| Quantity | Code default | E-047 central value | Range | Prediction |
| --- | --- | --- | --- | --- |
| Receiver thermal noise | 100 electrons | 706.5 electrons at 25 GS/s | 2821 at 1 GS/s | P1 kept |
| Adjacent-output crosstalk (contract, HAL) | -35 dB, -20 dB | -26.73 dB (ER 26.8 dB, N = 64, spread) | -42.43 to -1.83 dB | P2 kept |
| PACE-like shot fraction | 5e-5 | 9.24e-4 (IL 10 dB) | 6.93e-4 at IL 7.5 dB | P3 kept |
| PACE-like thermal fraction | 2e-5 | 2.41e-3 | 1.36e-3 at IL 7.5 dB | P3 kept |
| PACE-like detector (dark) fraction | 2e-5 | 3.31e-6 | 1.86e-6 at IL 7.5 dB | P3 kept |
| Implied ENOB (shot, thermal, dark) | (measured PACE system 7.61 bits) | 7.81 bits at IL 10 dB | 8.57 bits at IL 7.5 dB | P4 kept |

Reading: the thermal-noise default is about 7 times too small, the shot and thermal fractions of the PACE-like
descriptor are about 18 and 120 times too small at the central 10 dB point (14 and 68 times at 7.5 dB), the dark-current fraction is 6 times too large, and the contract
crosstalk default sits at the optimistic end of the extinction-ratio spread. The implied ENOB is within 0.2 bit
of PACE's measured 7.61 bits, so the stored values are mutually consistent at that operating point. These are
L0 estimates from labelled published points of different chips; they are not one device, not measured, and
carry no savings, speedup or hardware claim. No code default is changed by this run.

## Files

- `results.json` (`awen.noise-mapping-rules.v1`): every point with its inputs, the central values, the code and
  inventory defaults, the prediction outcomes, anchors, input hashes and environment.
- `SHA256SUMS`: hashes of the committed files.
