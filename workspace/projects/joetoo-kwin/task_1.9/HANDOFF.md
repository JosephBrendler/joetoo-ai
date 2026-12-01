# Step 1.9 — Version 1 packaging and integration HANDOFF

**Status (2026-12-01): ACTIVE — Step 1.9 source stabilization and readability
audit in progress; Gentoo release packaging remains open.** This is the
**sole active joetoo-kwin task dispatcher**. Step 1.8 CLI completion (`-s`,
`-i MANAGED_ID`, one-shot `-L under`) was accepted/merged through
[PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36) at
`main` `67c054c`; the archive/Step 1.9 transition was subsequently merged
through PR #37 (`b61655a`). Do not repeat native Step 1.8 acceptance solely
for administrative closure. Twelve production files are now maintainer-accepted
for readability; see [the ordered audit ledger](step1.9-comment-readability-audit-ledger.md).

## Source, scope, evidence and authority

- **Repository:** `JosephBrendler/joetoo-ai`;
  `workspace/projects/joetoo-kwin/`. Accepted Step 1.8 baseline was
  `main` `67c054c`; PR #37 merged the archive transition as `b61655a`.
  Active stabilization branch:
  `task/joetoo-kwin-step1.9-packaging-integration`. Latest **pushed**
  source checkpoint reported by the maintainer: `72f9c1c` (2026-12-01),
  recovery lint cleanup and design preparation; the F1–F3 patch was
  preflighted, applied and tested locally on top of that commit, not yet
  reported committed/pushed. Audit #12 was accepted in `701421c`
  (2026-11-30) after review in `862663a`; audit #13 is under final review.
  Audit #11 `libexec/joetoo_kwin_readonly.py` was accepted in
  `3cef660`; the earlier broker lint remediation was
  accepted in `e44ec95`. Broker readability
  audit was accepted in `6847113`; the intermediate remediation and
  patch-delivery skill were committed in `ace4e4a` and `cfc7672`.
  The registry audit was accepted in `872c59d` after partial
  acceptance in `461c33a`; the resource-helper audit was accepted
  in `fbce73f`.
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

## Source readability audit and broker/resource evidence (2026-12-01)

- **ACCEPTED production files (12/26):** `joetoo-kwin` and
  `libexec/joetoo-kwin-plan-functions` (`f4e9ba92`, 2026-11-25);
  `libexec/joetoo-kwin-launch-functions` and
  `libexec/joetoo-kwin-session.bashrc` (`98ce0d4`, 2026-11-27);
  `eselect/joetoo-kwin.eselect` (`fe35801`, 2026-11-28);
  `user-init.d/joetoo-kwind` (`875d8ca`, 2026-11-28);
  `libexec/joetoo-kwin-exposure.py` (`a8bb924`, 2026-11-28);
  `libexec/joetoo-kwind` (`6847113`, 2026-11-28);
  `libexec/joetoo_kwin_launch_resources.py` (`fbce73f`, 2026-11-29);
  `libexec/joetoo_kwin_registry.py` (`872c59d`, 2026-11-29);
  `libexec/joetoo_kwin_readonly.py` (`3cef660`, 2026-11-29); and
  `libexec/joetoo_kwin_managed_close.py` (`701421c`, 2026-11-30).
  **14 production files remain without acceptance.** `tools/joetoo-kwin-stage-upstream`
  is an accepted development/reference tool outside the release inventory.
- **Authoritative ordered review checklist:**
  [step1.9-comment-readability-audit-ledger.md](step1.9-comment-readability-audit-ledger.md).
  It enumerates **26 production source files**, including the Python broker,
  KWin JavaScript and three C++ files; `CMakeLists.txt` is a related native
  build-comment review. A file remains pending until maintainer acceptance.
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
- **Recovery audit #13 / F1–F3:** [December 1 evidence](step1.9-recovery-pylint-f1-f3-evidence-2026-12-01.md).
  Recovery and broker pylint 10.00/10 (Ok); managed-close lint invocation
  did not show a per-file check. All 11 patch paths applied; focused tests
  passed 100/100 in preflight and 100/100 after application. Native X11
  manual close, `-d`, reuse of desktop 4/slot 1, and same-session broker
  restart passed on gmki91. Maintainer reviewed ARCHITECTURE.md favorably.
  Audit #13 is VALIDATED for reported checks, not ACCEPTED; focused Wayland,
  full regression, and final maintainer comment review remain open.
- **Separate configuration-documentation follow-up:** `plan_defaults()`
  now uses local RDP initial client `1024x768` and remote `1024x768`;
  `joetoo-kwin-template.conf` and `docs/configuration-reference.md`
  still describe local initial `800x600` at `a8bb924`. Reconcile
  those references separately without reopening accepted comments.

## Current next actor and ordered actions

**Next actor: maintainer on the active Step 1.9 branch.** Personally
reread **audit #13** (`libexec/joetoo_kwin_recovery.py`), including the
new F2/F3 callback blocks; use the [maintainability prompt](step1.9-source-stabilization_comment_audit_prompt.md).
Review only the changed blocks of previously accepted files as necessary.
Before functional closure, obtain an actual managed-close lint report,
rerun the full headless regression suite, and perform a small native
Wayland retirement/recovery smoke test (see [evidence](step1.9-recovery-pylint-f1-f3-evidence-2026-12-01.md)).
No wholesale repeat of Step 1.6/1.7 native acceptance is requested.
Only the maintainer may accept #13; then record acceptance, commit/sign
and push as authorized, and proceed to **#14**
(`libexec/joetoo_kwin_persistence.py`). Keep functional closure and
installed-path QA distinct from source-comment acceptance.

1. **Reconcile source and installed runtime inventory:**
   `tools/joetoo-kwind-install-poc` installs the CLI but omits its
   read-only helper. The CLI probes a sibling `libexec/` path or
   `/usr/libexec/joetoo-kwin/`, neither of which is supplied by
   that POC install; other source-relative CLI helper paths also
   require inventory review. The development `--check` verifies
   only the 15 destinations it knows about, not CLI command closure.
   Include the accepted readonly helper and all SFTP/RDP/VNC/close/
   recovery/launch dependencies; repair installed lookup and both
   OpenRC `JOETOO_KWIND_EXEC` defaults. See [#11 evidence](step1.9-readonly-readability-evidence-2026-11-29.md).
2. **Human maintainability and provenance review:** follow the ordered
   audit ledger for pending Python/JS/**C++** production files, with
   related CMake commentary; track licensing and third-party provenance
   separately. Record focused validation and explicit maintainer acceptance.
   Do not repeat the twelve accepted audits; record any functional changes
   separately from comment/readability acceptance.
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
