# Step 1.9 — native C++ lint and remediation strategy (DRAFT)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

Status 2026-12-03: DRAFT, initial Wayland build and partial analyzer workflow
exercised; complete adapter analysis and native-X11 build/lint pending. Applies
to #24 adapter.cpp, #25 x11.cpp, #26 channel.h and related CMake commentary.
Preserve accepted Step 1.6 contracts; no installation, loading, live close,
service changes or source transfer. See observed baseline below.

## Baseline and tooling

Pin branch, HEAD, working bytes, SHA-256 and index modes for the three files
and CMakeLists.txt. Record Cppcheck, compiler, CMake and SDK versions.
The CMake project uses C++20, AUTOMOC, exact KWin 6.7.6 or KWinX11 6.7.6,
Qt6 Core/DBus/Widgets and XCB. Build configurations differ in compositor
library, plugin namespace and compile definitions. Do not substitute guessed
include paths or compile the effect as a standalone generic C++ file.

Use a fresh out-of-tree CMake build with a Makefiles or Ninja generator and
`-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`; build without installing to generate
moc output and establish compiler acceptance. Start with Wayland (includes
XWayland helper). If the exact separate native-X11 SDK is available, also
configure/build the `-DJOETOO_KWIN_X11=ON` variant; otherwise record it as
unrun, not passed. No change to optional native-X11 packaging policy.

Use Cppcheck's `--project=.../compile_commands.json` with `--file-filter`
for adapter.cpp/x11.cpp, allowing their included channel.h to be analyzed
in context. Inspect database entries before linting, including C++20 and
variant macros. Explicitly select `--std=c++20` for analysis (GCC 16 defaults
to GNU C++20 and CMake may omit an explicit standard flag). Use POSIX model
`--library=posix` for both files and Qt model `--library=qt` for adapter.cpp.
Do not mistake library models for complete KWin ABI knowledge. Use
`--check-level=exhaustive` for these small translation units and
`--checkers-report=...` when investigating coverage; report active checker
counts as coverage information, not scores. Run with
`--enable=warning,style,performance,portability,information`
`--inline-suppr` and `--error-exitcode=2`; retain complete output, rule IDs,
source locations, exit status, missing-include/configuration diagnostics.
Use the installed version's help to verify flags. Do not equate exit zero
with complete coverage. Investigate missing project/generated headers;
record system/library-model limitations rather than blindly suppressing.
Check both variants where available. Run `--check-config` separately to
diagnose preprocessing inputs; it is not the normal analysis pass. Analyze
the test-only XCB branch via
existing isolated regression build; if additional analysis is needed use
its exact compile flags. Do not use `--force` or `--enable=all` by default,
which may explore impossible configs or create unused-public-interface noise.
Use `--inconclusive` as a separate optional investigative pass.

References: https://cppcheck.sourceforge.io/manual.html and
https://cmake.org/cmake/help/latest/variable/CMAKE_EXPORT_COMPILE_COMMANDS.html.

## Production build and packaging constraints

Use the upstream CMake specification that the Gentoo ebuild will exercise.
Follow Section 3 of the
[packaging contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md)
for native build, SDK/ABI compatibility, compiler selection, installation paths,
version-aware rebuild policy and binpkg compatibility. Do not duplicate that
contract here. Record CMake configuration warnings and compiler diagnostics
separately from Cppcheck findings. Changes affecting build targets, language
requirements, SDK selection or installation paths are explicit build-policy
changes, not comment-only edits. Keep analyzer definitions/workarounds outside
production compiler settings; do not modify generated Qt code or weaken ABI
checks to satisfy analysis. Retain generated databases and reports in external
build directories, not the curated release inventory.

## Observed gmki91 baseline and current findings (2026-12-03)

The maintainer reported the following development results before the handoff
record commit `1ce72e8` (which changed only task documents):

- Cppcheck 2.20.0; CMake 4.3.4; GNU Make 4.4.1; GCC Hardened 16.2.1
  (compiler selected through `/usr/lib/distcc/bin/c++`); XCB 1.17.0;
  Qt 6.11.3; installed KWin and KWinX11 6.7.6. The demonstration reported
  `arrayIndexOutOfBounds` with exit 0 by default; use explicit error exit code.
- Wayland out-of-source configure, compilation database generation, AUTOMOC,
  compilation and link succeeded; output helper 29 KiB and effect 385 KiB.
  Local preprocessing/linking used gmki91; distcc compiled adapter.cpp and its
  generated effect moc unit on gmki92, helper units locally. No install/load.
- CMake emitted KDEInstallDirs warnings because GNUInstallDirs variables were
  already set. The compile database used GCC's default C++20 dialect without
  explicit `-std=`. Compiled helper path: `/usr/libexec/joetoo-kwin-close-x11`.
- Initial combined Cppcheck: `normalCheckLevelMaxBranches` and
  `constVariablePointer` (x11.cpp:136); generated adapter.moc
  `preprocessorErrorDirective`; analysis exit 2 and critical checker summary.
- Installed `/usr/include/qt6/QtCore/qtmetamacros.h` and generated adapter.moc
  both require `Q_MOC_OUTPUT_REVISION=69` (Qt 6.11.3). Adding this definition
  to Cppcheck only resolved its moc preprocessing check: `--check-config`
  returned 0. Normal exhaustive adapter analysis nevertheless stopped at
  `unknownMacro` for `KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED` (adapter.cpp:323),
  exit 2 and critical checker summary. A complete adapter inventory is not yet
  established; inspect the installed SDK macro before modeling it. Do not
  omit the support/default-enable logic silently or alter production code.
- Exhaustive helper-only analysis with `--std=c++20 --library=posix`
  completed: one `constVariablePointer` style finding, no reported branch
  limit, active checkers 172/186 (not a score), exit 2. Header is included in
  this translation unit; full adapter/header analysis remains pending.
- `python3 -m unittest discover -s tests -p 'test_managed_close*.py'`
  ran 65 tests in 2.786 s, OK. No skips reported. No new live or packaged QA.

The maintainer agreed with the following proposed dispositions on 2026-12-03;
this is approval of the directions, not a claim that patches have been applied
or that proposed CMake implementation choices have been verified.

| ID | Track | Disposition and status |
| --- | --- | --- |
| V1 | Verification | Verified analyzer-only moc revision 69 for this Qt environment; derive/check against actual SDK for future runs. |
| V2 | Verification | Use exhaustive analysis for these small native files; helper branch-limit report eliminated. |
| M1 | Mechanical | Proposed const pointee at x11.cpp:136; approved direction, not yet changed; compile/test with final docket. |
| V3 | Verification | New unknown KWin factory macro; open. Inspect actual definition/import/expansion and model precisely or document limited coverage; no blanket suppression. |
| B1 | Build policy | Investigate KDEInstallDirs-before-Qt ordering; compare install variables, helper path and isolated staged destinations before accepting change. |
| B2 | Build policy | Propose CMAKE_CXX_STANDARD_REQUIRED ON, preserve GNU extension compatibility; verify builds. |
| B3 | Build policy | Investigate configurable exact SDK version (default 6.7.6); no relaxation of exact compatibility or new 6.8 release gate. |
| B4 | Build policy | Coordinate one common helper install with separate compositor build directories; final ebuild implementation pending. |

C++ lint results are not acceptance of audits #24–#26. Exact source hashes,
complete adapter diagnostics, native-X11 configure/build/lint, and final
approved remediation and commentary verification remain to establish.

## Remediation docket and decision rules

Keep raw compiler diagnostics and Cppcheck findings distinct, deduplicate
by ID/location/context across translation units and variants, and identify
all header-origin findings. Categorize findings as M (mechanical), J
(judgment), V (verification/model/configuration), F (functional concern),
and B (build policy: CMake/SDK/install/ebuild-related disposition).
For each, inspect actual code, callers, relevant SDK/protocol and tests;
propose exact correction or reason to preserve, expected behavior/ABI impact,
and focused validation. Require maintainer disposition before consolidated
remediation; functional defects or redesigns are separately authorized.
Do not automatically refactor, replace raw pointers with owning pointers,
change Qt signals/slots or exported signatures, narrow casts or reorder
short-circuit guards merely to quiet an analyzer. Compiler and analyzer
findings are not proof of defects or equivalent semantics.

If justified, prefer a narrowly scoped `// cppcheck-suppress ID` immediately
before the reported construct, with adjacent concrete rationale, enabled by
`--inline-suppr`. Investigate unmatched suppressions and any new diagnostics.
Do not blanket-disable categories, suppress all missing includes, or set an
arbitrary numeric cleanliness score. Aim for no unexplained diagnostics under
selected profile with exact suppression inventory; document coverage limits.
Treat line length and compact statements separately (proposed advisory 100
columns for code; attached audit prompt prefers 80-character comment lines).
No clang-format or clang-tidy bulk fixes, additional tool installation or
validate_scripts integration is necessary for this increment. Reusable skill
policy should be finalized after the real findings and maintainer decisions.

## Commentary pass and validation

Follow the maintainer audit prompt and source-maintainability skill, with
Doxygen-compatible `/** ... */` (or `///`) contracts and adjacent tutorial
comments. Explain ownership, QObject lifetime, QPointer/unique_ptr, callback
captures, session bus authority, XCB request/reply and fence ordering, fd
ownership and SCM_CREDENTIALS, bounded watchdog/deadline, and precise failure
semantics. Explain CMake's exact ABI, AUTOMOC and distinct install paths.
Do not claim that current summarize_header parses Doxygen. No executable
changes during commentary audit; compare full token streams or compiler
preprocessed output with line-marker/source-location effects handled
explicitly, preserving literals, preprocessor directives, macros and moc
semantics. Simple regex comment stripping is insufficient. Rebuild both
available variants and rerun Cppcheck, confirm same authorized suppressions,
run focused native/broker/CLI tests. Check modes, hashes, whitespace, exact
paths and final committed revision. No AST/token claim without actual proof.

Existing offline tests: `tests/test_managed_close_native.py` compiles the
helper with JOETOO_CLOSE_TEST_FD and exercises synthetic XCB and private
credential channels; `tests/test_managed_close.py` and
`tests/test_managed_close_cli.py` cover broker/CLI contracts. Use
`python3 -m unittest discover -s tests -p 'test_managed_close*.py' -v` after
reviewing dependencies and skips. Record actual counts/skips, do not infer
native compositor behavior from offline testing. Live tests, loading and
packaged-path QA remain separate maintainer-controlled actions.

## Ordered next actions

1. Retain successful Wayland build and 65-test baseline; establish native
   source hashes/modes. Reconcile adapter factory macro analysis (V3), capture
   complete diagnostics and configure/build/analyze the available native-X11
   SDK variant. Keep exact SDK version protection.
2. Consolidate remaining findings with approved preliminary M/V/B dispositions;
   obtain any additional maintainer decisions before executable or CMake changes.
   Use verified patch delivery, separate build-policy validation and focused tests.
3. Complete Doxygen/inline reviews #24, #25, #26 and related CMake comments;
   validate and obtain separate per-file maintainer acceptance. Record evidence.
4. Finalize reusable C++ lint skill if the workflow proves useful; continue
   Step 1.9 integration without reopening the 24 accepted production audits.
