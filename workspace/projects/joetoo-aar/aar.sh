#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Source after the initialized Joetoo header in a disposable test shell.
# Definitions only. Results belong to the last completed call of each
# function. Copy them before another call. No asynchronous trap support.

_aar_byte() # Accept canonical decimal shell statuses without arithmetic
{
    # Reject leading zeroes, signs, oversized input and shell expressions
    # before a test or arithmetic expansion can interpret the operand.
    case ${1-} in
        [0-9]|[1-9][0-9]|1[0-9][0-9]|2[0-4][0-9]|25[0-5]) return 0 ;;
        *) return 1 ;;
    esac
}
# @usage _aar_byte STATUS
# @ret 0 for canonical 0..255, otherwise 1

decode_right_status() # Explain a mask while preserving its numeric value
{
    drs_ret=0 drs_detail=0
    # A diagnostic callback must never decode its own failure. The outer
    # invocation alone owns the guard and republishes its results below.
    if [ "${_drs_ACTIVE-}" ]; then
        drs_ret=1
        return "$drs_ret"
    fi
    _drs_ACTIVE=$TRUE
    if [ "$#" -gt 1 ] || ! _aar_byte "${1:-0}"; then
        set -- 1 0
        j_msg "-$err" -p -- 'decode_right_status requires a decimal mask 0..255' || set -- 1 2048
    else
        # Keep mask and accumulated diagnostic trouble private across calls.
        # Use one pass even for composite masks. The low bit describes the
        # action, so its message has notice severity.
        set -- "${1:-0}" 0
        for _drs_bit in 1 2 4 8 16 32 64 128; do
            [ "$(( $1 & _drs_bit ))" -ne 0 ] || continue
            _drs_level=$err
            case $_drs_bit in
                1) _drs_text='action returned nonzero'; _drs_level=$notice ;;
                2) _drs_text='no usable indicator' ;;
                4) _drs_text='invalid action status' ;;
                8) _drs_text='Unicode asset unavailable' ;;
                16) _drs_text='log destination unavailable' ;;
                32) _drs_text='terminal width or positioning failed' ;;
                64) _drs_text='invalid severity' ;;
                128) _drs_text='result emission failed' ;;
            esac
            j_msg "-$_drs_level" -m -- "report mask $_drs_bit: $_drs_text" || set -- "$1" 2048
        done
        unset _drs_bit _drs_level _drs_text
    fi
    drs_ret=$1 drs_detail=$2
    unset _drs_ACTIVE
    return "$drs_ret"
}
# @usage decode_right_status [MASK]
# @ret Valid input mask unchanged (empty or omitted means 0), invalid or reentrant call 1
# @vars drs_ret, drs_detail (2048 on diagnostic delivery failure), TRUE, notice, err
# @deps _aar_byte, j_msg
# @rule Guard nonzero returns even on successful diagnostic delivery.

_aar_diagnose() # Dispatch secondary diagnostics once for the outer operation
{
    # The guard belongs to the first diagnostic caller. A nested report
    # may still complete its action and publish its own primary outcome.
    if [ "${_adr_ACTIVE-}" ] || [ "${_drs_ACTIVE-}" ]; then return 0; fi
    _adr_ACTIVE=$TRUE
    _adr_rc=0
    if [ "$3" -ne 0 ] || [ "$4" -ne 0 ]; then
        j_msg "-$err" -p -- "AAR announcement status [$3], result-line status [$4]. Inspect before repeating." || _adr_rc=1
    fi
    # A normalized mask of 0 or 1 can still conceal an inconsistent child.
    if [ "$1" -gt 1 ] || [ "$(( $2 & 1024 ))" -ne 0 ]; then
        if [ "$(( $2 & 1024 ))" -ne 0 ]; then
            j_msg "-$err" -p -- 'Reporting action bit disagreed with the saved action status.' || _adr_rc=1
        fi
        # A valid decoder returns the mask. Only its detail signals a
        # secondary write failure, never the nonzero mask itself.
        decode_right_status "$1" || :
        if [ "$drs_detail" -ne 0 ]; then _adr_rc=1; fi
    fi
    set -- "$_adr_rc"
    unset _adr_ACTIVE _adr_rc
    return "$1"
}
# @usage _aar_diagnose MASK DETAIL ANNOUNCE_RC RESULT_LINE_RC
# @ret 1 on a diagnostic fault, 0 otherwise
# @deps j_msg, decode_right_status
# @vars Reads drs_detail and err. Owns the diagnostic guard.

_rs_indicator() # Select a policy-compatible indicator with ASCII fallback
{
    # Match the installed header styling for both ASCII alternatives.
    if [ "$1" = 0 ]; then
        _rsi_icon=${bin_check_mark_button-}
        _rsi_payload="${BGon}Ok"
    else
        _rsi_icon=${bin_cross_mark-}
        _rsi_payload="${BGon}!!"
    fi
    _rsi_rc=0
    if [ "${UNICODE_CAPABLE-}" ] && [ ! "${UNICODE_DISABLE-}" ]; then
        if [ "$_rsi_icon" ]; then
            _rsi_payload="${Boff}$_rsi_icon"
        else
            _rsi_rc=8
        fi
    fi
    # The parent owns this scratch output. Test its payload before adding
    # brackets so decoration cannot hide a failed construction.
    _rs_payload=$_rsi_payload
    set -- "$_rsi_rc"
    unset _rsi_icon _rsi_payload _rsi_rc
    return "$1"
}
# @usage _rs_indicator STATUS
# @ret 8 for a missing requested glyph, otherwise 0
# @vars Fills right_status scratch _rs_payload using header assets.

_rs_position() # Apply the header's screen policy before moving the cursor
{
    if [ "${QUIET-}" ] && [ ! "${INTERACTIVE-}" ]; then return 0; fi
    if [ ! "${DEBUG-}" ] && [ "$verbosity" -lt "$1" ]; then return 0; fi

    # d_do discards its command's status. Check CUF directly here. Bound
    # decimal input before subtraction and reserve six cells plus a margin.
    _rsp_rc=0
    _rsp_width=$(termwidth) || _rsp_rc=32
    case $_rsp_width in
        ''|0*|*[!0-9]*|???????*) _rsp_rc=32 ;;
    esac
    if [ "$_rsp_rc" -ne 0 ]; then _rsp_width=80; fi
    _rsp_move=$(( _rsp_width - 7 ))
    printf '\r' || _rsp_rc=32
    if [ "$_rsp_move" -gt 0 ]; then CUF "$_rsp_move" || _rsp_rc=32; fi
    set -- "$_rsp_rc"
    unset _rsp_rc _rsp_width _rsp_move
    return "$1"
}
# @usage _rs_position LEVEL
# @ret 32 for an observed width or cursor fault, 0 on success or suppression
# @deps termwidth, CUF, printf
# @vars QUIET, INTERACTIVE, DEBUG, verbosity

right_status() # Report action failure and independent indicator faults
{
    rs_ret=0 rs_detail=0
    _rs_mode=--normal
    case ${1-} in --normal|--rigorous) _rs_mode=$1; shift ;; esac
    _rs_level=${2:-$notice}
    if ! _aar_byte "${1-}"; then
        rs_ret=4
    else
        if [ "$1" != 0 ]; then rs_ret=1; fi
        case $_rs_level in [0-7]) ;; *) rs_ret=$(( rs_ret | 64 )) ;; esac
    fi
    if [ "$rs_ret" -le 1 ]; then
        _rs_payload=''
        _rs_indicator "$1" || rs_ret=$(( rs_ret | $? ))
        if [ -z "$_rs_payload" ]; then
            rs_ret=$(( rs_ret | 2 ))
        else
            _rs_position "$_rs_level" || rs_ret=$(( rs_ret | 32 ))
            # The header may silently fall back to screen output. Probe
            # only requested logs, isolating fatal redirection in a child.
            if [ "${LOGGING-}" ] && [ "$loglevel" -ge "$_rs_level" ]; then
                ( : 2>/dev/null >> "$logFile" ) || rs_ret=$(( rs_ret | 16 ))
            fi
            # Preserve mode and mask over the final messaging callback.
            set -- "$_rs_mode" "$rs_ret" 0
            j_msg "-$_rs_level" -m -p -t -N -- "${BBon}[ $_rs_payload ${BBon}]${Boff}" ||
                set -- "$1" "$(( $2 | 128 ))" 512
            _rs_mode=$1 rs_ret=$2 rs_detail=$3
        fi
    fi
    set -- "$_rs_mode" "$rs_ret" "$rs_detail"
    unset _rs_mode _rs_level _rs_payload
    if [ "$1" = --rigorous ]; then
        _aar_diagnose "$2" "$3" 0 0 || set -- "$1" "$2" "$(( $3 | 1 << 11 ))"
    fi
    rs_ret=$2 rs_detail=$3
    return "$rs_ret"
}
# @usage right_status [--normal|--rigorous] STATUS [LEVEL]
# @args Canonical 0..255 status, severity 0..7 (default notice)
# @ret rs_ret is a bitmask return status which combines failure modes for --
# @cont  bit 0 (1) action
# @cont  bit 1 (2) construction
# @cont  bit 2 (4) invalid status
# @cont  bit 3 (8) missing glyph
# @cont  bit 4 (16) log access
# @cont  bit 5 (32) positioning
# @cont  bit 6 (64) invalid level
# @cont  bit 7 (128) emission failure
# @vars rs_detail adds -
# @cont  * bit 8 (256) for descriptive emission failure
# @cont  bit 9 (512) for indicator write failure
# @cont  * bit 10 (1024) for inconsistent action bit
# @cont  bit 11 (2048) for diagnostics
# @cont  * - indicates capability not applicable/implemented
# @deps _aar_byte, _rs_indicator, _rs_position, j_msg, _aar_diagnose
# @req Initialized header, including logFile when logging is enabled.
# @rule Rigorous mode adds diagnostics without changing the return mask

_hr_emit() # Emit selected text without a prefix, timestamp or newline
{
    if [ "$1" = 0 ]; then
        _hrd_text=${2:-success!}
        _hrd_color=$BGon
    else
        _hrd_text=${3:-error!}
        _hrd_color=$BRon
    fi
    # Bypass j_msg here because selecting severity there adds a prefix.
    # Always let emit decide printing and logging independently.
    if [ "$4" -le 4 ]; then _hrd_dest=$STDERR; else _hrd_dest=$STDOUT; fi
    _hrd_mask=$(( _hrd_dest | INTERPRET | CONDITIONAL | ($4 << SEVERITY_OFFSET) ))
    if [ "${LOGGING-}" ]; then _hrd_mask=$(( _hrd_mask | LOG )); fi
    if [ "${DEBUG-}" ]; then _hrd_mask=$(( _hrd_mask | FORCE )); fi
    if [ "${QUIET-}" ]; then _hrd_mask=$(( _hrd_mask | SILENCE )); fi
    set -- "$_hrd_mask" " ($_hrd_color$_hrd_text$Boff)"
    unset _hrd_text _hrd_color _hrd_dest _hrd_mask
    emit "$1" "$2"
}
# @usage _hr_emit STATUS OK FAIL LEVEL
# @ret Raw emit status
# @deps emit
# @vars Header destination, color, severity and policy constants

handle_result() # Combine descriptive emission and indicator outcomes
{
    hr_ret=0 hr_rs_ret=0 hr_detail=0 hr_text_rc='' hr_action_rc=''
    _hr_mode=--normal
    case ${1-} in --normal|--rigorous) _hr_mode=$1; shift ;; esac
    _hr_level=${4:-$notice}
    if ! _aar_byte "${1-}"; then
        hr_ret=4
    else
        hr_action_rc=$1
        if [ "$1" != 0 ]; then hr_ret=1; fi
        case $_hr_level in [0-7]) ;; *) hr_ret=$(( hr_ret | 64 )) ;; esac
    fi
    if [ "$hr_ret" -le 1 ]; then
        # Suppression skips only the text stage. Save mode, action, level,
        # expected action bit and both messages before invoking dependencies.
        set -- "$_hr_mode" "$1" "$_hr_level" "$hr_ret" "${2-}" "${3-}"
        if [ "$2" = 0 ]; then _hr_selected=$5; else _hr_selected=$6; fi
        if [ "$_hr_selected" ] && [ "$_hr_selected" = "$no_msg" ]; then
            hr_text_rc=''
        elif _hr_emit "$2" "$5" "$6" "$3"; then
            hr_text_rc=0
        else
            hr_text_rc=$?
        fi
        # Replace the messages with the text status across the child call.
        set -- "$1" "$2" "$3" "$4" "$hr_text_rc"
        if right_status "$2" "$3"; then hr_rs_ret=0; else hr_rs_ret=$?; fi
        _hr_mode=$1 hr_action_rc=$2 hr_text_rc=$5 hr_detail=$rs_detail
        # A disagreeing child cannot rewrite the action bit. Preserve the
        # exact mask as well as the discrepancy for recovery decisions.
        hr_ret=$(( (hr_rs_ret & 254) | $4 ))
        if [ "$(( hr_rs_ret & 1 ))" -ne "$4" ]; then hr_detail=$(( hr_detail | 1024 )); fi
        if [ "${hr_text_rc:-0}" -ne 0 ]; then
            hr_ret=$(( hr_ret | 128 ))
            hr_detail=$(( hr_detail | 256 ))
        fi
    fi
    # A nested diagnostic may complete another report. Republish this one.
    # Preserve mode, mask, detail, saved action, raw indicator and text rc.
    set -- "$_hr_mode" "$hr_ret" "$hr_detail" "$hr_action_rc" "$hr_rs_ret" "$hr_text_rc"
    unset _hr_mode _hr_level _hr_selected
    if [ "$1" = --rigorous ]; then
        _aar_diagnose "$2" "$3" 0 0 || set -- "$1" "$2" "$(( $3 | 2048 ))" "$4" "$5" "$6"
    fi
    hr_ret=$2 hr_detail=$3 hr_action_rc=$4 hr_rs_ret=$5 hr_text_rc=$6
    return "$hr_ret"
}
# @usage handle_result [--normal|--rigorous] STATUS [OK [FAIL [LEVEL]]]
# @args Empty text selects defaults. Quoted "$no_msg" suppresses the description.
# @ret hr_ret preserves the action bit and combines right_status faults with
# @append bit 7 (128) for text failure
# @vars hr_action_rc and hr_text_rc are empty if invalid or skipped respectively.
# @append hr_rs_ret is the raw child mask, zero if validation skipped the child.
# @append hr_detail adds bit 8 (256) for text failure and bit 10 (1024) for action-bit mismatch.
# @vars hr_detail adds -
# @cont  bit 8 (256) for descriptive emission failure
# @cont  * bit 9 (512) for indicator write failure
# @cont  bit 10 (1024) for inconsistent action bit
# @cont  * bit 11 (2048) for diagnostics
# @cont  * - indicates capability not applicable/implemented
# @deps _aar_byte, _hr_emit, right_status, _aar_diagnose
# @rule Save the original action status separately when applying caller policy.

_aar_invoke() # Dispatch literal action arguments in the current shell
{
    # Parent retains announcement status, mode, layout, OK, FAIL, level
    # and label. Shift only this call's private copy of those seven fields.
    shift 7
    "$@"
}
# @usage _aar_invoke ANN MODE LAYOUT OK FAIL LEVEL LABEL COMMAND [ARGS...]
# @ret Original action status
# @warn Guarded functions must explicitly propagate internal failures.

_aar_finish() # Report a completed action and publish its independent outcomes
{
    # Entry layout is action, announcement, result line, mode, OK, FAIL,
    # level. Replace presentation inputs with observed mask and detail
    # before diagnostics. All callbacks may themselves trigger another AAR.
    if handle_result "$1" "$5" "$6" "$7"; then
        set -- "$1" "$2" "$3" "$4" 0 "$hr_detail"
    else
        set -- "$1" "$2" "$3" "$4" "$?" "$hr_detail"
    fi
    if [ "$4" = --rigorous ]; then
        _aar_diagnose "$5" "$6" "$2" "${3:-0}" ||
            set -- "$1" "$2" "$3" "$4" "$5" "$(( $6 | 2048 ))"
    fi
    aar_action_rc=$1 aar_announce_rc=$2 aar_result_line_rc=$3
    aar_hr_ret=$5 aar_detail=$6
    aar_expected_rc=0
    if [ "$aar_action_rc" -ne 0 ]; then aar_expected_rc=1; fi
    aar_report_fault=0
    if [ "$aar_hr_ret" -ne "$aar_expected_rc" ] || [ "$(( aar_detail & 1024 ))" -ne 0 ]; then
        aar_report_fault=1
    fi
    # Failed actions take precedence. A diagnostic write is secondary and
    # cannot turn an ordinary action failure into a different result.
    aar_ret=$aar_action_rc
    if [ "$aar_ret" -eq 0 ]; then
        if [ "$aar_report_fault" -ne 0 ] || [ "$aar_announce_rc" -ne 0 ] ||
           [ "${aar_result_line_rc:-0}" -ne 0 ]; then
            aar_ret=1
        fi
    fi
    return "$aar_ret"
}
# @usage _aar_finish ACTION ANN LINE MODE OK FAIL LEVEL
# @ret Action status first, otherwise 1 for primary presentation failure or 0
# @vars Publishes j_aar results from the private invocation frame.
# @deps handle_result, _aar_diagnose

j_aar() # Announce, execute exactly once and report a normally returning action
{
    aar_ret=0 aar_hr_ret=0 aar_detail=0
    aar_action_rc='' aar_announce_rc='' aar_result_line_rc=''
    aar_expected_rc='' aar_report_fault=''
    # Options precede the severity in a fixed order. Reject malformed
    # requests before the first announcement or action.
    _aar_mode=--normal _aar_layout=--output
    case ${1-} in --normal|--rigorous) _aar_mode=$1; shift ;; esac
    case ${1-} in --silent|--output) _aar_layout=$1; shift ;; esac
    case ${1-} in [0-7]) ;; *) aar_ret=2 ;; esac
    if [ "$#" -lt 3 ] || [ "$aar_ret" -ne 0 ]; then
        unset _aar_mode _aar_layout
        aar_ret=2
        printf '%s\n' 'j_aar [--normal|--rigorous] [--silent|--output] LEVEL LABEL COMMAND [ARGS...]' >&2 || :
        return "$aar_ret"
    fi

    # Snapshot mode, layout, messages, then original level, label and argv.
    # A nested action can change configuration without changing our frame.
    set -- "$_aar_mode" "$_aar_layout" "${aar_ok_msg-}" "${aar_err_msg-}" "$@"
    unset _aar_mode _aar_layout
    if [ "$2" = --silent ]; then _aar_opts=-pn; else _aar_opts=-p; fi
    if j_msg "-$5" "$_aar_opts" -- "$6 ..."; then
        set -- 0 "$@"
    else
        set -- "$?" "$@"
    fi
    unset _aar_opts
    # Announcement failure must not cancel or replay the action. Retain
    # only action, announcement, mode, layout, OK, FAIL, level and label.
    if _aar_invoke "$@"; then
        set -- 0 "$1" "$2" "$3" "$4" "$5" "$6" "$7"
    else
        set -- "$?" "$1" "$2" "$3" "$4" "$5" "$6" "$7"
    fi
    # Silent actions share the original line. Empty means never attempted.
    if [ "$4" = --silent ]; then
        _aar_line=''
    elif j_msg "-$7" -pn -- "$8 result:"; then
        _aar_line=0
    else
        _aar_line=$?
    fi
    set -- "$1" "$2" "$_aar_line" "$3" "$5" "$6" "$7"
    unset _aar_line
    _aar_finish "$@"
}
# @usage j_aar [--normal|--rigorous] [--silent|--output] LEVEL LABEL COMMAND [ARGS...]
# @args LEVEL 0..7, one label and literal command argv
# @opts Default normal diagnostics and separate output line. Use silent for quiet actions.
# @ret Original failure, otherwise 1 for presentation failure or 0. Invalid arguments return 2.
# @vars aar_ret, aar_action_rc, aar_hr_ret, aar_detail, aar_expected_rc,
# @append aar_report_fault, aar_announce_rc, aar_result_line_rc. Reads aar_ok_msg and aar_err_msg.
# @deps j_msg, _aar_invoke, _aar_finish
# @warn Guard nonzero returns under errexit. Only normally returning actions are supported.
