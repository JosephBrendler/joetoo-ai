# joetoo-kwin V1 maintenance — 0.1.4 (active)

## Approved direction — December 14, 2026 (EST)

The maintainer opened a new bounded maintenance task following accepted
0.1.3 and the packaging-only 0.1.3-r1 revision. Correct two reproducible
or source-supported robustness issues (M01 and M03); investigate M02 only
as warranted by evidence. See [scope and verification](SCOPE.md).
The maintainer retains the current extended-display arrangement and accepts
the V1 zero-origin limitation. Comprehensive multi-output support is a
[V2 consideration](version-2-multi-output-notes.md), not an implementation
requirement of this task.

## Status

| Gate | Disposition |
| --- | --- |
| Prior 0.1.3 development and installed acceptance | Complete; archived |
| Packaging revision 0.1.3-r1 | Released; gmki91 installed checks passed |
| M01 structured IPC response contamination | Implemented at `1f87431`; headless results recorded; native pending |
| M02 Qt placeholder-screen diagnostics / routing | Diagnostic routing confirmed; M02-A/B/C approved, candidate qualification pending; no display correction |
| M03 fractional geometry confirmation | Implemented at `1f87431`; headless results recorded; native pending |
| M04 multi-output architecture | Deferred to V2 consideration |
| KWin SDK revision mismatch on gmki91 | Resolved by rebuild; freshness warning remains |
| M01/M03 corrective implementation | Published checkpoint `1f87431` |
| Production Pylint (validator 1.0.28) | 18/18, all 10.00/10 |
| Renewed ShellCheck | S01–S06 accepted; 74 findings resolved; checkpoint `5d62c7c` |
| Headless regression and native development qualification | 1282 Python/180 JS passed after remediation; M02 regression and native pending |
| Administrative review, PR/merge, official source/ebuild and installed acceptance | Pending |

The accepted source remains 0.1.3; no 0.1.4 release or fleet deployment is
claimed. Existing 0.1.3 acceptance is not revoked. The original Step 1.9
remains closed; V2 remains unopened.

## Evidence index

- [M01/M03 implementation evidence](implementation-acceptance-evidence-2026-12-14.md) — checkpoint and headless results.
- [Renewed ShellCheck evidence](shellcheck-remediation-evidence-2026-12-14.md) — corrected validator, approved docket and accepted results.
- [M02 diagnostic routing evidence](m02-diagnostic-routing-evidence-2026-12-15.md) — findings, approved logging policy and candidate qualification.

- [Opening evidence, December 14](opening-evidence-2026-12-14.md) — packaging
  revision, native observations, locale workaround, fractional failure,
  diagnostics and evidence limits.
- [Scope and acceptance](SCOPE.md) — bounded corrective objectives, guards,
  qualification and release progression.
- [V2 multi-output notes](version-2-multi-output-notes.md) — exploratory
  findings, deferred design questions and current workaround.
- [Active handoff](HANDOFF.md) — dispatcher and next actor.
- [Archived 0.1.3 task](../archive/task_v1_0.1.3/README.md) and
  [installed acceptance](../archive/task_v1_0.1.3/installed-production-acceptance-evidence-2026-12-12.md)
  — prior baseline and residual observations.
- [Architecture](../ARCHITECTURE.md#12-version-2-considerations) and
  [V1 development plan](../DEVELOPMENT_PLAN_V1.md) — established contracts
  and historical development gates.

Original terminal logs and screenshots remain private. Evidence is normalized.
Project-level status/navigation points to this active task; archived
acceptance is historical and must not be rewritten.
