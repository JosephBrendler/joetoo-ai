# Reading Joetoo AAR results and handling failures

The [architecture](../ARCHITECTURE.md#responsibilities) explains which
function does each job. This guide shows what the caller can learn after
a call. The [contract](../CONTRACT.md#results-and-ownership) defines the
interface. The recovery conventions below are proposals for Step 9C.4.

## Start with one access check

Suppose a script needs to read a file. Two questions matter. Can the
script read it? Did the user receive an accurate report? A shell function
can return only one status, so the header also publishes named results
in the calling shell.

The header supplies `notice` (severity 5). The caller supplies `file`.
Here `test` is the command and `-r` and the filename are its arguments.
The caller chooses all names beginning with `check_`.

```sh
check_rc=0
j_aar --diagnose "$notice" "Check access" test -r "$file" || check_rc=$?
check_action=$aar_action_rc
check_mask=$aar_report_ret
check_detail=$aar_detail
```

| Caller saves | Source | Question answered |
| --- | --- | --- |
| `check_rc` | Shell return, also published as `aar_ret` | Did the whole operation succeed? |
| `check_action` | `aar_action_rc` | What did the command itself return? |
| `check_mask` | `aar_report_ret` | Which conditions did the selected reporter record? |
| `check_detail` | `aar_detail` | Which part of delivery failed, or did the action bit disagree? |

The first assignment covers success. On failure the right side of `||`
immediately saves the return, including under `set -e`. Each assignment
changes `$?`, so reading it after copying the globals would be too late.
The guard leaves the failure available for a deliberate decision.
`--diagnose` requests an explanation of unexpected faults. It does not
decide whether to retry, recover or stop.

### Read the four numbers together

| Situation | check_rc | check_action | check_mask | check_detail |
| --- | ---: | ---: | ---: | ---: |
| Readable, report delivered | 0 | 0 | 0 | 0 |
| Readability test false, report delivered | 1 | 1 | 1 | 0 |
| Readable, descriptive text failed | 1 | 0 | 128 | 256 |
| Readability test false and descriptive text failed | 1 | 1 | 129 | 256 |
| Readable, only opening announcement failed | 1 | 0 | 0 | 0 |
| Invalid invocation, no action | 2 | empty | 0 | 0 |

In the third row the file is readable. Fix the output problem without
rerunning the command. In the fourth row both problems need attention.
The fifth row shows why the four saved values may need two companions.
Save these alongside the first four if announcements matter.

```sh
check_open=$aar_announce_rc
check_close=$aar_result_line_rc
```

For a command that returns 37 and loses its descriptive text, the four
values are **37, 37, 129, 256**. Action failure takes precedence. A mask
stores only one bit for action failure and cannot recover the original 37.

## Published results by function

Use the results belonging to the function you called. They are shared
shell variables. Copy the ones you need before logging, cleanup or another
AAR call can replace them. Call directly in the current shell. A command
substitution or subshell cannot publish its assignments back to the parent.
Standalone help preserves earlier results. Reading them after help can
therefore describe an earlier operation.

### j_aar

| Global | Interpretation |
| --- | --- |
| `aar_ret` | Exact failed command status. For a successful command, 1 on a primary report or announcement fault, otherwise 0. Misuse returns 2. |
| `aar_action_rc` | Exact command status, including 2 if the command returned 2. Empty identifies misuse. Check for empty before arithmetic. |
| `aar_expected_rc` | Expected reporter action bit, 0 for success and 1 for failure. Empty on misuse. |
| `aar_report_ret` | Mask returned by handle_result or, with --no-descriptive, right_status. Zero on misuse. |
| `aar_report_fault` | Numeric 1 if the reporter mask differs from the expected bit or detail includes 1024. Otherwise 0. Empty on misuse. Test numerically because both "0" and "1" are nonempty. |
| `aar_announce_rc` | Opening announcement status. Empty when skipped. |
| `aar_result_line_rc` | Separate closing announcement status. Empty when skipped. The reporter still runs on a valid --no-after call. |
| `aar_detail` | Extended flags from this operation, including diagnostic delivery trouble. Zero on misuse. |

An announcement can fail while `aar_report_fault` is zero. A failed
diagnostic adds detail without changing the aggregate. The caller sets
`aar_ok_msg` and `aar_err_msg` to customize text. They are inputs.

### Direct calls

| Function | Published global | Meaning |
| --- | --- | --- |
| handle_result | `hr_action_rc` | Valid status supplied by the caller, empty on invalid status |
| handle_result | `hr_ret` | Combined text and indicator mask, also the shell return |
| handle_result | `hr_rs_ret` | Raw child indicator mask before correction of its action bit |
| handle_result | `hr_text_rc` | Descriptive emission status, empty when skipped |
| handle_result | `hr_detail` | Extended flags for this combined report |
| right_status | `rs_ret` | Indicator mask, also the shell return |
| right_status | `rs_detail` | Extended flags for the indicator call |
| decode_right_status | `drs_ret` | Supplied mask returned unchanged for valid input, 1 for invalid input |
| decode_right_status | `drs_detail` | Delivery of this explanation alone, 0 or 2048 |

Save the action yourself before calling right_status. An indicator-only
call leaves earlier `hr_*` values intact. They can be stale.

## Decoding a saved pair

Mask values combine by bitwise OR. Value 1 means action failure, 2 no
indicator, 4 invalid status, 8 unexpected Unicode fallback, 16 log failure,
32 width or cursor failure, 64 invalid severity and 128 emission failure.
See the [mask table](../CONTRACT.md#portable-reporting-mask) for details.

Detail values are separate. They identify descriptive text (256), indicator
delivery (512), action-bit disagreement (1024) and diagnostic delivery
(2048). Thus 129 is 1 plus 128, and 256 identifies the text as the part
that failed. Pass the two values from the same call separately.

For a later explanation, or when automatic diagnosis was disabled, use
the saved mask and detail. Avoid printing the same diagnosis twice.

```sh
# The decoder deliberately returns the mask. Check delivery separately.
decode_right_status "$check_mask" --detail "$check_detail" || :
check_explanation=$drs_detail
```

For mask 129 the decoder returns 129 even if every line was delivered.
Here the guard intentionally accepts that return. A nonzero
`check_explanation` means this explanation also encountered a write fault.
Keep `check_detail` for the original event. Never pass the aggregate or
the action status as the mask.

## Decide what an error means before choosing the guard

A return of 1 from j_aar can mean that the action returned 1, or that a
successful action was followed by a reporting failure. Retrying both can
repeat a completed operation. Decide recovery from the saved action status.
Then decide what to do about the quality of the report.

| Situation | Caller decision |
| --- | --- |
| Expected negative predicate | Take the alternate path, such as trying the next candidate |
| Recoverable action failure | Restore a known state and retry only when safe |
| Fatal action failure | Explain the failure and use the caller's cleanup and termination policy |
| Optional output failure | Diagnose once and retain the action outcome |
| Required audit record missing | Escalate independently and preserve evidence that the action ran |
| Diagnostic delivery failed | Record a separate flag or use a bounded independent fallback |

When logging is a prerequisite, verify it **before** beginning a critical
operation. An announcement failure does not stop j_aar from running its action.

## Existing callers with specialized return codes

The following function body fragment illustrates a rotation branch. It assumes
the action status was saved in _rl_rc and rl_ret was initialized on entry.

```sh
_rl_mask=0
handle_result --diagnose "$_rl_rc" rotated failed "$info" || _rl_mask=$?
_rl_detail=$hr_detail

if [ "$_rl_rc" -ne 0 ]; then
    rl_ret=$((rl_ret | 1))
fi
if [ "$((_rl_detail & 2048))" -ne 0 ]; then
    printf 'rotation action=%s report=%s detail=%s\n' "$_rl_rc" "$_rl_mask" "$_rl_detail" >&2 || :
fi
unset -v _rl_mask _rl_detail
```

Here the final fallback is best effort. Its failure cannot safely start another
round of reporting. If the caller must act on failed delivery, persist the
decision before attempting that write. Do not reuse a documented action bit
for a different condition. The example is guidance, not a change to rotation.

For direct reports, inspect mask bits 1 through 7 with `mask & 254`.
Also check `detail & 1024` for a corrected child action bit and
`detail & 2048` for failure of the diagnostic itself. An ordinary nonzero
action alone sets bit 0 and needs no secondary diagnostic. Save shared
results immediately before another call can overwrite them.

## Where a guard belongs

- Capture an action immediately with `rc=0` followed by `command || rc=$?`.
  A later assignment changes the value of `$?`. An inverted test changes it too.
- A guarded shell function can run with implicit errexit suppressed inside it.
  Write explicit checks within the function. Use a separate process to test
  the behavior of an unguarded call under set -e.
- Use `|| :` only for a deliberate decision. It makes the list succeed.
  For example, decode_right_status returns the supplied mask even when the
  explanation was delivered. Its caller can inspect drs_detail afterwards.
- In a compatibility bridge, preserving an existing action decision may
  justify a best-effort report. State why. Use --diagnose when the user needs
  an explanation. Capture the mask when it drives any further decision.

The [focused cases](../tests/focused.sh) test these distinctions with
controlled failures. Broad modernization and mandatory logging policy
remain separate maintainer decisions.
