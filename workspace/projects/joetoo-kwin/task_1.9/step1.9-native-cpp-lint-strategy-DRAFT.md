# Step 1.9 — native C++ lint and remediation strategy (DRAFT)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

Status 2026-12-03: proposed workflow, not executed or accepted. Applies to
#24 adapter.cpp, #25 x11.cpp, #26 channel.h and related CMake commentary.
Preserve accepted Step 1.6 contracts; no installation, loading, live close,
service changes or source transfer. The maintainer has Cppcheck installed on
gmki91; actual version, SDK availability and findings remain to establish.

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
variant macros. Select installed Qt and POSIX models with `--library=qt`
and `--library=posix`; do not mistake library models for complete KWin ABI
knowledge. Run with `--enable=warning,style,performance,portability,information`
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

## Remediation docket and decision rules

Keep raw compiler diagnostics and Cppcheck findings distinct, deduplicate
by ID/location/context across translation units and variants, and identify
all header-origin findings. Categorize findings as M (mechanical), J
(judgment), V (verification/model/configuration), F (functional concern).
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

1. Maintainer runs read-only baseline discovery and isolated CMake/Cppcheck
   commands; sends exact diagnostics and build results.
2. Cloud collaborator prepares consolidated C++ finding docket and proposed
   per-finding dispositions; maintainer approves; verified patch only then.
3. Complete Doxygen/inline reviews #24, #25, #26 and related CMake comments;
   validate and obtain separate per-file maintainer acceptance. Record evidence.
4. Finalize reusable C++ lint skill if the workflow proves useful; continue
   Step 1.9 integration without reopening the 24 accepted production audits.
