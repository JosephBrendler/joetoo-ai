# Step 1.9 — resident JavaScript audit #23 acceptance evidence

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**ACCEPTED by the maintainer, 2026-12-03, on gmki91.** This records
source maintainability acceptance, not a new native or installed-package
acceptance. The maintainer reported completed personal review and explicitly
accepted after final verification of the committed source.

## Source custody and chronological checkpoints

Branch: `task/joetoo-kwin-step1.9-packaging-integration`.

| Checkpoint | Commit |
|---|---|
| Original source before ESLint remediation | `be9eb4c469c3d3ec4a86d208ca10ebe2f75c56a1` |
| Signed/pushed ESLint remediation | `5cfd04c1cc7575c64b6ca7836a2bebc8743763dc` |
| Signed/pushed readability acceptance | `c144cfd317f8c6fa5f2126f899ba671d752c1d02` |

The final acceptance commit changes the resident and the repository
source-maintainability skill; GitHub verified its signature. The maintainer
also updated the patch-delivery skill to require runnable conversational
instructions. No production manifest changes were needed.

## Lint setup and approved dispositions

Node.js 26.12.1 and npm 11.20.0 on gmki91. The initial ESLint 9.39.4
experiment reported 29 warnings, no errors. Supported ESLint 10.16.0
reproduced the same findings with the explicit development-only
`tools/eslint-kwin.config.mjs`. ESLint was installed by the maintainer
under `$HOME/.local` (executable symlink in `bin`, package under
`lib64/node_modules`); no permanent PATH change or root npm install.
No npm project metadata, browser globals or Node shebang was needed.
The resident runs inside KWin, not Node.js; Node supplies development checks.

| ID | Finding | Count | Accepted disposition |
|---|---|---:|---|
| M1 | Lines over 100 columns | 64 | Wrap without executable changes |
| M2 | Local activation timestamp loose equality | 1 | Strict null comparison; initialization and assignments verified |
| J1 | Shadowed identifiers | 3 | Private scoped renames: finishInitialLayout, statusPayload, finishSingleLower |
| J2 | KWin tile loose null checks | 3 | Preserve null/undefined semantics; localized rationale and suppression |
| J3 | Complexity | 10 | Retain ordered guards and closure state; localized rationale and suppression |
| J4 | Statement count | 1 | Retain existing 51-statement callback; localized suppression |
| V1 | Unused exception bindings | 11 | Explicit `_unusedError` convention with narrow ESLint ignore pattern |
| Total | | 93 | 79 corrections/naming changes, 14 justified suppressed findings |

The 29 ESLint findings were `no-unused-vars` 11, `complexity` 10,
`eqeqeq` 4, `no-shadow` 3, `max-statements` 1. There are 13 suppression
directives for the 14 retained findings (one combined directive).
No broker/Bash interface names, JSON contracts, shortcut names or test
fixtures changed. Avoid unverified Qt engine syntax for optional catches.

## Remediation preflight and application

Maintainer ran the checksum-verified `step1.9-audit23-eslint-remediation-v1.zip`
preflight on gmki91. Exact original resident SHA-256:
`f37c92ea5e58b5aac561277f80a93576f805ef87021915b5ea62747f77422e77`.
Original config SHA-256:
`155baf0cff82781973bde38d02fc0414dc72ad6c71064bea69478c013f064fae`.
The generated patch SHA-256 was
`a6ac48bb402fabd34ef098b6b5faa099e45a0a98bfab61e96069244e09421d71`.

Reported preflight results: original warning inventory reproduced; baseline
180/180 JS tests; wrong-source negative control rejected; actual application
in temporary nested Git fixture, both paths applied cleanly; complete AST
parity after exactly 42 approved identifier nodes and one equality operator;
original comments preserved; unauthorized literal-change negative control
rejected; zero errors/warnings, exact 14 suppressed findings (10 complexity,
3 eqeqeq, 1 max-statements); candidate 180/180 JS tests; real checkout unchanged.
Actual application of both files succeeded; candidate hashes, Node syntax,
ESLint, line lengths, regression and whitespace passed. Resident 58,708 bytes,
mode 644; configuration 2,469 bytes, mode 644. Remediated resident SHA-256:
`575760899ece8d5af9ff24c6e9aea404d11aa02e81dcef3b75badeeb1c4bec42`.

A second extraction attempt exited at the existing-directory guard; it did
not repeat preflight. Future snippets should emit explicit failure diagnostics.

## Commentary and review

The `step1.9-audit23-jsdoc-v1.zip` increment uses conventional JSDoc for
module and function contracts, block/single-line comments for implementation
mechanics, and preserves literal comment anchors used by regression tests.
The revised source-maintainability skill records the agreed conventions.
The resident's documentation addresses:

- ordinary, optional and SDL placement, request identity, preserved fields,
  expiration, geometry convergence and asynchronous broker completion;
- window UUIDs, inventory revisions, snapshots and signal subscriptions;
- TigerVNC XID-to-UUID correlation and broker-owned authorization;
- initial layout cohort validation, one-shot activation, asynchronous focus
  observation, bounded timers, signal cleanup, and final readback;
- single-lower participating/protected window distinctions, exact target,
  authorization and peer-order/geometry evidence; and
- control-focus capture/restore independent of managed ownership.

Historical milestone prose was reconciled with current behavior. Executable
code, test extraction anchors and suppression directives/rationales/targets
were preserved. The maintainer reported candidate manifest checks, Node syntax,
ESLint, zero long lines, 180/180 JS regression and whitespace success, then
completed personal review and made additional comment edits before committing.
The final committed diff contained only comment changes in the resident.

## Final verification of committed source — maintainer transcript excerpt

The final run on gmki91 verified clean HEAD `c144cfd317f8c6fa5f2126f899ba671d752c1d02`,
compared against the accepted lint-remediated commit (not the earlier comment
candidate), and reported:

```text
=== VERIFY COMMITTED BASELINE ===
README.txt: OK
documentation.py: OK
prepare_preflight.py: OK
verify_ast.cjs: OK
=== EXACT EXECUTABLE TOKEN AND AST COMPARISON ===
PASS: exact executable tokens and AST; all 13 suppression directives, rationales and targets unchanged
=== SYNTAX VALIDATION ===
PASS: syntax validation
=== FINAL ESLINT VALIDATION ===
v10.16.0
PASS: ESLint validation
=== LINE LENGTH VALIDATION ===
Lines exceeding 100 columns: 0
=== JAVASCRIPT REGRESSION TESTS ===
1..180
# tests 180
# suites 0
# pass 180
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 219.275947
=== COMMITTED WHITESPACE VALIDATION ===
=== FINAL SOURCE IDENTITY ===
663498876de4087fc8f9f5d04f6f7ce5aefb1a36bd01ed54fdf4b16297e6ed68  joetoo-kwin-resident.js
91fd0a72a4dc653c064c498f23e57742009eb08780d184ef9831b5ee6e7316ec  tools/eslint-kwin.config.mjs
100644 be36f6e3fbf8e26e89d2ce9277f42885127a72d1 0       joetoo-kwin-resident.js
100644 50a376d52bfa403b0ada3e4de8a5bd0bf35ee7d3 0       tools/eslint-kwin.config.mjs
644 75625 joetoo-kwin-resident.js
644 2469 tools/eslint-kwin.config.mjs
PASS: final audit #23 verification completed
```

Final explicit maintainer acceptance followed the transcript. No unresolved
source-audit blocker remains for #23. Neither fresh live KWin runtime testing
nor a new full Python regression was required or claimed for this increment.
`validate_scripts` integration, persistent PATH policy and a possible ESLint
config comment referring to the skill remain deferred/nonblocking. Native
build and installed/package QA remain separate gates.

## Next

24/27 production files accepted; audit #24 adapter.cpp, #25 x11.cpp and #26
channel.h, with related CMake commentary. Establish C++ static-analysis/build
baseline and approved finding dispositions before executable remediation;
see [draft native lint strategy](step1.9-native-cpp-lint-strategy-DRAFT.md).
