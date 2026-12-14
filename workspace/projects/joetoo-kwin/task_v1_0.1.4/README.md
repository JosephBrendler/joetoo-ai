# joetoo-kwin V1 maintenance — 0.1.4 (opened)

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
| M01 structured IPC response contamination | Open; source-supported, workaround verified |
| M02 Qt placeholder-screen diagnostics / routing | Open investigation; defect unproved |
| M03 fractional geometry confirmation | Open; repeated native failure and source mechanism identified |
| M04 multi-output architecture | Deferred to V2 consideration |
| KWin SDK revision mismatch on gmki91 | Resolved by rebuild; freshness warning remains |
| 0.1.4 corrective implementation | Not started |
| Headless regression and native development qualification | Pending |
| Administrative review, PR/merge, official source/ebuild and installed acceptance | Pending |

The accepted source remains 0.1.3; no 0.1.4 release or fleet deployment is
claimed. Existing 0.1.3 acceptance is not revoked. The original Step 1.9
remains closed; V2 remains unopened.

## Evidence index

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
Project-level status/navigation should be reconciled with this new task in
the next authorized documentation integration; the archived acceptance is
historical and must not be rewritten.
