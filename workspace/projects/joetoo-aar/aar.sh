#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Source after the initialized Joetoo header in a disposable test shell.
# Definitions only. Results belong to the last completed call of each
# function. Copy them before another call. No asynchronous trap support.
#
# Reading these functions
# Each call gets its own numbered arguments. A shell variable assigned in
# a function can be overwritten by another call in the same shell. Save
# values needed across callbacks in this call's numbered arguments.
#
# In set -- "$2" "$1", the shell reads both old values first. It then
# replaces this function's list with those two values in reverse order.
# The -- ends option processing even if the first value starts with a dash.
# $# becomes 2. The caller's list is restored when the function returns.
# Quoted "$@" expands to one word per argument, preserving empty strings,
# spaces and literal wildcards. An unquoted expansion can lose all three.
#
# A status is a number from 0 to 255. A mask combines independent flags
# with bitwise OR (|). Test a flag with AND (&). For action status 42
# and a failed text write, handle_result returns 1 | 128 = 129. The
# original 42 survives in hr_action_rc. Extra detail (256 here) stays
# in a variable because it cannot fit in an eight-bit return value.

_aar_byte() # Accept canonical decimal shell statuses without arithmetic
{
    # match the spelling before any arithmetic can interpret input
    # as an expression or a leading zero as octal. A missing $1 becomes
    # empty even under set -u. The last three patterns cover 100 to 255
    case ${1-} in
        [0-9]|[1-9][0-9]|1[0-9][0-9]|2[0-4][0-9]|25[0-5]) return 0 ;;
        *) return 1 ;;
    esac
}
# @usage _aar_byte STATUS
# @ret 0 for canonical 0..255, otherwise 1

decode_right_status() # Explain a mask while preserving its numeric value
{
    # clear the published results even when validation ends this call early
    drs_ret=0 drs_detail=0
    # if j_msg calls back into this decoder, stop here. Only the outer
    # call may clear the guard and publish the final result
    if [ "${_drs_ACTIVE-}" ]; then
        drs_ret=1
        return "$drs_ret"
    fi
    _drs_ACTIVE=$TRUE
    # an omitted or empty mask means zero. Reject extra operands even
    # if the first one looks valid
    if [ "$#" -gt 1 ] || ! _aar_byte "${1:-0}"; then
        # store the rejection status in $1 and delivery detail in $2
        # a failed error message changes only $2 to 2048 (bit 11)
        set -- 1 0
        j_msg "-$err" -p -- 'decode_right_status requires a decimal mask 0..255' || set -- 1 2048
    else
        # replace the input with $1 = mask and $2 = diagnostic detail
        # each call to j_msg can overwrite shared results but cannot change
        # these two slots. For 129 the loop visits flags 1 and 128
        set -- "${1:-0}" 0
        for _drs_bit in 1 2 4 8 16 32 64 128; do
            # skip clear bits. An action failure alone is a notice
            # while a reporting fault calls for an error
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
            # retain $1 on failure and remember that at least one message
            # failed. A later successful write must not clear $2
            j_msg "-$_drs_level" -m -- "report mask $_drs_bit: $_drs_text" || set -- "$1" 2048
        done
        unset _drs_bit _drs_level _drs_text
    fi
    # publish both slots after the final callback, then release the guard
    drs_ret=$1 drs_detail=$2
    unset _drs_ACTIVE
    return "$drs_ret"
}
# @usage decode_right_status [MASK]
# @ret Valid mask unchanged. Empty or omitted means 0
# @cont Invalid input or reentry returns 1
# @vars drs_ret, drs_detail (2048 on delivery failure), TRUE, notice, err
# @deps _aar_byte, j_msg
# @rule Guard nonzero returns even on successful diagnostic delivery.

_aar_diagnose() # Dispatch secondary diagnostics once for the outer operation
{
    # a diagnostic may itself cause a report. Skip only the nested
    # diagnostic so a failed message cannot start an endless loop
    if [ "${_adr_ACTIVE-}" ] || [ "${_drs_ACTIVE-}" ]; then return 0; fi
    _adr_ACTIVE=$TRUE
    _adr_rc=0
    # announcement and result-line errors are separate from the mask
    # warn before a caller retries an action that may have succeeded
    if [ "$3" -ne 0 ] || [ "$4" -ne 0 ]; then
        j_msg "-$err" -p -- "AAR announcement status [$3], result-line status [$4]. Inspect before repeating." || _adr_rc=1
    fi
    # a mask above 1 includes a reporting error. Detail bit 10 also
    # requires attention when a corrected action bit leaves just 0 or 1
    if [ "$1" -gt 1 ] || [ "$(( $2 & 1024 ))" -ne 0 ]; then
        if [ "$(( $2 & 1024 ))" -ne 0 ]; then
            j_msg "-$err" -p -- 'Reporting action bit disagreed with the saved action status.' || _adr_rc=1
        fi
        # the decoder returns the mask even on successful delivery
        # || : accepts that expected nonzero status under set -e
        # read its separate delivery result before calling anything else
        decode_right_status "$1" || :
        if [ "$drs_detail" -ne 0 ]; then _adr_rc=1; fi
    fi
    # replace all four inputs with the delivery status in $1 so unset
    # can clear the shared scratch names without losing the return value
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
    # choose the ASCII text first. Keep it if Unicode is disabled or
    # unavailable. Only a requested but missing icon sets the fault bit
    if [ "$1" = 0 ]; then
        _rsi_icon=${bin_check_mark_button-}
        _rsi_payload="${BGon}Ok"
    else
        _rsi_icon=${bin_cross_mark-}
        _rsi_payload="${BGon}!!"
    fi
    _rsi_rc=0
    # Joetoo flags use nonempty for true and empty for false
    # the string "0" would count as true in these tests
    if [ "${UNICODE_CAPABLE-}" ] && [ ! "${UNICODE_DISABLE-}" ]; then
        if [ "$_rsi_icon" ]; then
            _rsi_payload="${Boff}$_rsi_icon"
        else
            _rsi_rc=8
        fi
    fi
    # hand the unbracketed text to right_status for its empty check
    # reuse $1 for the fault bit so cleanup cannot erase the result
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
    # a suppressed screen update must not move the cursor. Logging
    # is checked separately by right_status even when this returns early
    if [ "${QUIET-}" ] && [ ! "${INTERACTIVE-}" ]; then return 0; fi
    if [ ! "${DEBUG-}" ] && [ "$verbosity" -lt "$1" ]; then return 0; fi

    # call CUF directly because d_do discards its command status
    # capture termwidth output and check the command status as well
    _rsp_rc=0
    _rsp_width=$(termwidth) || _rsp_rc=32
    # reject empty, zero-prefixed, nondecimal and seven-digit or
    # longer widths before subtracting. Fall back to 80 but keep bit 5
    case $_rsp_width in
        ''|0*|*[!0-9]*|???????*) _rsp_rc=32 ;;
    esac
    if [ "$_rsp_rc" -ne 0 ]; then _rsp_width=80; fi
    # return to the left margin and leave seven cells at the right
    # skip forward motion on narrow screens. Only failures returned by
    # printf or CUF are visible here
    _rsp_move=$(( _rsp_width - 7 ))
    printf '\r' || _rsp_rc=32
    if [ "$_rsp_move" -gt 0 ]; then CUF "$_rsp_move" || _rsp_rc=32; fi
    # replace the level with the saved result before clearing scratch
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
    # start fresh. Consume an optional mode with shift so the status
    # and level always occupy $1 and $2 after option parsing
    rs_ret=0 rs_detail=0
    _rs_mode=--normal
    case ${1-} in --normal|--rigorous) _rs_mode=$1; shift ;; esac
    _rs_level=${2:-$notice}
    # a malformed status gives no evidence about the action. For a
    # valid status keep bit 0 even if the severity also proves invalid
    if ! _aar_byte "${1-}"; then
        rs_ret=4
    else
        if [ "$1" != 0 ]; then rs_ret=1; fi
        case $_rs_level in [0-7]) ;; *) rs_ret=$(( rs_ret | 64 )) ;; esac
    fi
    # only 0 and 1 represent valid input. A missing glyph still leaves
    # ASCII text. OR in the helper status immediately before $? changes
    if [ "$rs_ret" -le 1 ]; then
        _rs_payload=''
        _rs_indicator "$1" || rs_ret=$(( rs_ret | $? ))
        # check the content before adding brackets. An empty payload has
        # no indicator to position or send
        if [ -z "$_rs_payload" ]; then
            rs_ret=$(( rs_ret | 2 ))
        else
            _rs_position "$_rs_level" || rs_ret=$(( rs_ret | 32 ))
            # probe a requested log because the header may silently fall
            # back to screen output. The subshell confines redirection errors
            # opening for append may create a file but cannot prove delivery
            if [ "${LOGGING-}" ] && [ "$loglevel" -ge "$_rs_level" ]; then
                ( : 2>/dev/null >> "$logFile" ) || rs_ret=$(( rs_ret | 16 ))
            fi
            # save $1 mode, $2 mask and $3 detail across j_msg
            # if it fails, rebuild those slots with bit 7 in the mask
            # and bit 9 in detail to identify the indicator write
            set -- "$_rs_mode" "$rs_ret" 0
            j_msg "-$_rs_level" -m -p -t -N -- "${BBon}[ $_rs_payload ${BBon}]${Boff}" ||
                set -- "$1" "$(( $2 | 128 ))" 512
            _rs_mode=$1 rs_ret=$2 rs_detail=$3
        fi
    fi
    # all paths now save the same three slots, even invalid input
    # diagnostics can run another report and overwrite rs_ret
    set -- "$_rs_mode" "$rs_ret" "$rs_detail"
    unset _rs_mode _rs_level _rs_payload
    if [ "$1" = --rigorous ]; then
        # no announcement or result line here. If diagnostics fail,
        # 1 << 11 selects 2048. OR it into $3 without changing $2
        _aar_diagnose "$2" "$3" 0 0 || set -- "$1" "$2" "$(( $3 | 1 << 11 ))"
    fi
    # restore this call's mask and detail after any nested callbacks
    rs_ret=$2 rs_detail=$3
    return "$rs_ret"
}
# @usage right_status [--normal|--rigorous] STATUS [LEVEL]
# @args Canonical 0..255 status, severity 0..7 (default notice)
# @ret rs_ret combines the flags below. Zero means all flags are clear
# @cont  bit 0 (1) action
# @cont  bit 1 (2) construction
# @cont  bit 2 (4) invalid status
# @cont  bit 3 (8) missing glyph
# @cont  bit 4 (16) log access
# @cont  bit 5 (32) positioning
# @cont  bit 6 (64) invalid level
# @cont  bit 7 (128) emission failure
# @vars rs_detail carries flags outside the returned byte
# @cont  bit 9 (512) indicator write failure
# @cont  bit 11 (2048) diagnostic delivery failure
# @deps _aar_byte, _rs_indicator, _rs_position, j_msg, _aar_diagnose
# @req Initialized header, including logFile when logging is enabled.
# @rule Rigorous mode adds diagnostics without changing the return mask

_hr_emit() # Emit selected text without a prefix, timestamp or newline
{
    # choose the message for the actual outcome. The colon in :-
    # selects the default for both missing and empty text. handle_result
    # has already checked the separate suppression request
    if [ "$1" = 0 ]; then
        _hrd_text=${2:-success!}
        _hrd_color=$BGon
    else
        _hrd_text=${3:-error!}
        _hrd_color=$BRon
    fi
    # use emit directly to keep the description on the current line
    # levels 0 to 4 select stderr. Shift the level into its reserved
    # bits so it cannot overwrite destination or policy flags
    if [ "$4" -le 4 ]; then _hrd_dest=$STDERR; else _hrd_dest=$STDOUT; fi
    _hrd_mask=$(( _hrd_dest | INTERPRET | CONDITIONAL | ($4 << SEVERITY_OFFSET) ))
    # add each requested policy independently. The header decides
    # whether screen and log output are allowed
    if [ "${LOGGING-}" ]; then _hrd_mask=$(( _hrd_mask | LOG )); fi
    if [ "${DEBUG-}" ]; then _hrd_mask=$(( _hrd_mask | FORCE )); fi
    if [ "${QUIET-}" ]; then _hrd_mask=$(( _hrd_mask | SILENCE )); fi
    # replace the four inputs with the two arguments emit needs
    # $1 is the mask and $2 is one colored string including its space
    # cleanup runs first so the final command returns emit's status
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
    # reset published values. Empty means no valid action or no text
    # attempt. A numeric zero for text means the attempt succeeded
    hr_ret=0 hr_rs_ret=0 hr_detail=0 hr_text_rc='' hr_action_rc=''
    _hr_mode=--normal
    # shift removes only a recognized mode, leaving status, success
    # text, failure text and severity in the original legacy order
    case ${1-} in --normal|--rigorous) _hr_mode=$1; shift ;; esac
    _hr_level=${4:-$notice}
    # save the exact action separately from its single failure bit
    # reject invalid input before selecting text or positioning a cursor
    if ! _aar_byte "${1-}"; then
        hr_ret=4
    else
        hr_action_rc=$1
        if [ "$1" != 0 ]; then hr_ret=1; fi
        case $_hr_level in [0-7]) ;; *) hr_ret=$(( hr_ret | 64 )) ;; esac
    fi
    if [ "$hr_ret" -le 1 ]; then
        # expand the old arguments before replacing them. Save $1 mode,
        # $2 action, $3 level, $4 expected action bit, $5 OK and $6 FAIL
        # for example, 42 with no messages gives --normal 42 5 1 "" ""
        # when notice is 5. The empty strings still occupy two slots
        set -- "$_hr_mode" "$1" "$_hr_level" "$hr_ret" "${2-}" "${3-}"
        if [ "$2" = 0 ]; then _hr_selected=$5; else _hr_selected=$6; fi
        # only the selected nonempty sentinel skips text. Quote "$no_msg"
        # at the call site to preserve its leading space. Empty text asks
        # for defaults. Capture a failed write before another command runs
        if [ "$_hr_selected" ] && [ "$_hr_selected" = "$no_msg" ]; then
            hr_text_rc=''
        elif _hr_emit "$2" "$5" "$6" "$3"; then
            hr_text_rc=0
        else
            hr_text_rc=$?
        fi
        # keep slots 1 to 4 and replace both messages with $5 text status
        # the child runs in normal mode so only this caller may diagnose
        # copy its detail immediately, even when its mask is nonzero
        set -- "$1" "$2" "$3" "$4" "$hr_text_rc"
        if right_status "$2" "$3"; then hr_rs_ret=0; else hr_rs_ret=$?; fi
        _hr_mode=$1 hr_action_rc=$2 hr_text_rc=$5 hr_detail=$rs_detail
        # 254 has bits 1 through 7 set. Keep these child faults and
        # restore bit 0 from $4. Preserve the raw mask in hr_rs_ret and
        # record any disagreement in detail bit 10
        hr_ret=$(( (hr_rs_ret & 254) | $4 ))
        if [ "$(( hr_rs_ret & 1 ))" -ne "$4" ]; then hr_detail=$(( hr_detail | 1024 )); fi
        # count skipped text as zero for this test alone. A write fault
        # sets bit 7 in the return mask and bit 8 in detail. Thus action
        # 42 with child mask 1 and failed text yields 129 and detail 256
        if [ "${hr_text_rc:-0}" -ne 0 ]; then
            hr_ret=$(( hr_ret | 128 ))
            hr_detail=$(( hr_detail | 256 ))
        fi
    fi
    # freeze $1 mode, $2 combined mask, $3 detail, $4 exact action,
    # $5 child mask and $6 text status. A diagnostic callback may
    # overwrite every shared result. Its own failure changes only $3
    set -- "$_hr_mode" "$hr_ret" "$hr_detail" "$hr_action_rc" "$hr_rs_ret" "$hr_text_rc"
    unset _hr_mode _hr_level _hr_selected
    if [ "$1" = --rigorous ]; then
        _aar_diagnose "$2" "$3" 0 0 || set -- "$1" "$2" "$(( $3 | 2048 ))" "$4" "$5" "$6"
    fi
    # restore this call's results before returning the combined mask
    hr_ret=$2 hr_detail=$3 hr_action_rc=$4 hr_rs_ret=$5 hr_text_rc=$6
    return "$hr_ret"
}
# @usage handle_result [--normal|--rigorous] STATUS [OK [FAIL [LEVEL]]]
# @args Empty text selects defaults. Quote "$no_msg" to skip text only
# @ret hr_ret preserves the action bit and combines right_status faults with
# @append bit 7 (128) for text failure
# @vars hr_action_rc is empty for invalid status, hr_text_rc for skipped text
# @cont hr_rs_ret is the raw child mask, zero when validation skips it
# @cont  hr_detail bit 8 (256) descriptive emission failure
# @cont  bit 9 (512) indicator failure copied from rs_detail
# @cont  bit 10 (1024) inconsistent action bit
# @cont  bit 11 (2048) diagnostic delivery failure
# @deps _aar_byte, _hr_emit, right_status, _aar_diagnose
# @rule Save the original action status separately when applying caller policy.

_aar_invoke() # Dispatch literal action arguments in the current shell
{
    # the first seven words hold announcement status, mode, layout,
    # OK, FAIL, level and label. Drop them from this copy only
    # "$@" now starts with the command. Run it once without eval or a
    # subshell so argument boundaries and ordinary shell effects survive
    shift 7
    "$@"
}
# @usage _aar_invoke ANN MODE LAYOUT OK FAIL LEVEL LABEL COMMAND [ARGS...]
# @ret Original action status
# @warn Guarded functions must explicitly propagate internal failures.

_aar_finish() # Report a completed action and publish its independent outcomes
{
    # on entry $1 action, $2 announcement, $3 line status, $4 mode,
    # $5 OK, $6 FAIL and $7 level. Request normal reporting so j_aar
    # owns diagnostics. Keep slots 1 to 4 and replace 5 to 7 with the
    # returned mask and detail. In else, $? is still that mask
    if handle_result "$1" "$5" "$6" "$7"; then
        set -- "$1" "$2" "$3" "$4" 0 "$hr_detail"
    else
        set -- "$1" "$2" "$3" "$4" "$?" "$hr_detail"
    fi
    # only the diagnostic treats an unattempted line as zero
    # on failure keep slots 1 to 5 and add bit 11 to detail in $6
    if [ "$4" = --rigorous ]; then
        _aar_diagnose "$5" "$6" "$2" "${3:-0}" ||
            set -- "$1" "$2" "$3" "$4" "$5" "$(( $6 | 2048 ))"
    fi
    # publish after callbacks. An action returning 42 predicts mask 1
    # mask 129 therefore means reporting also failed. A corrected low
    # bit can hide disagreement, so check detail bit 10 as well
    aar_action_rc=$1 aar_announce_rc=$2 aar_result_line_rc=$3
    aar_hr_ret=$5 aar_detail=$6
    aar_expected_rc=0
    if [ "$aar_action_rc" -ne 0 ]; then aar_expected_rc=1; fi
    aar_report_fault=0
    if [ "$aar_hr_ret" -ne "$aar_expected_rc" ] || [ "$(( aar_detail & 1024 ))" -ne 0 ]; then
        aar_report_fault=1
    fi
    # return 42 in that example. Only a successful action can become
    # status 1 because of a primary reporting fault. Secondary diagnostic
    # trouble stays in detail so it cannot change retry policy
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
    # clear the preceding call's results. If validation returns 2,
    # an empty aar_action_rc distinguishes misuse from an action exit of 2
    aar_ret=0 aar_hr_ret=0 aar_detail=0
    aar_action_rc='' aar_announce_rc='' aar_result_line_rc=''
    aar_expected_rc='' aar_report_fault=''
    # consume mode then layout. Each shift moves the next word to $1
    # require a level, label and command before printing or running it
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

    # example call with optional arguments already consumed
    # j_aar --rigorous --silent 5 check test -r "two words"
    # the remaining list is 5, check, test, -r, "two words"
    # prepend $1 mode, $2 layout, $3 OK and $4 FAIL to that list
    # $5 is now level, $6 label and $7 onward the command and arguments
    # saving both messages prevents a nested action changing our choices
    set -- "$_aar_mode" "$_aar_layout" "${aar_ok_msg-}" "${aar_err_msg-}" "$@"
    unset _aar_mode _aar_layout
    # silent keeps the announcement open for the result. It does
    # not redirect the command. Use output mode if the action prints
    if [ "$2" = --silent ]; then _aar_opts=-pn; else _aar_opts=-p; fi
    # prepend the announcement status. "$@" copies every old slot
    # one position to the right. In else, expand $? immediately
    # the command now starts at $8, which explains shift 7 in _aar_invoke
    if j_msg "-$5" "$_aar_opts" -- "$6 ..."; then
        set -- 0 "$@"
    else
        set -- "$?" "$@"
    fi
    unset _aar_opts
    # run once even if the announcement failed. Save the action status
    # first and keep just the old seven bookkeeping fields. The new order
    # is action, announcement, mode, layout, OK, FAIL, level and label
    if _aar_invoke "$@"; then
        set -- 0 "$1" "$2" "$3" "$4" "$5" "$6" "$7"
    else
        set -- "$?" "$1" "$2" "$3" "$4" "$5" "$6" "$7"
    fi
    # in silent mode an empty line status means no extra line was
    # attempted. In output mode record the result label's own status
    if [ "$4" = --silent ]; then
        _aar_line=''
    elif j_msg "-$7" -pn -- "$8 result:"; then
        _aar_line=0
    else
        _aar_line=$?
    fi
    # insert line status at $3 and drop layout and label. Pass action,
    # announcement, line, mode, OK, FAIL and level to _aar_finish
    # its final status becomes the return value of j_aar
    set -- "$1" "$2" "$_aar_line" "$3" "$5" "$6" "$7"
    unset _aar_line
    _aar_finish "$@"
}
# @usage j_aar [--normal|--rigorous] [--silent|--output] LEVEL LABEL
# @append COMMAND [ARGS...]
# @args LEVEL 0..7, one label and literal command argv
# @opts Default --normal --output. Use --silent for quiet actions
# @ret Action failure first, otherwise 1 for primary reporting failure or 0
# @cont Usage errors return 2 before running the command
# @vars aar_ret is the final status. aar_action_rc is the exact action result
# @cont aar_hr_ret and aar_detail preserve the reporting mask and detail
# @cont aar_expected_rc is the expected action bit
# @cont aar_report_fault flags an unexpected mask or action-bit mismatch
# @cont aar_announce_rc and aar_result_line_rc record separate message writes
# @cont The caller supplies optional aar_ok_msg and aar_err_msg
# @deps j_msg, _aar_invoke, _aar_finish
# @warn Guard under set -e. Actions must return control to the shell
# @ex j_aar --silent 5 "Check access" test -r "two words"

d_do_argv() # Run literal arguments when the requested level is visible
{
    # publish a fresh state even when the request fails validation
    # a command can itself return 2, so status alone cannot identify misuse
    dda_ret=0 dda_state=invalid
    if [ "$#" -lt 2 ] || [ -z "${2-}" ]; then
        dda_ret=2
        return "$dda_ret"
    fi
    case $1:${verbosity-} in
        [0-7]:[0-7]) ;;
        *) dda_ret=2; return "$dda_ret" ;;
    esac

    # DEBUG bypasses the threshold only after the inputs are valid
    # skipped and successful commands both return zero
    if [ ! "${DEBUG-}" ] && [ "$verbosity" -lt "$1" ]; then
        dda_state=skipped
        return "$dda_ret"
    fi

    # discard the level. The new $1 names the command, even if it is
    # the only word. Quoted "$@" never interprets a command string
    # save $? immediately and restore our state after any nested call
    shift
    if "$@"; then dda_ret=0; else dda_ret=$?; fi
    # callers read dda_state after return to distinguish a skipped command
    # from one that ran successfully. Both return zero
    # shellcheck disable=SC2034
    dda_state=ran
    return "$dda_ret"
}
# @usage d_do_argv LEVEL COMMAND [ARGS...]
# @args LEVEL and verbosity must each be one digit from 0 to 7
# @ret Command status when dispatched, 0 if skipped, 2 on invalid input
# @vars dda_ret holds the result. dda_state is invalid, skipped or ran
# @cont Reads verbosity and DEBUG. A failed lookup still counts as ran
# @rule Use a named function for compound work. Return failures explicitly
# @warn Commands must return control. Guard nonzero results under set -e
# @ex d_do_argv 5 CUF 10

CUF() # Move the cursor right and preserve the terminal write status
{
    # keep the header's default count and integer validation. Use this
    # invocation's $1 directly so no shared _reps needs cleanup
    if ! isint "${1:-1}"; then return 1; fi

    # CSI starts the control sequence and C selects forward movement
    # leave printf last so a failed write reaches the caller unchanged
    printf '%b' "${CSI}${1:-1}C"
}
# @usage CUF [COUNT]
# @args Missing or empty COUNT defaults to 1. Retains isint semantics
# @ret 1 for invalid input, otherwise the status of printf
# @deps isint, printf
# @vars Reads CSI from the initialized header
# @note A successful write cannot confirm the terminal moved the cursor
