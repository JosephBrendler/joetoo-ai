# Step 1.9 — Version 1 packaging and integration HANDOFF

**Status (2026-12-07): ACTIVE — P6; 0.1.1 published and native-tested; corrective development B2/C/D/E for 0.1.2 next.** PR #40 merged runtime-integration closure; PR #39 merged
B1–B4 and its acceptance evidence; original production audit remains closed.
This is the **sole active joetoo-kwin task dispatcher**. Step 1.8 was accepted
through PR #36 (`67c054c`); the archive transition was merged in PR #37
(`b61655a`). The source-readability audit and its closure records were merged
through [PR #38](https://github.com/JosephBrendler/joetoo-ai/pull/38).
See [merge evidence](step1.9-pr38-merge-closure-2026-12-03.md) and the
[closed audit ledger](step1.9-comment-readability-audit-ledger.md).

## Source, scope, evidence and authority

- **Repository:** `JosephBrendler/joetoo-ai`;
  `workspace/projects/joetoo-kwin/`.
- **Active branch:** `task/joetoo-kwin-step1.9-source-release`, created
  from PR #40 merge `53671af1675e723115a87cb6270589e05001df1f`.
  Historical runtime-integration checkpoints:
  R1–R5 signed checkpoint: `0b6209e2cf7200fd544677d08233b70171100d25`;
  previous merged baseline `fd6b0e0` (PR #39).
  Prior engineering commit `34f353e` and admin closure `2d732c5` accepted;
  [native build evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md).
- **R6A signed checkpoint:** `b4aeeda704c9b94afabec353cdf389afb16b9d4b`;
  [R6A acceptance and blocked retention evidence](step1.9-R6A-acceptance-evidence-2026-12-04.md).
- **R6B signed engineering checkpoint:** `2e269e5df39705358fd4332a4aa8396c475f5830`;
  [R6B final acceptance evidence](step1.9-R6B-acceptance-evidence-2026-12-04.md). R6A deferred retention
  is now native accepted. 1,355 regressions, five static checks, 25/25 POC
  components and all bounded native R6B checks passed. The maintainer accepted
  all six changed production/configuration files. No new runtime files or
  MANIFEST entries were required.
- **BI signed engineering checkpoint:** `942e3c983894913a618aa4d70b6ff4614a7288c5`;
  parent R1–R6 documentation-only closure `195cd2da777b8e02325c27f61e664f459bd9eda3`.
  [BI final acceptance evidence](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md):
  1,364 regressions, three actual static checks, 25/25 POC components, all
  bounded native-X11 checks and explicit personal review of all three changed
  scripts accepted. No remaining source-readability review or new runtime files.
- **Current objective:** complete P6 through B2/C/D/E corrective development,
  0.1.2 source/ebuild release and installed acceptance. P1–P5 remain accepted.
  Published engineering baseline: `542100f353d33ad8c3b89de1fe028c9bccaf4787`.
  [0.1.1 native evidence and approved corrective scope](step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).
- **Design:** [ARCHITECTURE §9/§11/§12](../ARCHITECTURE.md);
  [Version 1 development plan](../DEVELOPMENT_PLAN_V1.md);
  [project status](../README.md).
- **Detailed packaging scope:** [Step 1.9 README](README.md) and
  [revised packaging inventory/contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md).
  The latter remains a **revised draft** until outstanding installed-image
  and ebuild verification. Version 1 default-on `+x11` is already decided.
  Source-to-source selection is the project-root [`MANIFEST`](../MANIFEST);
  the human-run staging/checking tool is
  [`tools/joetoo-kwin-stage-upstream`](../tools/joetoo-kwin-stage-upstream).
- **Completed source delivery:** provenance/licensing at `8d3a2fa`,
  architecture separation at `c718af5`, final source transfer and accepted
  archive, and signed upstream publication at `344fbe7d`. See
  [consolidated source-release acceptance evidence](step1.9-source-release-acceptance-evidence-2026-12-06.md),
  [provenance ledger](step1.9-source-provenance-audit-ledger.md) and
  [staging/AAR evidence](step1.9-source-staging-aar-evidence-2026-12-05.md).
- **Reserved operations:** the maintainer controls authorization, commits,
  PR merges, native KWin/service tests, integration into `joetoo-upstream`
  and `joetoo`, `tarup`, Portage builds and publication. Neither this
  HANDOFF nor the archive permits an agent to modify protected repos or
  administer hosts.

## Historical source readability audit and broker/resource evidence (2026-12-03; merged in PR #38)

- **ACCEPTED production files (27/27):** `joetoo-kwin` and
  `libexec/joetoo-kwin-plan-functions` (`f4e9ba92`, 2026-11-25);
  `libexec/joetoo-kwin-launch-functions` and
  `libexec/joetoo-kwin-session.bashrc` (`98ce0d4`, 2026-11-27);
  `eselect/joetoo-kwin.eselect` (`fe35801`, 2026-11-28);
  `user-init.d/joetoo-kwind` (`875d8ca`, 2026-11-28);
  `libexec/joetoo-kwin-exposure.py` (`a8bb924`, 2026-11-28);
  `libexec/joetoo-kwind` (`6847113`, 2026-11-28);
  `libexec/joetoo_kwin_launch_resources.py` (`fbce73f`, 2026-11-29);
  `libexec/joetoo_kwin_registry.py` (`872c59d`, 2026-11-29);
  `libexec/joetoo_kwin_readonly.py` (`3cef660`, 2026-11-29);
  `libexec/joetoo_kwin_managed_close.py` (`701421c`, 2026-11-30);
  `libexec/joetoo_kwin_recovery.py` (`797f908`, 2026-12-01);
  `libexec/joetoo_kwin_persistence.py` (`0225234`, `865751c`, 2026-12-02);
  `libexec/joetoo_kwin_rdp_launch.py` and `libexec/joetoo_kwin_rdp_target.py`
  (`07c59de`, 2026-12-02);
  `libexec/joetoo_kwin_vnc_launch.py`, `libexec/joetoo_kwin_vnc_target.py` and
  `libexec/joetoo_kwin_vnc_identity.py` (`6ed577d`, 2026-12-03);
  `libexec/joetoo_kwin_sftp_target.py`, `libexec/joetoo_kwin_sftp_advisory.py`
  and `libexec/joetoo_kwin_sftp_capability.py` (`9542769`, 2026-12-03);
  `joetoo-kwin-resident.js` (`5cfd04c`, `c144cfd`, 2026-12-03);
  `libexec/joetoo_python.py` (`1349e43`, 2026-12-02); and
  `native/managed-close/adapter.cpp`, `x11.cpp`, `channel.h` (`6b972b9`,
  2026-12-03). **All 27 production files are accepted.**
  `tools/joetoo-kwin-stage-upstream` is an accepted historical development/
  reference tool outside the release inventory; its December 5 AAR update
  is technically validated, pending explicit maintainer acceptance.
  See [staging/AAR evidence](step1.9-source-staging-aar-evidence-2026-12-05.md).
- **Authoritative ordered review checklist:**
  [step1.9-comment-readability-audit-ledger.md](step1.9-comment-readability-audit-ledger.md).
  It enumerates **27 production source files**, including the Python broker,
  KWin JavaScript and three C++ files; `CMakeLists.txt` is a related native
  build-comment review. All ordered production entries are accepted.
- **Selector functional evidence:**
  [step1.9-eselect-configs-evidence-2026-11-27.md](step1.9-eselect-configs-evidence-2026-11-27.md).
  The user-owned `configs/` update is committed/pushed (`0dd2ba3`). Before
  commit, ShellCheck exited 0 and **18/18** focused selector tests passed.
  Selector readability acceptance followed in `fe35801`; OpenRC
  user-service readability acceptance followed in `875d8ca`. These
  do **not** prove packaged-path QA. No `/etc` selector management
  or installer HOME-plan initialization is intended.
- **Exposure-helper acceptance and native panel-warning evidence:**
  [step1.9-exposure-readability-panel-warning-evidence-2026-11-28.md](step1.9-exposure-readability-panel-warning-evidence-2026-11-28.md).
  In `a8bb924` the maintainer accepted the novice-oriented Python
  comment audit and deliberately removed the panel-check exclusion.
  On `gmki91`, a three-window plan (`panel`, `panel`, `over`) generated
  two panel-exposure warnings before launch confirmation; after a
  successful managed `-x` clean sweep, `-o -f` completed **3/3**.
  This is development/native evidence, not installed-package acceptance.
- **Broker acceptance / final lint and regression evidence:** comment
  readability was accepted in `6847113`; final pylint remediation
  was accepted, signed and pushed in `e44ec95`. On `gmki91`,
  `validate_scripts-1.0.22 -l` reported **10.00/10**, no reported
  findings, and **Ok**; 1,117 Python and 180 JavaScript tests passed.
  The development installer check and live broker/native-close D-Bus
  introspection also succeeded. A separate suppression audit found
  **189 suppressed pylint messages** via **113 directive lines**,
  with **zero useless suppressions**. The commit subject
  references an **earlier 142-finding suppression estimate** from
  remediation accounting, not the measured current total. These are
  development results; packaged-path QA remains open.
- **Resource-helper acceptance (#9):**
  [step1.9-launch-resources-readability-evidence-2026-11-28.md](step1.9-launch-resources-readability-evidence-2026-11-28.md).
  The maintainer accepted, signed, committed and pushed the comment audit
  in `fbce73f` (2026-11-29), together with the patch-delivery skill.
  The prior evidence reports five isolated focused resource tests passing;
  this acceptance does not establish packaged-path QA.
- **Registry acceptance (#10):**
  [step1.9-registry-readability-evidence-2026-11-29.md](step1.9-registry-readability-evidence-2026-11-29.md).
  The maintainer committed partial acceptance in `461c33a`, applied
  targeted pylint fixes and suppressions, and accepted/pushed `872c59d`.
  On `gmki91`, `validate_scripts-1.0.22 -l` reported pylint 10.00/10
  and `Ok`; that does not establish packaged-path QA.
- **Readonly-helper acceptance (#11):**
  [step1.9-readonly-readability-evidence-2026-11-29.md](step1.9-readonly-readability-evidence-2026-11-29.md).
  The maintainer explicitly accepted/pushed `3cef660` using
  `git commit -s -S`. On `gmki91`, `validate_scripts-1.0.22 -l`
  improved from pylint 9.55/10 (seven findings) to **10.00/10**,
  **Ok**; the targeted `test_step1_8_readonly_cli.py` suite passed
  **9/9** after cleanup. An earlier development test run passed
  1,117 Python and 180 JavaScript tests and broker/native-close D-Bus
  introspection; that broader run preceded the final readonly lint patch.
  See evidence for the distinct installed-path gap, which does not
  reopen source-comment acceptance.
- **Managed-close acceptance (#12):** the maintainer completed the
  novice-oriented comment/docstring audit, signed and pushed
  `701421c` (2026-11-30), following `862663a`. The maintainer's
  `restart_joetoo-kwind test` on `gmki91` reinstalled the 15-file
  development image, restarted the broker, passed **1,117/1,117 Python**
  and **180/180 JavaScript** tests, passed installer `--check`, and
  confirmed KWinBridge and KWinCloseNative D-Bus introspection.
  `validate_scripts libexec/joetoo_kwin_managed_close.py -l` was also
  invoked; the captured transcript does not show a per-file pylint score.
  These are source/development results, not packaged-path QA.
- **Recovery acceptance #13 / F1–F3:** [December 1 recovery evidence](step1.9-recovery-pylint-f1-f3-evidence-2026-12-01.md).
  Maintainer completed the personal block-by-block review, signed and
  pushed `797f908`. Final actual recovery lint: **10.00/10, Ok**;
  deliberate documented module-line-limit waiver only for C0302.
  F1–F3 focused tests passed 100/100, native X11 and Wayland retirement,
  reuse and recovery passed (including broker-downtime absence and
  two-target Wayland `-x`). After correcting two obsolete test fixtures,
  focused historical-observation tests passed **21/21** and full Python
  discovery **1,125/1,125**; earlier JS **180/180** passed. Both plain
  and context-aware CLI ShellCheck runs reported Ok. Full tests preceded
  the final comment edits; the acceptance-record preflight includes a
  complete-module AST comparison excluding docstrings. No packaged-path
  QA or new native cycle at `797f908` is claimed.
- **Joetoo Python #27 / persistence #14 (2026-12-02):** both formally
  accepted and pushed. Shared exact-integer migration: 51 predicates in 12
  consumers, four library tests and 1,129 full Python tests passed in the
  incubation preflight; library and five previously accepted consumers at
  pylint 10.00/10. Persistence: 10.00/10, complete readability AST parity,
  65/65 existing focused tests; separate cleanup task passed 71/71 focused
  tests, with final lint 10.00/10. The subsequent maintainer development
  restart at HEAD `0225234` with the cleanup applied passed **1,135/1,135
  Python** and **180/180 JavaScript**, the 16-file installer update/check,
  service restart, and KWinBridge/KWinCloseNative readiness/introspection;
  cleanup accepted in `865751c`. See [Joetoo Python incubation evidence](step1.9-joetoo-python-incubation-evidence-2026-12-01.md)
  and [persistence acceptance evidence](step1.9-persistence-readability-cleanup-evidence-2026-12-02.md). The bounded cleanup task is closed;
  Version 2 decomposition remains deferred, and production-package QA
  remains open. Do not repeat accepted source reviews or native tests merely
  to close these records.
- **RDP acceptance #15/#16 (2026-12-02):** explicitly accepted, signed
  and pushed in `07c59de`. Both modules at pylint 10.00/10 (Ok);
  reconstructed pre-commentary source and complete AST parity excluding
  docstrings; four bounded descriptor regression methods, including the
  separately validated final `main()` correction. Final focused tests
  **223/223**, full **1,139 Python / 180 JS**; 16-file development update
  and broker restart passed. Native mixed SSH/RDP layout 5/5 and recovery
  of all six managed windows after restart passed; no remote authentication
  or packaged-path acceptance is inferred. See [RDP acceptance evidence](step1.9-rdp-readability-descriptor-evidence-2026-12-02.md).
  No repeat audit or new RDP correctness task is required.
- **VNC acceptance #17–#19 (2026-12-03):** maintainer completed personal
  review, signed and pushed `6ed577d`. Approved remediation addressed 230
  original pylint findings (212 corrections / 18 justified suppressions)
  and four separately authorized ownership defects, with five regression
  methods in existing suites. Local preflight passed 50/50 after lint and
  55/55 after correctness remediation; five negative controls reproduced
  six expected failures. All three readability patches passed executable
  AST comparison; accepted source blobs were reconstructed and rechecked
  against the retained corrected baseline. Final actual lint for all three
  modules: **10.00/10, Ok**; the launcher improved from 9.97/10 after the
  documented C0302 module-length waiver. The maintainer supplied all three
  post-acceptance per-file checks on gmki91 (2026-12-03).
  Final focused 55/55, full **1,144 Python / 180 JS**, development update,
  restart and installer check passed. No new native VNC launch, live
  recovery snapshot or packaged-path QA is claimed. See [VNC acceptance evidence](step1.9-vnc-readability-ownership-evidence-2026-12-03.md).
  #17–#19 are closed for maintainer source acceptance; final lint evidence
  is complete. No repeat audit is required.
- **SFTP #20–#22 acceptance (2026-12-03):** maintainer approved 33 pylint dispositions (29 corrections,
  four localized suppressions), retained the existing mmap ownership protection,
  and approved explicit tool-path argument passing. Three contract-preservation
  regression methods passed on original and remediated code; no comparable
  ownership defect was reproduced. Signed/pushed remediation `b2950df` and
  readability acceptance `9542769` (2026-12-03). Final pylint for all three modules:
  **10.00/10 (Ok)**, complete executable AST parity excluding genuine docstrings,
  28/28 focused tests in readability preflight, **1,147 Python / 180 JS** in
  final development regression. The installer update, service restart and final
  reported checks succeeded; no fresh native SFTP or packaged-path QA is inferred.
  See [SFTP acceptance evidence](step1.9-sftp-readability-remediation-evidence-2026-12-03.md).
  No repeat audit is required.
- **Resident JavaScript #23 acceptance:**
  The maintainer accepted #23 on 2026-12-03 after personal review and final
  verification of signed/pushed `c144cfd`, following ESLint remediation `5cfd04c`.
  All 93 findings were dispositioned (79 corrections/naming changes, 14
  justified findings retained under 13 localized directives). Final executable
  tokens and AST match the lint-remediated baseline exactly; suppression
  rationales and targets are unchanged. Node syntax, ESLint 10.16.0 (zero
  unsuppressed warnings/errors), zero lines over 100 columns, 180/180 JS tests
  and committed whitespace checks passed. No new live native or packaged QA
  is inferred. See [resident JavaScript acceptance evidence](step1.9-resident-js-readability-evidence-2026-12-03.md).
- **Native remediation accepted (historical lint/F1 checkpoint):**
  Native C++ remediation and separate F1 alignment accepted at signed/pushed
  `c5388fc` (2026-12-03), following packaging/strategy `ad76ab0`. Both
  KWin 6.7.6 variants build; exhaustive Cppcheck controls detect four
  approved suppressed findings, zero unexplained project diagnostics,
  31/11 retained SDK findings and 172/186 active checkers. Both independent
  65-test regression runs passed without skips. See [native C++ remediation evidence](step1.9-native-cpp-remediation-evidence-2026-12-03.md).
  This is remediation acceptance, not commentary or live/packaged QA.
- **Native commentary and workflow verification (2026-12-03):**
  The maintainer-operated Cppcheck workflow and commentary checks passed on
  2026-12-03: all original C++ lines preserved, 279 comment lines added;
  eight normalized compiler-preprocessed translation units identical;
  both variants built and the same four approved findings were detected
  without suppressions, zero unexplained project findings with them,
  31/11 external SDK findings unchanged, and 65 focused tests passed.
  The related CMake comment-only patch also passed both builds, pinned
  report comparison, 65 regressions and source checksum verification.
  The workflow and initial commentary were committed at signed `3d6106a`.
- **Final native source acceptance (#24–#26, 2026-12-03):**
  The maintainer completed personal review of #24–#26, signed/pushed
  `6b972b9` (2026-12-03), and supplied final SHA-256 values and a clean diff
  check. Both native variants configured/built; moc revision 69; four expected
  raw project diagnostics, zero after approved suppressions, zero helper
  findings, unchanged 31/11 external SDK findings and 65/65 focused regressions
  (`cppcheck-ha_noiw9`). Initial metadata/native README review was accepted
  at `49fe2f6`. See [native readability acceptance evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) for the
  chronology, exact source identities, suppression correction and review limits.
  No new live or packaged-path QA is claimed.
- **Runtime integration follow-up:** R1/R2 identified eight missing POC
  helpers; accepted R1–R5 includes all 21 private files, corrects CLI and both
  OpenRC default paths, SFTP capability/advisory distinction and RDP initial
  dimensions. Evidence and local validation are separate from package QA.

## Current next actor and ordered actions

**Next actor: maintainer review/publication of this evidence checkpoint;
then cloud/local corrective development as directed by the maintainer.**
0.1.1 source and ebuild are published (`faf8e4f1`, `bf7037fc`); previous
0.1.0 tarball restored (`9c9d1032`). 0.1.1 installed native testing on gmki91
and q552u01 is sufficient to dispatch corrections, not to accept the release.
See [0.1.1 native evidence and detailed B2/C/D/E scope](step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).
Historical source acceptance (1,408 headless regressions and contextual lint)
remains recorded at `7fb1257`; [prior A/B evidence](step1.9-P6-corrective-source-acceptance-evidence-2026-12-07.md).
Current source baseline is signed/published `542100f` (development tools only).

1. Maintainer reviews, signs and publishes this documentation-only checkpoint
   on the active branch. No source changes, new deployment or merge in this
   increment. Preserve the private genuine obsolete checkpoint fixture and
   the current gmki91 failed-reset evidence; no further native test required
   before corrective development.
2. Redo B as B2: original zap script is the design reference. Prefer a Bash
   function in `joetoo-kwin` and normal case dispatch, normal header
   `confirm_continue_or_exit()`, AAR and readiness polling. Remove dependence
   on the broken broker's pre-reset classification/availability, preserve
   independent obsolete-file validation and safe archival. No unnecessary
   checkpoint dump or new formatter. Address the explicitly rejected long
   CLI condition, update matching help/manual/tests, and personally review
   complete changed files. See detailed contract/QA in the evidence and
   revised ARCHITECTURE §8.1. Investigate the recovery transition only where
   independently necessary; do not add a second authorization subsystem.
3. C: implement production OpenRC startup responsibility for native effect
   activation and verified availability, including already-loaded behavior
   and bounded readiness. A already works; C is not a protected-/proc fix.
   D: assign package BUILD from a PVR-generated package-owned file; source
   change in joetoo-ai, ebuild integration by maintainer in joetoo. E: bound
   RDP mission retention, clean resolved successful directories without
   disrupting active worker/viewer or unresolved ownership. Exact path,
   retention bounds and code disposition to be reviewed during implementation.
4. Apply the patching, header/CLI, AAR, source-maintainability and applicable
   lint skills. Complete focused failure/success/dispatch tests, real per-file
   static checks, full Python/JS suites and personal readability review.
   Changes are limited to the affected CLI, recovery, service, RDP lifecycle,
   related configuration/docs/tests and packaging advice; disclose and seek
   maintainer direction before broadening the scope. No historical audit redo.
5. Following source acceptance, maintainer performs curated stage plan/apply/
   verify/release-check (53-entry baseline; reconcile any approved changes),
   produces and verifies 0.1.2 tarball and ebuild, retains previous 0.1.1
   source, updates Manifest/cache, validates both native USE variants and
   image isolation. Preserve source-only per-host SDK policy. Correct the
   duplicate binpkg informational message if still present. tarup-001 is a
   separate maintenance issue, not part of this development increment.
6. Source emerge on gmki91 and q552u01; use fresh graphical sessions and
   production paths, no POC restart/install. Verify automatic effect startup,
   package BUILD, B2 with the existing genuine historical fixture (no repeated
   reboot ceremony), decline/current refusal, exact archive, empty ready
   broker and post-reset launch/restore, and E cleanup without harming other
   viewers. Repeat affected native tests on both backends; record gaps.
7. Only after installed acceptance: final release/native evidence, Phase 2
   closure, archive `task_1.9/` to `archive/task_step1.9/`, repair links,
   signed publication and final PR/merge under maintainer control.

## Completion and stop boundary

Prospective release acceptance target: `dev-util/joetoo-kwin-0.1.2`, native
baseline KWin 6.7.6 and automatic SDK selection. Neither 0.1.0 nor 0.1.1 is
accepted for fleet deployment. No root broker, kernel/capability/ptrace
weakening, POC bypass, KWin 6.8 qualification, Version 2 panel reflow,
new clients or broad refactor. No protected-repository writes, commits,
publication, host administration or native service/build actions by agents.
The maintainer retains review, signing, publication and deployment authority.
