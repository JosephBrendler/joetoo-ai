# Proposed function-family contract

## Public calls and results

`report_action ACTION_RC LEVEL [OK FAIL]` reports an already saved, canonical
decimal shell status (0..255), at severity 0..7. Message operands are paired;
omitting them reads optional caller configuration `aar_ok_msg` /
`aar_err_msg`. Unset configuration passes empty strings. Explicit arguments
(including empty strings) take precedence over configuration. Empty text selects
`handle_result`'s own defaults (currently `success!` / `error!`); the initialized
header's quoted `"$no_msg"` sentinel suppresses descriptive text but retains the
right-margin indicator. AAR provides no independent fallback text.

`announce_act_report [--silent|--output] LEVEL LABEL COMMAND [ARGS...]` runs
exactly one literal argument vector in the current shell. Default `--output`
preserves the existing KWin call shape. It emits a complete announcement, then
an open result line after the action. `--silent` leaves the initial line open
and issues no second announcement. It snapshots configured result messages
before running the action. It does not parse shell command text.

Both publish these six bindings after completing all callbacks:

| Binding | Meaning |
| --- | --- |
| `aar_action_rc` | Original action status |
| `aar_report_rc` | Raw `handle_result` exit status, including action bit |
| `aar_expected_rc` | 0 for successful action, 1 for failed action |
| `aar_report_fault` | Numeric status classification: 0 when mask equals expected, otherwise 1 |
| `aar_announce_rc` | First `j_msg` status; 0 for standalone `report_action` |
| `aar_result_line_rc` | Second `j_msg` status; 0 if no second call |

These are numeric statuses, not Joetoo pseudo-boolean flags. Invalid arguments
return 2, print a diagnostic and clear all six bindings to empty: no action or
report was attempted. Return 2 otherwise remains ambiguous with action status
2; the bindings disambiguate it.

Aggregate return: original nonzero action status; otherwise 1 if the reporting
mask differs from expected, or either captured announcement failed; otherwise 0.
An expected mask of 1 is **not** a separate reporting fault. The action runs
despite announcement failure, and is never retried. A successful action followed
by a presentation failure must be inspected before a caller considers repetition.

Mask diagnostics state observed/expected values, original action status and
unexpected bits (`mask & ~1`). Missing or spurious action bit is diagnosed by
whole-mask comparison, including mask zero for a failed action. Diagnostics
and decoder are best effort after a known fault. Decoder return is deliberately
ignored: its contract returns the input mask, not delivery success. Their
individual delivery statuses are not additional output bindings.

## POSIX storage and action requirements

Each invocation stores its working frame in its own positional parameters.
Private helpers shift away presentation operands to dispatch quoted `"$@"`;
their parent keeps its frame. These helpers are implementation details, not an
additional workflow API. No `local`, arrays, arithmetic commands, `eval`, command
substitution, pipeline, or action subshell appears in the library.

Synchronous nested calls are supported, including calls within messaging and
decoder dependencies. The outer completion republishes its own results. Copy
the result bindings immediately before any later AAR call. They are not a stack,
an accumulation mechanism, or safe for asynchronous/reentrant signal-trap use.
Do not bind them read-only or shadow them with Bash dynamically scoped locals.
No other candidate variables are assigned. Header dependencies have their own
global writes and reentrancy limitations; this library cannot repair those.

Actions may intentionally modify ordinary variables, cwd, and IFS. Function
positional parameters restore on return; the caller's argument boundaries remain
intact. An external executable cannot mutate its parent's state. Explicit caller
subshells, pipelines and command substitutions have their usual state-isolation
semantics. An empty command name is an attempted action returning shell failure;
a missing command operand is an invalid interface call.

**Actions and dependencies must return normally.** Action functions must check
and propagate every material internal failure, preserve these function definitions
and result bindings, and avoid changing shell options/traps during execution.
`exit`, `exec`, fatal expansion errors, special-builtin redirection errors and
signals can bypass completion. This is neither a sandbox nor a transaction.

The action runs in an `if` condition, so implicit `errexit` inside a function is
suppressed on the qualified shells. Even a bare wrapper invocation cannot restore
arbitrary action-function `-e` semantics. Guard the aggregate when nonzero is
expected; a bare failed aggregate under `-e` exits after publishing results.
Candidate expansion/validation supports `-u`; the initialized dependencies must
also support the chosen options. Suppression of ordinary returns does not prevent
fatal shell errors in a dependency. Keep safety-sensitive operations under direct
caller policy where appropriate.

Use normally returning commands/functions as actions. Dispatching shell-control
builtins is outside this interface's behavioral preservation contract. Interface
validation precedes reporting; action-status precedence applies to valid calls,
while malformed calls return the documented interface error 2.

## Rigorous use without a third public API

Execute the action directly, immediately save its status, call `report_action`
conditionally, then immediately copy the result bindings into caller-owned
accounting state. Decide continuation/recovery using the original action status
and the separate presentation statuses. Capture direct announcements separately.
This retains the broker-reset distinction between mission outcome, safe recovery,
and accumulated reporting trouble without inventing a workflow engine.

For an ordinary operation, independent results can also be copied immediately
after a guarded convenience call. An aggregate of 1 alone cannot tell action
status 1 from reporting-only failure; this deliberate compatibility convention
is useful for simple gates but insufficient for retries or accounting.

The maintainer approved the lowercase result names and optional message
configuration names, with default/suppression policy delegated to the header.
Candidate acceptance, explicit mode switches, paired message overrides and
continue-on-announcement-failure policy remain subject to PR #44 review. No
lower-level contract change is proposed here.
