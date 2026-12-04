# Step 1.9 — Version 1 packaging and integration HANDOFF

**Status (2026-12-03): ACTIVE — 27/27 production-source readability audits
accepted; administrative closure/PR merge pending; Step 1.9 packaging open.**
This is the **sole active joetoo-kwin task dispatcher**. Step 1.8 CLI completion (`-s`,
`-i MANAGED_ID`, one-shot `-L under`) was accepted/merged through
[PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36) at
`main` `67c054c`; the archive/Step 1.9 transition was subsequently merged
through PR #37 (`b61655a`). Do not repeat native Step 1.8 acceptance solely
for administrative closure. All 27 production files are maintainer-accepted
for readability; see [the ordered audit ledger](step1.9-comment-readability-audit-ledger.md).

## Source, scope, evidence and authority

- **Repository:** `JosephBrendler/joetoo-ai`;
  `workspace/projects/joetoo-kwin/`. Accepted Step 1.8 baseline was
  `main` `67c054c`; PR #37 merged the archive transition as `b61655a`.
  Active stabilization branch:
  `task/joetoo-kwin-step1.9-packaging-integration`. Latest **pushed**
  source checkpoint: `6b972b9a90fc87ddfada3474d15620e911f4e713`
  (signed #24–#26 acceptance); metadata/native README accepted at `49fe2f6`.
  Earlier CMake commentary/workflow `3d6106a` and lint/F1 `c5388fc`,
  resident readability `c144cfd` and ESLint remediation `5cfd04c` remain
  accepted. Closure records are proposed on the same branch; the packaging
  contract `ad76ab0` is retained. VNC acceptance records `44432e5`
  and final lint evidence `dae0cb6` are pushed; RDP records `fc05be7`.
  Signed maintainer acceptances: #27 `1349e43`, #14 readability
  `0225234`, #14 targeted correctness and tests `865751c`,
  #15/#16 RDP readability and bounded corrections `07c59de`;
  #17–#19 VNC readability and bounded corrections `6ed577d`;
  #20–#22 SFTP remediation `b2950df` and readability `9542769`;
  #23 ESLint remediation `5cfd04c` and readability `c144cfd`.
  Earlier accepted source checkpoints remain recorded in the audit ledger
  and task README; recovery F1–F3 at `319cc46` and #13 at `797f908`
  remain closed for their accepted scope. Intermediate broker remediation
  and patch-delivery skill commits: `ace4e4a` and `cfc7672`.
- **Design:** [ARCHITECTURE §9/§11/§12](../ARCHITECTURE.md); the
  [project status](../README.md); [Step 1.8 archived acceptance](../archive/task_step1.8/README.md).
- **Detailed packaging scope:** [Step 1.9 README](README.md) and
  [revised packaging inventory/contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md).
  The latter remains a **revised draft** until outstanding installed-image,
  optional native-X11 plugin and ebuild choices are verified/settled.
  Source-to-source selection is the project-root [`MANIFEST`](../MANIFEST);
  the human-run staging/checking tool is
  [`tools/joetoo-kwin-stage-upstream`](../tools/joetoo-kwin-stage-upstream).
- **Completed preparation:** MANIFEST and staging script committed; eight
  colocated configuration READMEs, three inactive configuration examples,
  `release/README.md`, initial licensing metadata and the native close
  sources are in the development checkout. No current upstream parity,
  accepted tarball, production ebuild or installed-image QA is claimed.
- **Reserved operations:** the maintainer controls authorization, commits,
  PR merges, native KWin/service tests, integration into `joetoo-upstream`
  and `joetoo`, `tarup`, Portage builds and publication. Neither this
  HANDOFF nor the archive permits an agent to modify protected repos or
  administer hosts.

## Source readability audit and broker/resource evidence (2026-12-03)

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
  `tools/joetoo-kwin-stage-upstream` is an accepted development/reference
  tool outside the release inventory.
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
- **Separate SFTP documentation/integration follow-up:** reconcile
  `ARCHITECTURE.md` (capability uncertainty stops preflight; advisory does not);
  the 16-file POC installer includes the SFTP target but omits advisory and
  capability. Review source/installed CLI lookup and package coverage separately.
- **Separate configuration-documentation follow-up:** `plan_defaults()`
  now uses local RDP initial client `1024x768` and remote `1024x768`;
  `joetoo-kwin-template.conf` and `docs/configuration-reference.md`
  still describe local initial `800x600` at `a8bb924`. Reconcile
  those references separately without reopening accepted comments.

## Current next actor and ordered actions

**Next actor: maintainer reviews/applies the administrative closure records,
then signs, commits, pushes and performs the audit PR/merge.**
Review and commit these administrative closure records on
`task/joetoo-kwin-step1.9-packaging-integration`; maintainer opens/reviews
and merges the audit PR to `main` (regular merge preferred to retain signed
acceptance history). Merge is not yet evidenced. After synchronization with
`origin/main`, the proposed next branch is
`task/joetoo-kwin-step1.9-native-build-integration`; retain `task_1.9/` as
the active task directory.

**Next engineering work after merge (separate maintainer authorization):**
Resolve B1–B4 with separate build and staged-install verification: KDEInstallDirs
ordering and destination parity (B1), mandatory C++20 (B2), configurable exact
KWin SDK selection preserving the 6.7.6 baseline (B3), and one common-helper
build/install (B4). Then reconcile `native/managed-close/README.md` with actual
SDK policy, variant availability, paths, common-helper ownership, broker
contracts, links, installed documentation destination and provenance. The
README remains in MANIFEST; the exact historical archive does not.
Use the verified `tools/joetoo-kwin-cppcheck` and
[the native strategy](step1.9-native-cpp-lint-strategy-DRAFT.md). No repeat source-readability audit is required.
Live native operations and packaged-path QA remain separate; no automatic
commit, push, install or effect load.

The following separate Step 1.9 obligations remain open:

1. **Reconcile source and installed runtime inventory:**
   `tools/joetoo-kwind-install-poc` installs the CLI but omits its
   read-only helper. The CLI probes a sibling `libexec/` path or
   `/usr/libexec/joetoo-kwin/`, neither of which is supplied by
   that POC install; other source-relative CLI helper paths also
   require inventory review. The development `--check` verifies
   only the 16 destinations it knows about, not CLI command closure.
   Include the accepted readonly helper and all SFTP/RDP/VNC/close/
   recovery/launch dependencies; repair installed lookup and both
   OpenRC `JOETOO_KWIND_EXEC` defaults. See [#11 evidence](step1.9-readonly-readability-evidence-2026-11-29.md).
2. **Provenance and native build policy:** 27/27 production readability
   reviews are closed; resolve B1–B4 and verify staged paths separately.
   Reconcile final copyright/SPDX, third-party provenance and header
   exceptions (including the now-attributed `metadata.json`), without
   reopening accepted source comments. Record intentional functional or
   dependency changes separately.
3. **Curate and validate source transfer:** human-run `--plan`, `--apply`,
   `--verify`/`--release-check`, inspect stale/unlisted files and links,
   review the source archive and run `tarup` only when ready.
4. **Create and validate the production ebuild:** inspect `${ED}` against
   the source-to-installed contract in an isolated fixture, including an
   SFTP restore intent; decide the optional legacy native-X11 effect policy,
   then run maintainer-operated installed-path native Wayland/X11 smoke QA.

## Completion and stop boundary

The first target remains `dev-util/joetoo-kwin-0.1.0` with an accepted
KWin 6.7.6 development baseline. KWin 6.8, Version 2 panel reflow,
parallel remote authentication, new viewer clients and general focus-policy
redesign are **not** release prerequisites. No release succeeds by merely
passing source-tree or POC-installer tests; actual source provenance,
`tarup`, Portage installed-image completeness, path/isolation and appropriate
native package smoke checks require separate maintainer verification.
