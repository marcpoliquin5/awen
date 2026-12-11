# Optional CUDA ablation validation - 2026-12-11 ET

The existing CPU-default nonlinear/efficiency harnesses gained explicit CUDA
placement and synchronized completed-work timing for preregistered E-042/E-043.
Architecture, loss, optimizer, data and schedules are unchanged. E-042's registered
final-checkpoint selection happens after training. Saved GPU record merging retains
the original environment instead of querying or relabeling the merge host.

- The 26 existing nonlinear/efficiency tests passed after the initial device
  extension (source bytes committed at `8eb37d3`), using CPU defaults under cu129.
- All 14 final device/profiling/metadata tests passed at source `5fff49c`: ten
  synthetic CUDA efficiency variants, a CUDA nonlinear end-to-end profile, CPU
  fallback/profiling checks, and merging saved GPU records without querying the current hardware.
- Fifteen new synthetic verdict checks passed (43 research tests on this registration
  branch before E-041's eight tests were integrated). Negative predictions remain
  mechanically valid; missing/duplicate data, NaNs, incorrect parameters, false CPU
  execution and bad summaries are rejected.
- Full registered runs at `5fff49c`: E-042 12/12 networks, E-043 30/30, mechanical
  pass for both, 17 input checks plus corpus/teacher/historical anchors verified.

The suite evidence describes software behavior, not photonic hardware performance.
Synthetic checks are distinct from the full 1,500-update registered runs. CUDA
nondeterminism warnings in the full runs were registered and retained. E-041's
separate CPU MNIST experiment and the prior filelock-validation matrix remain in
their own immutable dated records.

The combined tree at `f6b106a` then passed all 283 research/script cases (51 + 232),
repository policy, all JSON/schema checks, the unchanged device-default inventory
and safe model loading. This includes E-041's eight validator tests and the STATUS
line/link guard. Those commands and outputs are retained as `combined-*` records.

The final installed-wheel model suite at `bc7d867` also passed on Torch 2.14.1+cpu /
filelock 4.5.0: **304 pass, 26 conditional skips, no failures**. This exercises the
unchanged CPU default after the CUDA extension. Its 11 new CUDA-only cases were
executed in the 14-case device run; older CUDA, original-input and missing-native
cases retain the separate coverage documented in the earlier laptop matrix.
`final-cpu-environment.json` fingerprints the actual installed modules.

JUnit and logs are covered by `SHA256SUMS`. Required CI independently retests the
final combined tree before merge; do not substitute these records for that gate.
