#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# Each runner invocation is a fresh process. Strict mode applies to the actual
# candidate and stubs, not merely to a parent process checking an exit status.
set -eu
: "${TEST_PROJECT:?runner must supply absolute project path}"
aar_action_rc=source-sentinel
unset aar_ok_msg aar_err_msg
# shellcheck source=../aar.sh
. "$TEST_PROJECT/aar.sh"
# shellcheck source=stubs.sh
. "$TEST_PROJECT/tests/stubs.sh"
TEST_CHECKS=0
TEST_CASE=${1-suite}
reset_stubs

equal() # Fail immediately with a named expected/observed comparison
{
    TEST_CHECKS=$(( TEST_CHECKS + 1 ))
    if [ "$1" != "$2" ]; then
        printf 'FAIL %s: expected <%s>, got <%s>\n' "$3" "$2" "$1" >&2
        exit 1
    fi
}
# @usage equal ACTUAL EXPECTED LABEL
# @ret 0 on equality; exits test process on mismatch
# @vars Increments TEST_CHECKS.

capture() # Capture aggregate without letting errexit terminate the suite
{
    if "$@"; then TEST_RC=0; else TEST_RC=$?; fi
}
# @usage capture COMMAND [ARGS...]
# @ret 0; stores immediate status in TEST_RC
# @warn Deliberately conditional; bare-invocation cases run separately.

action_status() # Record action execution and return the requested status
{
    TEST_EVENTS=${TEST_EVENTS}A
    return "$1"
}
# @usage action_status RC
# @ret RC; appends action event to TEST_EVENTS

action_args() # Verify literal forwarding, then make a caller-visible change
{
    equal "$#" 5 argc
    equal "$1" '' empty-argument
    equal "$2" 'a b' spaced-argument
    equal "$3" '*' literal-glob
    equal "$4" '-x' option-like-argument
    equal "$5" 'line
two' newline-argument
    TEST_STATE=changed
}
# @usage action_args EMPTY SPACED GLOB OPTION MULTILINE
# @ret 0; sets TEST_STATE after argument checks

action_nested() # Exercise nesting and overwrite former scratch-name collisions
{
    capture announce_act_report --silent 4 inner action_status 17
    equal "$TEST_RC" 17 nested-status
    equal "$aar_action_rc" 17 nested-action-result
    # These ordinary names would corrupt a global-scratch implementation.
    # The AAR result namespace is reserved, but inner calls also overwrite it.
    # shellcheck disable=SC2034
    action_rc=99 report_rc=88 expected=77 label=changed _ps_action_rc=66
    aar_action_rc=55 aar_report_rc=44 aar_report_fault=1
    aar_ok_msg=changed
    return 37
}
# @usage action_nested
# @ret 37; mutates ordinary caller state and completes an inner AAR call

implicit_failure() # Demonstrate why action functions need explicit error checks
{
    false
    TEST_STATE=continued
}
# @usage implicit_failure
# @ret 0 after a false command when conditional invocation suppresses -e

explicit_failure() # Preserve an internal failure under guarded invocation
{
    false || return 41
    TEST_STATE=unreachable
}
# @usage explicit_failure
# @ret 41 before setting TEST_STATE

action_output() # Emit action output and prove it still runs in this shell
{
    TEST_STATE=output-ran
    printf '%s\n' 'payload with spaces'
}
# @usage action_output
# @ret printf status; mutates TEST_STATE

action_ifs() # Exercise an intentional caller-visible shell-state change
{
    IFS=,
}
# @usage action_ifs
# @ret 0; sets caller IFS to comma

case ${1-suite} in
    bare-success)
        announce_act_report --silent 5 bare action_status 0
        equal "$aar_action_rc" 0 bare-success
        ;;
    bare-action-fail)
        announce_act_report 5 bare action_status 37
        exit 99 # Must not be reached with a bare failing aggregate under -e.
        ;;
    bare-report-fail)
        TEST_MASK=16 TEST_DECODER_RC=93
        report_action 0 5
        exit 99
        ;;
    bare-action-and-report-fail)
        TEST_MASK=16 TEST_DECODER_RC=93
        report_action 37 5
        exit 99
        ;;
    bare-implicit)
        announce_act_report --silent 5 bare implicit_failure
        equal "$TEST_STATE/$aar_action_rc" continued/0 bare-conditional-errexit
        ;;
    without-errexit)
        set +e
        announce_act_report --silent 5 no-e action_status 37
        equal "$?/$aar_action_rc" 37/37 without-errexit
        ;;
    suite)
        equal "$aar_action_rc" source-sentinel source-has-no-initialization
        equal "${aar_ok_msg+set}/${aar_err_msg+set}" / source-leaves-config-unset
        # Exhaust all possible reporting masks for both action classes. Each
        # independent oracle uses the inspected bit-0-only expected contract.
        for TEST_ACTION in 0 37; do
            TEST_BITS=0
            while [ "$TEST_BITS" -le 255 ]; do
                reset_stubs
                TEST_MASK=$TEST_BITS
                capture report_action "$TEST_ACTION" 5
                equal "$aar_action_rc" "$TEST_ACTION" matrix-action
                equal "$aar_report_rc" "$TEST_BITS" matrix-raw-mask
                if [ "$TEST_ACTION" -eq 0 ]; then
                    equal "$aar_expected_rc" 0 matrix-success-expectation
                    if [ "$TEST_BITS" -eq 0 ]; then
                        equal "$TEST_RC" 0 matrix-success
                    else
                        equal "$TEST_RC" 1 matrix-report-only
                    fi
                else
                    equal "$aar_expected_rc" 1 matrix-failure-expectation
                    equal "$TEST_RC" 37 matrix-preserved-action
                fi
                if [ "$TEST_BITS" -eq "$aar_expected_rc" ]; then
                    equal "$aar_report_fault" 0 matrix-no-report-fault
                    equal "$TEST_DECODES" 0 matrix-no-decode
                else
                    equal "$aar_report_fault" 1 matrix-report-fault
                    equal "$TEST_DECODES" 1 matrix-decode
                    case $TEST_MSG_TRACE in
                        *"expected [$aar_expected_rc]"*"unexpected bits [$(( TEST_BITS & ~1 ))]"*) ;;
                        *) equal diagnostic missing matrix-mask-diagnostic ;;
                    esac
                fi
                TEST_BITS=$(( TEST_BITS + 1 ))
            done
        done
        for TEST_ACTION in 1 2 42 126 127 255; do
            reset_stubs
            capture report_action "$TEST_ACTION" 7
            equal "$TEST_RC" "$TEST_ACTION" original-status-range
        done

        reset_stubs
        capture report_action 0 6 'all done' 'bad news'
        equal "$TEST_OK/$TEST_FAIL/$TEST_LEVEL" 'all done/bad news/6' custom-text-severity
        capture report_action 1 4 '' ''
        equal "$TEST_OK/$TEST_FAIL" / explicit-empty-text
        aar_ok_msg=config-ok aar_err_msg=config-fail
        capture report_action 0 5
        equal "$TEST_OK/$TEST_FAIL" config-ok/config-fail configuration-text
        # Explicit empty operands select header defaults, not config overrides.
        capture report_action 0 5 '' ''
        equal "$TEST_OK/$TEST_FAIL" / explicit-empty-overrides-config
        capture report_action 1 5 'explicit ok' 'explicit fail'
        equal "$TEST_OK/$TEST_FAIL" 'explicit ok/explicit fail' explicit-custom-overrides-config
        # AAR must forward the initialized header sentinel literally.
        no_msg=' \b'
        capture report_action 0 5 "$no_msg" "$no_msg"
        equal "$TEST_OK/$TEST_FAIL" "$no_msg/$no_msg" explicit-sentinel-overrides-config
        for TEST_MODE in --silent --output; do
            aar_ok_msg=$no_msg aar_err_msg=$no_msg
            capture announce_act_report "$TEST_MODE" 5 sentinel action_status 0
            equal "$TEST_OK/$TEST_FAIL" "$no_msg/$no_msg" configured-sentinel
            aar_ok_msg='' aar_err_msg=''
            capture announce_act_report "$TEST_MODE" 5 empty action_status 37
            equal "$TEST_OK/$TEST_FAIL" / configured-empty-wrapper
            capture report_action 37 5
            equal "$TEST_OK/$TEST_FAIL" / configured-empty-report
            unset aar_ok_msg aar_err_msg
            capture announce_act_report "$TEST_MODE" 5 defaults action_status 0
            equal "$TEST_OK/$TEST_FAIL" / unset-wrapper-config
            capture report_action 0 5
            equal "$TEST_OK/$TEST_FAIL" / unset-report-config
        done
        aar_ok_msg=only-ok
        capture report_action 0 5
        equal "$TEST_OK/$TEST_FAIL" only-ok/ independent-success-config
        unset aar_ok_msg
        aar_err_msg=only-fail
        capture report_action 37 5
        equal "$TEST_OK/$TEST_FAIL" /only-fail independent-failure-config
        unset aar_err_msg
        capture announce_act_report 5 default-mode action_status 0
        equal "$TEST_OK/$TEST_FAIL" / unset-default-mode

        reset_stubs
        capture announce_act_report --silent 5 quiet action_status 0
        equal "$TEST_RC/$TEST_EVENTS" 0/JAH silent-order
        equal "$TEST_MSG_TRACE" '-5 -pn -- quiet ...|' silent-flags
        reset_stubs
        capture announce_act_report 5 noisy action_status 0
        equal "$TEST_RC/$TEST_EVENTS" 0/JAJH output-order
        equal "$TEST_MSG_TRACE" '-5 -p -- noisy ...|-5 -pn -- noisy result:|' output-flags

        # Injection is independent: announcement-only, fresh-line-only and
        # combined faults, on both successful and failed actions.
        for TEST_ACTION in 0 39; do
            for TEST_INJECTION in ann line both; do
                reset_stubs
                case $TEST_INJECTION in
                    ann) TEST_ANN_FAIL=11 ;;
                    line) TEST_LINE_FAIL=12 ;;
                    both) TEST_ANN_FAIL=11 TEST_LINE_FAIL=12 ;;
                esac
                capture announce_act_report --output 5 presentation action_status "$TEST_ACTION"
                equal "$aar_announce_rc" "$TEST_ANN_FAIL" independent-announcement
                equal "$aar_result_line_rc" "$TEST_LINE_FAIL" independent-result-line
                equal "$aar_action_rc" "$TEST_ACTION" action-still-executed
                equal "$aar_report_fault" 0 reporting-independent-from-announcement
                if [ "$TEST_ACTION" -eq 0 ]; then
                    equal "$TEST_RC" 1 presentation-only-aggregate
                else
                    equal "$TEST_RC" 39 action-wins-over-announcements
                fi
            done
        done
        reset_stubs
        TEST_ANN_FAIL=11 TEST_MASK=128 TEST_DECODER_RC=97 TEST_DIAG_FAIL=98
        capture announce_act_report --silent 5 all-fail action_status 255
        equal "$TEST_RC/$aar_action_rc/$aar_report_rc/$aar_announce_rc" 255/255/128/11 simultaneous-all-path-failures
        equal "$aar_result_line_rc" 0 silent-has-no-second-line

        reset_stubs
        TEST_STATE=old
        set -- caller '' 'caller args'
        capture announce_act_report 5 args action_args '' 'a b' '*' '-x' 'line
two'
        equal "$TEST_STATE" changed state-in-current-shell
        equal "$#/$1/$2/$3" '3/caller//caller args' caller-positional-preservation
        equal "$TEST_RC" 0 args-aggregate
        reset_stubs
        capture announce_act_report --output 5 output action_output > "$TEST_TMP/output"
        equal "$TEST_STATE" output-ran output-state
        equal "$(cat "$TEST_TMP/output")" 'payload with spaces' action-output
        # Current directory and IFS changes are intentional action state too.
        capture announce_act_report --silent 5 directory cd "$TEST_PROJECT/tests"
        equal "$PWD" "$TEST_PROJECT/tests" current-directory
        cd "$TEST_PROJECT"
        TEST_SAVED_IFS=$IFS
        capture announce_act_report --silent 5 ifs action_ifs
        equal "$IFS" , caller-ifs
        IFS=$TEST_SAVED_IFS
        reset_stubs
        aar_ok_msg=outer-ok aar_err_msg=outer-fail
        capture announce_act_report --silent 6 outer action_nested
        equal "$TEST_RC/$aar_action_rc/$aar_report_rc/$aar_expected_rc" 37/37/1/1 nested-outer-results
        equal "$aar_report_fault/$aar_announce_rc/$aar_result_line_rc" 0/0/0 nested-outer-presentation
        equal "$TEST_OK/$TEST_FAIL/$TEST_LEVEL" outer-ok/outer-fail/6 configuration-snapshot
        equal "$action_rc/$report_rc/$expected/$label/$_ps_action_rc" 99/88/77/changed/66 intentional-caller-state
        unset aar_ok_msg aar_err_msg
        reset_stubs
        TEST_NEST_REPORT=yes
        capture report_action 0 5
        equal "$TEST_RC/$aar_action_rc/$aar_report_rc" 0/0/0 nested-report-dependency
        reset_stubs
        TEST_MASK=16 TEST_NEST_DECODE=yes
        capture report_action 37 5
        equal "$TEST_RC/$aar_action_rc/$aar_report_rc" 37/37/16 nested-decoder-dependency

        reset_stubs
        capture announce_act_report --silent 5 implicit implicit_failure
        equal "$TEST_STATE/$TEST_RC" continued/0 conditional-errexit-limitation
        capture announce_act_report --silent 5 explicit explicit_failure
        equal "$TEST_STATE/$TEST_RC" continued/41 explicit-action-errors
        TEST_OR_RC=0
        announce_act_report --silent 5 or-list action_status 43 || TEST_OR_RC=$?
        equal "$TEST_OR_RC/$aar_action_rc" 43/43 or-list-context
        if ! announce_act_report --silent 5 inverted action_status 44; then
            equal "$?/$aar_action_rc" 0/44 inverted-context-original-result
        else
            equal success failure inverted-context
        fi
        # A compound action belongs in a function; literal argv is never eval.
        capture announce_act_report --silent 5 literal 'not-a-command; false'
        equal "$TEST_RC" 127 no-eval-dispatch
        capture announce_act_report 5 external sh -c 'exit 23'
        equal "$TEST_RC/$aar_action_rc" 23/23 external-action

        # Missing operands and malformed status data must be safe under -u.
        for TEST_BAD in '' -1 256 01 08 '1+1' 'x=7' 9999999999999999999999; do
            capture report_action "$TEST_BAD" 5
            equal "$TEST_RC" 2 invalid-status
            equal "$aar_action_rc/$aar_report_rc" / invalid-clears-results
        done
        capture report_action
        equal "$TEST_RC" 2 missing-report-args
        capture report_action 0 8
        equal "$TEST_RC" 2 invalid-severity
        capture report_action 0 5 unpaired
        equal "$TEST_RC" 2 unpaired-messages
        capture announce_act_report
        equal "$TEST_RC" 2 missing-wrapper-args
        capture announce_act_report --silent 5 label
        equal "$TEST_RC" 2 missing-command
        capture announce_act_report 8 label action_status 0
        equal "$TEST_RC" 2 wrapper-invalid-severity
        ;;
    *) printf '%s\n' 'Unknown test case' >&2; exit 2 ;;
esac
printf 'PASS %s: %s checks\n' "$TEST_CASE" "$TEST_CHECKS"
