#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# Run from any cwd. Each invocation gets its own project-contained evidence
# directory; retaining it makes failures and successful checks reviewable.
set -eu
TEST_PROJECT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)
TEST_TMP=$(mktemp -d "$TEST_PROJECT/evidence/run.XXXXXX")
export TEST_PROJECT TEST_TMP
printf 'Evidence: %s\n' "$TEST_TMP"
TEST_FAILURES=0

check() # Execute one named subprocess and compare its exact exit status
{
    # Parameters: label, expected status, command argv. A nested helper keeps
    # the label/expectation private while shifting them away for execution.
    if invoke "$@" > "$TEST_TMP/$1.log" 2>&1; then
        set -- "$1" "$2" 0
    else
        set -- "$1" "$2" "$?"
    fi
    if [ "$3" -eq "$2" ]; then
        printf 'PASS %s (exit %s)\n' "$1" "$3"
    else
        printf 'FAIL %s: expected %s, got %s; see %s.log\n' "$1" "$2" "$3" "$1"
        TEST_FAILURES=$(( TEST_FAILURES + 1 ))
    fi
}
# @usage check LABEL EXPECTED COMMAND [ARGS...]
# @ret 0; records log and increments TEST_FAILURES on mismatch
# @vars Reads TEST_TMP; writes TEST_FAILURES.

invoke() # Execute argv without consuming the parent's comparison frame
{
    shift 2
    "$@"
}
# @usage invoke LABEL EXPECTED COMMAND [ARGS...]
# @ret Command status unchanged

for TEST_SHELL in sh bash busybox dash ksh mksh yash zsh; do
    if ! command -v "$TEST_SHELL" >/dev/null 2>&1; then
        printf 'UNAVAILABLE shell: %s\n' "$TEST_SHELL"
        continue
    fi
    case $TEST_SHELL in
        bash) set -- bash --posix ;;
        busybox) set -- busybox ash ;;
        zsh) set -- zsh --emulate sh ;;
        *) set -- "$TEST_SHELL" ;;
    esac
    for TEST_SOURCE in aar.sh tests/stubs.sh tests/cases.sh tests/run.sh tests/integration.sh; do
        check "$TEST_SHELL-syntax-${TEST_SOURCE##*/}" 0 "$@" -n "$TEST_PROJECT/$TEST_SOURCE"
    done
    for TEST_CASE in suite bare-success bare-implicit without-errexit; do
        check "$TEST_SHELL-$TEST_CASE" 0 "$@" "$TEST_PROJECT/tests/cases.sh" "$TEST_CASE"
    done
    check "$TEST_SHELL-bare-action" 37 "$@" "$TEST_PROJECT/tests/cases.sh" bare-action-fail
    check "$TEST_SHELL-bare-report" 1 "$@" "$TEST_PROJECT/tests/cases.sh" bare-report-fail
    check "$TEST_SHELL-bare-combined" 37 "$@" "$TEST_PROJECT/tests/cases.sh" bare-action-and-report-fail
    if [ -r /usr/sbin/script_header_joetoo ]; then
        # Each shell gets a fresh fixture; repeated extraction must not reuse
        # a prior shell's directory, outputs or log destination.
        mkdir "$TEST_TMP/$TEST_SHELL-integration"
        TEST_INTEGRATION_TMP=$TEST_TMP/$TEST_SHELL-integration
        case $TEST_SHELL in
            busybox)
                # Full-header ash failure is an observed dependency defect.
                # Preserve and check the exact failure, separately from the
                # candidate-only suite; a changed result requires inspection.
                check "$TEST_SHELL-header-known-failure" 2 env TEST_TMP="$TEST_INTEGRATION_TMP" "$@" "$TEST_PROJECT/tests/integration.sh" normal
                check "$TEST_SHELL-header-failure-cause" 0 grep -q \
                    'line 3823: arithmetic syntax error' \
                    "$TEST_TMP/$TEST_SHELL-header-known-failure.log"
                ;;
            *)
                check "$TEST_SHELL-header" 0 env TEST_TMP="$TEST_INTEGRATION_TMP" "$@" "$TEST_PROJECT/tests/integration.sh" normal
                check "$TEST_SHELL-metadata" 0 env TEST_TMP="$TEST_INTEGRATION_TMP" "$@" "$TEST_PROJECT/tests/integration.sh" metadata
                ;;
        esac
        # These probes report observed dependency limitations, without treating
        # them as candidate portability passes or suppressing their diagnostics.
        for TEST_PROBE in source-nounset calls-nounset log-fault text-fault; do
            if env TEST_TMP="$TEST_INTEGRATION_TMP" "$@" "$TEST_PROJECT/tests/integration.sh" "$TEST_PROBE" > "$TEST_TMP/$TEST_SHELL-$TEST_PROBE.log" 2>&1; then
                printf 'DEPENDENCY PROBE %s %s: exit 0\n' "$TEST_SHELL" "$TEST_PROBE"
            else
                printf 'DEPENDENCY PROBE %s %s: exit %s (inspect log)\n' "$TEST_SHELL" "$TEST_PROBE" "$?"
            fi
        done
    else
        printf '%s\n' 'UNAVAILABLE installed header integration'
    fi
done
if command -v bash >/dev/null 2>&1 && [ -r /usr/sbin/script_header_joetoo ]; then
    # Compare with POSIX mode: default Bash recovers from the header's colon
    # redirection fault, while the POSIX-shell probes exit inside the dependency.
    check bash-default-log-fault 0 env TEST_TMP="$TEST_TMP/bash-integration" \
        bash "$TEST_PROJECT/tests/integration.sh" log-fault
fi
if command -v shellcheck >/dev/null 2>&1; then
    check shellcheck-posix 0 shellcheck -x -P SCRIPTDIR -s sh \
        "$TEST_PROJECT/aar.sh" "$TEST_PROJECT/tests/stubs.sh" \
        "$TEST_PROJECT/tests/cases.sh" "$TEST_PROJECT/tests/run.sh" \
        "$TEST_PROJECT/tests/integration.sh"
else
    printf '%s\n' 'UNAVAILABLE ShellCheck'
fi
printf 'Qualification failures: %s\n' "$TEST_FAILURES"
[ "$TEST_FAILURES" -eq 0 ]
