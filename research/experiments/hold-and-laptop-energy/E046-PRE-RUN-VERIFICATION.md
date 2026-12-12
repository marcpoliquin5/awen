# E-046 final verification before the full grid

2026-12-11 ET, after E-045's 36-trial GPU capture completed and before any
corrected-baseline grid execution:

- Locked Python 3.12 CPU environment, filelock 4.5.0, `pip check` passed.
- Normal package tests: `awen-models/tests research/tests scripts/tests`:
  **615 passed, 27 conditional skips**, 74.45 seconds. Includes the corrected-source
  dimensional anchor, installed-wheel import outside a checkout, source-data tests,
  and within/across-window telemetry counter checks. No registered heater grid is
  executed by these synthetic tests.
- Tested source checkout: `7bb0ac36040f40ad0a66e16a1be425d0b6fde41e`.
- E-046 registration was publicly committed as `d83afe0` before its implementation;
  data correction #334 passed the full required gate and merged as `d0ad8b8`.
- The original E-044 record and the full E-045 raw record remain preserved.

This final pre-run record is committed after the normal package tests. It closes
the previously disclosed development-order deviation: the first driver checkpoint
preceded a successful host pytest run because the host lacks Torch. All synthetic
and normal package checks above passed before this final commit and before any
full E-046 outcome. No protocol, input, equation or prediction changed.
