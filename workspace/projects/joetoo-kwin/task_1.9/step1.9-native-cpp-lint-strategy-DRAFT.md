# Step 1.9 — native C++ lint and remediation strategy (DRAFT)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

Status 2026-12-04: lint/F1 accepted at `c5388fc`; initial commentary and
workflow validated at `3d6106a`; three native source audits accepted at
`6b972b9` and merged through PR #38. B1–B4 passed actual native builds,
staged installation and development Cppcheck; the wrapper's supplemental
readability review was personally accepted and signed/pushed at `34f353e`.
See [native build integration evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md). No packaged install/load/live close or upstream transfer is claimed.
See [native readability acceptance evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) and the
[prior native C++ remediation evidence](step1.9-native-cpp-remediation-evidence-2026-12-03.md).

## Baseline and tooling

Pin branch, HEAD, working bytes, SHA-256 and index modes for the three files
and CMakeLists.txt. Record Cppcheck, compiler, CMake and SDK versions.
The CMake project requires C++20, ECM 6, AUTOMOC, installed KWin or KWinX11
SDK (AUTO; exact 6.7.6 override for reproduction), Qt6 Core/DBus/Widgets
and XCB. Configurations differ in compositor library, plugin namespace and
compile definitions. Do not substitute guessed include paths or compile the
effect as a standalone generic C++ file.

Use a fresh out-of-tree CMake build with a Makefiles or Ninja generator and
`-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`; build without installing to generate
moc output and establish compiler acceptance. Start with Wayland (includes
XWayland helper). Native-X11 development coverage is also mandatory: use
`-DJOETOO_KWIN_X11=ON -DJOETOO_KWIN_X11_BUILD_HELPER=ON`. If the SDK is
unavailable, record that required development coverage as unrun, not passed.
Production native-X11 delivery is optional and default-on for Version 1;
production Wayland owns the single common helper.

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

## Observed gmki91 baseline and accepted remediation (2026-12-03)

Native C++ remediation and separate F1 alignment accepted at signed/pushed
`c5388fc` (2026-12-03), following packaging/strategy `ad76ab0`. Both
KWin 6.7.6 variants build; exhaustive Cppcheck controls detect four
approved suppressed findings, zero unexplained project diagnostics,
31/11 retained SDK findings and 172/186 active checkers. Both independent
65-test regression runs passed without skips. See [native C++ remediation evidence](step1.9-native-cpp-remediation-evidence-2026-12-03.md).
This is remediation acceptance, not commentary or live/packaged QA.

V1: derive Qt moc revision from the actual header and generated guard.
V2: exhaustive profile. V3: derive a separate compilation database,
reclassifying only adapter SDK `-isystem` to `-I`; verify factory bodies.
Extra command-line `-I` alone failed. V4: preserve and classify all
external SDK diagnostics without blanket suppression.

M1–M3 and J1 corrected; J2–J5 retain three directives for four findings.
F1 alignment separately approved and validated. No further executable
remediation is authorized by this record.

B1–B4 passed actual 6.7.6 build/stage and exact mismatch rejection on gmki91.
The accepted wrapper has Pylint 10.00/10 and exact diagnostic report parity
across both development variants. Do not add a KWin 6.8 release gate.

## Repeatable project validation

From the project directory run `tools/joetoo-kwin-cppcheck --self-test`
and `tools/joetoo-kwin-cppcheck --variant both`. The new wrapper derives
actual SDK and moc inputs, retains unsuppressed/enabled comparisons and
logs in a fresh external scratch directory, and records `report.json`.
Require zero unexplained project diagnostics, all approved suppression
targets verified and focused regressions without skips. Review external
SDK changes rather than fixing or suppressing them automatically.
`--expect-report PATH` pins the same tool/profile, line-specific diagnostic
inventory, suppression targets and test count; after commentary moves
lines, compare remapped targets explicitly instead of ignoring differences.
Do not assume a new directive is approved simply because the tool finds it.
The original strict validator is retained in the historical remediation
bundle; current wrapper is not part of the production manifest.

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
validate_scripts integration is necessary for this increment. Use the reusable `joetoo-cppcheck-remediation-procedure` skill; its
project wrapper must be verified before relying on it.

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

## Commentary/workflow verification

The maintainer-operated Cppcheck workflow and commentary checks passed on
2026-12-03: all original C++ lines preserved, 279 comment lines added;
eight normalized compiler-preprocessed translation units identical;
both variants built and the same four approved findings were detected
without suppressions, zero unexplained project findings with them,
31/11 external SDK findings unchanged, and 65 focused tests passed.
The related CMake comment-only patch also passed both builds, pinned
report comparison, 65 regressions and source checksum verification.
The workflow and initial commentary were committed at signed `3d6106a`.

The maintainer completed personal review of #24–#26, signed/pushed
`6b972b9` (2026-12-03), and supplied final SHA-256 values and a clean diff
check. Both native variants configured/built; moc revision 69; four expected
raw project diagnostics, zero after approved suppressions, zero helper
findings, unchanged 31/11 external SDK findings and 65/65 focused regressions
(`cppcheck-ha_noiw9`). Initial metadata/native README review was accepted
at `49fe2f6`. See [native readability acceptance evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) for the
chronology, exact source identities, suppression correction and review limits.
No new live or packaged-path QA is claimed.

Keep suppression rationale, directive and diagnostic target together when
wrapping code; a token-equivalent change can move the diagnostic line and
invalidate the suppression. Validate both modes and reject unmatched directives.

## Ordered next actions

1. Audit administrative closure and PR #38 merge are complete. See
   [merge evidence](step1.9-pr38-merge-closure-2026-12-03.md) and [HANDOFF.md](HANDOFF.md).
2. B1–B4 and supplemental wrapper acceptance are recorded at `34f353e`;
   complete administrative PR closure using the linked evidence.
3. Continue installed-path/runtime-inventory reconciliation and release
   provenance without reopening the 27 accepted audits.
