---
name: joetoo-shellcheck-remediation-procedure
description: Investigate, decide, and deliver bounded ShellCheck remediation for Joetoo shell sources and sourced libraries, qualifying the validator and preserving runtime contracts and readable source.
status: DRAFT -- use as a guide and recommend improvements from experience
---

# Joetoo ShellCheck remediation — maintainer-directed procedure

## Purpose and authority

Apply the investigation/decision/implementation pattern in the
[Joetoo Pylint remediation procedure](../joetoo-pylint-remediation-procedure/SKILL.md)
to shell sources. Follow current AGENTS.md, active task scope, the
[source maintainability skill](../joetoo-source-maintainability/SKILL.md), and
[patch delivery skill](../joetoo-patch-delivery/SKILL.md). The maintainer owns
qualitative changes, suppressions, acceptance, commits and publication.
Do not alter protected repositories, live services, runtime data or host
configuration. A zero-warning score does not justify weakening behavior.

Use the [patch-delivery skill](../joetoo-patch-delivery/SKILL.md) for exact
working-source custody, independent Git and filesystem modes, maintainer
refinement reconciliation, language-checker selection, permission-sensitive
fixtures, integrated invocation and four separately runnable delivery phases.
Use the [canonical maintainability skill](../joetoo-source-maintainability/SKILL.md)
for novice-maintainer explanations and bounded review of recurring resource
and permission defects. These are completion requirements, not optional
formatting suggestions.

## Phase I — qualify, investigate, decide

1. Pin the current branch, commit, working bytes/modes, applicable shell
   dialects, source manifest, `validate_scripts` and ShellCheck versions,
   configuration/directives and actual invocation cwd. Distinguish committed
   source from local edits. Inventory executables, sourced libraries,
   configuration fragments and release inputs; distinguish development
   fixtures and generated files. Record skips and their reasons.
2. Qualify the validator: require actual per-file checking, success on clean
   targets and nonzero exit on syntax-valid lint-negative canaries as well as
   malformed syntax; check aggregate exit codes on mixed directory missions.
   A contextual wrapper using `shellcheck -x` alone can silently omit findings
   in sourced targets. `-a -x` reports sourced findings, including dependencies;
   a malformed sourced file may report SC1094 rather than detailed syntax.
   Record the exact tools, options, outcomes and limitations. Do not count
   unvalidated, skipped or suppressed targets as clean. A prior invalid
   contextual lint acceptance must be superseded by fresh evidence, not erased.
3. Separate **source substitution** from **context injection**. A
   `# shellcheck source=...` directive can substitute a filtered static stub
   for a complex runtime header; adding the stub to a wrapper does not prevent
   ShellCheck following another source statement. Review transitive source
   directives and context discovery before linting; do not inadvertently
   analyze the full dynamic Joetoo header. Use `-lC` for caller-dependent
   fragments where appropriate, and integrated direct/contextual CLI lint
   plus independent library lint. A directory scan skips shebang-less files;
   explicitly target actual shell libraries with `validate_scripts -lC FILE`
   (one target only), or use appropriate direct ShellCheck syntax/context.
   `-C` requires `-l`; use `-C=FILE` for an explicit static stub. The stub
   is not executed and does not replace the caller-provided runtime header. Never source executable targets merely to
   lint them. `/dev/null` redirects static analysis only; require evidence that
   the excluded dependency is either represented by context or intentionally
   not part of this validation contract.
4. Build a docket of every diagnostic by file, exact anchor, code and count.
   Deduplicate repeated findings from integrated and standalone runs, but
   preserve distinct coverage. Classify M (mechanical), J (judgment-dependent),
   V (verification-dependent), F (functional concern). Inspect callers,
   callees, tests, dynamic scopes, configuration precedence and safety gates.
   State evidence, alternatives, recommendation, verification requirements
   and approval state. Keep possible functional defects separate; do not
   change behavior without a distinct maintainer decision.
5. Close decisions interactively, in coherent groups. Prior approvals apply
   only to sufficiently comparable constructs. Record exactly which edits and
   suppressions are authorized. Then produce one consolidated verified patch
   when feasible; reopen only genuinely new decisions.

## Recurring finding families

| Finding | Investigation and recommended decision criteria |
| --- | --- |
| SC2086, quoting | Check intended splitting/globbing, argument cardinality, empty operands, pathname safety and shell dialect. Quote complete pathnames/arguments where appropriate; never quote a deliberately split expression blindly. |
| SC2004, arithmetic | Check operand type, array/subscript semantics, evaluation and injection risks. Remove unnecessary `$` only when meaning remains equivalent. |
| SC2016, literal strings | Determine who evaluates the embedded language (jq, awk, sed, regex, trap, format). Preserve literal variable references, whitespace, escaping, argument bindings and right-hand comments. Do not convert jq strings to double quotes to satisfy lint. |
| SC2154, external variables | Identify exact providers, initialization/order, scalar/array type and caller-local dynamic scope; compare integrated and standalone reports. Do not add runtime dummy assignments, exports or defaults merely for lint. Consider appropriate static-only context or narrow justified suppressions. |
| SC2034, unused assignments | Trace actual direct/indirect use (`varlist`, indirect expansion, sourced consumers, exported child environments). Retain verified consumers; remove genuinely dead variables only with authorization. |
| SC2174, mkdir | Check `-p`, explicit mode, caller umask, existing directory behavior, ownership, symlink checks and privacy requirements. New intermediate directories get umask-derived permissions (GNU mkdir ensures required owner write/search); existing directories are unchanged. Probe modes in a disposable tree. |
| SC1090/SC1091/SC1094, sources | Inspect exact source paths, directives, context resolution and parsing. Do not ignore a real parse error or widen source search to expensive dynamic headers. |
| Pseudo-booleans | Joetoo TRUE/FALSE are string conventions; verify actual header contract. Preserve tests, return codes and quoting rather than treating them as arbitrary integer truth values. |

## Phase II — internal implementation passes

**A.** Apply approved mechanical edits only; preserve complete-file content,
comments, shebangs, modes, names, metadata tags, configuration precedence,
argument order, return values, pipelines, PIPESTATUS, traps, file descriptors,
resource ownership and announce/act/report behavior. Never alter `set -e`,
`pipefail`, permissions or process lifetime just to remove lint.

**B.** Apply approved suppressions with truthful adjacent explanations.
ShellCheck directives normally cover the next complete command, including
an existing compound command; a directive before the first command may have
file scope. Check scope with the installed version. A single directive does
not automatically cover a sequence of standalone assignments. Prefer a
narrow existing block when safe; otherwise use per-statement directives and
one rationale for the related group. Preserve incremental jq assignments and
inline/right-hand comments. Avoid new braces/subshells solely for lint unless
explicitly authorized and equivalence verified. Never apply blanket warning
exclusions or obscure new unrelated findings. Verify independently that the
intended findings disappear and no other findings are concealed.

**C.** Validate complete source syntax in the actual dialect without execution;
compare complete-file changes against exact authorized anchors (including
comment insertion and only enumerated executable differences). Shell has no
Python AST-equivalence guarantee; use literal argument comparisons, focused
probes and project regressions where appropriate. Run actual installed lint
for integrated and standalone targets; inspect full outputs and exit statuses.
Check shebang, path coverage, mode, Git whitespace, and all intended files.
For a temporary candidate, resolve static source directives to the candidate
rather than the original checkout; do not silently claim success from checking
old dependencies. If a producer cannot run actual lint, disclose the blocker
and require a complete-source recipient preflight before application.

## Delivery and acceptance

Follow the patch-delivery skill: exact full-file pins and modes, one
checksum-verified ZIP for related files, commit-free isolated Git fixture,
actual application from the prescribed cwd, explicit applied-path and hash
verification, separate maintainer preview and application. A generated patch
may be necessary when complete source cannot be transferred to the producer;
require complete local source identity and real validation before application.
Test rejection controls, preserve unrelated changes and never auto-apply.

Record warning disposition counts, source identities, all suppressions and
rationales, mechanical differences, validator canaries and actual test output.
Report unrun checks and separately scoped findings; the maintainer decides
acceptance and signed commit/push. Revalidate after changes. Do not reopen
historical gates or claim native qualification from headless tests.

## Completion criteria

Every reported occurrence is fixed, justified and scoped, separately deferred,
or recorded as a functional concern; every qualitative choice is approved;
actual lint and regressions support the intended scope; prior false success
is explicitly corrected; and the maintainer has a reviewable patch and
honest evidence. Improve this DRAFT skill using observed failure modes, not
speculative machinery.
