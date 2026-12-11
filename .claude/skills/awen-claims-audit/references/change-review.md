# Change review (PRs, commits, automation runs) and repo health

## Per change
a) **Lane / scope.** Automation lanes: L1 CI and dependency health; L2 E-040 width-scaling engine; L3 sourcing
   measured values into `hardware_assumptions.yaml` (one per PR); L4 conversion-minimizing compiler pass; L5 AI
   models robust under noise; L6 optical Fourier layer from H4; L7 scribe (STATUS, weekly decision digest).
   Flag work outside any lane, new subprojects, websites/marketing, quantum or Casimir work, and mixed-scope PRs
   (one PR spanning several lanes is hard to audit - e.g. #305, 28 files).
b) **Progress.** Does it move energy per useful MAC, accuracy under realistic noise, or evidence quality? Flag
   churn: report-only PRs, duplicates, two open PRs in one lane, reverts, PRs idle > 3 days.
c) **Truth.** New numbers without a read source (citation + table/figure); defaults changed without a registered
   use; data and default changes mixed in one PR; speedup/savings/"beats GPU" claims; results computed before
   registration; preregistration edited after its run started; missing evidence levels; vendor TDP baselines.
d) **Reserved decisions.** Release tags/signing, license, base-model choice and downloads, landing research drafts
   on main, deleting branches, anything "pending Marc" in DECISIONS.md, spending money. Flag if an automation or
   agent decided one.
e) **CI.** If the required gate is red: which step, which advisory/test, and whether a fix PR exists. A
   RustSec failure is fixed lockfile-only across awen-compiler, awen-runtime and awen-native (PR #311 pattern).
f) **Code quality where it matters to truth.** Tests for new public behavior; deterministic seeds; results
   reproducible from the committed command.

## Repo health (fingerprint first)
```
gh api repos/marcpoliquin5/awen/commits/main --jq .sha
gh pr list -R marcpoliquin5/awen --state open --limit 100 --json number,title,headRefName,headRefOid,updatedAt,isDraft
gh run list -R marcpoliquin5/awen --branch main --workflow "AWEN Required Quality Gate" --limit 1 --json conclusion,databaseId,createdAt
gh run view <id> -R marcpoliquin5/awen --log-failed | grep -E "RUSTSEC|error|FAILED"
```
Compare with the last audit's fingerprint if one was saved. Review only what changed. Verdicts:
ON TRACK (progress in lanes, gate green), DRIFTING (off-lane or churn), STALLED (no output for hours/days),
RED CI (required gate failing on main).

## Known state to compare against (2026-12-10)
- Main `930a967` (#311 serde_json fix merged 2026-12-10); required gate green again after being red since 2026-12-07.
- E-040 registration PR #310 waits on Marc (D-046).
- Stale/duplicate PRs: #302, #303 (carried into #305), #210 (superseded), #206 (redundant); October research
  drafts #128 #136 #137 #140 #144 #148 #150 #153 #161; #138 PACE defaults (Marc only); #294 README.
- Automations: no GitHub output since 2026-12-05.
