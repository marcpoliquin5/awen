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

Still missing: E-003 / E-008 three-seed extensions, a chosen pretrained model and domain
evaluation, sourced/calibrated device-noise values, photonic hardware, continuous
heater hold-power accounting, a measured system-energy baseline and three published
photonic-result reproductions. Passing these software checks does not complete Phase 2.
