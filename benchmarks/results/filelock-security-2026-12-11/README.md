# filelock security refresh - 2026-12-11 ET

Both generated CPython 3.12 Linux lockfiles now pin **filelock 4.5.0**, replacing
4.2.4 with PyPI wheel/sdist hashes. This is the only changed package version.
Both generators apply `requirements/security-overrides.txt` and a package-specific
2026-12-11T00:00:00Z cutoff. A historical opentelemetry-api cutoff correction preserves
its existing 1.45.2 pin rather than silently downgrading it during regeneration.

Validation ran at commit `22b5660ecc8ab121853772d7bc56af26818e7daa`, sequentially in
Linux Docker/WSL 2 environments on Marc's Core Ultra 9 / RTX 5070 Ti laptop.
The CPU lane used Torch 2.14.1+cpu; CUDA used Torch 2.13.0+cu129 and detected the GPU.
Both used Python 3.12.16 and filelock 4.5.0. Exact lock hashes are in `environment.json`.

| Check | CPU | CUDA 12.9 |
| --- | --- | --- |
| Hashed lock install + `pip check` | pass | pass |
| Scripts | 232 pass | 232 pass |
| Framework integrations | 60 pass | 60 pass |
| Models | 300 pass, 16 conditional skips | 300 pass, 16 conditional skips |
| Installed dependency audit | 0 known vulnerabilities | 0 known vulnerabilities |
| Normalized CPU lock audit (71 pins) | 0 known vulnerabilities | 0 known vulnerabilities |
| Normalized CUDA lock audit (90 pins) | 0 known vulnerabilities | 0 known vulnerabilities |

A separate CPU `AWENCTL=/usr/local/bin/awenctl pytest awen-models/tests/test_convert.py`
run passed all four cases, closing its conditional CLI skip. The union is **594 distinct
passing cases**, not a sum of repeated CPU/CUDA runs. CUDA availability and the CPU-only
refusal case cover opposite configurations. Thirteen immutable historical-result replays
and the missing-native error path remain covered by the
[earlier laptop validation](../laptop-validation-2026-12-10/README.md).
The complete laptop correctness inventory is now 838 distinct Python cases (one new
security regression) and the previously recorded 459 Rust tests; Rust code did not change.

The lock audit strips only local version suffixes (`+cpu`, `+cu129`) for advisory lookup
and uses `pip-audit --no-deps --disable-pip` against every exact upstream pin. Installation
still uses the original vendor wheel pins and `--require-hashes`. Installed audits skip
unpublished local AWEN packages and the vendor-suffixed Torch builds; those skip reasons
are preserved. Zero findings describes this advisory snapshot, not a security guarantee.

JUnit, audit JSON, normalized inputs and command exit records are preserved here with
`SHA256SUMS`. The original December 10 audit JSON is unchanged and correctly records the
finding as it existed then. New commits after this validation add documentation/evidence
only; they do not change the tested locks or source.

To reproduce: check out the tested commit, install the appropriate lock with
`python -m pip install --require-hashes -r requirements/<cpu-or-cu129>-py312.txt`, install
local AWEN packages with `--no-deps`, and run the commands in `steps.json`. Use a built
`awenctl` via `AWENCTL` for CLI conversion. CUDA requires an exposed NVIDIA GPU; run CPU
and CUDA model suites sequentially to avoid laptop host-RAM pressure.
