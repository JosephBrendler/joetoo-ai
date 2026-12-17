# 0.1.4 — M01/M03 implementation checkpoint evidence

Date: December 14, 2026 (EST). This records maintainer-reported evidence
from the implementation checkpoint, not a new native acceptance.

## Identity and scope

Branch `task/joetoo-kwin-v1-0.1.4-maintenance`; opening commit
`dfdf6e7b7c47119880b46eaea953785815b3ac76`; signed published checkpoint
`1f8743149e04394f4c28af014b05724ef1292eb6`.
The commit message refers to M01 and M02; the implementation actually covers
M01 and M03. The signed commit is retained without rewriting history.

M01 separates structured qdbus6 stdout and diagnostic stderr, validates
request IDs, retains diagnostics and stops on failed or malformed submissions;
no implicit resubmission or changed identity authorization. M03 permits an
inclusive one-logical-pixel absolute difference in each requested geometry
component, preserves observations and exact identity/desktop/sticky checks,
and rejects invalid geometry. Resident JavaScript was not changed.

## Reported qualification of checkpoint

| Check | Reported result |
| --- | --- |
| Complete Python suite | 1282 passed (187.093 s) |
| Complete JavaScript suite | 180 passed |
| Focused Python subset | 192 passed |
| Supplemental XDG fixture subset | 10 passed |
| Broker Pylint after maintainer formatting correction | 10.00/10 |
| Subsequent production Pylint, validator 1.0.28 | 18/18 files, each 10.00/10 |

Focused tests are subsets, not additive totals. The complete suite preceded
the final formatting-only correction; renewed integrated regression is pending.
The earlier contextual ShellCheck pass is not reliable because the old wrapper
omitted `--check-sourced`; see [renewed lint evidence](shellcheck-remediation-evidence-2026-12-14.md).
No previous Python or JS regression outcome is invalidated by that specific
ShellCheck reporting defect. The separate validator exit-status defect means
individual reported results, not aggregate success alone, are evidence.

## Remaining gates

Renewed shell lint and regression on the remediation candidate; M02
read-only investigation of launch-terminal descriptor inheritance and Qt output
messages; native M01/M03 and combined regression; administrative review and
release/installed acceptance. M04 remains deferred to V2. No production
0.1.4 release or native acceptance is claimed here.

## Subsequent disposition — December 15, 2026 (EST)

The pending development gates above were subsequently qualified on gmki91;
see [native corrective acceptance](native-corrective-acceptance-evidence-2026-12-15.md)
for actual M02 v3, M01/M02/M03 native results and presentation regression,
and [M05 evidence](m05-resource-advisory-evidence-2026-12-15.md) for the final
1310 Python/180 JS baseline. Earlier observations and limitations remain
historical; cross-platform and installed 0.1.4 acceptance remain pending.
