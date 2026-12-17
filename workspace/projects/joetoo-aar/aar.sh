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

j_aar() # Announce and report an ordinary current-shell operation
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

right_status()  # (POSIX) right-margin indicator of status $1, per severity $2
{ rs_ret=0; _rs_CUF_OK="$TRUE"
  # guard - reject zero args or non integer status code (check in that order)
  if [ $# -lt 1 ] || ! isint $1 ; then
    j_msg "-${err}"  "\nError: right_status requires integer status code"
    return $(( rs_ret | ( 1 << 2 ) ))   # bit 2 = invalid status code
  fi
  _rs_status=$1; _rs_lvl=${2:-$notice}  # default to notice severity
  [ "$_rs_status" -eq 0 ] || rs_ret=$(( rs_ret | ( 1 << 0 ) ))   # bit 0 = surveilled action failed (propogate status)
  # guard - reject non integer or out of range severity (check in that order)
  if ! isint "$_rs_lvl" || [ "$_rs_lvl" -lt 0 ] || [ "$_rs_lvl" -gt 7 ] ; then
    j_msg "-${err}"  "\nError: right_status requires valid integer severity"
    return $(( rs_ret | ( 1 << 6 ) ))   # bit 6 = invalid severity level passed
  fi
  # choose ascii or emoji messages per policy - use _rs_width to know how far from right margin to print status
  # presently _rs_width=7 in all cases [ Ok ], [ !! ], [ <2-col-emoju> ] are all 6 cols
  #   plus 1 col to ensure a character ON the right margin does now result it terminal adding extra newline
  #   (include guard against unset $bin_unicode_chars)
  if [ "$_rs_status" -eq 0 ]; then
    if [ "$UNICODE_CAPABLE" ] && [ ! "$UNICODE_DISABLE" ] && [ "$bin_check_mark_button" ]; then
      [ -z "$bin_check_mark_button" ] && rs_ret=$(( rs_ret | (1 << 3) ))   # bit 3 = emoji failed to render (precook error)
      _rs_msg="${BBon}[ ${Boff}${bin_check_mark_button} ${BBon}]${Boff}"
      _rs_width=7
    else
      _rs_msg="${BBon}[ ${BGon}Ok ${BBon}]${Boff}"
      _rs_width=7
    fi
  else
    if [ "$UNICODE_CAPABLE" ] && [ ! "$UNICODE_DISABLE" ] && [ "$bin_cross_mark" ]; then
      [ -z "$bin_cross_mark" ] && rs_ret=$(( rs_ret | (1 << 3) ))   # bit 3 = emoji failed to render (precook error)
      _rs_msg="${BBon}[ ${Boff}${bin_cross_mark} ${BBon}]${Boff}"
      _rs_width=7
    else
      _rs_msg="${BBon}[ ${BGon}!! ${BBon}]${Boff}"
      _rs_width=7
    fi
  fi
  # if _rs_msg is null, the status mmessage was not rendered properly
  [ -z "$_rs_msg" ] && rs_ret=$(( rs_ret | (1 << 1) ))   # bit 1 = right status failed to render
  # get termwidth and calculate status position
  _rs_tw=$(termwidth) || rs_ret=$(( rs_ret | ( 1 << 5 ) ))   # bit 5 = termwidth / CUF failure
  isint "$_rs_tw" || _rs_tw=80 # default to 80 just in case {though termwidth() should do that anyway}
  _rs_move=$(( _rs_tw - _rs_width ))
  [ "$_rs_move" -lt 0 ] && _rs_move=0
  # apply silence policy to cursor movement like emit will do for printing
  if [ "$QUIET" ] && [ ! "$INTERACTIVE" ]; then _rs_CUF_OK="$FALSE"; fi
  # apply severity handling to cursor movement like emit will do for printing
  if [ "$_rs_CUF_OK" ] ; then
    # use the passed severity level to gate the d_do logic
    d_do '
      #move the cursor. absolute start at left edge, then fwd to calculated position; unset and return if error
      printf "%b" "\r"
      if ! CUF "$_rs_move" ; then
        unset -v _rs_status _rs_lvl _rs_msg _rs_tw _rs_width _rs_move _rs_CUF_OK
        return $(( rs_ret | ( 1 << 5 ) ))   # bit 5 = termwidth / CUF failure
      fi
    ' "$_rs_lvl"
  fi
  # verify logging works
  if [ "$LOGGING" ]; then
    : >>"$logFile" 2>/dev/null || rs_ret=$(( rs_ret | (1 << 4) ))
  fi

  # call j_msg with -m -p flags to supress prefix, -t to supress timestamp; -N force newline; _rs_lvl for severity
  j_msg "-${_rs_lvl}" -m -p -t -N "$_rs_msg"

  [ $? -eq 0 ] || rs_ret=$(( rs_ret | ( 1 << 7 ) ))   # bit 7 = internal emit failure
  unset -v _rs_status _rs_lvl _rs_msg _rs_tw _rs_width _rs_move _rs_CUF_OK _rs_bitmask _rs_dest; return "$rs_ret" ; }
# @usage right_status <status_code> [severity_level] || <fail-action>
# @args $1 integer status code (0=Ok, nonzero=failure); $2 severity level (default=notice)
# @vars LOGGING, DEBUG, QUIET, UNICODE_CAPABLE, UNICODE_DISABLE
# @deps j_msg emit termwidth CUF isint emoji_safe d_do
# @ret 0 on success; bitmask on any failure
# @cont bit 0 (1) - action failed
# @cont bit 1 (2) right_status failed to render
# @cont bit 2 (4) - invalid status code passed
# @cont bit 3 (8) emoji rendering failure
# @cont bit 4 (16) logging failure
# @cont bit 5 (32) - termwidth / CUF failure
# @cont bit 6 (64) - severity level invalid
# @cont bit 7 (128) - internal emit failure
# @rule severity-aware reporting; output suppressed if verbosity < level unless FORCE is set
# @rule prints to stdout/stderr; uses emit directly to manage bitmask and avoid j_msg prefixing
# @cont preserves context-aware logging: e.g. j_msg "-${notice}" -n "doing work"; right_status $? 5
# @rule cursor movement handled via '\r' and CUF, gated by d_do with passed severity
# @note acts as a surveillance proxy: reports observed results of previous commands
# @ex j_msg "-${info}" -n "creating file"; sudo touch /tmp/file; right_status $? 6
# @note right_status is a canonical UI primitive for the "report-result" step of the
# @cont announce/act/report idiom.


handle_result()  # (POSIX) if status $1 is 0, descriptive result $2 else $3; then right_status
{ hr_ret=0; _hr_status="$1"; _hr_ok_msg_in="$2"; _hr_err_msg_in="$3"
  _hr_lvl=${4:-$notice}  # default to notice severity
  # guard: reject invalid status code
  if ! isint "$_hr_status" ; then j_msg "-${err}" "error: handle_result requires \$1 to be integer exit_status"; return 1; fi
  # pick case and construct the appropriate message
  case "$_hr_status" in
    0 )
      if [ "$_hr_ok_msg_in" = "${no_msg}" ] ; then _hr_msg=""; else _hr_msg=" (${BGon}${_hr_ok_msg_in:-success!}${Boff})"; fi
      ;;
    * )
      if [ "$_hr_err_msg_in" = "${no_msg}" ] ; then _hr_msg=""; else _hr_msg=" (${BRon}${_hr_err_msg_in:-error!}${Boff})"; fi
      ;;
  esac
  # cannot just use j_msg to build bitmask and get emit to print status
  #   b/c policy dictates j_msg applies PREFIX when asked to set severity
  # so handle_result must build its own bitmask for emit (no PREFIX, no TIMESTAMP, CONDITIONAL, SEVERITY)
  # use the severity-appropriate destination (STDOUT/STDERR)
  # IMPORTANT: No NEWLINE (right_status does that), No PREFIX, No TIMESTAMP
  [ "$_hr_lvl" -le 4 ] && _hr_dest=$STDERR || _hr_dest=$STDOUT
  # load bitmask as described above
  _hr_bitmask=$(( _hr_dest | INTERPRET | CONDITIONAL | ( _hr_lvl << SEVERITY_OFFSET ) ))
  # apply global envinoment to bitmask so emit can apply policies (standard j_msg logic, but NO TIMESTAMP)
  [ "$LOGGING" ] && _hr_bitmask=$(( _hr_bitmask | LOG ))
  [ "$DEBUG" ]   && _hr_bitmask=$(( _hr_bitmask | FORCE ))
  [ "$QUIET" ]   && _hr_bitmask=$(( _hr_bitmask | SILENCE ))
  # call emit (not j_msg) to emit the descriptive text (if any)
  [ ! -z "$_hr_msg" ] && emit "$_hr_bitmask" "$_hr_msg"
  # now call right_status to render status symbol and close the line on screen and in log, as applicable
  right_status "$_hr_status" "$_hr_lvl"; hr_ret=$?
  unset -v _hr_status _hr_ok_msg_in _hr_err_msg_in _hr_lvl _hr_msg _hr_bitmask _hr_dest; return "$hr_ret" ; }
# @usage handle_result <status> <ok_msg> <err_msg> [severity] || <fail-action>
# @args $1 exit status; $2 success text; $3 error text; $4 severity (default=notice)
# @vars LOGGING, DEBUG, QUIET, no_msg
# @deps j_msg emit right_status isint
# @ret returns exit status from right_status ($hr_ret)
# @note severity-aware; uses emit with custom bitmask to append text without timestamp, prefix, or newline
# @note only constructs the message string for the branch matching the status
# @note preserves context-aware logging: j_msg "-${notice}" -n "task"; handle_result $? "done" "failed" 5
# @note prints inline descriptive text, then calls right_status to close the line
# @ex j_msg "-${notice}" -n "syncing data"; do_sync; handle_result $? "ok" "failed" 5
# @note handle_result is a canonical UI primitive for the "report-result" step of the
# @cont announce/act/report idiom.


decode_right_status()   # (POSIX) decode right_status return bitmask
{ drs_ret=0; _drs_status=${1:-0}
  if ! isint "$_drs_status"; then
    j_msg "-${err}" -p "decode_right_status requires integer <right_status_result>"
    return 1; fi
    # bit 0 - surveilled/reported action itself returned nonzero
    if [ $(( _drs_status & (1 << 0) )) -ne 0 ]; then
        j_msg "-${notice}" -m "right_status bit 0 set: reported operation returned nonzero"
    fi
    # bit 1 - status message construction failure
    if [ $(( _drs_status & (1 << 1) )) -ne 0 ]; then
        j_msg "-${err}" -m "right_status bit 1 set: status message was empty"
    fi
    # bit 2 - invalid/missing status argument supplied to right_status
    if [ $(( _drs_status & (1 << 2) )) -ne 0 ]; then
        j_msg "-${err}" -m "right_status bit 2 set: invalid status argument"
    fi
    # bit 3 - unicode status-symbol error
    if [ $(( _drs_status & (1 << 3) )) -ne 0 ]; then
        j_msg "-${err}" -m "right_status bit 3 set: rnicode status-symbol error"
    fi
    # bit 4 - logging destination failure
    if [ $(( _drs_status & (1 << 4) )) -ne 0 ]; then
        j_msg "-${err}" -m "right_status bit 4 set: failed to access logFile"
    fi
    # bit 5 - terminal width or cursor movement failure
    if [ $(( _drs_status & (1 << 5) )) -ne 0 ]; then
        j_msg "-${err}" -m "right_status bit 5 set: termwidth/CUF failure"
    fi
    # bit 6 - invalid severity argument
    if [ $(( _drs_status & (1 << 6) )) -ne 0 ]; then
        j_msg "-${err}" -m "right_status bit 6 set: invalid severity"
    fi
    # bit 7 - final j_msg failure
    if [ $(( _drs_status & (1 << 7) )) -ne 0 ]; then
        j_msg "-${err}" -m "right_status bit 7 set: final j_msg failed"
    fi
    drs_ret="$_drs_status"
    unset -v _drs_status
    return "$drs_ret"
}
# @usage decode_right_status <right_status_result>
# @args 1: integer bitmask returned by right_status or handle_result
# @ret emits descriptions of set bits; returns input bitmask; 1 if arg is invalid
# @deps isint j_msg
# @vars err notice
# @rule bit 0: reported/surveilled operation returned nonzero
# @rule bit 1: right_status status-message construction failed
# @rule bit 2: right_status received invalid/missing status argument
# @rule bit 3: right_status unicode status-symbol error
# @rule bit 4: right_status failed to access logFile
# @rule bit 5: right_status termwidth/CUF failure
# @rule bit 6: right_status received invalid severity
# @rule bit 7: right_status final j_msg failed
# @note multiple bits may be set; each set bit is reported independently
