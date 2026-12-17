# joetoo-kwin — Version 1 development plan

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

Development-only record, not part of the curated source distribution. The
[architecture](ARCHITECTURE.md) defines the product. The [archived HANDOFF](archive/task_step1.9/HANDOFF.md) records V1 closure; the
[project README](README.md) reports status. Historical gates are retained
from `8d3a2fa`, with Step 1.9 updated to its final merged acceptance.

## Current source delivery status (2026-12-09 EST)

P1–P5 are accepted. Provenance/licensing was signed at `8d3a2fa` and
architecture/development-plan separation at `c718af5`. Final maintainer-run
source transfer passed plan 108/108, apply 268/268, verify 108/108 and
release-check 112/112 (596 operations, zero failures); only `ARCHITECTURE.md`
changed. Replacement `joetoo-kwin-0.1.0.tbz2` has 53 curated files plus two
license files; compression, archive/source and both license-byte comparisons
passed. The previous unpublished archive was retained outside the release tree;
only `ARCHITECTURE.md` differed between extracted archives. The maintainer
accepted the final archive, SHA-256:
`a2638067d3244da24709377ede6c4798fb69b78fde9d442d21a56556bf12dc87`.
Signed upstream commit [`344fbe7d`](https://github.com/JosephBrendler/joetoo-upstream/commit/344fbe7d0a721c6a651a98a1632d1769cd1ad9bf)
was verified locally and its publication confirmed by GitHub ancestry. P6
0.1.0 build/image qualification and actual merges on gmki91 and q552u01
passed in that initial round; native startup qualification was then open. The maintainer approved
the build-info compatibility correction and `-z` administrative checkpoint
archival/reset for 0.1.1.
See [P6 qualification evidence and corrective scope](archive/task_step1.9/step1.9-P6-production-qualification-evidence-2026-12-06.md).
See [consolidated source-release acceptance evidence](archive/task_step1.9/step1.9-source-release-acceptance-evidence-2026-12-06.md).
Corrective development is accepted at signed/published `7fb1257`: both
source corrections, 1,408 headless regressions, and contextual lint passed.
See [Correction B and combined source acceptance evidence](archive/task_step1.9/step1.9-P6-corrective-source-acceptance-evidence-2026-12-07.md).
0.1.1 source/ebuild publication and two-host installed native QA are complete
for this testing round, not final acceptance. Correction A passed; confirmed
obsolete reset failed safely (B2), production native-effect activation (C)
and package BUILD (D) failed, and bounded RDP retention (E) is next.
See [0.1.1 native qualification and corrective-development evidence](archive/task_step1.9/step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).
B2 source acceptance at `cac08d4` and combined B2/C/D/E source acceptance
at `ed02a51549b60b71dbf37bfabd17348a1fbc7f09` are signed/published. Actual contextual lint and
1,248 Python + 180 JS regressions passed. See [0.1.2 corrective source acceptance evidence](archive/task_step1.9/step1.9-P6-0.1.2-corrective-source-acceptance-evidence-2026-12-08.md).
The 0.1.2 source transfer passed 596 operations with zero failures; signed
upstream release `e1c94bf7`, overlay `2497227f` and guidance correction
`28b29337` are published. Installed native qualification passed on gmki91
X11 and q552u01 Wayland/XWayland for A/B2/C/D/E and the nine-window
launch/save/sweep/restore workflow on each host. The maintainer accepted
the documented residual findings on 2026-12-09: fractional geometry
verification false-negative risk, transient startup readiness, KIO diagnostics
and separate SDL registration diagnostic retention. No further V1 corrective
release is required for this acceptance. Fleet deployment remains a separate
maintainer decision.
See [0.1.2 final release and native acceptance evidence](archive/task_step1.9/step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md).
Neither 0.1.0 nor 0.1.1 is accepted for fleet deployment. Final P6 evidence
was signed and pushed at `124b0c4`; administrative closure was signed at
`6f38420`. [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41) at `f1b9d17779efb2466ebf85154eff7ddce158c2bc`
closed Step 1.9 and Version 1 development on December 9, 2026 (EST).
Version 2 development is pending, not opened. No fleet rollout is authorized.

### Maintenance after Version 1 closure

The maintainer may reopen Version 1 for corrective development before Version 2
begins, using a new branch and separately identified development step/task,
not the archived Step 1.9. Once Version 2 begins, corrections may be included
in the authorized Version 2 work or, if urgent, handled separately in a new
Version 1 corrective branch/task and reconciled into Version 2 as appropriate.
See [future development and maintenance](README.md#future-development-and-maintenance)
for the agreed policy. No new development step is opened by this record.

The bounded [archived 0.1.3 maintenance task](archive/task_v1_0.1.3/README.md) completed
candidate implementation, headless regression (1270 Python and 180 JS tests)
and native development qualification on December 11, 2026 (EST), at source
`15f63cfcc717a3bc36f1c6ca7c677af338cdd5e4`. See the task's evidence index for
Plasma lifecycle, generic timing, aggregate managed-close reports, SDL sizing,
`-V`, production-scale Wayland and native X11 qualification and limitations.
Administrative evidence was signed and pushed at `98ae2fd`; the archive
transition and maintenance task merged in [PR #42](https://github.com/JosephBrendler/joetoo-ai/pull/42)
at `362933612e0336ff2f4d489c826497e42b4d08a7`.
Official source `0c8f34c8` and overlay `064efaa4` were published.
Installed qualification on gmki91 and q552u01 Wayland and slim2 native X11
is complete with documented residual observations. The maintainer accepted
0.1.3 as the V1 production baseline on December 12, 2026 (EST), ending native
qualification. See [installed production evidence](archive/task_v1_0.1.3/installed-production-acceptance-evidence-2026-12-12.md).
This does not reopen Step 1.9, authorize fleet rollout or open Version 2.

The maintainer opened [0.1.4 maintenance](archive/task_v1_0.1.4/README.md) on
December 14, 2026 (EST), separate from archived Step 1.9. M01/M02/M03 and M05
corrective development, maintenance tooling and native platform qualification
are accepted. Pre-retirement regression was 1310 Python/180 JS; the final
active baseline after intentional retirement is 1174 Python/134 JS PASS.
Development-native compatibility was accepted at `dd6648d` and source
release preparation plus D-Bus reference correction at `75ba2d1`.
Official source `b8b077fb` and overlay `3cc1736c` publish 0.1.4.
On December 16 the maintainer accepted installed 0.1.4 Wayland on gmki91
(57 preserved managed windows) and native X11 on nuthuvia (no retained
registrations/reservations after launch/close tests). Both diagnostic USE
flag variants passed. See [production release evidence](archive/task_v1_0.1.4/production-release-acceptance-evidence-2026-12-16.md) and
[archived handoff](archive/task_v1_0.1.4/HANDOFF.md).
0.1.4 supersedes 0.1.3/0.1.3-r1 as the active V1 release. V1 and the 0.1.4
maintenance effort are closed. Closure archive publication, approval and
merge of `task/joetoo-kwin-v1-0.1.4-maintenance` into `main` through
[PR #45](https://github.com/JosephBrendler/joetoo-ai/pull/45) remain maintainer actions.
V2/M04 remains unopened; no fleet rollout is authorized.

## Numbered implementation and review gates — V1 closure checkpoint

Completion history is maintained in README and task evidence. Each gate
identifies a product objective; it is **not** independent permission for an
AI agent to edit code, deploy, connect to remote hosts, or merge. Later
accepted decisions refine older scope outlines without rewriting history.

| Gate | Deliverable | Acceptance / status |
| --- | --- | --- |
| **1.1–1.4d** | Architecture, OpenRC user service, resident KWin observation, UUID correlation, managed registry/queries, multiwindow placement | **ACCEPTED, CLOSED AND MERGED (through 2026-10-28, PRs [#19](https://github.com/JosephBrendler/joetoo-ai/pull/19)–[#22](https://github.com/JosephBrendler/joetoo-ai/pull/22))**; native X11/Wayland validation and [Step 1.4 closure](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/step1.4/HANDOFF.md). Earlier Steps 1.1–1.3 are included in the accepted baseline. |
| **1.5a** | Configuration precedence, shared planner, colorized `-c`, initial `-f`, `-v` and `-q` | **ACCEPTED, CLOSED AND MERGED (2026-10-29, [PR #23](https://github.com/JosephBrendler/joetoo-ai/pull/23))**; grouped/repeated verbosity modifiers and CLI parsing foundation established. |
| **1.5b** | All six interactive `-m` forms, independent preservation of omitted desktop/position/size values, shared left/right geometry | **ACCEPTED, CLOSED AND MERGED (2026-10-29, [PR #24](https://github.com/JosephBrendler/joetoo-ai/pull/24))**; all six forms verified on native X11 and Wayland, including preservation of the legacy five-integer form and native `-v`/`-q` behavior; [acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5b-native-validation.md). |
| **1.5c.1** | Configured `-o` preflight, validated launch plan, confirmation and invalid-plan refusal | **ACCEPTED, CLOSED AND MERGED (2026-10-31, [PR #25](https://github.com/JosephBrendler/joetoo-ai/pull/25))**; first configured-launch increment. |
| **1.5c.2** | Sequential managed launches, positive UUID registration, geometry and duplicate-slot safety | **ACCEPTED, CLOSED AND MERGED (2026-10-31, [PR #25](https://github.com/JosephBrendler/joetoo-ai/pull/25))**; confirmed registration and placement with retained identity safeguards. |
| **1.5c.3** | Original local Bash, `ssh_wrapper` and unavailable-SSH placeholders | **ACCEPTED, CLOSED AND MERGED (2026-10-31, [PR #25](https://github.com/JosephBrendler/joetoo-ai/pull/25))**; original interactive-shell behavior and transport/placement separation preserved. |
| **1.5c.4** | Desktop capacity, Dolphin local launches, XDG discovery, application-independent `under/panel/over`, grouped launches, bounded initial stack/focus | **ACCEPTED, CLOSED AND MERGED (2026-11-01, [PR #26](https://github.com/JosephBrendler/joetoo-ai/pull/26))**; native X11/Wayland closure; [acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c4-native-acceptance.md). |
| **1.5c.5a** | Dolphin SFTP integration | **ACCEPTED, CLOSED AND MERGED (2026-11-02 merge, [PR #27](https://github.com/JosephBrendler/joetoo-ai/pull/27))**; managed X11/Wayland SFTP launches and remote browsing demonstrated; optional NSS/TCP advisories remain non-enforcing diagnostics. |
| **1.5c.5b** | TigerVNC viewer over authenticated SSH | **ACCEPTED, CLOSED AND MERGED (2026-11-02 merge, [PR #27](https://github.com/JosephBrendler/joetoo-ai/pull/27))**; native X11 and Wayland/XWayland viewer identity, placement, owned SSH tunnel and teardown verified. |
| **1.5c.5c** | Comparative RDP feasibility and implementation decision | **ACCEPTED, CLOSED AND MERGED (2026-11-05, [PR #28](https://github.com/JosephBrendler/joetoo-ai/pull/28))**; affirmative feasibility; SDL3 FreeRDP selected as the first RDP implementation, not as the preferred/default client. |
| **1.5c.5d** | Managed SDL FreeRDP under configured `-o`; layered configuration and profile selection | **ACCEPTED, CLOSED AND MERGED (2026-11-11, [PR #29](https://github.com/JosephBrendler/joetoo-ai/pull/29))**; exact UUID/placement/lifecycle on native X11/Wayland, layered configuration, bounded clean-failure continuation, strict `/sec:nla /cert:deny` defaults, successful trusted GDM connection and invalid-certificate refusal with verified cleanup; [final acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c5d-increment5-final-native-acceptance-2026-11-11.md). |
| **1.5d** | Single-recipe `-L` launch (`over` only, no reflow), read-only `-l` inventory and integrated native regression | **ACCEPTED, CLOSED AND MERGED (2026-11-12, [PR #30](https://github.com/JosephBrendler/joetoo-ai/pull/30))**; safe unused-slot reservation, exact-UUID placement, verified one-shot raise, existing-window preservation and accepted `-o` semantics; [native acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5d-native-acceptance-2026-11-12.md). |
| **1.6** | Managed `-d MANAGED_ID` and `-x` graceful close/retirement | **ACCEPTED, CLOSED AND MERGED (2026-11-18, [PR #32](https://github.com/JosephBrendler/joetoo-ai/pull/32), `a6999e2`)**; authenticated close, progressive retirement, retained failed/unresolved records and no force killing; [archived X11/Wayland evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.6/README.md). |
| **1.7 (includes former 1.8)** | Private same-session checkpoint/reconciliation plus durable `.conf` last-good snapshot, `-S` and `-r` | **ACCEPTED, CLOSED AND MERGED (2026-11-19, [PR #33](https://github.com/JosephBrendler/joetoo-ai/pull/33), `df118da`)**; verified recovery, private snapshot/history and fresh-instance restore; [archived X11/Wayland evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md). |
| **1.8 (new CLI completion)** | Read-only `-s` broker status, `-i MANAGED_ID` detail and verified one-shot `-L ... under`; `-L ... panel` remains Version 2 | **ACCEPTED, CLOSED AND MERGED (2026-11-23, [PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36), `67c054c`)**; native X11/Wayland and regression evidence, accepted Version 1 controller-return focus policy and deferred competing-activation limitation; [archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.8/README.md). |
| **1.9** | Source stabilization, human maintainability-comment review, curated source transfer, `tarup`, Gentoo ebuild and installation/upgrade QA | **ACCEPTED, CLOSED AND MERGED (2026-12-09, [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41), `f1b9d17`)**; P1–P6 accepted, 0.1.2 production baseline on gmki91 X11 and q552u01 Wayland/XWayland with documented limits; [final evidence](archive/task_step1.9/step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md) and [closure record](archive/task_step1.9/HANDOFF.md). |


## Historical design and verification context

Preserve established POCs as historical references; do not rewrite them
without separate authorization.

This is the project-specific design record for `joetoo-ai/workspace/projects/joetoo-kwin/`.
It distinguishes accepted requirements, implemented and accepted contracts, proposed
future capabilities, and open design questions. The [project README](README.md)
records current implementation status. The [accepted Step 1.6 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.6/README.md)
and [Step 1.7 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md), plus the
[Step 1.8 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.8/README.md), preserve their merged
results and evidence. The [archived Step 1.9 HANDOFF](archive/task_step1.9/HANDOFF.md)
records accepted version 1 packaging/integration; [Step 1.5c.4 native closure](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c4-native-acceptance.md)
and other task evidence retain the earlier acceptance history.

Repository-root, workspace and project `AGENTS.md` instructions govern AI collaboration.
Official sources and Gentoo packaging belong in `joetoo-upstream` and `joetoo`,
respectively. Their repository-specific AI restrictions take precedence; no new
write authorization is granted by this architecture.


**ACCEPTED AND MERGED (2026-11-19, [PR #33](https://github.com/JosephBrendler/joetoo-ai/pull/33),
`df118da`).** The maintainer combined the formerly separate Steps 1.7 and 1.8
into one delivered recovery/snapshot milestone. The two responsibilities retain
**distinct data representations, trust and verification contracts**. See the
[Step 1.7 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md),
[formal acceptance](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/step1.7-maintainer-acceptance-2026-11-19.md)
and [PR #33 merge closure](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/step1.7-pr33-merge-closure-2026-11-19.md).


### Accepted Step 1.7 boundary and evidence

The delivered contract uses authenticated KWin source/UUID reconciliation for
an unchanged session and complete managed launch recipes for new-instance
restore. It refuses incomplete snapshots and occupied desktop/slot restores;
manual frame adjustments are not promised by `-r`. The accepted native X11 and
Wayland tests, including failed-save preservation and retained missing-record
history, are documented in the [Step 1.7 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md).
A fresh KWin session must never inherit destructive authority over old UUIDs.

Step 1.9 packaging was the final distinct version 1 workstream; these accepted
Step 1.7 decisions are not Version 2 deferrals.

The accepted detailed requirements and their chronological decisions are
preserved in [Step 1.5 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/README.md),
[final managed RDP acceptance](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c5d-increment5-final-native-acceptance-2026-11-11.md),
and the current [configuration reference](docs/configuration-reference.md).
No superseded Option C/diagnostic-gate text is an active requirement.

**Step 1.6 accepted contract, revised in Step 1.9:** A confirmed
`-d MANAGED_ID` gracefully closes one exact managed window or verifies its
absence, then retires its record and slot. A confirmed `-x` uses a fixed
set and retires verified targets progressively. Both retain failed or
uncertain targets without force kill or false rollback. The original
Step 1.6 evidence documents its historical retention behavior. The native
adapter and X11 fence are
specified in [native managed-close](native/managed-close/README.md); evidence
and qualifications are in [the archived Step 1.6 task](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.6/README.md).

## 13. Development, verification and release tooling architecture

The development checkout contains runtime source, tests, diagnostic helpers,
legacy proofs of concept and release-preparation tools. They serve different
purposes and are not interchangeable with an installed Gentoo package.
The [project README](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/README.md#development-files-and-checks) lists practical
checks and current validation platforms; task archives preserve dated results.
This section records durable verification **boundaries**, not test counts,
host-specific commands or an additional curated-file inventory.

### Headless checks and isolation

- `tests/` contains Python `unittest` and Node.js tests for state,
  configuration, parsing, launch/recovery contracts, and KWin/broker protocol
  behavior with controlled fixtures or mocks where appropriate. The Bash CLI,
  helper scripts, and native sources also require suitable syntax/static/build
  checks. A headless PASS establishes only the behavior exercised by that test.
- Negative and uncertain outcomes are first-class cases: malformed targets,
  mismatched identities, changed session owners, missing installed helpers,
  timeouts, cleanup uncertainty, and refusal without unsafe fallback.
- Tests must not rely accidentally on a developer checkout, user's HOME,
  ambient `PYTHONPATH`, running compositor, or reachable remote endpoint when
  they purport to verify an isolated production installation. A mock cannot
  establish real KWin identity, client readiness or network authentication.

### Native session verification

Real KDE/KWin X11 and Wayland/XWayland sessions are needed to validate observed
window identity, broker/resident reconnection, focus/stacking/geometry,
managed close and resource-specific viewer behavior. Verify the actual loaded
native effect and helper variant for the compositor/SDK rather than inferring
compatibility from successful compilation. Distinguish local registration and
placement from remote connection, authentication and usability. Service stop
or restart must leave managed applications running; unresolved identities
must fail conservatively. These are maintainer-operated or expressly
separately authorized tests, not automatic headless checks.

The [historical user-local POC installer](archive/maintenance-pre-0.1.4/README.md)
is retired from routine development. The [runtime tools](tools/README.md)
select checkout or packaged paths using the installed OpenRC user service;
their qualification is not an ebuild installed-image completeness test.
Session restart/diagnostic tools require separate native operator control. The
[project README](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/README.md#development-files-and-checks) is the appropriate
place for runnable commands and current harness entry points.

### Source transfer, archive and package acceptance

1. The project-root [`MANIFEST`](MANIFEST) is the sole explicit curated
   **source-to-source** allowlist. Human-operated
   [`tools/joetoo-kwin-stage-upstream`](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/tools/joetoo-kwin-stage-upstream)
   separates default planning from deliberate transfer, byte/mode verification
   and release checks. It does not create the tarball or certify installation.
2. The maintainer audits curated source, links, modes, comments, copyright,
   SPDX/provenance and unexpected files before `tarup` creates a source archive
   under `joetoo-upstream`. The archive is not a development-directory copy.
3. A separate `joetoo` ebuild owns **source-to-installed-file** mapping,
   dependencies, KWin plugin variants, system configuration protection,
   OpenRC lifecycle and licensing. The actual installed image must include
   every required private helper and resolve imports/paths without the source
   checkout, including restore resource dependencies; no installer may mutate
   user HOME or auto-enable an effect/service.
4. Only after installed-image isolation and package checks pass can native
   **packaged-path** X11/Wayland smoke tests establish release acceptance.
   POC checks, headless tests and native *development-tree* results cannot
   substitute for this final gate.

The historical install inventory and stage gates for completed Step 1.9
are in the [revised packaging contract](https://github.com/JosephBrendler/joetoo-ai/blob/main/workspace/projects/joetoo-kwin/archive/task_step1.9/step1.9-packaging-inventory-contract-REVISED-DRAFT.md)
and [archived HANDOFF](archive/task_step1.9/HANDOFF.md). `joetoo-upstream` and `joetoo`
retain their separate repository policies and human-maintainer integration
boundaries. Development tools and test fixtures are not included in the
release merely because they exist in `joetoo-ai`.


## Separation evidence

The original complete architecture remains available at the pinned baseline:
https://github.com/JosephBrendler/joetoo-ai/blob/8d3a2fa81ba3c3f8d1b1d803092535f23eeddfc5/workspace/projects/joetoo-kwin/ARCHITECTURE.md
