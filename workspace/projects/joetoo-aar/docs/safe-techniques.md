# Using AAR safely in loops and scripts

Draft user manual • Standalone development interface

After initialization, ask any of the four public reporting functions for
`-h` or `--help` alone. Help preserves the last operational record.
In a long-lived interactive shell, check that the definitions you loaded
match the candidate. An older usage line may indicate a stale definition.

## Process each file and keep going

Use both announcements when the action prints. The closing label reconnects
the result to the file after any intervening output. Use `--no-after` only
for an action you expect to be quiet. It does not silence output.

```sh
batch_failed=0
for item in README.md 'a file with spaces' bogus.md CONTRACT.md; do
    if j_aar --diagnose "$notice" "List [$item]" ls -ld -- "$item"; then
        aggregate=0
    else
        aggregate=$?
        batch_failed=1
    fi

    # save this operation before another call can replace its results
    action_rc=$aar_action_rc
    mask=$aar_report_ret
    detail=$aar_detail
    printf '%s aggregate=%s action=%s mask=%s detail=%s\n' \
        "$item" "$aggregate" "$action_rc" "$mask" "$detail"
done
printf 'Any failed operation or primary report: %s\n' "$batch_failed"
# End of commands

```

The guard lets a script using `set -e` continue. The loop prints a summary
and leaves policy to the caller. A final success cannot clear batch_failed.
Use `for item do ... done` inside a function to iterate its quoted arguments.
Avoid splitting a space-delimited string. Quote each filename. If you use
an action function, check each important command and propagate its failure
explicitly because the wrapper calls the function in a conditional context.

A missing file normally produces an error from ls, an error indicator,
the original nonzero action status and mask 1 with detail 0. That is a
correct report. `--diagnose` explains unexpected reporting or announcement
problems. It cannot infer why ls failed. Check stderr for that explanation.
An empty action field identifies invalid wrapper usage. Inspect
`aar_announce_rc` and `aar_result_line_rc` separately for announcement
problems. Empty means skipped. Never retry a successful action automatically
because reporting failed.

## Explain a saved report

To request an explanation even for an ordinary failure, omit automatic
diagnostics and use this inside the loop after copying the fields.

```sh
if [ -n "$action_rc" ] && { [ "$mask" -ne 0 ] || [ "$detail" -ne 0 ]; }; then
    decode_right_status "$mask" --detail "$detail" || :
    explanation_fault=$drs_detail
    printf 'Diagnostic delivery detail: %s\n' "$explanation_fault"
fi
# End of commands

```

The decoder intentionally returns the original byte, so the guard accepts
a nonzero return for these known-valid inputs. The decoder's own write
failure sets drs_detail to 2048. Input detail 2048 describes an earlier
failure. Do not recursively try to explain failed diagnostic writes.

Pair rs_ret with rs_detail, hr_ret with hr_detail, and aar_report_ret
with aar_detail. Passing aar_ret or the wrapper's immediate shell status
as MASK can produce a plausible but false diagnosis. For example, action
status 32 can mean an ordinary failure with report mask 1. A reporting
mask of 32 means width or positioning trouble.

## How long are results safe?

A normal loop is sequential. Reuse the same variable names if you consume
the record before the next call. For deferred review, copy each record to
distinct storage or write it to your chosen log before continuing. Separate
input names provide no protection against overwriting results.

Save the original status before calling right_status. It publishes no
rs_action_rc. handle_result publishes hr_action_rc for a valid status.
After j_aar use the wrapper's record even if reporting called other helpers.
A later invocation of a child can replace that child's fields. Positional
parameters protect in-progress synchronous calls, not an unbounded history.
Avoid reentrant signal traps and do not rely on a subshell, pipeline or
background job to publish globals back to its parent.

See the [contract](../CONTRACT.md) and [design](../ARCHITECTURE.md).

## When the loop starts background jobs

With `j_aar ... &`, the worker owns its published variables. The parent
may still see a perfectly valid result from an older foreground call.
Save `$!` immediately. Waiting for that PID returns the worker status,
which for a normally completed wrapper is the wrapper return code.
Do not pass it to the mask decoder. Waiting does not copy variables.

If the action itself starts work with `&` and immediately returns,
j_aar observes the launcher. Have the launcher wait for its own child
and return that status to report completion.

For quiet jobs, launch the actions first and report in the parent. Here
both checks can run together, and only the parent writes status lines.
The example assumes the header and candidate are already loaded.

```sh
test -r README.md &
readme_pid=$!
test -r CONTRACT.md &
contract_pid=$!

for job_pid in "$readme_pid" "$contract_pid"; do
    case $job_pid in
        "$readme_pid") label=README.md ;;
        *) label=CONTRACT.md ;;
    esac
    if wait "$job_pid"; then action_rc=0; else action_rc=$?; fi
    if j_msg "-$notice" -n -- "Read access to $label"; then
        announcement_rc=0
    else
        announcement_rc=$?
    fi
    if handle_result "$action_rc"; then mask=0; else mask=$?; fi
    detail=$hr_detail
    printf '%s action=%s announcement=%s mask=%s detail=%s\n' \
        "$label" "$action_rc" "$announcement_rc" "$mask" "$detail"
done

# End of commands

```

This example assumes valid child PIDs and uninterrupted waits. A signal
can interrupt wait before a child finishes. A supervisor must account
for that separately. Save noisy output per job if it could interrupt
another job's status line. For policy decisions, consume each record
inside the loop or retain it under a distinct job ID.
