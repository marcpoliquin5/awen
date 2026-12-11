# Session 2026-12-11 ET: dependency security and Phase 2 replication

Marc requested the filelock fix in both lockfiles, affected retesting, a green merge
of #315, and continued feasible Phase 2 work on the laptop.

#315 merged as `002bf4a` after required gate 48725587158 passed at exact head `7b85085`.
A follow-up GitHub Dependabot query confirmed all 60 filelock alerts across the two
lockfiles are marked `fixed`.
Both locks now use filelock 4.5.0 with distribution hashes and reproducible generator
constraints. Other package versions are unchanged. Both hashed installs and audits
pass; the CPU/CUDA reruns cover 594 distinct passing cases, no failures. The historical
December 10 findings are retained. [Security records](../../benchmarks/results/filelock-security-2026-12-11/README.md).

E-041 registration #316 merged as `d255cda` after gate 48727683928 passed at `41e4793`.
E-041 was preregistered in a separate commit/PR before training and completed on the
CPU: nine networks, 72 noisy and nine ideal accuracies, mechanical pass, P1 kept.
The same-model primary mean gain is 46.17 pp (paired t 95% interval [40.41, 51.92] pp).
The ideal-accuracy tradeoff and E-022's transfer reversal remain explicit.
[Results, pins and limits](../../awen-models/results/photon-three-seed/README.md).

E-042 / E-043 were preregistered publicly at `f733345` before their implementation
and full runs at `5fff49c`. All 12 nonlinear and 30 efficiency GPU runs completed
1,500 updates per network (63,000 total), both mechanical pass / P1 kept. Gated primary
loss gain is 0.09145 nats/char (paired t 95% CI [0.07102, 0.11189]); recursive primary
gain is 0.10505 [0.09800, 0.11210], with 3.699x baseline MAC count. Low-rank and other
unfavorable variants remain visible; CUDA attention nondeterminism warnings are retained.
The CPU defaults, device-physics values and historical results are unchanged.
[Nonlinear](../../awen-models/results/nonlinear-three-seed-cuda/README.md) /
[efficiency](../../awen-models/results/efficiency-three-seed-cuda/README.md) results.

This closes the historical E-003/E-005/E-008 three-seed gaps: 51 full training runs
across the three registered replications. Completed test containers were stopped
intentionally after their commands exited successfully; Docker remains available.

Still missing: a chosen pretrained model and domain
evaluation, sourced/calibrated device-noise values, photonic hardware, continuous
heater hold-power accounting, a measured system-energy baseline and three published
photonic-result reproductions. Passing these software checks does not complete Phase 2.
