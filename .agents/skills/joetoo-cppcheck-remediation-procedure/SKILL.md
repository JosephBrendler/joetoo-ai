---
name: joetoo-cppcheck-remediation-procedure
description: Establish actual C/C++ build and Cppcheck baselines, classify and remediate findings with maintainer approval, verify suppressions and regressions, and preserve production build policy. Use for Joetoo native-source audits, not deployment.
---

# Joetoo C/C++ static-analysis and remediation procedure

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

## Scope and authority

Use with the applicable AGENTS.md, joetoo-source-maintainability and
joetoo-patch-delivery skills. Inspect actual sources, build descriptions,
callers, headers, tests and current task authorization. Do not edit protected
repositories, install/load native modules, invoke live services, or commit.
The build system and packaging contract remain authoritative. Analysis-only
workarounds must not leak into production flags, ebuilds or curated sources.

Use the [patch-delivery skill](../joetoo-patch-delivery/SKILL.md) for exact
working-source custody, independent Git and filesystem modes, maintainer
refinement reconciliation, language-checker selection, permission-sensitive
fixtures, integrated invocation and four separately runnable delivery phases.
Use the [canonical maintainability skill](../joetoo-source-maintainability/SKILL.md)
for novice-maintainer explanations and bounded review of recurring resource
and permission defects. These are completion requirements, not optional
formatting suggestions.

`validate_scripts` is not a C/C++ checker. Use Cppcheck and the actual native
build/syntax workflow; JS uses ESLint and appropriate syntax/tests. The same
review/decision/remediation/qualification principles apply, not the same checker.

## 1. Establish reproducible baseline

- Record branch, HEAD, full source hashes/modes, tool versions, compiler,
  language dialect, SDK identities, build variants and relevant configuration.
- Configure and build out of source with the actual build system. For CMake,
  use a supported generator with `CMAKE_EXPORT_COMPILE_COMMANDS=ON`. Build
  before analyzing when generated files such as Qt moc output are required.
  Respect compiler/toolchain selection; never hard-code a production compiler.
- Inspect the database entries, flags, include paths and preprocessor defines
  for each owned translation unit. Analyze included project headers in
  context, including all materially distinct supported variants. Record
  unavailable variants as unrun, not passed. Keep test-only configurations
  distinct; test them with their actual flags and isolated regression suite.
- Use `--project` and an appropriate `--file-filter`, installed library
  models and explicit language standard. Run `--check-config` separately.
  For small native files, prefer `--check-level=exhaustive` when supported;
  enable warning, style, performance, portability and information, plus
  `--error-exitcode=2`. Verify installed help. Do not use `--force`,
  `--enable=all` or `--inconclusive` indiscriminately. Capture full logs and
  checker reports. Exit zero or an active-checker fraction is not coverage
  proof or a numeric cleanliness score.

## 2. Resolve analysis configuration without altering production

If Cppcheck cannot parse an external macro, inspect the actual SDK definition
and compare `-E` preprocessing before and after an analysis-only adjustment.
Use real headers and definitions preferentially, not invented stubs. In the
validated joetoo-kwin Qt/KWin case, adding `-I` on the command line did not
resolve the imported system include. A derivative compilation database with
only the selected KWin `-isystem PATH` converted to `-IPATH` did. Verify the
original database remains byte-identical, the matching header is processed,
and the factory macro expands with all support/default-enable/create bodies.
Discover the Qt moc revision from the actual installed header and generated
moc guard; require agreement before adding its definition to Cppcheck only.
Do not mask `unknownMacro`, preprocessing errors, missing includes or critical
checker reports to obtain a clean result. Document residual model limitations.

## 3. Classify findings and approve dispositions

Keep raw compiler, analyzer, external SDK and build-policy findings distinct.
Deduplicate owned-source diagnostics by rule, source location and context;
retain full per-variant reports, including header origins. Do not edit external
headers or hide warnings wholesale. Review new external findings, especially
errors or contract-affecting changes; a changed SDK inventory is not necessarily
an owned-source defect. Record the approved external baseline when needed.

| Track | Action |
| --- | --- |
| M | Mechanical: propose exact minimal correction and verify semantics. |
| J | Judgment: preserve or correct after inspecting actual intent and API. |
| V | Verification: resolve configuration, model or coverage limitations. |
| F | Functional: separate authorization and focused behavior tests. |
| B | Build policy: separate SDK, CMake, installation and packaging validation. |

Explain each finding, source evidence, proposed exact correction or reason to
retain, expected ABI/behavior impact and tests. Obtain maintainer disposition
before executable changes; never refactor just to satisfy an analyzer. Preserve
short-circuit order, ownership, protocol, exported interfaces and Qt semantics.

## 4. Narrow suppressions and negative controls

Use adjacent `// cppcheck-suppress ID` or `// cppcheck-suppress[ID1,ID2]`
with concrete rationale immediately above the directive. Do not suppress a
whole file/category or change system macros. Keep directive, rationale and
target together in later commentary/formatting edits. For every relevant
translation unit and variant, retain an unsuppressed control and compare
with `--inline-suppr`: approved targets must be detectable without suppression
and disappear with it; unrelated diagnostics must remain visible. Header
findings may be context-specific; do not demand an unmatched suppression in
a translation unit that never reports the finding. Prove all approved targets
in their intended contexts. Flag stale/unmatched suppressions and unexpected
changes to checker coverage. Acceptance is zero **unexplained owned-source**
findings, not necessarily process exit zero when external SDK findings remain.
Never treat a newly discovered source directive as approved merely because it
exists: reconcile its IDs, target and rationale with the maintainer docket.

## 5. Validation and delivery

Use verified patch delivery against the exact pre-edit bytes. Run applicable
complete builds, negative-control analysis, focused regression tests and
mode/hash/whitespace checks after every stage and independent post-application
parity verification. Repeat expensive builds only when identity, environment
or changed contracts warrant it; disclose unavailable qualification. Separate commentary-only work: compare complete tokens or real
compiler preprocessed output with source locations handled explicitly; retain
macros, literals and suppression targets. Do not claim AST/token equivalence
without proof. Use Doxygen-compatible contracts and tutorial inline comments
per the maintainability skill. Record counts/skips, coverage limitations,
external diagnostics, tool versions, logs and final signed source checkpoint.
Never infer live-compositor or installed-package behavior from offline tests.

## Proven project implementation and limits

`workspace/projects/joetoo-kwin/tools/joetoo-kwin-cppcheck` implements the
project-specific profile developed at `c5388fc`. See the task's native C++
strategy and remediation evidence for commands, original results and limits.
Its reusable wrapper discovers versions and counts; `--expect-report` is an
optional exact diagnostic-profile check for a stable environment/line map.
It deliberately refuses unfamiliar database forms and unsupported suppression
syntax. It is not a generic CMake/Qt parser or evidence of all-branch coverage.
The original stage-pinned `validate_native.py` remains in the remediation
bundle as historical evidence. Do not ship these development tools in the
production source archive or add Cppcheck as a runtime dependency.
