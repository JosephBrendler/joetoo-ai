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
    capture j_aar --no-after 4 inner action_status 17
    equal "$TEST_RC" 17 nested-status
    equal "$aar_action_rc" 17 nested-action-result
    # These ordinary names would corrupt a global-scratch implementation.
    # The AAR result namespace is reserved, but inner calls also overwrite it.
    # shellcheck disable=SC2034
    action_rc=99 report_rc=88 expected=77 label=changed _ps_action_rc=66
    aar_action_rc=55 aar_report_ret=44 aar_report_fault=1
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
        j_aar --no-after 5 bare action_status 0
        equal "$aar_action_rc" 0 bare-success
        ;;
    bare-action-fail)
        j_aar 5 bare action_status 37
        exit 99 # Must not be reached with a bare failing aggregate under -e.
        ;;
    bare-report-fail)
        TEST_TEXT_RC=16
        j_aar 5 bare true
        exit 99
        ;;
    bare-action-and-report-fail)
        TEST_TEXT_RC=16
        j_aar 5 bare action_status 37
        exit 99
        ;;
    bare-implicit)
        j_aar --no-after 5 bare implicit_failure
        equal "$TEST_STATE/$aar_action_rc" continued/0 bare-conditional-errexit
        ;;
    without-errexit)
        set +e
        j_aar --no-after 5 no-e action_status 37
        equal "$?/$aar_action_rc" 37/37 without-errexit
        ;;
    suite)
        # exercise both zero outcomes, then a failing action and bad input
        capture d_do_argv 7 action_status 42
        equal "$TEST_RC/$dda_ret/$dda_state/$TEST_EVENTS" 0/0/skipped/ skipped
        capture d_do_argv 5 action_status 0
        equal "$TEST_RC/$dda_ret/$dda_state/$TEST_EVENTS" 0/0/ran/A ran
        capture d_do_argv 5 action_status 42
        equal "$TEST_RC/$dda_ret/$dda_state/$TEST_EVENTS" 42/42/ran/AA failed
        capture d_do_argv 8 action_status 0
        equal "$TEST_RC/$dda_ret/$dda_state/$TEST_EVENTS" 2/2/invalid/AA level
        capture d_do_argv 5
        equal "$TEST_RC/$dda_state" 2/invalid missing
        capture d_do_argv 5 ''
        equal "$TEST_RC/$dda_state" 2/invalid empty
        capture d_do_argv 5 false
        equal "$TEST_RC/$dda_state" 1/ran no-args
        capture d_do_argv 5 'true; true' 2>"$TEST_TMP/literal.log"
        equal "$TEST_RC/$dda_state" 127/ran no-eval
        capture d_do_argv 5 test 'two words; *' = 'two words; *'
        equal "$TEST_RC/$dda_state" 0/ran literal
        capture d_do_argv 5 test -z ''
        equal "$TEST_RC/$dda_state" 0/ran empty-operand
        capture d_do_argv 5 d_do_argv 7 false
        equal "$TEST_RC/$dda_state" 0/ran nested-skip
        DEBUG=$TRUE
        capture d_do_argv 7 action_status 2
        equal "$TEST_RC/$dda_state" 2/ran debug
        verbosity=''
        capture d_do_argv 5 true
        equal "$TEST_RC/$dda_state" 2/invalid invalid-verbosity
        reset_stubs
        equal "$aar_action_rc" source-sentinel definitions-only
        equal "${aar_ok_msg+set}/${aar_err_msg+set}" / config-untouched
        for TEST_MODE in --no-diagnose --diagnose; do
            for TEST_ACTION in 0 1 2 37 42 126 127 255; do
                reset_stubs
                capture j_aar "$TEST_MODE" --no-after 5 test action_status "$TEST_ACTION"
                equal "$TEST_RC/$aar_ret/$aar_action_rc" "$TEST_ACTION/$TEST_ACTION/$TEST_ACTION" original
                equal "$TEST_EVENTS/$TEST_DIAGS/$aar_result_line_rc" JATI/0/ silence
                equal "$aar_report_ret/$aar_report_fault" "$(( TEST_ACTION != 0 ))/0" normal-mask
                TEST_TEXT_RC=23
                capture j_aar "$TEST_MODE" 5 test action_status "$TEST_ACTION"
                equal "$hr_text_rc/$hr_detail/$aar_detail" 23/256/256 text
                equal "$hr_ret/$aar_report_ret" "$((128 | (TEST_ACTION != 0)))/$hr_ret" combined
                equal "$TEST_EVENTS" JATIJALTI exactly-once
                if [ "$TEST_ACTION" -eq 0 ]; then
                    equal "$TEST_RC" 1 report-only
                else
                    equal "$TEST_RC" "$TEST_ACTION" action-wins
                fi
                if [ "$TEST_MODE" = --no-diagnose ]; then
                    equal "$TEST_DIAGS" 0 normal-quiet
                else
                    equal "$TEST_DIAGS" "$(( 2 + (TEST_ACTION != 0) ))" single-owner
                fi
            done
        done
        reset_stubs
        capture handle_result 0
        equal "$TEST_TEXT/$TEST_SYMBOL/$hr_text_rc" ' (success!)/[ Ok ]/0' defaults
        capture handle_result 42 '' '' 4
        equal "$TEST_RC/$hr_action_rc/$TEST_TEXT/$TEST_SYMBOL" '1/42/ (error!)/[ !! ]' failure
        equal "$((TEST_MASK & 3))" 2 stderr
        capture handle_result 0 custom bad 5
        equal "$TEST_TEXT/$((TEST_MASK & 3))" ' (custom)/1' stdout
        capture handle_result 1 ok custom-error
        equal "$TEST_TEXT" ' (custom-error)' custom-error
        TEST_TEXT_RC=42
        capture handle_result 42 "$no_msg" "$no_msg"
        equal "$TEST_RC/$hr_text_rc/$hr_detail" 1//0 skip
        aar_ok_msg=$no_msg aar_err_msg=$no_msg
        capture j_aar 5 suppress true
        equal "$TEST_RC/$hr_text_rc" 0/ configured
        unset aar_ok_msg aar_err_msg
        TEST_SYMBOL_RC=9
        capture handle_result 42
        equal "$TEST_RC/$hr_rs_ret/$hr_detail" 129/129/768 both
        TEST_DIAG_RC=3 TEST_NEST=yes
        capture j_aar --diagnose --no-after 5 test action_status 42
        equal "$TEST_RC/$aar_report_ret/$aar_detail/$TEST_DIAGS" 42/129/2816/4 recursion
        equal "${_ad_ACTIVE-unset}/${_drs_ACTIVE-unset}" unset/unset guard-cleanup
        reset_stubs
        capture right_status 0
        equal "$rs_detail/$TEST_MOVE" 0/ quiet
        QUIET='' TEST_WIDTH=08
        capture right_status 1
        equal "$TEST_RC/$TEST_MOVE" 33/73 malformed-width
        TEST_WIDTH=90 TEST_CUF_RC=1
        capture right_status 0
        equal "$TEST_RC/$TEST_MOVE" 32/83 cursor
        TEST_MOVE=''
        capture right_status 0 7
        equal "$TEST_RC/$TEST_MOVE" 0/ severity
        DEBUG=0
        capture right_status 0 7
        equal "$TEST_RC/$TEST_MOVE" 32/83 debug
        reset_stubs
        # the ordinary stubs use empty colors. Give each color a distinct
        # token so a green failure cannot look like a passing test
        BGon='<green>' BRon='<red>'
        capture right_status 0
        equal "$TEST_RC/$TEST_SYMBOL" '0/[ <green>Ok ]' ascii-success-color
        capture right_status 42
        equal "$TEST_RC/$TEST_SYMBOL" '1/[ <red>!! ]' ascii-failure-color
        UNICODE_CAPABLE=$TRUE
        capture right_status 42
        equal "$TEST_RC/$TEST_SYMBOL" '9/[ <red>!! ]' missing-failure-icon
        BGon='' BRon=''
        reset_stubs
        UNICODE_CAPABLE=0
        capture right_status 0
        equal "$TEST_RC/$TEST_SYMBOL" '8/[ Ok ]' fallback
        bin_cross_mark=X
        capture right_status 42
        equal "$TEST_RC/$TEST_SYMBOL" '1/[ X ]' glyph
        UNICODE_DISABLE=0
        capture right_status 0
        equal "$TEST_RC" 0 deliberate-ascii
        LOGGING=0 logFile="$TEST_TMP/absent/log"
        capture handle_result 42
        equal "$TEST_RC" 17 log-fault
        capture right_status 0 7
        equal "$TEST_RC" 0 filtered-log
        reset_stubs
        for TEST_BAD in '' -1 256 01 08 '1+1' 'x=7' 9999999999999999999999; do
            capture handle_result "$TEST_BAD"
            equal "$TEST_RC/$hr_action_rc/$hr_rs_ret/$hr_text_rc" 4//0/ invalid
            capture right_status "$TEST_BAD"
            equal "$TEST_RC/$rs_ret" 4/4 invalid-direct
        done
        capture handle_result
        equal "$TEST_RC" 4 missing
        capture handle_result 1 ok bad 'x=7'
        equal "$TEST_RC/$TEST_EVENTS" 65/ invalid-level
        capture right_status 0 8
        equal "$TEST_RC" 64 invalid-level-direct
        capture j_aar 8 label action_status 0
        equal "$TEST_RC/$aar_ret/$aar_action_rc/$TEST_EVENTS" 2/2// invalid-wrapper
        capture j_aar --no-after 5 label
        equal "$TEST_RC" 2 missing-command
        capture decode_right_status 256
        equal "$TEST_RC/$drs_ret" 1/1 decoder-range
        # Invalid input must use the same cleanup path as a valid mask.
        equal "${_drs_bit+x}${_drs_text+x}${_drs_level+x}${_drs_ACTIVE+x}" '' decoder-clean
        capture decode_right_status
        equal "$TEST_RC" 0 decoder-default
        equal "${_hr_mode-unset}/${_rs_level-unset}/${_aar_opts-unset}" unset/unset/unset cleanup

        # Simulate an active outer decoder. A nested call must return
        # before it writes either published results or loop variables.
        _drs_ACTIVE=$TRUE _drs_bit=128 _drs_text=outer _drs_level=3
        drs_ret=129 drs_detail=2048
        capture decode_right_status 32
        equal "$TEST_RC/$drs_ret/$drs_detail" 1/129/2048 reentry-publication
        equal "$_drs_ACTIVE/$_drs_bit/$_drs_text/$_drs_level" "$TRUE/128/outer/3" reentry-state
        unset _drs_ACTIVE _drs_bit _drs_text _drs_level
        capture decode_right_status
        equal "$TEST_RC/$drs_ret/$drs_detail" 0/0/0 decoder-reset

        # Exercise punctuation as caller data, independent of stage detection.
        reset_stubs
        TEST_ANN_LABEL='' TEST_RESULT_LABEL=''
        capture j_aar --before --after 5 'two words' action_status 0
        equal "$TEST_ANN_LABEL" 'two words' unchanged-label
        equal "$TEST_RESULT_LABEL" 'two words result:' result-label
        capture j_aar --no-after 5 'my result:' action_status 0
        equal "$TEST_EVENTS" JALTIJATI silent-label-suffix

        # Each failed announcement remains independent of the actual report.
        # Rigorous presentation trouble must never trigger a second action
        # or invent a reporting mask when only announcements failed.
        reset_stubs
        TEST_ANN_FAIL=11 TEST_LINE_FAIL=12 TEST_DIAG_RC=13
        capture j_aar --diagnose 5 test action_status 0
        equal "$TEST_EVENTS/$TEST_DIAGS" JALTI/1 announce-only
        equal "$TEST_RC/$aar_action_rc/$aar_report_ret/$aar_detail" 1/0/0/2048 announce-delivery
        reset_stubs
        TEST_SYMBOL_RC=12
        capture handle_result --diagnose 0
        equal "$TEST_RC/$hr_detail/$TEST_DIAGS" 128/512/2 direct-indicator-failure
        TEST_TEXT_RC=13 TEST_DIAG_RC=14 TEST_NEST=yes
        capture handle_result --diagnose 42
        equal "$TEST_RC/$hr_text_rc/$hr_rs_ret/$hr_detail" 129/13/129/2816 nested-direct
        reset_stubs
        capture j_aar --no-after 5 clean true
        equal "$aar_ret/$aar_detail/$hr_detail/$rs_detail" 0/0/0/0 cleared
        capture handle_result 0 only-success
        equal "$TEST_TEXT" ' (only-success)' one-message
        capture handle_result 1 only-success
        equal "$TEST_TEXT" ' (error!)' missing-error
        reset_stubs
        TEST_WIDTH=6 QUIET=0 INTERACTIVE=0
        capture right_status 0
        equal "$TEST_RC/$TEST_MOVE" 0/ narrow
        reset_stubs
        capture j_aar --no-after 5 'action returns two' action_status 2
        equal "$TEST_RC/$aar_action_rc" 2/2 action-two
        capture j_aar
        equal "$TEST_RC/$aar_action_rc/$aar_report_ret" 2//0 invalid-after-two
        # Check individual and combined faults for both action classes.
        for TEST_ACTION in 0 39; do
            for TEST_INJECTION in ann line both; do
                reset_stubs
                case $TEST_INJECTION in
                    ann) TEST_ANN_FAIL=11 ;;
                    line) TEST_LINE_FAIL=12 ;;
                    both) TEST_ANN_FAIL=11 TEST_LINE_FAIL=12 ;;
                esac
                capture j_aar --before --after 5 presentation action_status "$TEST_ACTION"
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
        TEST_STATE=old
        set -- caller '' 'caller args'
        capture j_aar 5 args action_args '' 'a b' '*' '-x' 'line
two'
        equal "$TEST_STATE" changed state-in-current-shell
        equal "$#/$1/$2/$3" '3/caller//caller args' caller-positional-preservation
        equal "$TEST_RC" 0 args-aggregate
        reset_stubs
        capture j_aar --before --after 5 output action_output > "$TEST_TMP/output"
        equal "$TEST_STATE" output-ran output-state
        equal "$(cat "$TEST_TMP/output")" 'payload with spaces' action-output
        # Current directory and IFS changes are intentional action state too.
        capture j_aar --no-after 5 directory cd "$TEST_PROJECT/tests"
        equal "$PWD" "$TEST_PROJECT/tests" current-directory
        cd "$TEST_PROJECT"
        TEST_SAVED_IFS=$IFS
        capture j_aar --no-after 5 ifs action_ifs
        equal "$IFS" , caller-ifs
        IFS=$TEST_SAVED_IFS
        reset_stubs
        aar_ok_msg=outer-ok aar_err_msg=outer-fail
        capture j_aar --no-after 6 outer action_nested
        equal "$TEST_RC/$aar_action_rc/$aar_report_ret/$aar_expected_rc" 37/37/1/1 nested-outer-results
        equal "$aar_report_fault/$aar_announce_rc/$aar_result_line_rc" 0/0/ nested-outer-presentation
        equal "$TEST_TEXT" " (outer-fail)" configuration-snapshot
        equal "$action_rc/$report_rc/$expected/$label/$_ps_action_rc" 99/88/77/changed/66 intentional-caller-state
        unset aar_ok_msg aar_err_msg
        reset_stubs
        capture j_aar --no-after 5 implicit implicit_failure
        equal "$TEST_STATE/$TEST_RC" continued/0 conditional-errexit-limitation
        capture j_aar --no-after 5 explicit explicit_failure
        equal "$TEST_STATE/$TEST_RC" continued/41 explicit-action-errors
        TEST_OR_RC=0
        j_aar --no-after 5 or-list action_status 43 || TEST_OR_RC=$?
        equal "$TEST_OR_RC/$aar_action_rc" 43/43 or-list-context
        if ! j_aar --no-after 5 inverted action_status 44; then
            equal "$?/$aar_action_rc" 0/44 inverted-context-original-result
        else
            equal success failure inverted-context
        fi
        # A compound action belongs in a function; literal argv is never eval.
        capture j_aar --no-after 5 literal 'not-a-command; false'
        equal "$TEST_RC" 127 no-eval-dispatch
        capture j_aar 5 external sh -c 'exit 23'
        equal "$TEST_RC/$aar_action_rc" 23/23 external-action

        # Cover all twelve valid flag combinations, both action outcomes
        # and five independent/combined delivery conditions. A skipped stage
        # must remain empty, not a fabricated successful write.
        for TEST_LAYOUT in before after both; do
            case $TEST_LAYOUT in
                before) TEST_BEFORE=--before TEST_AFTER=--no-after TEST_PREFIX=JA ;;
                after) TEST_BEFORE=--no-before TEST_AFTER=--after TEST_PREFIX=AL ;;
                both) TEST_BEFORE=--before TEST_AFTER=--after TEST_PREFIX=JAL ;;
            esac
            for TEST_DESC in --descriptive --no-descriptive; do
                for TEST_MODE in --no-diagnose --diagnose; do
                    for TEST_ACTION in 0 37; do
                        for TEST_INJECTION in none text indicator announcements all; do
                            reset_stubs
                            case $TEST_INJECTION in
                                text|all) TEST_TEXT_RC=23 ;;
                            esac
                            case $TEST_INJECTION in
                                indicator|all) TEST_SYMBOL_RC=42 ;;
                            esac
                            case $TEST_INJECTION in
                                announcements|all) TEST_ANN_FAIL=11 TEST_LINE_FAIL=12 ;;
                            esac
                            # A direct reporter must not overwrite handle_result's
                            # last published record, even when text would fail.
                            hr_ret=99 hr_detail=876 hr_text_rc=99 hr_action_rc=99 hr_rs_ret=99
                            TEST_ANN_EXPECT=$TEST_ANN_FAIL TEST_LINE_EXPECT=$TEST_LINE_FAIL
                            [ "$TEST_LAYOUT" != after ] || TEST_ANN_EXPECT=''
                            [ "$TEST_LAYOUT" != before ] || TEST_LINE_EXPECT=''
                            TEST_MASK_EXPECT=$(( TEST_ACTION != 0 ))
                            TEST_DETAIL_EXPECT=0
                            TEST_EVENTS_EXPECT=$TEST_PREFIX
                            if [ "$TEST_DESC" = --descriptive ]; then
                                TEST_EVENTS_EXPECT=${TEST_EVENTS_EXPECT}T
                                if [ "$TEST_TEXT_RC" -ne 0 ]; then
                                    TEST_MASK_EXPECT=$(( TEST_MASK_EXPECT | 128 ))
                                    TEST_DETAIL_EXPECT=256
                                fi
                            fi
                            if [ "$TEST_SYMBOL_RC" -ne 0 ]; then
                                TEST_MASK_EXPECT=$(( TEST_MASK_EXPECT | 128 ))
                                TEST_DETAIL_EXPECT=$(( TEST_DETAIL_EXPECT | 512 ))
                            fi
                            TEST_REPORT_EXPECT=$(( TEST_MASK_EXPECT != (TEST_ACTION != 0) ))
                            TEST_AGG_EXPECT=$TEST_ACTION
                            if [ "$TEST_ACTION" -eq 0 ] &&
                               { [ "$TEST_REPORT_EXPECT" -ne 0 ] ||
                                 [ "${TEST_ANN_EXPECT:-0}" -ne 0 ] || [ "${TEST_LINE_EXPECT:-0}" -ne 0 ]; }; then
                                TEST_AGG_EXPECT=1
                            fi
                            # Deliberately interleave categories and reverse
                            # the before/after order compared with the usage.
                            capture j_aar "$TEST_AFTER" "$TEST_MODE" "$TEST_DESC" "$TEST_BEFORE" \
                                5 'matrix label' action_status "$TEST_ACTION"
                            equal "$TEST_RC/$aar_ret/$aar_action_rc" "$TEST_AGG_EXPECT/$TEST_AGG_EXPECT/$TEST_ACTION" flag-aggregate
                            equal "$aar_report_ret/$aar_detail/$aar_report_fault" "$TEST_MASK_EXPECT/$TEST_DETAIL_EXPECT/$TEST_REPORT_EXPECT" flag-report
                            equal "$aar_announce_rc/$aar_result_line_rc" "$TEST_ANN_EXPECT/$TEST_LINE_EXPECT" flag-announcements
                            equal "$TEST_EVENTS" "${TEST_EVENTS_EXPECT}I" flag-exactly-once
                            if [ "$TEST_DESC" = --no-descriptive ]; then
                                equal "$hr_ret/$hr_detail/$hr_text_rc/$hr_action_rc/$hr_rs_ret" 99/876/99/99/99 flag-direct
                            else
                                equal "$hr_ret/$hr_detail" "$TEST_MASK_EXPECT/$TEST_DETAIL_EXPECT" flag-descriptive
                            fi
                            if [ "$TEST_LAYOUT" != after ]; then equal "$TEST_ANN_LABEL" 'matrix label' flag-label; fi
                            if [ "$TEST_LAYOUT" != before ]; then equal "$TEST_RESULT_LABEL" 'matrix label result:' flag-result-label; fi
                            TEST_DIAG_EXPECT=0
                            if [ "$TEST_MODE" = --diagnose ]; then
                                if [ "${TEST_ANN_EXPECT:-0}" -ne 0 ] || [ "${TEST_LINE_EXPECT:-0}" -ne 0 ]; then
                                    TEST_DIAG_EXPECT=1
                                fi
                                if [ "$TEST_REPORT_EXPECT" -ne 0 ]; then
                                    TEST_DIAG_EXPECT=$(( TEST_DIAG_EXPECT + 1 + (TEST_ACTION != 0) ))
                                    # each failed phase also has its own explanation
                                    TEST_DIAG_EXPECT=$(( TEST_DIAG_EXPECT + ((TEST_DETAIL_EXPECT & 256) != 0) + ((TEST_DETAIL_EXPECT & 512) != 0) ))
                                fi
                            fi
                            equal "$TEST_DIAGS" "$TEST_DIAG_EXPECT" flag-diag-owner
                        done
                    done
                done
            done
        done

        # Both orders of every contradiction are rejected before any action
        # or message. Repeat a valid option to establish idempotent parsing.
        for TEST_PAIR in 'diagnose no-diagnose' 'before no-before' 'after no-after' 'descriptive no-descriptive' 'no-before no-after'; do
            for TEST_REVERSE in 0 1; do
                reset_stubs
                if [ "$TEST_REVERSE" -eq 0 ]; then
                    set -- "--${TEST_PAIR%% *}" "--${TEST_PAIR#* }"
                else
                    set -- "--${TEST_PAIR#* }" "--${TEST_PAIR%% *}"
                fi
                capture j_aar "$@" 5 invalid action_status 0
                equal "$TEST_RC/$aar_action_rc/$aar_report_ret/$aar_detail/$TEST_EVENTS" 2//0/0/ flag-rejected
                equal "$aar_announce_rc/$aar_result_line_rc/$aar_expected_rc/$aar_report_fault" /// flag-invalid-stages
            done
        done
        for TEST_BAD in --normal --rigorous --silent --output --bogus; do
            reset_stubs
            capture j_aar "$TEST_BAD" 5 invalid action_status 0
            equal "$TEST_RC/$TEST_EVENTS" 2/ retired-or-unknown-option
        done
        capture j_aar --no-before --no-before --no-descriptive --after --after 5 repeat action_status 0
        equal "$TEST_RC/$TEST_EVENTS/$aar_announce_rc/$aar_result_line_rc" 0/ALI//0 repeat-option
        equal "${_aar_DIAGNOSTIC+x}${_aar_ANN_BEFORE+x}${_aar_ANN_AFTER+x}${_aar_DESCRIPTIVE+x}${_aar_seen_diag+x}${_aar_seen_before+x}${_aar_seen_after+x}${_aar_seen_desc+x}${_aar_line+x}" '' flag-cleanup
        reset_stubs
        TEST_SYMBOL_RC=42 TEST_DIAG_RC=13 TEST_NEST=yes
        capture j_aar --diagnose --no-before --no-descriptive 5 outer action_status 37
        equal "$TEST_RC/$aar_action_rc/$aar_report_ret/$aar_detail/$TEST_DIAGS" 37/37/129/2560/3 direct-nested-diagnostics
        equal "${_ad_ACTIVE-unset}/${_drs_ACTIVE-unset}" unset/unset direct-guard-cleanup
        reset_stubs
        aar_ok_msg=outer-ok aar_err_msg=outer-fail
        capture j_aar --no-before --no-descriptive 5 outer action_nested
        equal "$TEST_RC/$aar_action_rc/$aar_report_ret/$aar_announce_rc/$aar_result_line_rc" 37/37/1//0 direct-nested-action
        equal "$TEST_EVENTS" JATILI direct-nested-events
        unset aar_ok_msg aar_err_msg
        reset_stubs
        capture right_status --no-diagnose 0
        equal "$TEST_RC/$TEST_DIAGS" 0/0 direct-rs-option
        capture handle_result --no-diagnose 0
        equal "$TEST_RC/$TEST_DIAGS" 0/0 direct-hr-option

        # help must not disturb any previous report or use messaging
        reset_stubs
        rs_ret=32 rs_detail=512 hr_ret=129 hr_detail=256 hr_action_rc=42
        drs_ret=1 drs_detail=2048 aar_ret=42 aar_report_ret=129 aar_detail=768
        # Give redirected help a nonempty palette and caller-owned scratch.
        # Neither the terminal escapes nor private formatting state may leak.
        Boff=RESET BGon=GREEN _func_color=FUNCTION
        _msg=caller _page=caller _SP=caller
        for TEST_FN in right_status handle_result decode_right_status j_aar; do
            "$TEST_FN" -h > "$TEST_TMP/short" 2> "$TEST_TMP/help-err"
            "$TEST_FN" --help > "$TEST_TMP/long" 2>> "$TEST_TMP/help-err"
            cmp "$TEST_TMP/short" "$TEST_TMP/long"
            if grep -Eq 'RESET|GREEN|FUNCTION' "$TEST_TMP/short"; then exit 1; fi
            [ "$_msg/$_page/$_SP" = caller/caller/caller ] || exit 1
            [ "$Boff/$BGon/$_func_color" = RESET/GREEN/FUNCTION ] || exit 1
            # Dotted labels share one colon column within each page.
            awk '/[.][.]:/ { n = index($0, ":"); if (col && col != n) exit 1; col = n }
                 END { if (!col) exit 1 }' "$TEST_TMP/short" || exit 1
            grep -Fq "usage: $TEST_FN " "$TEST_TMP/short" || exit 1
            for TEST_SECTION in Options Arguments Notes Examples; do
                grep -Fq "$TEST_SECTION --" "$TEST_TMP/short" || exit 1
            done
            UNICODE_CAPABLE=$TRUE UNICODE_DISABLE='' bin_sparkles='MARK' \
                "$TEST_FN" -h > "$TEST_TMP/glyph"
            grep -Fq " MARK usage: $TEST_FN " "$TEST_TMP/glyph" || exit 1
            UNICODE_DISABLE=$TRUE "$TEST_FN" -h > "$TEST_TMP/ascii"
            grep -Fq " * usage: $TEST_FN " "$TEST_TMP/ascii" || exit 1
            if grep -q '[.]$' "$TEST_TMP/short"; then exit 1; fi
            case $TEST_FN in
                right_status) grep -Fq 'right_status 0' "$TEST_TMP/short" || exit 1 ;;
                handle_result) grep -Fq '(success!) / (error!)' "$TEST_TMP/short" || exit 1 ;;
                decode_right_status)
                    # Verify each index and its decimal weight in the same columns.
                    TEST_BIT=0
                    while [ "$TEST_BIT" -lt 12 ]; do
                        TEST_ROW=$(printf '     %3d (%4d)  ' "$TEST_BIT" "$((1 << TEST_BIT))")
                        grep -Fq "$TEST_ROW" "$TEST_TMP/short" || exit 1
                        TEST_BIT=$(( TEST_BIT + 1 ))
                    done ;;
                j_aar) grep -Fq 'file="/usr/bin/pylint"' "$TEST_TMP/short" || exit 1 ;;
            esac
            [ ! -s "$TEST_TMP/help-err" ]
            equal "$rs_ret/$rs_detail/$hr_ret/$hr_detail/$hr_action_rc" 32/512/129/256/42 help-reporter
            equal "$drs_ret/$drs_detail/$aar_ret/$aar_report_ret/$aar_detail" 1/2048/42/129/768 help-owner
            equal "$TEST_EVENTS/$TEST_DIAGS" /0 help-no-events
        done
        Boff='' BGon=''
        unset _msg _page _SP _func_color
        capture j_aar -h 5 label action_status 0 2>/dev/null
        equal "$TEST_RC/$TEST_EVENTS" 2/ help-no-execution
        capture handle_result 0 -h
        equal "$TEST_TEXT" ' (-h)' help-literal
        for TEST_BAD in '' 1 0256 -256 257 4096 '256+512' 'x=256'; do
            capture decode_right_status 128 --detail "$TEST_BAD"
            equal "$TEST_RC/$drs_ret" 1/1 invalid-detail
        done
        capture decode_right_status 128 --detail
        equal "$TEST_RC" 1 missing-detail
        capture decode_right_status 128 --other 256
        equal "$TEST_RC" 1 unknown-detail
        # check every high-bit combination against both boundary masks
        TEST_HIGH=0
        while [ "$TEST_HIGH" -le 3840 ]; do
            for TEST_LOW in 0 255; do
                reset_stubs
                capture decode_right_status "$TEST_LOW" --detail "$TEST_HIGH"
                equal "$TEST_RC/$drs_ret/$drs_detail" "$TEST_LOW/$TEST_LOW/0" detail-return
                for TEST_FLAG in 256 512 1024 2048; do
                    case $TEST_DIAG_TEXT in
                        *"report mask $TEST_FLAG:"*) TEST_SEEN=1 ;;
                        *) TEST_SEEN=0 ;;
                    esac
                    equal "$TEST_SEEN" "$(( (TEST_HIGH & TEST_FLAG) != 0 ))" detail-presence
                done
            done
            TEST_HIGH=$(( TEST_HIGH + 256 ))
        done
        reset_stubs
        TEST_DIAG_RC=7
        capture decode_right_status 129 --detail 3840
        equal "$TEST_RC/$drs_detail/$TEST_DIAGS" 129/2048/6 detail-write-failure
        reset_stubs
        capture decode_right_status 0 --detail 2048
        equal "$TEST_RC/$drs_detail/$TEST_DIAGS" 0/0/1 earlier-vs-current
        reset_stubs
        # Exercise every decoder return and both action classes. Only the
        # last matrix replaces the child to inject impossible raw masks.
        TEST_BITS=0
        while [ "$TEST_BITS" -le 255 ]; do
            reset_stubs
            capture decode_right_status "$TEST_BITS"
            equal "$TEST_RC/$drs_ret" "$TEST_BITS/$TEST_BITS" decoder
            TEST_COUNT=0
            for TEST_BIT in 1 2 4 8 16 32 64 128; do
                if [ "$(( TEST_BITS & TEST_BIT ))" -ne 0 ]; then TEST_COUNT=$(( TEST_COUNT + 1 )); fi
            done
            equal "$TEST_DIAGS" "$TEST_COUNT" decoded-bits
            TEST_BITS=$(( TEST_BITS + 1 ))
        done
        reset_stubs
        _rs_indicator() # Force construction failure after fallback
        {
            _rs_payload=''
        }
        # @usage _rs_indicator STATUS
        # @ret 0 with no usable payload
        capture right_status --diagnose 42
        equal "$TEST_RC/$TEST_DIAGS" 3/2 construction
        right_status() # Inject a raw child mask into the real parent
        {
            rs_detail=0
            return "$TEST_BITS"
        }
        # @usage right_status STATUS LEVEL
        # @ret Injected byte
        for TEST_ACTION in 0 37; do
            TEST_BITS=0
            while [ "$TEST_BITS" -le 255 ]; do
                TEST_EXPECT=$(( TEST_ACTION != 0 ))
                TEST_FIXED=$(( (TEST_BITS & 254) | TEST_EXPECT ))
                TEST_MISMATCH=$(( (TEST_BITS & 1) != TEST_EXPECT ))
                TEST_FAULT=$(( TEST_BITS != TEST_EXPECT ))
                for TEST_MODE in --no-diagnose --diagnose; do
                    reset_stubs
                    capture j_aar "$TEST_MODE" 5 matrix action_status "$TEST_ACTION"
                    equal "$aar_action_rc/$hr_rs_ret" "$TEST_ACTION/$TEST_BITS" preserved
                    equal "$aar_report_ret/$hr_ret" "$TEST_FIXED/$TEST_FIXED" normalized
                    equal "$aar_detail" "$(( TEST_MISMATCH * 1024 ))" discrepancy
                    equal "$aar_report_fault" "$TEST_FAULT" report-fault
                    if [ "$TEST_ACTION" -ne 0 ]; then
                        equal "$TEST_RC" "$TEST_ACTION" action-priority
                    else
                        equal "$TEST_RC" "$TEST_FAULT" reporting-priority
                    fi
                    if [ "$TEST_MODE" = --diagnose ]; then
                        equal "$(( TEST_DIAGS != 0 ))" "$TEST_FAULT" rigorous-only
                    else
                        equal "$TEST_DIAGS" 0 no-decode
                    fi
                    reset_stubs
                    capture j_aar "$TEST_MODE" --no-descriptive 5 raw action_status "$TEST_ACTION"
                    equal "$aar_action_rc/$aar_report_ret" "$TEST_ACTION/$TEST_BITS" direct-raw
                    equal "$aar_detail/$aar_report_fault" "$(( TEST_MISMATCH * 1024 ))/$TEST_FAULT" direct-discrepancy
                    if [ "$TEST_ACTION" -ne 0 ]; then
                        equal "$TEST_RC" "$TEST_ACTION" direct-action-priority
                    else
                        equal "$TEST_RC" "$TEST_FAULT" direct-reporting-priority
                    fi
                    if [ "$TEST_MODE" = --diagnose ]; then
                        equal "$(( TEST_DIAGS != 0 ))" "$TEST_FAULT" direct-diagnose
                    else
                        equal "$TEST_DIAGS" 0 direct-no-decode
                    fi
                done
                TEST_BITS=$(( TEST_BITS + 1 ))
            done
        done
        ;;
    *) printf '%s\n' 'Unknown test case' >&2; exit 2 ;;
esac
printf 'PASS %s: %s checks\n' "$TEST_CASE" "$TEST_CHECKS"
