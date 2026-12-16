#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# Real, UNMODIFIED installed header; no operational workflows. Sourcing sets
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
# Use the installed variable-analysis stub without changing runtime sourcing.
# shellcheck source=/usr/sbin/script_header_joetoo.shellcheck_var_stub
. /usr/sbin/script_header_joetoo
LOGGING=$FALSE DEBUG=$FALSE QUIET=$TRUE INTERACTIVE=$FALSE
logFile=$TEST_TMP/header.log
: > "$logFile"
verbosity=$debug loglevel=$debug UNICODE_DISABLE=$TRUE
# shellcheck source=../aar.sh
. "$TEST_PROJECT/aar.sh"
case ${1-normal} in
    calls-nounset) set -u ;;
esac
set -e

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
        announce_act_report --silent "$notice" 'real quiet success' integration_action silent 0
        require "$AAR_ACTION_RC/$AAR_REPORT_RC/$AAR_REPORT_FAULT" 0/0/0 header-success
        require "$INTEGRATION_STATE" changed header-current-shell
        # Sentinel and paired empty text use the header's existing policy.
        report_action 0 "$notice" "$no_msg" "$no_msg"
        require "$AAR_REPORT_RC" 0 header-no-msg-sentinel
        if report_action 23 "$info" '' ''; then
            require success failure header-empty-message-failure
        else
            require "$?/$AAR_REPORT_RC" 23/1 header-empty-message-failure
        fi
        if announce_act_report "$info" 'real output failure' integration_action output 37; then
            require success failure header-failed-action
        else
            require "$?/$AAR_ACTION_RC/$AAR_REPORT_RC/$AAR_REPORT_FAULT" 37/37/1/0 header-action-failure
        fi
        # Exercise real delivery and log writing exclusively in the test root.
        QUIET=$FALSE LOGGING=$TRUE
        announce_act_report --output "$notice" 'real visible success' integration_action output 0
        require "$AAR_REPORT_RC/$AAR_ANNOUNCE_RC/$AAR_RESULT_LINE_RC" 0/0/0 header-visible-success
        grep -q 'real visible success' "$logFile"
        printf '%s\n' 'PASS real-header success, failure, state, output, logging'
        ;;
    log-fault)
        # A nonexistent parent is deliberate; no path outside TEST_TMP is used.
        LOGGING=$TRUE logFile=$TEST_TMP/absent/log
        if report_action 0 "$notice"; then
            require success failure header-log-fault
        else
            require "$?/$AAR_ACTION_RC/$AAR_REPORT_FAULT" 1/0/1 header-log-fault
            require "$(( AAR_REPORT_RC & 16 ))" 16 header-log-bit
        fi
        printf '%s\n' 'PASS real-header logging fault'
        ;;
    text-fault)
        # Keep the actual handle_result, right_status, j_msg and decoder.
        # Only their low-level emit dependency is fault-injected in this child.
        # Its first (descriptive-text) failure is lost by current handle_result.
        TEST_EMITS=0
        emit() # Inject only the first descriptive-text delivery failure
        {
            TEST_EMITS=$(( TEST_EMITS + 1 ))
            [ "$TEST_EMITS" -ne 1 ]
        }
        # @usage emit MASK MESSAGE
        # @ret 1 on first call, 0 thereafter; test-only dependency replacement
        # @vars Increments TEST_EMITS in this child process.
        report_action 0 "$notice"
        require "$AAR_REPORT_RC/$AAR_REPORT_FAULT" 0/0 header-hidden-text-failure
        printf '%s\n' 'DEPENDENCY DEFECT: handle_result lost descriptive emit failure'
        ;;
    metadata)
        # summarize_header enumerates a fixed header filename convention.
        # Copy ONLY the candidate to a disposable fixture, then temporarily
        # direct extraction there. No installed header or function is replaced.
        mkdir "$TEST_TMP/metadata"
        cp "$TEST_PROJECT/aar.sh" "$TEST_TMP/metadata/script_header_joetoo"
        JOETOO_HEADER_DIR=$TEST_TMP/metadata
        for INTEGRATION_FN in _aar_invalid report_action _aar_invoke _aar_complete _aar_run announce_act_report; do
            summarize_header -f "$INTEGRATION_FN" > "$TEST_TMP/meta-$INTEGRATION_FN"
            grep -q "$INTEGRATION_FN()" "$TEST_TMP/meta-$INTEGRATION_FN"
            grep -q 'usage' "$TEST_TMP/meta-$INTEGRATION_FN"
            grep -q 'returns' "$TEST_TMP/meta-$INTEGRATION_FN"
        done
        # Verify the actual parser's append and forced continuation rendering.
        grep -q 'Invalid arguments return 2' "$TEST_TMP/meta-report_action"
        grep -q 'fault; else 0' "$TEST_TMP/meta-announce_act_report"
        printf '%s\n' 'PASS actual summarize_header extraction: six functions'
        ;;
    source-nounset) printf '%s\n' 'Header initialization supports nounset' ;;
    *) printf '%s\n' 'Unknown integration mode' >&2; exit 2 ;;
esac
