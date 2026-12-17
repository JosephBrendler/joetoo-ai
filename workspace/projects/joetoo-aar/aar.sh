#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Candidate shared-header functions; source after the Joetoo messaging header.
# Definitions only: sourcing this file neither initializes nor emits anything.
# Private storage uses function positional parameters, which POSIX restores
# after a call. No scratch globals, local extension, eval, or action subshell.
# aar_* result globals describe the last COMPLETED call. Copy them immediately
# for accounting across calls. They are not a stack or an asynchronous API.

_aar_invalid() # Reject an invalid interface call and invalidate prior results
{
    # API misuse must be diagnosable even without working header functions.
    # Empty results mean no action/report was attempted, not success status 0.
    printf '%s\n' "AAR: invalid arguments: $1" >&2 || :
    aar_action_rc='' aar_report_rc='' aar_expected_rc='' aar_report_fault=''
    aar_announce_rc='' aar_result_line_rc=''
    return 2
}
# @usage _aar_invalid REASON
# @args $1: fixed interface diagnostic
# @ret 2; prints to stderr; clears all six AAR result globals
# @deps printf, :
# @vars Writes aar_action_rc, aar_report_rc, aar_expected_rc,
# @append aar_report_fault, aar_announce_rc, aar_result_line_rc.
# @req Private helper; exactly one argument.
# @rule Do not leave stale successful results after an invalid call.

report_action() # Report a saved action status without losing its original value
{
    # Accept the established two operands, or a pair of custom messages.
    # Check arity before expanding positional parameters under nounset.
    case $# in
        2|4) ;;
        *) _aar_invalid 'report_action ACTION_RC LEVEL [OK FAIL]'; return 2 ;;
    esac
    # Canonical decimal shell statuses only. Reject signs, octal-looking text,
    # arithmetic expressions and unbounded integers BEFORE arithmetic use.
    case $1 in
        0|[1-9]|[1-9][0-9]|1[0-9][0-9]|2[0-4][0-9]|25[0-5]) ;;
        *) _aar_invalid 'ACTION_RC must be canonical decimal 0..255'; return 2 ;;
    esac
    case $2 in
        [0-7]) ;;
        *) _aar_invalid 'LEVEL must be 0..7'; return 2 ;;
    esac

    # Frame: action, severity, success text, failure text, expected mask.
    # The outer '-' preserves explicit empty arguments even with configuration.
    # Unset configuration passes empty text, selecting the header defaults.
    # The header decides how empty text and its no_msg sentinel are rendered.
    set -- "$1" "$2" "${3-${aar_ok_msg-}}" \
        "${4-${aar_err_msg-}}" "$(( $1 != 0 ))"
    # Expand the saved $? as an operand BEFORE set replaces the shell status.
    # Appending it to this invocation's argv survives nested dependency calls.
    if handle_result "$1" "$3" "$4" "$2"; then
        set -- "$@" 0
    else
        set -- "$@" "$?"
    fi

    # $6 is the observed bitmask. Compare the WHOLE mask, so missing bit 0
    # is detected even when no additional bits are present. Bit 0 alone is
    # expected for any failed action; bits 1..7 belong to the reporting path.
    if [ "$6" -ne "$5" ]; then
        j_msg "-${err-3}" -p -- \
            "Result reporting fault [$6]; expected [$5]; action status [$1]; unexpected bits [$(( $6 & ~1 ))]" || :
        if [ "$1" -eq 0 ]; then
            j_msg "-${err-3}" -p -- \
                'Action succeeded; reporting failed. Inspect before repeating.' || :
        fi
        # The decoder returns its INPUT mask, usually nonzero. Guard it so
        # that diagnostic status cannot trigger errexit or replace the action.
        # Diagnostics are best effort after an already established fault.
        decode_right_status "$6" || :
    fi

    # Publish only after all messaging/decoder calls. A nested call may have
    # overwritten these globals; the private positional frame remains intact.
    # Public output bindings are consumed by callers sourcing this library.
    # shellcheck disable=SC2034
    aar_action_rc=$1 aar_report_rc=$6 aar_expected_rc=$5
    aar_announce_rc=0 aar_result_line_rc=0
    if [ "$6" -eq "$5" ]; then
        aar_report_fault=0
    else
        aar_report_fault=1
    fi
    [ "$1" -eq 0 ] || return "$1"
    return "$aar_report_fault"
}
# @usage report_action ACTION_RC LEVEL [OK FAIL]
# @args $1: captured canonical decimal status 0..255; $2: severity 0..7
# @args $3/$4: optional paired success/failure text, including empty strings
# @ret Original nonzero action status; else 1 for reporting fault; else 0.
# @cont Invalid arguments return 2 and clear all result globals.
# @deps handle_result, j_msg, decode_right_status, _aar_invalid
# @vars Reads optional aar_ok_msg/aar_err_msg, err
# @append (fallback 3), and dependencies' header policy/state.
# @vars Writes aar_action_rc, aar_report_rc, aar_expected_rc,
# @append aar_report_fault (numeric 0/1), aar_announce_rc=0,
# @append aar_result_line_rc=0. Dependencies may change their own globals.
# @req Initialized messaging dependencies with the inspected bitmask contract.
# @rule No application policy, retries, PN dependency or decoder propagation.
# @note aar_report_rc is raw handle_result status, not the action status.
# @warn Copy results before another AAR call; guard aggregate return under -e.

_aar_invoke() # Remove the saved presentation frame and execute literal argv
{
    # Frame: announcement status, mode, OK, FAIL, severity, label, argv...
    # A separate function lets the parent retain that frame while this one
    # shifts it away. Quoted "$@" preserves empty arguments and whitespace.
    shift 6
    "$@"
}
# @usage _aar_invoke ANNOUNCE_RC MODE OK FAIL LEVEL LABEL COMMAND [ARGS...]
# @args First six operands: private frame; remainder: literal action argv
# @ret Action's status without translation.
# @deps Supplied command or function
# @vars No AAR scratch globals; action may change caller-visible state.
# @req Private helper, valid frame; called in a conditional by _aar_run.
# @warn Action functions must explicitly propagate internal failures.

_aar_complete() # Finish a captured operation and combine presentation outcomes
{
    # Frame: result-line rc, action rc, announcement rc, mode, OK, FAIL,
    # severity, label, argv... . Do not rely on AAR globals until report_action
    # has finished: an action or a diagnostic can itself perform nested AAR.
    if [ "$1" -ne 0 ] || [ "$3" -ne 0 ]; then
        j_msg "-${err-3}" -p -- \
            "AAR announcement status [$3]; result-line status [$1]; action status [$2]. Inspect before repeating." || :
    fi
    # Consume the published independent results below, rather than the helper's
    # aggregate return. The guard lets a failed action/report reach that policy.
    report_action "$2" "$7" "$5" "$6" || :
    # Public output bindings are consumed by callers sourcing this library.
    # shellcheck disable=SC2034
    aar_announce_rc=$3 aar_result_line_rc=$1

    # A failed announcement never cancels or repeats the operation. After
    # completion, action failure wins; presentation-only faults aggregate to 1.
    [ "$2" -eq 0 ] || return "$2"
    if [ "$3" -ne 0 ] || [ "$1" -ne 0 ]; then return 1; fi
    return "$aar_report_fault"
}
# @usage _aar_complete LINE_RC ACTION_RC ANN_RC MODE OK FAIL LEVEL LABEL ARGV...
# @args Private positional frame captured by _aar_run
# @ret Original nonzero action status; else 1 for presentation fault; else 0.
# @deps j_msg, report_action
# @vars Writes six AAR result globals through report_action, then announcement
# @append and result-line statuses; reads err (fallback 3), aar_report_fault.
# @req Valid frame; dependencies return normally without modifying AAR APIs.
# @rule Complete reporting despite independently failed announcements.

_aar_run() # Keep a private presentation frame across current-shell action calls
{
    # Frame: mode, OK, FAIL, severity, label, command, args...
    if [ $# -lt 6 ]; then
        _aar_invalid 'announce_act_report [--silent|--output] LEVEL LABEL COMMAND [ARGS...]'
        return 2
    fi
    case $4 in
        [0-7]) ;;
        *) _aar_invalid 'LEVEL must be 0..7'; return 2 ;;
    esac
    # A same-line announcement is appropriate only for a genuinely silent
    # action. -- prevents an option-like label becoming a j_msg switch.
    case $1 in
        silent)
            if j_msg "-$4" -pn -- "$5 ..."; then
                set -- 0 "$@"
            else
                set -- "$?" "$@"
            fi
            ;;
        output)
            if j_msg "-$4" -p -- "$5 ..."; then
                set -- 0 "$@"
            else
                set -- "$?" "$@"
            fi
            ;;
    esac
    # Frame now starts with announcement rc. A guarded function call disables
    # implicit errexit inside that action on the qualified shells. Explicit
    # action error handling is required; this wrapper cannot restore it.
    if _aar_invoke "$@"; then
        set -- 0 "$@"
    else
        set -- "$?" "$@"
    fi

    # Frame now starts action rc, announcement rc, mode, OK, FAIL, level,
    # label. Output-producing actions need a fresh open result line.
    if [ "$3" = output ]; then
        if j_msg "-$6" -pn -- "$7 result:"; then
            _aar_complete 0 "$@"
        else
            _aar_complete "$?" "$@"
        fi
    else
        _aar_complete 0 "$@"
    fi
}
# @usage _aar_run MODE OK FAIL LEVEL LABEL COMMAND [ARGS...]
# @args Private frame; MODE is silent or output, supplied by public wrapper.
# @ret Aggregate from _aar_complete; 2 for invalid arguments.
# @deps j_msg, _aar_invalid, _aar_invoke, _aar_complete
# @vars No scratch globals; dependencies/action may change external state.
# @req Action returns normally and explicitly checks its internal failures.
# @rule Action runs exactly once in the current shell, even if j_msg fails.
# @note Does not change shell options, traps, IFS or the caller's argv.

announce_act_report() # Announce and report an ordinary current-shell operation
{
    # Capture configured messages before invoking the action, which may change
    # configuration or nest this wrapper. Unset values select the header defaults; no global writes.
    case ${1-} in
        --silent)
            shift
            _aar_run silent "${aar_ok_msg-}" \
                "${aar_err_msg-}" "$@"
            ;;
        --output)
            shift
            _aar_run output "${aar_ok_msg-}" \
                "${aar_err_msg-}" "$@"
            ;;
        *)
            _aar_run output "${aar_ok_msg-}" \
                "${aar_err_msg-}" "$@"
            ;;
    esac
}
# @usage announce_act_report [--silent|--output] LEVEL LABEL COMMAND [ARGS...]
# @opts --silent: share announcement/result line; --output: separate lines
# @args LEVEL: severity 0..7; LABEL: operator text; COMMAND/ARGS: literal argv
# @ret Original nonzero action status; else 1 for any captured presentation
# @append fault; else 0. Invalid arguments return 2 with empty results.
# @deps _aar_run and its messaging dependencies; supplied action
# @vars Reads optional aar_ok_msg/aar_err_msg, err;
# @append writes aar_action_rc, aar_report_rc, aar_expected_rc,
# @append aar_report_fault, aar_announce_rc, aar_result_line_rc.
# @req Action must return normally, explicitly handle errors and preserve AAR
# @append function definitions/result bindings. Header must be initialized.
# @rule Default output mode preserves the established LEVEL LABEL ARGV API.
# @note Nested synchronous calls restore positional frames; completed results
# @append overwrite prior results. Direct AAR remains available for policy.
# @warn Guard nonzero returns under -e. No wrapper can preserve arbitrary
# @append action-function errexit behavior; exit/exec/option/trap changes escape.
