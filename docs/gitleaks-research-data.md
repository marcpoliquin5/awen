# Secret scanning and research-data false positives

The first #336 gate (48870362859) reported 118 `generic-api-key` findings:
116 unquoted `min_J_per_token` JSON numbers and two public tokenizer SHA-256
digests in the E-045 environment record. Every finding was checked against its
committed line. The two hashes match the registered source/checkpoint files;
the numeric findings are energy values, not strings or authentication material.

`.gitleaks.toml` extends all default rules and adds two rule-specific exceptions:

1. An entire JSON line containing only an unquoted numeric `min_J_per_token`
   field, **and** one of the two exact E-044/E-046 result paths.
2. One of the two exact verified public file hashes, **and** the exact E-045
   `environment.json` path.

There is no disabled rule, whole-file exclusion, commit exclusion or general
hash/numeric exclusion. This path/value conjunction also works after a squash
merge changes commit identities. Historical result values and source commits
remain unchanged.

Gitleaks 8.24.3, matching the action, passed the PR's first-parent history scan
with this configuration. Real-binary regression controls also verify that all
five of these still produce findings: an API-key string in an allowed result
file; a string in its numeric field; a different hash in the environment file;
the known hash in an unrelated file; and the same numeric field in an unrelated
file. The two legitimate digests and the allowed bare number do not trigger.
The test creates deterministic fake values at runtime and never uses credentials.

Run `python -m pytest scripts/tests/test_gitleaks_research_config.py -q` with
Gitleaks on PATH. CI can also find the action's `/tmp/gitleaks-8.24.3/gitleaks`.
The actual controls passed using the pinned upstream Docker image
`ghcr.io/gitleaks/gitleaks:v8.24.3`, digest
`sha256:e1b35e12a8c6fa8901f060459cfb6b2fc4c484d3afbe3b029733a3bbfab07055`.
