#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# Controlled dependencies: numeric statuses are not Joetoo pseudo-booleans.

reset_stubs() # Reset fault injection and observable messaging effects
{
    TEST_EVENTS='' TEST_MSG_TRACE='' TEST_MESSAGES=0 TEST_DECODES=0
    TEST_ANN_FAIL=0 TEST_LINE_FAIL=0 TEST_DIAG_FAIL=0
    TEST_OK='' TEST_FAIL='' TEST_LEVEL='' TEST_ACTION_SEEN=''
    unset TEST_MASK TEST_DECODER_RC TEST_NEST_REPORT TEST_NEST_DECODE
}
# @usage reset_stubs
# @ret 0; resets TEST_* counters, traces and injections
# @vars Writes TEST_* globals for this isolated test process.

j_msg() # Record message order and inject independent delivery failures
{
    TEST_EVENTS=${TEST_EVENTS}J
    TEST_MESSAGES=$(( TEST_MESSAGES + 1 ))
    TEST_MSG_TRACE="$TEST_MSG_TRACE$*|"
    # Use call number to distinguish first announcement, fresh result line,
    # and later diagnostic delivery. Return failures without printing output.
    case $TEST_MESSAGES in
        1) return "$TEST_ANN_FAIL" ;;
        2) return "$TEST_LINE_FAIL" ;;
        *) return "$TEST_DIAG_FAIL" ;;
    esac
}
# @usage j_msg OPTIONS... MESSAGE
# @ret Injected status; records literal option/message sequence
# @vars Writes TEST_EVENTS, TEST_MESSAGES, TEST_MSG_TRACE; reads TEST_*_FAIL.

handle_result() # Return an injected bitmask or the normal action-failed bit
{
    TEST_EVENTS=${TEST_EVENTS}H
    # Nested dependency calls stress the candidate's PRIVATE positional frame,
    # including configuration/result mutations before the outer call returns.
    if [ "${TEST_NEST_REPORT-}" ]; then
        unset TEST_NEST_REPORT
        report_action 23 4 nested-ok nested-fail || :
    fi
    # Observations are public to the test suite that sources this module.
    # shellcheck disable=SC2034
    TEST_ACTION_SEEN=$1 TEST_OK=$2 TEST_FAIL=$3 TEST_LEVEL=$4
    return "${TEST_MASK-$(( $1 != 0 ))}"
}
# @usage handle_result ACTION_RC OK FAIL LEVEL
# @ret TEST_MASK, or bit 0 from ACTION_RC
# @vars Writes TEST_EVENTS and argument observations; reads injection globals.

decode_right_status() # Model decoder's input-mask return rather than success
{
    TEST_EVENTS=${TEST_EVENTS}D
    TEST_DECODES=$(( TEST_DECODES + 1 ))
    if [ "${TEST_NEST_DECODE-}" ]; then
        unset TEST_NEST_DECODE
        report_action 19 3 || :
    fi
    return "${TEST_DECODER_RC-$1}"
}
# @usage decode_right_status MASK
# @ret Input mask by default, or TEST_DECODER_RC for injection
# @vars Writes TEST_EVENTS/TEST_DECODES; reads decoder/nesting injections.
