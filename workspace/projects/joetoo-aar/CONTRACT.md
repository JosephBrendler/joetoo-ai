# Reporting contracts

## Development interface

The following standalone enhancement builds on the accepted Step 7F.2 interface. Baseline native
qualification and maintainer review passed; see the
[Step 7 closure record](evidence/step7-closure-2026-12-19.md). See [ownership and nesting](ARCHITECTURE.md).
The [previous contract](evidence/step7f-pre-interface-contract-2026-12-19.md)
is preserved as evidence. No revised shared API has shipped.

| Call | Result |
|---|---|
| `right_status [--diagnose\|--no-diagnose] STATUS [LEVEL]` | `rs_ret` indicator mask |
| `handle_result [--diagnose\|--no-diagnose] STATUS [OK [FAIL [LEVEL]]]` | `hr_ret` combined mask |
| `decode_right_status [MASK [--detail DETAIL]]` | `drs_ret` returns the valid mask unchanged; 1 on invalid input |
| `j_aar [OPTIONS] LEVEL LABEL COMMAND [ARGS...]` | `aar_ret` aggregate action-priority status |

Retain default notice severity for the legacy reporting primitives and
status-only calls. Unset or empty text selects header defaults. A quoted
`"$no_msg"` suppresses only description when using handle_result.

### Help and explicit detail

Each of the four functions accepts standalone `-h` or `--help`. Print to
stdout with printf and return its write status. Preserve operational
results, skip logging and execute no action. Help in a label, message
or command argument remains data. Other calls retain ordinary parsing.

The optional pair follows an explicit MASK operand (empty still means 0).
DETAIL must be canonical unsigned decimal, zero or any combination of
256, 512, 1024 and 2048. Reject unknown bits, expressions, leading zeroes
and malformed argument lists with 1. Explain each set bit of MASK OR
DETAIL once, subject to header policy. Return MASK alone, even for
detail-only input. Input 2048 describes an earlier write. drs_detail
describes this decoder's own delivery. Automatic diagnosis passes saved
detail and never retries its own failed writes. See [safe techniques](docs/safe-techniques.md).

### Wrapper options and presentation

| Independent option pair | Default | Effect |
|---|---|---|
| `--diagnose` / `--no-diagnose` | `--no-diagnose` | Explain unexpected primary outcomes, without changing their status |
| `--before` / `--no-before` | `--before` | Initial announcement |
| `--after` / `--no-after` | `--after` | Closing result announcement |
| `--descriptive` / `--no-descriptive` | `--descriptive` | Select handle_result or direct right_status |

Options precede LEVEL and may appear in any order. Repeating the same
option is harmless; specifying both choices in any pair is invalid.
At least one announcement must be enabled. Unknown options and the
superseded development options are invalid. Missing level, label or
command is invalid. Reject malformed calls with 2 before any action or
ordinary announcement, clear prior stage results, and issue usage text.
An action returning 2 is distinguished by its recorded action status.

| Before | After | Announcement behavior |
|---|---|---|
| On | On | Complete initial LABEL line, action, open LABEL result: line, report |
| On | Off | Open initial LABEL line, action, report |
| Off | On | Action, open LABEL result: line, report |
| Off | Off | Invalid; no action |

Both reporting choices are allowed for each valid announcement layout.
Use before-only for silent actions; the wrapper does not silence the
action itself. After-only permits retrospective reporting. The initial
announcement is the caller-supplied label verbatim; the result
announcement appends ` result:`. Severity and the initialized header
govern visibility. A suppressed message is not necessarily an error.

Descriptive reporting invokes handle_result (which invokes right_status);
indicator-only reporting goes directly to right_status. The wrapper
snapshots `aar_ok_msg` and `aar_err_msg` without rewriting configuration.
The messages are ignored in the direct path. The original quoted
no_msg mechanism remains supported for descriptive mode.

For valid calls execute the literal argument vector exactly once even
if an announcement fails. The wrapper owns diagnostics; children use
their no-diagnose default. The direct public primitives accept one
optional leading diagnostic switch; their legacy positional order is
unchanged. No aliases for the superseded development options or wrapper
names are provided.

## Portable reporting mask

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
inconsistent raw result available for diagnosis. In the combined
mask restore the valid action bit and flag the inconsistency in the detail
record. Treat a mismatch as reporting trouble even if no higher bit is set.

Extended diagnostic flags in a separate variable are 256 for
descriptive failure, 512 for indicator delivery failure, 1024 for an
action-bit discrepancy and 2048 for a failed diagnostic write. Keep them
out of shell returns. Map delivery failures explicitly to bit 7. Do not
truncate extended flags and assume the low byte communicates every detail.
The decoder should use phase-neutral wording for bit 7. Preserve its raw
mask return and record diagnostic write trouble separately. The decoder accepts an omitted or empty mask as zero.

### Results and ownership

The reporting primitives validate before arithmetic and output. The
byte grammar is 0 or an unsigned decimal without leading zeroes up to
255; levels are 0..7. Invalid status returns mask 4; invalid level
returns 64 plus the valid action bit. Empty level selects notice.
Legacy surplus operands on the two primitives remain ignored. The
decoder rejects surplus arguments; omitted or empty mask defaults to zero.

| Wrapper result | Meaning |
|---|---|
| `aar_action_rc` | Exact action exit status; empty on invalid invocation |
| `aar_report_ret` | Raw return of selected reporter (hr_ret or rs_ret); 0 on invalid invocation |
| `aar_expected_rc` | Expected action bit (0 or 1); empty on invalid invocation |
| `aar_report_fault` | 0 or 1 for additional mask bits or action-bit disagreement; empty on invalid invocation |
| `aar_announce_rc` | Initial announcement exit status, empty if skipped |
| `aar_result_line_rc` | Closing announcement exit status, empty if skipped |
| `aar_detail` | Wider detail bits; 0 on invalid invocation |
| `aar_ret` | Aggregate return |

The new common result replaces development-only `aar_hr_ret`, because
the wrapper may select either reporter. No alias is provided; active
candidate callers use `aar_report_ret`. Primitive result names remain
unchanged. A direct indicator report does not reset or overwrite the
last handle_result record.

Compare the full reporter mask with the expected bit, and record
detail bit 10 (1024) on disagreement. The direct path preserves the
raw right_status mask; handle_result restores the action bit and saves
the raw child mask in hr_rs_ret. A skipped report on invalid usage is
distinguished by the empty action status. Skipped announcements are not
failures. Text suppression leaves hr_text_rc empty.

The aggregate returns the original nonzero action status, otherwise
1 on primary reporting or announcement failure, else 0. Diagnostics
are optional and best effort: failed diagnostic writes add detail bit
11 (2048) but do not change the primary mask or aggregate. An ordinary
failed action with mask 1 does not require secondary explanation.
For action 42 plus textual delivery failure and successful indicator
delivery, expect hr_rs_ret=1, hr_ret=129, aar_report_ret=129 and aar_ret=42.
For an action returning zero with the same fault the respective values
are 0, 128, 128 and 1.

On operational calls each function initializes its own published return variable on entry,
assigns its final value on every completion path and never unsets it.
Only private scratch is removed. Save the owning function's published
results immediately before its next invocation. Nested callbacks may
overwrite a child's last result; the outer completion restores its own
published frame. For an action run directly, save the exact status before
calling handle_result or right_status, and guard their nonzero returns.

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
Private scratch is cleaned up; header dependencies have their own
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
