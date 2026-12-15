# V1 0.1.4 maintenance — active handoff

**Task/authority:** maintainer opened `task_v1_0.1.4` on December 14, 2026
(EST); bounded V1 corrective maintenance. See [scope](SCOPE.md).
Step 1.9 and 0.1.3 remain archived; V2 is unopened.

**Baseline and branch:** accepted source 0.1.3, packaging 0.1.3-r1.
Branch `task/joetoo-kwin-v1-0.1.4-maintenance`, published implementation
checkpoint `1f8743149e04394f4c28af014b05724ef1292eb6` (M01/M03, despite
M02 in its commit message). Verify local working state before application.

**Current authorized action:** implement approved S01–S06 ShellCheck
remediation, new DRAFT remediation skill and active evidence/navigation.
Preserve jq strings/inline comments, caller-supplied variables and archive
permissions. No broad suppressions, unrelated refactors or V2 changes.

**Latest evidence:** M01/M03 implementation and reported headless regression
are recorded in [implementation evidence](implementation-acceptance-evidence-2026-12-14.md).
Installed validator 1.0.28 reveals 74 unique diagnostics in CLI/planning/launch
sources; all dispositions approved; candidate lint and regression acceptance
pending. See [lint evidence](shellcheck-remediation-evidence-2026-12-14.md).
The earlier contextual success is superseded; Python 18/18 at 10.00/10.

**Next actor:** maintainer preflights and reviews consolidated patch, applies
only after successful candidate checks, runs renewed lint and full regression,
and returns exact results for acceptance/evidence. Resolve newly discovered
findings separately. Then resume M02 read-only diagnostic investigation and
native M01/M03 qualification. See [task status](README.md),
[architecture](../ARCHITECTURE.md) and [V2 notes](version-2-multi-output-notes.md).
No host administration, protected-repository writes, commit/push, merge,
publication or fleet rollout is authorized by this handoff.
