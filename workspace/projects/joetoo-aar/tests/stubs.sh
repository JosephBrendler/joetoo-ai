#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# Only the messaging dependencies are replaced here. The real reporting
# family stays active until the final isolated raw-mask test.
# Header globals are consumed by sourced functions.
# shellcheck disable=SC2034
TRUE=0 FALSE='' notice=5 err=3 STDOUT=1 STDERR=2 LOG=4 INTERPRET=8
# shellcheck disable=SC2034
CONDITIONAL=64 FORCE=128 SILENCE=256 SEVERITY_OFFSET=15
# shellcheck disable=SC2034
BBon='' Boff='' BGon='' BRon='' no_msg=' \b'

reset_stubs() # Reset independent delivery injections and observation state
{
    # shellcheck disable=SC2034
    verbosity=5 loglevel=5 LOGGING='' QUIET=0 DEBUG='' INTERACTIVE=''
    # shellcheck disable=SC2034
    UNICODE_CAPABLE='' UNICODE_DISABLE='' bin_check_mark_button='' bin_cross_mark=''
    TEST_EVENTS='' TEST_TEXT='' TEST_SYMBOL='' TEST_MOVE='' TEST_MASK=''
    TEST_TEXT_RC=0 TEST_SYMBOL_RC=0 TEST_DIAG_RC=0 TEST_WIDTH=80 TEST_CUF_RC=0
    TEST_ANN_FAIL=0 TEST_LINE_FAIL=0 TEST_DIAG_TEXT='' TEST_DIAGS=0 TEST_NEST=''
    # The calling test suite reads these two observation variables.
    # shellcheck disable=SC2034
    TEST_ANN_LABEL='' TEST_RESULT_LABEL=''
}
# @usage reset_stubs
# @ret 0 on reset

termwidth() # Supply decimal width or deliberately malformed data
{
    printf '%s' "$TEST_WIDTH"
}
# @usage termwidth
# @ret printf status

CUF() # Observe movement separately from its success
{
    # shellcheck disable=SC2034
    TEST_MOVE=$1
    return "$TEST_CUF_RC"
}
# @usage CUF CELLS
# @ret Injected movement status

emit() # Capture descriptive writes
{
    # shellcheck disable=SC2034
    TEST_MASK=$1 TEST_TEXT=$2
    TEST_EVENTS=${TEST_EVENTS}T
    return "$TEST_TEXT_RC"
}
# @usage emit MASK TEXT
# @ret Injected text status

j_msg() # Classify stages by their switches rather than by invocation count
{
    case $2 in
        -m)
            if [ "$3" = -p ]; then
                # shellcheck disable=SC2034
                TEST_SYMBOL=$7
                TEST_EVENTS=${TEST_EVENTS}I
                return "$TEST_SYMBOL_RC"
            fi ;;
        -n)
            # Before-only announcements leave the line open, even if the
            # caller's own label happens to end in " result:".
            # shellcheck disable=SC2034
            TEST_ANN_LABEL=$5
            TEST_EVENTS=${TEST_EVENTS}J
            return "$TEST_ANN_FAIL" ;;
        -p)
            # The output layout starts with -p -- LABEL and closes
            # with -p -n -- TEXT. Record both payloads independently.
            if [ "$3" = -n ] && [ "$4" = -- ]; then
                # shellcheck disable=SC2034
                TEST_RESULT_LABEL=$5
                TEST_EVENTS=${TEST_EVENTS}L
                return "$TEST_LINE_FAIL"
            fi
            # Diagnostics also use -p -- TEXT. During diagnosis let
            # them reach the fault injector below, regardless of text.
            if [ "$3" = -- ] && [ -z "${_ad_ACTIVE-}${_drs_ACTIVE-}" ]; then
                # shellcheck disable=SC2034
                TEST_ANN_LABEL=$4
                TEST_EVENTS=${TEST_EVENTS}J
                return "$TEST_ANN_FAIL"
            fi ;;
    esac
    TEST_DIAG_TEXT="$TEST_DIAG_TEXT|$4"
    TEST_DIAGS=$(( TEST_DIAGS + 1 ))
    if [ "$TEST_NEST" ]; then
        TEST_NEST=''
        j_aar --diagnose --no-after 4 inner false || :
    fi
    return "$TEST_DIAG_RC"
}
# @usage j_msg LEVEL OPTIONS... -- TEXT
# @ret Independent injected announcement, line, indicator or diagnostic status
