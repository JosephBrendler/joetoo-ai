# Historical contract at checkpoint 57dffb4

Preserved for comparison only. Superseded by [the active contract](../CONTRACT.md).

# Reporting contracts

## Development interface

The maintainer approved `j_aar`, `hr_rs_ret`, `aar_hr_ret` and `aar_ret`.
The following concrete design is for qualification in this project only.
See [ownership and nesting](../ARCHITECTURE.md). No shared API has shipped.

| Proposed call | Result |
|---|---|
| `right_status [--normal\|--rigorous] STATUS [LEVEL]` | `rs_ret` indicator mask |
| `handle_result [--normal\|--rigorous] STATUS [OK [FAIL [LEVEL]]]` | `hr_ret` combined mask |
| `decode_right_status MASK` | `drs_ret` returns the valid mask unchanged, returns 1 on invalid input |
| `j_aar [--normal\|--rigorous] [--silent\|--output] LEVEL LABEL COMMAND [ARGS...]` | `aar_ret` aggregate action-priority status |

Retain default notice severity for legacy reporting and output mode for
the wrapper. Preserve status-only calls. Unset or empty text selects header
defaults. A quoted `"$no_msg"` suppresses only the description. The wrapper
snapshots `aar_ok_msg` and `aar_err_msg` without rewriting caller configuration.
Guard missing operands before expansion. Validate decimal action codes
0..255 and levels 0..7 before arithmetic. Audit historical integer forms
before tightening accepted inputs. Reject invalid wrapper usage with 2
before execution and invalidate prior stage results. An action returning
2 remains distinguishable by its recorded action status.

## Proposed portable mask

| Bit | Value | Meaning and test |
|---|---:|---|
| 0 | 1 | Valid action status was nonzero, regardless of output suppression |
| 1 | 2 | Indicator construction yielded no usable indicator after fallback |
| 2 | 4 | Missing or invalid action status, no inferred action failure |
| 3 | 8 | Requested Unicode asset missing unexpectedly, use ASCII fallback |
| 4 | 16 | A logging failure was positively identified |
| 5 | 32 | Width lookup or requested cursor positioning failed |
| 6 | 64 | Invalid severity, preserve bit 0 if the action was valid |
| 7 | 128 | Descriptive or indicator emission returned failure |

Validate status first, then severity. Stop on invalid input before ordinary
rendering. Combine independent faults by OR. Preserve the raw child mask
in `hr_rs_ret`, capture the exact text status in `hr_text_rc` and the
original operation in `hr_action_rc`. Compare the complete child mask
with expected 0 or 1. Flag missing as well as extra bits. Leave an
inconsistent raw result available for diagnosis. In the proposed combined
mask restore the valid action bit and flag the inconsistency in the detail
record. Treat a mismatch as reporting trouble even if no higher bit is set.

Proposed extended diagnostic flags in a separate variable are 256 for
descriptive failure, 512 for indicator delivery failure, 1024 for an
action-bit discrepancy and 2048 for a failed diagnostic write. Keep them
out of shell returns. Map delivery failures explicitly to bit 7. Do not
truncate extended flags and assume the low byte communicates every detail.
The decoder should use phase-neutral wording for bit 7. Preserve its raw
mask return and record diagnostic write trouble separately. Existing
no-argument decoder behavior defaults to zero. Qualify that legacy form
before changing validation.

`aar_hr_ret` captures `hr_ret`. Keep `aar_action_rc`, `aar_announce_rc`
and `aar_result_line_rc` separately. Return the original nonzero action
status, otherwise 1 on primary reporting or announcement failure, else 0.
Diagnostic delivery never revises that result. For action 42 plus text
failure and successful indicator delivery, expect `hr_rs_ret=1`,
`hr_ret=129`, `aar_hr_ret=129` and `aar_ret=42`. With action zero the same
fault gives 0, 128, 128 and 1. Capture detailed results immediately.

The return variables belong to the function named by their prefix. Set
each to zero on entry, assign its final value even on early returns and
never unset it. Only private scratch is removed. The [consumer audit](upstream-consumer-compatibility-audit-2026-12-17.md)
tracks behavior changes requiring review before integration.

## Candidate behavior under review

For this implementation the byte grammar is 0 or an unsigned decimal
without leading zeroes up to 255. This is narrower than the old isint
predicate. Both primitives return 4 on invalid action input, even though
legacy handle_result returned 1. An invalid level returns 64 plus the
valid action bit. Empty severity selects notice. Legacy surplus operands
on the two reporting primitives remain ignored. The decoder treats an
empty or omitted operand as zero and rejects additional operands.

`rs_detail`, `hr_detail` and `aar_detail` accumulate the corresponding
stage flags. `drs_detail` records decoder write trouble. An independent
diagnostic callback can overwrite a child's last results. Read the
outermost operation's published record after it returns. Suppression
leaves `hr_text_rc` empty. A silent action leaves `aar_result_line_rc`
empty. No valid action means an empty action code. A skipped child has
a zero-initialized return variable and invalid input in the parent.

Wrapper messages come from `aar_ok_msg` and `aar_err_msg`. Direct
handle_result accepts its own positional text. On a valid wrapper call
`aar_expected_rc` is the expected action bit. Numeric `aar_report_fault`
is 1 for a reporting discrepancy or additional mask bits and 0 otherwise.
It excludes announcement faults. On invalid usage these two fields and
the stage codes are empty, `aar_hr_ret` and `aar_detail` are zero and
`aar_ret` is 2. Wrapper arguments use the documented order. The wrapper
does not redirect action output, including in silent mode.

## Checkpoint interface

The remainder describes 6c3996e only. The former report_action and
announce_act_report names have no aliases in the development candidate.

### Public calls and results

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

### POSIX storage and action requirements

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

### Rigorous use without a third public API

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
lower-level change was part of that checkpoint.

## Development helpers for conditional execution and cursor writes

The candidate leaves the header's public `d_do` unchanged. Use the new
`d_do_argv LEVEL COMMAND [ARGS...]` only for work that may be skipped.
The level and verbosity must each be 0 through 7. Nonempty DEBUG overrides
the threshold after validation. The command runs directly in the current
shell, even for one word. Use a named function for compound commands and
return failures explicitly. Do not pass a shell program as a single string.

| Event | dda_state | dda_ret and function status |
|---|---|---|
| Invalid input or verbosity | invalid | 2 |
| Level above threshold, DEBUG empty | skipped | 0 |
| Dispatch attempted, including lookup failure | ran | Exact command status |

Save both values before another call. A return of 2 can be a command result.
The helper assumes ordinary synchronous return, including guarded failures.
The upstream `CUF` (required header 1.0.16 or qualified successor) keeps the existing count default and isint validation.
Invalid input returns 1. A valid request returns the printf status. This
exposes write failures to callers including _rs_position, which maps them
to bit 5 (32). Audit callers that assume valid input always returns zero. CUF is no longer
defined by aar.sh.
