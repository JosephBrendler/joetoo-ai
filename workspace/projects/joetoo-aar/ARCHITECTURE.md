# j_aar reporting family architecture

For Step 9, see the [integrated header](integration/script_header_joetoo).
The [caller guide](docs/reporting-policy.md#start-with-one-access-check)
traces a single access check from the command through the reporter to
the application. Its [result tables](docs/reporting-policy.md#published-results-by-function)
identify the globals owned by each function. The architecture below
originated in PR #44.

The [candidate](aar.sh) implements the [development contract](CONTRACT.md).
The earlier interface is preserved in the [historical contract](evidence/step7f-pre-interface-contract-2026-12-19.md). The revised independently
selectable options passed native qualification and maintainer review.
See the [Step 7 closure record](evidence/step7-closure-2026-12-19.md).

## Responsibilities

The header foundation initializes shared policy and assets once. Core
validators serve all three pillars. AAR belongs to messaging and severity.
It uses UI and layout for positioning and symbols. The CLI and application
retain operational decisions. See [source conventions](REFERENCES.md).

1. `j_aar()` snapshots presentation options, announces, invokes literal
   arguments once in the current shell, captures the action status immediately,
   and optionally opens a separate result line. Enable before, after or
   both; reject neither. Dispatch exactly one chosen reporter through the
   common finishing helper. Preserve independent initial and result-line
   failures and the common reporting mask. For ordinary returning
   failures retain the checkpoint policy of continuing after announcement
   trouble. Never replay an operation to repair output.
2. `handle_result()` validates before arithmetic or output, chooses text,
   captures descriptive `emit` status when requested, then attempts the
   indicator even after a recoverable text failure. Use an explicit guard
   for omitted text so suppression cannot enter an error branch.
3. `right_status()` constructs the indicator, applies severity and silence
   policy to cursor movement and output, attempts delivery, and classifies
   observable failures. Missing requested assets differ from intentional
   ASCII selection. A successful write cannot prove visible glyph rendering.
4. The caller saves independent results before the next invocation and
   decides whether to continue, recover, retry or terminate. A stopped
   service remains stopped even when its status message failed.

## How a call publishes results

The synchronous call returns one shell status. Each public function also
owns a small set of globals. The [caller guide](docs/reporting-policy.md#published-results-by-function)
defines all 17 fields and shows when to save them. The
[contract](CONTRACT.md#results-and-ownership) governs their interpretation.

| Owner | Shell status | Other results published by that owner |
| --- | --- | --- |
| `j_aar` | `aar_ret` | `aar_action_rc`, `aar_expected_rc`, `aar_announce_rc`, `aar_result_line_rc`, `aar_report_ret`, `aar_report_fault`, `aar_detail` |
| `handle_result` | `hr_ret` | `hr_action_rc`, `hr_rs_ret`, `hr_text_rc`, `hr_detail` |
| `right_status` | `rs_ret` | `rs_detail` |
| `decode_right_status` | `drs_ret` | `drs_detail` |

On an ordinary call, `j_aar` saves the command status before any report
can replace it. The selected reporter supplies a mask and detail from the
same invocation. With descriptive output these come from `handle_result`.
With indicator-only output they come directly from `right_status`. In
either case the caller can read the same `aar_*` fields. Reading `hr_*`
after an indicator-only call can expose a previous command's results.

The wrapper checks the reporter's action bit against the saved command
outcome. A disagreement still counts as a fault when a child corrected
the bit and recorded detail 1024. Announcement failures are independent.
For example, a successful action and a failed opening announcement can
produce `aar_ret=1` with both `aar_action_rc=0` and `aar_report_ret=0`.
The application can then repair the presentation without repeating the
action. See the [worked cases](docs/reporting-policy.md#read-the-four-numbers-together).

## Emission reporting health

The integrated Step 9E.2 `emit()` engine returns an independent
four-bit reporting-health mask: 1 for an authorized unwritable log,
2 for stdout failure, 4 for stderr failure and 8 for logfile
classification, filtering or write failure. Multiple bits can coexist.
Zero denotes successful emission or intentional suppression.
The subshell isolates scratch variables and shell-option changes;
its return status is the explicit result, not a published global.
The corrected engine enables pipefail before screen and log pipelines.
For screen streams, printf produces the output and cat writes to the
selected destination. This avoids observed ksh builtin printf failure
contaminating subsequent output; log pipelines retain their cat/tr sinks
and guarded trailing newline. Shell-option changes remain confined to
the subshell. All eight native invocations passed the direct checks.

Do not OR the raw engine result directly into an AAR report byte:
the bits belong to different contracts. `handle_result()` captures
descriptive emission status in `hr_text_rc`, maps nonzero to primary
bit 7 (128) and detail bit 8 (256), and attempts the indicator after
a recoverable text failure. The action outcome remains independent.
The `j_aar()` wrapper owns the caller-facing aggregate and the
separate action and reporting results described above. The
[preliminary correction record](evidence/step9e2-emit-correction.md)
documents the new engine contract; the [9E.5 native record](evidence/step9e5-native-2026-12-23.md)
establishes real caller propagation and bounds the inherited limitations.
General `j_msg()` aggregation across multiple emits and helper failures
is separate follow-up work; no comprehensive error-propagation claim
is made for it.

## Diagnostic ownership

Default to no diagnostics. The optional --diagnose switch adds best-effort
diagnostics. For the same primary outcomes either choice publishes the
same masks and returns.
For each direct reporting call the outermost public operation owns one
diagnostic pass. A parent leaves diagnostics disabled in its children,
combines their results, then invokes the public decoder at most once if
unexpected bits or an action-bit discrepancy exist. An ordinary failed
action with mask 1 needs no secondary explanation. A missing expected bit
requires an explicit mismatch message even when the returned mask is zero.
Announcement-only failures need their own context, never a fabricated
right-status mask.

Keep diagnostic calls on a path through messaging primitives that cannot
call the reporting family. Guard the decoder's nonzero return. If callbacks
can re-enter diagnostics, inhibit only nested diagnostic dispatch, restore
the guard on every return and test its cleanup. A failed diagnostic must
never recursively diagnose itself or replace the primary outcome. Respect
verbosity, loglevel, severity, quiet and debug policies.

## Why keep a byte and separate detail?

A two-bit summary (action failed, reporting failed) would simplify basic
policy decisions. It would also repurpose bit 1 and discard the specific
faults carried by existing masks. Keep the byte to preserve those meanings
for callers that save only the return code. This avoids a new incompatibility
while retaining the [accepted consumer risks](QUALIFICATION.md#7d3-transition-assessment).

The [consumer audit](evidence/upstream-consumer-compatibility-audit-2026-12-17.md)
found seven decoder calls in two application files. The reviewed tmux
checks distinguish bit 0 from higher bits. KWin compares with expected
0 or 1. These checks alone need no specific higher bit, but their saved
byte would lose fault identity under the proposed two-bit summary.
The sample cannot establish fleet-wide compatibility.

The primary mask occupies bits 0..7 and detail deliberately occupies
bits 8..11. OR restores the original positions without translation:
`report_status=$(( hr_ret | hr_detail ))`. For example, 129 OR 256
gives 385 (action failed, emission failed, description failed). The decoder
uses 385 internally and returns 129. Passing detail by value allows later
diagnosis of a saved pair without guessing which function last wrote a
global. The wrapper separately preserves exact action and announcement
statuses. They cannot be reconstructed from these twelve bits.

## State and nesting

Use the [shell development rules](../../../.agents/skills/joetoo-shell-development/SKILL.md).
Initialize each owned return variable on operational entry. Standalone
help bypasses initialization and preserves the last operation. Preserve published
values on return. Clean up function-prefixed scratch on all returns.
Copy child results immediately. A prefix prevents accidental collisions
between different functions but cannot isolate two calls of the same one.
Across arbitrary actions or nested diagnostics, preserve needed values in
the current invocation's positional parameters where necessary. Explain
each position and change of layout next to its use. Publish final results
after callbacks return, including zeroes for successful stages. Distinguish
skipped stages from attempted success in the detailed record.

The design assumes synchronous, normally returning dependencies. A shell
terminated by a redirection error cannot publish results. Test that hazard
in a disposable child shell. See the [review](evidence/reporting-family-architecture-review-2026-12-17.md).

## If I were to start from scratch

What should a caller get back when three actions finish out of order?
For one foreground call, the current shell can read the last published
result immediately. For concurrent work, I would give the caller a job
handle at submission and a complete result record at collection. This is
a design alternative, outside the current synchronous contract.

A supervisor could assign a run identifier and a sequence number before
launching each job. A UUID is useful when combining independent runs.
Keep the PID for waiting on a live child. A PID can be reused, and the
same command or label may occur many times.

The simplest design backgrounds only the actions. The parent waits for
each saved PID, reports one result at a time and owns the records. This
keeps cursor movement and diagnostics under one writer. Submission-order
collection can delay a fast job behind a slow one, even while both run.

If each worker must run the whole AAR cycle, have it send one complete
record over a dedicated channel before exiting. Include the job ID,
action status, announcement statuses, reporter, mask, detail and final
wrapper status. The supervisor validates the ID and accepts one result
per job. Treat a missing or partial record as unavailable, even when
wait returns zero. Keep action output separate from control data.

A UUID identifies a record and JSON can encode it. Neither shares memory
between shells. Only the supervisor needs a table, with a policy for
retiring collected records. Keeping this facility outside the POSIX
reporters avoids imposing a JSON parser, ID generator or job lifecycle
on every foreground caller. See [safe techniques](docs/safe-techniques.md).
