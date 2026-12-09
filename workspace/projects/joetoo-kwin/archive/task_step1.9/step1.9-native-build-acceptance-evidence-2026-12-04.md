# Step 1.9 — B1–B4 native build integration and supplemental wrapper acceptance

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**2026-12-04 (EST), gmki91. Engineering increment accepted, signed and pushed;
administrative PR closure pending.** Maintainer supplied the terminal output
in the collaboration conversation and explicitly accepted the Cppcheck wrapper.
This record consolidates selected command/output excerpts and their results;
retained host logs are identified below, not copied or independently accessed.
No claim of installed-package acceptance, upstream transfer, tarball generation,
new Wayland live provenance testing or completion of all Phase 1 is made.

## 1. Source identity and acceptance boundary

Repository: `JosephBrendler/joetoo-ai`, project `workspace/projects/joetoo-kwin/`.
Branch: `task/joetoo-kwin-step1.9-native-build-integration`.
Original audit merged in PR #38 at `abcbbc606de83236b508162b8eaf1c84ece8e480`;
see [merge closure](step1.9-pr38-merge-closure-2026-12-03.md).
Administrative transition: `123859bcf487b597d29269153c4517ff5e0f16d8`.
Final engineering checkpoint:
[`34f353ee891f7e14330fee1245ba0f93bd03911b`](https://github.com/JosephBrendler/joetoo-ai/commit/34f353ee891f7e14330fee1245ba0f93bd03911b).
GitHub branch API independently confirmed this HEAD, its parent `123859b`,
valid cryptographic signature and sign-off; commit time 2026-12-04 01:45:28 EST
(06:45:28 UTC). Maintainer's output:

```text
[task/joetoo-kwin-step1.9-native-build-integration 34f353e] B1-B4 and phase 1 admin closure for step 1.9
 16 files changed, 655 insertions(+), 121 deletions(-)
 create mode 100644 workspace/projects/joetoo-kwin/libexec/joetoo_kwin_build_info.py
 create mode 100644 workspace/projects/joetoo-kwin/tests/test_kwin_build_info.py
   123859b..34f353e  HEAD -> task/joetoo-kwin-step1.9-native-build-integration
```

The 16 files are ARCHITECTURE.md, MANIFEST, joetoo-kwin,
libexec/joetoo_kwin_build_info.py, native/managed-close/{CMakeLists.txt,README.md},
task_1.9/{HANDOFF.md,README.md,step1.9-packaging-inventory-contract-REVISED-DRAFT.md},
tests/{test_control_focus.py,test_kwin_build_info.py,test_openrc_user_setup.py,
test_step1_5a_plan.py}, tools/{joetoo-kwin-cppcheck,joetoo-kwind-install-poc},
and user-init.d/joetoo-kwind. No accepted C++, resident JS or broker code changed.
The commit message does not imply Phase 1 source release is finished.

## 2. Approved build policy and actual implementation

| Finding | Approved disposition and evidence |
| --- | --- |
| B1 | Require ECM >= 6.0 before `KDEInstallDirs6`, then Qt6. Respect effective KDE directories rather than hard-code paths. |
| B2 | C++20 mandatory (`CMAKE_CXX_STANDARD_REQUIRED ON`); existing extension/toolchain policy retained. |
| B3 | One `JOETOO_KWIN_SDK_VERSION` default `AUTO`; explicit numeric EXACT override for reproduction. `JOETOO_KWIN_PACKAGE` AUTO/explicit full CPV from dependency root, not a second SDK selector. Record actual SDK/version/CPV per variant. |
| B4 | Mandatory Wayland effect and XCB helper. Supplemental native-X11 production configuration installs only its effect and record; both development configurations build helper and effect, using explicit helper override. Version 1 default-on `+x11`. |

Production resident JS and generated build records are system-wide, readable
by all users, not administrator-editable provenance/config or per-user copies.
Normal POC installation still uses the per-account resident and permits missing
development records with an explicit warning. `qlist` exact installed CPV and
live D-Bus KWin owner/process/version are compared by the shared checker at
OpenRC startup and CLI graphical-mutation admission. Revision-only mismatch
warns; upstream mismatch, stale running compositor and missing/invalid required
production record error. Dry-run/help/read-only remain available. Same-CPV
rebuilds are not fully detectable; this is not binary fingerprint/ABI proof.
Existing KWin loader and broker identity safeguards remain authoritative; no
new gate on direct broker D-Bus requests was implemented in this increment.

Maintainer requires source-built delivery, not precompiled joetoo-kwin binpkgs.
Phase 2 must verify applicable Portage restrictions and dependency-root queries;
minimum-version dependency direction is preferred, not perpetual exact 6.7.6
pinning. Rebuild after KWin upgrades and restart graphical session; actual 6.8
qualification and automated rebuild policy remain subsequent work.

## 3. Patch delivery, failures and corrections

- `step1.9-native-build-integration-v1.zip`: local generator verified exact
  pinned blobs/modes, complete candidate, nested isolated application and
  actual byte/path parity. All 15 intended paths applied cleanly; original
  diff 436 insertions/82 deletions. Eight checker tests passed. Focused suites
  8 build-info + 54 OpenRC/installer + 23 planner + 65 managed-close = 150/150.
- Initial actual configure in `b1b4-2cxgnb60` failed at ECMQueryQt.cmake:84:
  `No Qt5 qmake executable found. Can't check QT_INSTALL_PREFIX as required`.
  Reordering KDEInstallDirs before Qt without specifying ECM version caused
  Qt5 default selection. This was a candidate error, not a Qt5 dependency.
- `step1.9-native-build-correction-v1.zip`: ECM minimum 6.0 fixes selection;
  three build-info Pylint findings (C0325/R0916/C0123) corrected with strict
  JSON bool rejection preserved, and one newly introduced wrapper long line
  wrapped. Exact all-15-file parity and nested application PASS; three paths
  changed (+12/-7). Build-info Pylint 9.70 -> 10.00/10, 8/8 tests;
  wrapper 9.24 -> 9.27/10 and 4/4 self-tests.
- `step1.9-cppcheck-readability-v1.zip`: actual supplemental patch against
  corrected wrapper. Complete-file AST parity after only enumerated changes
  (two dictionary literals, explicit profile/command parameters in nested
  function, genuine docstrings). Exact help parity, seven simulated analyzer
  call/report/failure comparisons and four baseline/candidate self-tests.
  Maintainer preflight verified all 15 hashes; nested apply and actual apply
  succeeded, +211/-38. Second attempted application correctly stopped on
  target SHA-256 mismatch, protecting already-applied source. No rollback or
  reapplication required.
- Full Python regression initially failed with 12 failure reports (including
  subtests) in `ControlFocusCliTests` because its isolated CLI fixture lacked
  `joetoo_kwin_build_info.py`. This was a test-fixture omission, not a proven
  focus or production launch defect. Maintainer added a two-line checker stub
  to `tests/test_control_focus.py` (blob `91ae78c` -> `62f237d`):

  ```python
  # Isolate focus tests from the installed package DB and live KWin.
  (self.folder/'libexec/joetoo_kwin_build_info.py').write_text('raise SystemExit(0)\n')
  ```

  Focused 17/17 PASS twice (1.015s, 0.970s); final full suite 1,156/1,156.
  Checker unit and planner mismatch coverage remain separate; production gate
  is unchanged. `git diff --check` passed. Final working inventory 16 paths.

### Verified working-source SHA-256 values from maintainer output

```text
38a2c13ce2d85ec996acd12a29caf79f21d97af28639b320849358c7ab227c1f native/managed-close/CMakeLists.txt
40e77cd6716a9ae45ccb77921a4bb01dc49e738916e5f0b81964c5d06dd4901a libexec/joetoo_kwin_build_info.py
95564d5edeb43692a2974bd124be48a79b5cafc2fb281a883da6d1199e6f273b tools/joetoo-kwin-cppcheck (pre-readability)
8bb7be4d6c79337f65b7eed1992f7ed72193b55cfa1dd1261f23ac2a27c4890d tools/joetoo-kwin-cppcheck (accepted)
```

## 4. Real native build and DESTDIR image

Command (after correction): `python3 ~/Downloads/step1.9-native-build-integration-v1/validate-native.py --jobs 2`.
Retained host scratch: `~/scratch/joetoo-kwin-native-build/b1b4-h2uamqcb/`.
Both actual 6.7.6 SDK builds configured/compiled/staged successfully. The
validation driver checks the absence of the original GNUInstallDirs ordering
warning, helper ownership, stage counts, previous-file hash preservation,
plugin namespace and both compiled absolute helper paths. It rejected exact
SDK `999.999.999` for the intended KWin mismatch, not an unrelated failure.
The actual CMake project requires C++20; GNU 16.2.1 was reported in the initial
configuration transcript. No live install or effect load by the driver.

Selected output:

```text
PASS wayland: staged ['usr/lib64/libexec/joetoo-kwin-close-x11', 'usr/lib64/qt6/plugins/kwin/effects/plugins/joetoo_managed_close.so', 'usr/share/joetoo-kwin/build-info/kwin-wayland.json']; helper=/usr/lib64/libexec/joetoo-kwin-close-x11
PASS x11: staged ['usr/lib64/qt6/plugins/kwin-x11/effects/plugins/joetoo_managed_close.so', 'usr/share/joetoo-kwin/build-info/kwin-x11.json']; helper=/usr/lib64/libexec/joetoo-kwin-close-x11
PASS: production build and staged image, one helper, exact mismatch rejection
PASS: both development builds/Cppcheck and focused native regressions; /home/joe/scratch/joetoo-kwin-native-build/b1b4-h2uamqcb
```

Both before/after cache displays used `/usr`, `KDE_INSTALL_USE_QT_SYS_PATHS=ON`.
Before: libdir `lib64`, libexecdir `libexec`, data/plugin cache values empty.
After: libdir/libexecdir/data/plugin cache values empty. The effective values
are established by actual stage contents and compiled helper definition, not
inferred from empty cache entries. Observed native helper is distinct from
private Python `/usr/libexec/joetoo-kwin/` policy; do not hard-code host-specific
`lib64` in portable build rules. No proof of eclass override behavior yet.

Retained files include `{wayland,x11}-{configure,cache,build,stage}.log`,
`{wayland,x11}-baseline-{configure,cache}.log`, `bad-sdk.log`, `cppcheck.log`,
both build directories and combined `image/`. Both records are 0644, generated
with SDK/version/CPV from actual builds:

```json
{"schema":1,"compositor":"kwin_wayland","sdk":"KWin","sdk_version":"6.7.6","package":"kde-plasma/kwin-6.7.6"}
```

```json
{"schema":1,"compositor":"kwin_x11","sdk":"KWinX11","sdk_version":"6.7.6","package":"kde-plasma/kwin-x11-6.7.6"}
```

## 5. Supplemental development wrapper comment/readability acceptance

Maintainer requested complete audit of `tools/joetoo-kwin-cppcheck`, not included
in original curated 27-file production audit. Full function and block-level
commentary added, individual imports/constants documented, subprocess/evidence
and failure boundaries explained; unchanged module docstring/CLI help.
Of 20 reported findings, five long lines wrapped, four test docstrings added,
two dict constructors converted, four loop-cell warnings removed by explicit
arguments. Narrow documented suppressions retain hyphenated CLI module name,
three cohesive local-count limits (`derive`, `analyze`, `main`) and main's
statement count. No global lint configuration change. Maintainer explicitly
said: "I have also reviewed and accept the cppcheck wrapper" (2026-12-04).

`validate_scripts-1.0.22 -lC`: build-info helper 10.00/10, wrapper 10.00/10
(previous 9.27), `joetoo-kwin`, OpenRC user service and POC installer Ok.
Four wrapper offline self-tests PASS (0.006s final local invocation). The
seven simulated parity cases were ordinary, shared, config, missing-unit,
external-change, unsuppressed-remains and unexplained.

Actual exact native report comparison:

```text
Comparing against /home/joe/scratch/joetoo-kwin-native-build/b1b4-h2uamqcb/cppcheck/cppcheck-yzazayzk/report.json
Validation logs retained at /home/joe/scratch/joetoo-kwin-cpp-audit/cppcheck-virbjh3p
Verified Qt moc revision: 69
PASS: wayland, x11; 65 regressions; logs /home/joe/scratch/joetoo-kwin-cpp-audit/cppcheck-virbjh3p
```

`--expect-report` compared cppcheck version, complete per-variant diagnostic
profiles, suppression inventory and regression count. Both variants built
with AUTO and helper override ON; preprocess and check-config passed. Each
adapter emitted exactly the four approved raw project findings:

| Source:line | Rule | Count |
| --- | --- | ---: |
| adapter.cpp:490 | useStlAlgorithm | 1 |
| channel.h:47 | cstyleCast | 1 |
| channel.h:62 | cstyleCast | 1 |
| channel.h:62 | dangerousTypeCast | 1 |

After inline suppressions: zero project residual in both variants; helper
zero raw/project findings in both. External SDK diagnostics retained exactly
(31 Wayland occurrences, 11 X11); not suppressed or treated as project defects.
Adapter exit 2 is expected for classified diagnostics; helper exit 0.
Both builds used actual `/usr/include/kwin` or `/usr/include/kwin-x11` and
`/usr/include/qt6/QtCore/qtmetamacros.h`. Generated moc revision matched 69.
Exact report comparison passed; scratch database hashes vary with build paths.
No change to accepted C++ source or suppression inventory.

## 6. Final source/development and live evidence

`./tools/restart_joetoo-kwind test` stopped the user service, updated 17 POC
files including the checker, preserved prior service/resident/CLI versions
in the per-user archive, unloaded resident, started service, and reported
native managed-close effect already available. Initial Python suite:
`Ran 1156 tests in 164.709s; FAILED (failures=12)` (fixture defect above).
JavaScript: 180 tests, pass 180, fail/cancelled/skipped/todo 0 (229.787992ms).
After test-only correction:

```text
Ran 17 tests in 0.970s
OK
Ran 1156 tests in 169.329s
OK
```

Full totals 1,156 Python + 180 JavaScript = 1,336 tests, excluding separately
reported overlapping focused suites and wrapper self-tests. The final full
Python run warns about absent development build-info in one fixture; not a
production mismatch. No need to repeat JavaScript for the test-only edit.

Live `./joetoo-kwin -c` and `-o` on gmki91: desktop 4, 1920x1080, 90% terminal
width budget, four Konsole SSH panels plus one SDL RDP `under` viewer. Expected
explicit-layer budget warning [5/4]. Dry run predicted panel positions
(38,21), (911,21), (38,522), (911,522), each 854x491; RDP under rectangle
(19,10) 1881x1015. Confirmed launch registered four terminal windows and
completed owned viewer launch and initial stack/focus. Remote authentication
not asserted. Selected output:

```text
joetoo-kwin: WARN: development build-info absent; native loader checks still apply
Entries: completed [5], failed [0], skipped [0]; incomplete desktop cohorts [0]
Configured layout: [5/5] windows completed ... (completed)
```

This confirms development fallback and actual launch, not a live match to
staged records or identity of a newly installed effect. Separate actual
provenance check followed.

### Live build-info validation (native X11, 2026-12-04)

Maintainer used staged records at
`~/scratch/joetoo-kwin-native-build/b1b4-h2uamqcb/image/usr/share/joetoo-kwin/build-info`.
`ls -l` showed `kwin-wayland.json` 131 bytes and `kwin-x11.json` 134 bytes,
both `-rw-r--r--`, owner joe, Dec 4 01:00. Contents match records above.
`qlist -Ive` exact query output:

```text
kde-plasma/kwin-6.7.6
kde-plasma/kwin-x11-6.7.6
Severity: 0
Result:   built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
Build-info runtime check completed successfully
```

Direct `info.check(Path(records))` and executable checker via
`JOETOO_KWIN_BUILD_INFO_DIR="$records" python3 -B libexec/joetoo_kwin_build_info.py --development`
returned success. The active D-Bus owner was **native X11**, not Wayland.
Both records exist but only active variant was checked live. No package DB or
runtime record modification, no root action, no simulated KWin upgrade; negative
revision/SDK/stale/invalid-record cases covered by offline tests. Production
missing-record enforcement and actual newly installed/loaded effect verification
remain package smoke QA. No new live Wayland provenance claim.

## 7. Administrative closure and next increment

B1–B4 build/staging and supplemental wrapper review are accepted. Engineering
commit is signed/pushed; administrative records and PR/merge remain maintainer
operations. No repeat of historical 27/27 audit or native matrix is needed
solely for this documentation change. New build-info module is validated and
signed in the integration commit; its separate personal readability review
was not explicitly recorded (bounded review during final source inventory).

**Subsequent closure (2026-12-04):** the original checker baseline and
supplemental status reporting passed native and static verification; the
maintainer explicitly accepted the helper, CLI and service changes at signed
`942e3c9`. See [BI final acceptance evidence](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md).
The historical next actions below are superseded by the current [HANDOFF](HANDOFF.md).

Next: after PR merge/fresh branch, reconcile all CLI helpers and POC 17-file
inventory (readonly and SFTP advisory/capability known omissions), synchronize
OpenRC executable defaults and preserve source/POC/production isolation, verify
source and installed lookup closure. Keep system-wide resident and build records
readable by all users, no automatic HOME initialization or service start.
Reconcile RDP initial dimensions, SFTP advisory/capability documentation and
copyright/SPDX/provenance. Then human-run source transfer plan/apply/verify/
release-check, review unlisted files and tarup. Phase 2 ebuild implements
source-only delivery, +x11, installed CPV/dependency-root checks and staged/
installed-path QA, including both compositor smoke tests. See [HANDOFF](HANDOFF.md)
and [revised contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md).
