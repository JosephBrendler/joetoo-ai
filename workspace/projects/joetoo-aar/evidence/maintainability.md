# Initial-development comprehension audit

Status proposed: **VALIDATED**, pending maintainer acceptance and independent
cloud review. This is source review evidence, not an acceptance grant.

Applied `joetoo-source-maintainability` and the inspected historical stabilization
method throughout initial code/test development. Reread each complete production
function and its return paths; checked contracts against the actual dependencies
and exercised the actual metadata parser in a disposable fixture.

| Function | Inline blocks explained and reviewed |
| --- | --- |
| `_aar_invalid` | Diagnostic independent of broken messaging; empty outputs mean not attempted; invalid-interface status |
| `report_action` | Arity before nounset expansion; bounded canonical decimal validation before arithmetic; configured versus explicit empty text; positional frame and immediate capture; expected bit 0 versus whole-mask anomaly; extra bits and success-after-report-fault warning; decoder guard; publish after callbacks; action precedence |
| `_aar_invoke` | Why a child function shifts away six saved operands; quoted argv boundaries and current-shell execution |
| `_aar_complete` | Frame order; nested-output lifetime; independent announcement fault; best-effort known-fault diagnostic; report despite presentation failure; restore announcement statuses; action-first aggregate |
| `_aar_run` | Validation before side effects; silent/output layout; announcement capture; positional frame evolution; guarded-action errexit effect; new result-line capture |
| `announce_act_report` | Compatibility-preserving optional mode dispatch; message snapshot before action/nesting; reserved result lifetime and control-flow limits |

Each has a column-one declaration/comment, following-line brace and literal
column-one metadata. Contracts describe arguments, return/output, dependencies,
external state, requirements and relevant rules/warnings; none assert that header
globals or arbitrary action semantics are isolated. `@append` joins one logical
entry; `@cont` deliberately separates invalid-call return behavior. Actual
extraction confirmed all six declarations and their usage/return entries.

Straightforward tests/assignments/returns need no separate narration when their
adjacent block already explains the invariant. No nontrivial production block
was intentionally left unexplained. All code in this project is newly drafted;
no pre-existing explanatory comments were removed.

Supporting source inventory: `tests/stubs.sh`, `tests/cases.sh`,
`tests/integration.sh`, `tests/run.sh`, and `aar.conf.example`. Reviewed injection
versus observation namespaces, immediate capture, per-process strict-mode tests,
expected-exit comparisons, command-not-eval dispatch, disposable metadata naming,
probe classification, optional shell discovery and retained logs. Test functions
have concise metadata; their scope and purpose do not require copying production
API contracts. The nested test-only `emit` declaration intentionally belongs to
an injection case and is not part of the public metadata extraction inventory.

Static-analysis remediation: corrected ambiguous empty assignments and export
quoting; used external source-following directives and the existing header
variable stub; applied narrow SC2034 suppressions to public library/stub outputs.
The integration fixture's SC2034 suppression covers globals consumed by actual
external header functions. No production portability warning was suppressed.

Separate concerns: global output bindings require caller discipline; positional
frames duplicate argv in memory rather than providing arbitrary stack variables;
four private helpers add some indirection. These are deliberate, documented
POSIX tradeoffs for current-shell state and synchronous nesting. No generalized
workflow engine or new runtime dependency was added. Verified lower-level header
defects are recorded in QUALIFICATION, not concealed by commentary or repaired
under this source-readability audit.
