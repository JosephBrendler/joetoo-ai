#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# Real, UNMODIFIED header in a fresh child shell; no operational workflows. Sourcing sets
# shell variables and reads installed assets. All output/logs stay in TEST_TMP.
# Header configuration and discoveries are consumed by external functions.
# shellcheck disable=SC2034
: "${TEST_PROJECT:?}" "${TEST_TMP:?}"
LOGGING='' DEBUG='' QUIET=0 INTERACTIVE='' TERM=dumb COLUMNS=80
case ${1-normal} in
    source-nounset) unset JOETOO_ENVIRONMENT_ALREADY_SOURCED; set -u ;;
    *) JOETOO_ENVIRONMENT_ALREADY_SOURCED='' ;;
esac
# Full header initialization is not assumed safe under -e/-u. The selected
# source-nounset probe intentionally records its inherited initialization fault.
# A trusted absolute test directory may select a disposable header copy.
JOETOO_HEADER_DIR=${TEST_HEADER_DIR:-/usr/sbin}
# shellcheck source=../script_header_joetoo.shellcheck_filtered_stub
. "$JOETOO_HEADER_DIR/script_header_joetoo" || exit 2
LOGGING=$FALSE DEBUG=$FALSE QUIET=$TRUE INTERACTIVE=$FALSE
logFile=$TEST_TMP/header.log
: > "$logFile"
verbosity=$debug loglevel=$debug UNICODE_DISABLE=$TRUE
# Test the inherited messaging path before loading any candidate definition.
if [ "${1-}" = baseline ]; then
    command -v emit >/dev/null || exit 2
    j_msg "-$notice" -p -- "header baseline" || exit 2
    exit 0
fi
# shellcheck source=../aar.sh
. "$TEST_PROJECT/aar.sh"
case ${1-normal} in
    calls-nounset) set -u ;;
esac
set -e
# Start from header-owned defaults, independent of inherited environment.
unset aar_ok_msg aar_err_msg

require() # Stop integration qualification at the first mismatched result
{
    if [ "$1" != "$2" ]; then
        printf 'FAIL integration %s: expected <%s>, got <%s>\n' "$3" "$2" "$1" >&2
        exit 1
    fi
}
# @usage require ACTUAL EXPECTED LABEL
# @ret 0 on equality, exits 1 on mismatch

integration_action() # Mutate state and optionally emit controlled action output
{
    INTEGRATION_STATE=changed
    [ "$1" = silent ] || printf '%s\n' 'integration action payload'
    return "$2"
}
# @usage integration_action silent|output RC
# @ret RC; sets INTEGRATION_STATE in the current shell

case ${1-normal} in
    normal|calls-nounset)
        j_aar --no-after "$notice" 'real quiet success' integration_action silent 0
        require "$aar_action_rc/$aar_report_ret/$aar_report_fault" 0/0/0 header-success
        require "$INTEGRATION_STATE" changed header-current-shell
        # Sentinel and paired empty text use the header's existing policy.
        handle_result 0 "$no_msg" "$no_msg" "$notice"
        require "$hr_ret" 0 header-no-msg-sentinel
        if handle_result 23 '' '' "$info"; then
            require success failure header-empty-message-failure
        else
            require "$?/$hr_ret" 1/1 header-empty-message-failure
        fi
        if j_aar "$info" 'real output failure' integration_action output 37; then
            require success failure header-failed-action
        else
            require "$?/$aar_action_rc/$aar_report_ret/$aar_report_fault" 37/37/1/0 header-action-failure
        fi
        # Exercise real delivery and log writing exclusively in the test root.
        QUIET=$FALSE LOGGING=$TRUE
        j_aar --before --after "$notice" 'real visible success' integration_action output 0
        require "$aar_report_ret/$aar_announce_rc/$aar_result_line_rc" 0/0/0 header-visible-success
        grep -q 'real visible success' "$logFile"
        # Inspect actual descriptive output without requiring a particular
        # colour or glyph. Direct handle_result ignores wrapper settings.
        handle_result 0 > "$TEST_TMP/default-ok" 2>&1
        grep -Fq 'success!' "$TEST_TMP/default-ok"
        if handle_result 37 > "$TEST_TMP/default-err" 2>&1; then
            require success failure default-error-status
        else
            require "$?" 1 default-error-status
        fi
        grep -Fq 'error!' "$TEST_TMP/default-err"
        aar_ok_msg=custom-success aar_err_msg=custom-failure
        j_aar --no-after "$notice" custom integration_action silent 0 > "$TEST_TMP/custom-ok" 2>&1
        grep -Fq 'custom-success' "$TEST_TMP/custom-ok"
        if j_aar --no-after "$notice" custom integration_action silent 37 > "$TEST_TMP/custom-err" 2>&1; then
            require success failure custom-error-status
        else
            require "$?" 37 custom-error-status
        fi
        grep -Fq 'custom-failure' "$TEST_TMP/custom-err"
        # Test the new direct path with both a skipped initial announcement
        # and an unchanged earlier descriptive report. The action runs in
        # the caller's shell and the direct path ignores configured text.
        j_aar --no-before --no-descriptive "$notice" 'direct retrospective' integration_action output 0 > "$TEST_TMP/direct-ok" 2>&1
        require "$aar_report_ret/$aar_announce_rc/$aar_result_line_rc/$hr_ret" 0//0/1 header-direct
        grep -Fq 'direct retrospective result:' "$TEST_TMP/direct-ok"
        grep -Fq 'integration action payload' "$TEST_TMP/direct-ok"
        grep -Fq 'Ok' "$TEST_TMP/direct-ok"
        if grep -Eq 'custom-success|success!' "$TEST_TMP/direct-ok"; then
            require visible suppressed direct-no-description
        fi
        if j_aar --no-descriptive --no-after "$notice" 'direct failure' integration_action silent 37 > "$TEST_TMP/direct-err" 2>&1; then
            require success failure header-direct-failure
        else
            require "$?/$aar_report_ret/$aar_announce_rc/$aar_result_line_rc" 37/1/0/ header-direct-failure
        fi
        grep -Fq '!!' "$TEST_TMP/direct-err"
        if grep -Eq 'custom-failure|error!' "$TEST_TMP/direct-err"; then
            require visible suppressed direct-no-error-description
        fi
        handle_result 0 '' '' "$notice" > "$TEST_TMP/explicit-empty" 2>&1
        grep -Fq 'success!' "$TEST_TMP/explicit-empty"
        handle_result 0 "$no_msg" "$no_msg" "$notice" > "$TEST_TMP/sentinel" 2>&1
        require "$hr_ret" 0 sentinel-report-status
        if grep -Eq 'success!|custom-success' "$TEST_TMP/sentinel"; then
            require visible suppressed sentinel-descriptive-text
        fi
        grep -Fq 'Ok' "$TEST_TMP/sentinel"
        if handle_result 37 "$no_msg" "$no_msg" "$notice" > "$TEST_TMP/sentinel-err" 2>&1; then
            require success failure sentinel-error-status
        else
            require "$?/$hr_ret" 1/1 sentinel-error-status
        fi
        if grep -Eq 'error!|custom-failure' "$TEST_TMP/sentinel-err"; then
            require visible suppressed sentinel-error-description
        fi
        grep -Fq '!!' "$TEST_TMP/sentinel-err"
        unset aar_ok_msg aar_err_msg
        printf '%s\n' 'PASS real-header default, custom, explicit-empty and suppression policy'
        printf '%s\n' 'PASS real-header success, failure, state, output, logging'
        ;;
    log-fault)
        # A nonexistent parent is deliberate; no path outside TEST_TMP is used.
        LOGGING=$TRUE logFile=$TEST_TMP/absent/log
        if j_aar --no-after "$notice" log-test true; then
            require success failure header-log-fault
        else
            require "$?/$aar_action_rc/$aar_report_fault" 1/0/1 header-log-fault
            require "$(( aar_report_ret & 16 ))" 16 header-log-bit
        fi
        printf '%s\n' 'PASS real-header logging fault'
        ;;
    text-fault)
        # Keep the actual handle_result, right_status, j_msg and decoder.
        # Only their low-level emit dependency is fault-injected in this child.
        # The first write must be reported even when the indicator succeeds.
        TEST_EMITS=0
        emit() # Inject only the first descriptive-text delivery failure
        {
            TEST_EMITS=$(( TEST_EMITS + 1 ))
            [ "$TEST_EMITS" -ne 1 ]
        }
        # @usage emit MASK MESSAGE
        # @ret 1 on first call, 0 thereafter; test-only dependency replacement
        # @vars Increments TEST_EMITS in this child process.
        if handle_result 0; then
            require success failure text-fault
        else
            require "$?/$hr_text_rc/$hr_rs_ret/$hr_detail" 128/1/0/256 text-fault
        fi
        printf '%s\n' 'PASS descriptive failure preserved'
        ;;
    cursor)
        # exercise the published 1.0.16 CUF with real header constants and isint
        require "$(CUF)" "${CSI}1C" default-count
        require "$(CUF '')" "${CSI}1C" empty-count
        require "$(d_do_argv 5 CUF 12)" "${CSI}12C" cursor-sequence
        if CUF invalid; then exit 1; else require "$?" 1 invalid-count; fi

        # force a distinctive write error in a child without changing
        # the real printf used by the remainder of this process
        (
            # d_do_argv dispatches CUF, which calls this replacement printf
            # only this child shell should see the injected failure
            # shellcheck disable=SC2329
            printf() { return 42; }
            if d_do_argv 5 CUF 2; then exit 1; else [ "$?" -eq 42 ]; fi
            [ "$dda_ret/$dda_state" = 42/ran ]
        )
        printf '%s\n' 'PASS cursor output, validation and write failure'
        ;;
    metadata)
        # summarize_header enumerates a fixed header filename convention.
        # Copy ONLY the candidate to a disposable fixture, then temporarily
        # direct extraction there. No installed header or function is replaced.
        mkdir "$TEST_TMP/metadata"
        cp "$TEST_PROJECT/aar.sh" "$TEST_TMP/metadata/script_header_joetoo"
        JOETOO_HEADER_DIR=$TEST_TMP/metadata
        for INTEGRATION_FN in isbyte_val decode_right_status _aar_diagnose _rs_indicator _rs_position right_status _hr_emit handle_result _aar_invoke _aar_finish j_aar d_do_argv; do
            summarize_header -f "$INTEGRATION_FN" > "$TEST_TMP/meta-$INTEGRATION_FN"
            grep -q "$INTEGRATION_FN()" "$TEST_TMP/meta-$INTEGRATION_FN"
            grep -q 'usage' "$TEST_TMP/meta-$INTEGRATION_FN"
            grep -q 'returns' "$TEST_TMP/meta-$INTEGRATION_FN"
        done
        grep -Fq 'bit 7 (128) emission failure' "$TEST_TMP/meta-right_status"
        grep -Fq -- '--diagnose' "$TEST_TMP/meta-right_status"
        grep -Fq -- '--no-descriptive' "$TEST_TMP/meta-j_aar"
        grep -Fq 'aar_report_ret' "$TEST_TMP/meta-j_aar"
        # CUF is now owned by the upstream header, not by aar.sh.
        JOETOO_HEADER_DIR=${TEST_HEADER_DIR:-/usr/sbin}
        summarize_header -f CUF > "$TEST_TMP/meta-CUF"
        grep -q 'CUF()' "$TEST_TMP/meta-CUF"
        grep -q 'usage' "$TEST_TMP/meta-CUF"
        grep -q 'returns' "$TEST_TMP/meta-CUF"
        grep -Fq 'status of printf' "$TEST_TMP/meta-CUF"
        printf '%s\n' 'PASS actual summarize_header extraction: twelve candidate functions and upstream CUF'
        ;;
    source-nounset) printf '%s\n' 'Header initialization supports nounset' ;;
    *) printf '%s\n' 'Unknown integration mode' >&2; exit 2 ;;
esac
