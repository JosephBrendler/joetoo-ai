# joetoo-kwin V1 maintenance — 0.1.4 (accepted, closed)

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
| M01 structured IPC | Native gmki91 and regression accepted; exact ID and sanitized snapshot export |
| M02 diagnostic routing | Native gmki91 and regression accepted; M02-D evidence only, no display correction |
| M03 fractional geometry | Native fractional-scale gmki91 accepted; 100%-scale gmki91 Wayland/XWayland and nuthuvia native X11 passed; active regression PASS |
| M04 multi-output architecture | Deferred to V2; unopened |
| M05 resource advisory | Native healthy probe/launch and controlled EMFILE accepted; closure confirmed |
| KWin SDK revision on gmki91 | Rebuilt against 6.7.6-r1; protected executable-freshness WARN remains |
| Static qualification | Validator 1.0.28: prior production Pylint 18/18 at 10.00/10; renewed ShellCheck S01–S06 (74 findings); changed runtime checks PASS including M05 Pylint 10.00/10 |
| Published corrective checkpoints | `1f87431`, `5d62c7c`, `85d0889`, `2a1e556` (M01–M03 presentation acceptance) |
| Corrective development regression (before re-tooling) | 1310 Python/180 JS PASS, M05 working candidate including AST-equivalent formatting correction |
| gmki91 registry at corrective acceptance | 57 present, 0 missing/uncertain, 62 observed; synchronized, recovery ready, 67 successful requests |
| Corrective development documentation checkpoint | Signed/published `dcefbab`; M01–M03/M05 accepted on gmki91 |
| Maintenance runtime re-tooling | F02/T01 signed; integrated 1332 Python/180 JS PASS; native legacy migration and development-to-production switch accepted; 57/57 associations preserved, account 0600 and 100 ms policy |
| Experimental tool/test retirement | Signed/published `486f4a0`; archive parity and 1169 Python/134 JS PASS |
| Active tools stabilization and personal readability review | Signed/published `6d903dd`; four Python tools at 10.00/10, four shell tools PASS; 1179 Python/134 JS PASS |
| OpenRC helper descriptor correction and retirement | Signed/published `078288a` and `70f02f0`; five helper tests retired, independent packaged configuration test retained |
| Current active source regression | 1174 Python (187.272 s)/134 JS (132.975614 ms), all 1308 PASS; exact candidate verified and published at `70f02f0` |
| SK01–SK14 skill improvement/consolidation | Six Markdown files accepted and signed/published `4e3d1cb`; canonical source maintainability skill with compatibility entry point |
| Evidence consolidation | Signed/published `11faea4`; five task documentation files independently verified |
| gmki91 100%-scale Wayland/XWayland | Development checkout at `11faea4`; exact requested frames, XWayland viewer close, 57/57 original associations preserved, 59 successful requests |
| nuthuvia native X11 | Installed 0.1.3-r1 obsolete checkpoint reset PASS; development checkout at `11faea4`; exact Konsole moves/placement, RDP placement, verified native X11 closures, 3 successful requests, no retained registrations or reservations |
| Development native-platform acceptance | Signed/published `dd6648d`; corrective development accepted |
| Curated MANIFEST review | 57 entries retained; actual read-only plan: 13 updates, one creation, 43 unchanged, 116 operations/0 failures |
| Source release preparation | Accepted at signed/pushed `75ba2d1`; corrected `/KWin` example; contextual ShellCheck PASS |
| Curated tarball and overlay | Source `b8b077fb`, overlay `3cc1736c`; published 0.1.4, 59 archive files verified |
| Installed Wayland | gmki91: 57 recovered windows, six fractional moves, verified temporary launch/close, enabled diagnostic parity |
| Installed native X11 | nuthuvia: four exact moves, Konsole and SDL RDP launch/close, zero retained reservations, disabled diagnostic exclusion |
| Technical acceptance and task closure | Accepted by maintainer December 16; archived record; signed closure commit/push and [PR #45](https://github.com/JosephBrendler/joetoo-ai/pull/45) approval/merge into `main` remain maintainer actions |

0.1.4 is the current accepted source release and ebuild, superseding
0.1.3/0.1.3-r1 on the tested hosts. V1 and this maintenance effort are closed;
V2 is not opened. No fleet rollout is claimed. The closure-only documentation
revision does not modify or republish the released tarball or ebuild.

## Evidence index

- [Final production release and installed acceptance](production-release-acceptance-evidence-2026-12-16.md) — published identities, package inspection, native Wayland/X11 results, closure and residual observations.

- [Source release preparation](source-release-preparation-evidence-2026-12-16.md) — curated inventory, actual transfer plan, attribution review, optional D-Bus diagnostic reference and remaining release gates.

- [native platform compatibility evidence](native-platform-compatibility-evidence-2026-12-16.md) — December 16; 100%-scale Wayland/XWayland and native X11 results, obsolete checkpoint recovery, runtime provenance and qualification limits.

- [Maintenance runtime and tool retirement, December 16](maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md) — native selection results, F02/T01, archive rationale and measured retirement acceptance.
- [Maintenance tool stabilization and skill consolidation, December 16](maintenance-tool-stabilization-evidence-2026-12-16.md) — inventory, readability, descriptor correction, final helper retirement, checkpoints and regression progression.

- [Native M01–M03 corrective acceptance](native-corrective-acceptance-evidence-2026-12-15.md) — M02 v3 delivery, native transition and qualification, reporting refinements and final source checkpoint.
- [M05 resource advisory acceptance](m05-resource-advisory-evidence-2026-12-15.md) — resource investigation, verified delivery and final regression, healthy launch and retirement.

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
- [Archived handoff](HANDOFF.md) — final disposition and remaining administrative actions.
- [Archived 0.1.3 task](../task_v1_0.1.3/README.md) and
  [installed acceptance](../task_v1_0.1.3/installed-production-acceptance-evidence-2026-12-12.md)
  — prior baseline and residual observations.
- [Architecture](../../ARCHITECTURE.md#12-version-2-considerations) and
  [V1 development plan](../../DEVELOPMENT_PLAN_V1.md) — established contracts
  and historical development gates.

Original terminal logs and screenshots remain private. Evidence is normalized.
Project-level status/navigation points to this closed archival record.
Earlier acceptance remains historical; no new task is authorized.
