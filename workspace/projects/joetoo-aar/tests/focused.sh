#!/bin/sh
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# The Python driver creates a private HOME for each test case,
# copies the integrated header family into HOME/integration,
# creates fixture-only and starts this shell with cwd=HOME.
# Refuse direct execution outside that prepared environment.
# Private copy only. The Python driver supplies an empty home and fixed argv.
[ "$PWD" = "$HOME" ] && [ "$JOETOO_HEADER_DIR" = "$HOME/integration" ] &&
    [ -f ./fixture-only ] || exit 90
fail() { printf 'FAIL %s\n' "$*" >&2; exit 91; }
sudo() { fail 'unexpected sudo'; }
mount() { fail 'unexpected mount'; }
umount() { fail 'unexpected umount'; }
cryptsetup() { fail 'unexpected cryptsetup'; }
ask_pass() { fail 'unexpected prompt'; }
LOGGING='' DEBUG='' QUIET=0 INTERACTIVE='' COLUMNS=80
# Analyze the integrated header using ShellCheck's source path.
### shellcheck source=./integration/script_header_joetoo
# shellcheck source=script_header_joetoo
. "$JOETOO_HEADER_DIR/script_header_joetoo" || fail load
separator() { :; }
j_msg() { :; }
termwidth() { printf '80\n'; }
CUF() { :; }
emit() { return "$sink_rc"; }
LOGGING='' DEBUG='' QUIET=0 INTERACTIVE='' UNICODE_DISABLE=0
verbosity=7 loglevel=7 logFile=$HOME/log sink_rc=0
PN=probe BUILD=test user=fixture
: > log || fail log

# Keep assertions in the caller's shell to observe the published variables.
expect() {
    expected=$1
    shift
    observed=0
    "$@" || observed=$?
    [ "$observed" = "$expected" ] || fail "$* returned $observed, expected $expected"
}

action() { calls=$((calls + 1)); return "$1"; }
matrix() {
    # Inputs are action, sink, reporter mask, detail and aggregate.
    calls=0 sink_rc=$2
    action_rc=0
    action "$1" || action_rc=$?
    report=0
    handle_result --diagnose "$action_rc" ok failed "$notice" || report=$?
    [ "$calls/$action_rc/$hr_action_rc/$report/$hr_ret/$hr_detail" = "1/$1/$1/$3/$3/$4" ] ||
        fail "primitive action=$1 sink=$2 mask=$report detail=$hr_detail"
    calls=0 aggregate=0
    j_aar --diagnose "$notice" test action "$1" || aggregate=$?
    [ "$calls/$aar_action_rc/$aar_report_ret/$aar_detail/$aggregate" = "1/$1/$3/$4/$5" ] ||
        fail "aggregate action=$1 sink=$2 mask=$aar_report_ret detail=$aar_detail rc=$aggregate"
}

case $1 in
    bare)
        set -e
        printf '%s\n' armed
        j_aar "$notice" test action 37
        fail 'bare failure continued' ;;
    guarded)
        set -e
        matrix 0 0 0 0 0
        matrix 37 0 1 0 37
        matrix 0 42 128 256 1
        matrix 37 42 129 256 37
        # Lose the secondary explanation too. Preserve the primary mask.
        j_msg() { case "$*" in *"report mask "*) return 42 ;; esac; return 0; }
        expect 128 handle_result --diagnose 0 ok failed "$notice"
        [ "$hr_detail/$drs_detail" = 2304/2048 ] || fail 'diagnostic failure detail' ;;
    progress)
        cmd_seq_file=$HOME/commands status_file=$HOME/checkpoint num_cmds=5
        # Invoked indirectly through the command sequence.
        # shellcheck disable=SC2329
        step() { calls=$((calls + 1)); }
        for number in 1 2 3 4 5; do printf 'step%sstep %s\n' "$US" "$number"; done > commands
        calls=0
        expect 1 run_sequence missing 1 5
        expect 1 run_sequence . 1 5
        [ "$calls" = 0 ] && [ ! -e missing ] || fail 'ran before validation'
        printf '5\n' > checkpoint
        expect 0 _pc_action_resume
        [ "$starting_step" = 5 ] || fail resume
        expect 0 run_sequence "$status_file" "$starting_step" 5
        [ "$calls/$(cat checkpoint)" = 1/1 ] || fail wrap
        # Invalidate the file after validation. No retries or later steps.
        # Use a fresh path that changes from regular file to directory.
        step() { calls=$((calls + 1)); mv checkpoint saved || fail fixture; mkdir checkpoint || fail fixture; }
        calls=0
        expect 1 run_sequence checkpoint 1 5 2> write.err
        [ "$calls" = 1 ] && [ -d checkpoint ] && [ -s write.err ] || fail 'lost progress' ;;
    confirmation)
        INTERACTIVE=$TRUE
        for response in n invalid; do
            yn_prompt() { answer=$response; }
            if maybe_format_warning mock >/dev/null; then fail 'refusal continued'; fi
        done
        expect 2 format_warning mock >/dev/null ;;
    discovery)
        # Only empty ordinary files and simulated mount operations.
        crypt_keydev_mountpoint=fixture/ crypt_keyfile=/alternate
        mkdir fixture || fail fixture
        blkid() { printf 'mock: LABEL="sample" TYPE="ext4"\n'; }
        grep() {
            if [ "${3-}" = /proc/mounts ]; then return 1; fi
            command grep "$@"
        }
        mount() { mounts=$((mounts + 1)); return "$mount_rc"; }
        mounts=0 mount_rc=32 sink_rc=42
        expect 1 _get_luks_keyfile
        expect 2 _get_luks_keyfile missing
        expect 3 _get_luks_keyfile sample
        mount_rc=0
        expect 4 _get_luks_keyfile sample
        : > fixture/alternate
        expect 0 _get_luks_keyfile sample
        [ "$mounts/$keyfile" = 3/fixture/alternate ] || fail path ;;
    selection)
        unset crypt_keydev_list crypt_keydev_mountpoint crypt_keyfile keyfile
        expect 0 _get_unlock_method
        [ "$unlock_method" = prompt ] || fail fallback
        crypt_keydev_list='first second' crypt_keydev_mountpoint=fixture crypt_keyfile=/sample
        seen='' cleanups=0 sink_rc=42
        # Indirectly invoked during candidate selection.
        # shellcheck disable=SC2329
        _get_luks_keyfile() {
            seen=$seen$1
            if [ "$1" = first ]; then return 4; fi
            keyfile=fixture/sample
        }
        umount() { [ "$1" = fixture ] || fail target; cleanups=$((cleanups + 1)); }
        expect 0 _get_unlock_method
        [ "$seen/$cleanups/$unlock_method" = firstsecond/1/key ] || fail selection
        _get_luks_keyfile() { return 2; }
        ask_pass() { printf 'fixture'; }
        _unlock_device() { [ "$1" = prompt ] || fail method; seen=$seen$2; [ "$2" = second ]; }
        seen=''
        expect 1 unlock_luks_devices first second
        [ "$seen/$_ulds_pass" = firstsecond/ ] || fail aggregate ;;
    rotation)
        # Execute the actual inner sh command with fake filesystem operations.
        # All operands are constant private fixture names.
        logFile=log
        : > log.1
        : > log.2
        sudo() {
            [ "$1/$2" = sh/-c ] || fail dispatch
            sh -c '
                record() { echo "$1" >> trace; [ "$1" != "$fault" ]; }
                mv() { record "$2"; }
                touch() { record create; }
                chown() { record owner; }
            '"$3"
        }
        export fault
        sink_rc=42
        trace=""
        for fault in log.2 log.1 log create owner none; do
            : > trace
            if [ "$fault" = none ]; then expect 0 rotate_logfile; else expect 1 rotate_logfile; fi
            if [ "$fault" != none ]; then trace="${trace}$fault "; fi
            [ "$(tr '\n' ' ' < trace)" = "$trace" ] || fail "rotation $fault"
        done
        logFile=new
        fault=create
        expect 2 rotate_logfile
        fault=none
        expect 0 rotate_logfile ;;
    validators)
        sink_rc=42
        d_do() { :; }
        # invoked indirectly by the integrated validation functions
        # shellcheck disable=SC2329
        sudo() { return "$mock_rc"; }
        mock_rc=0
        expect 0 validate_dir .
        expect 0 validate_dir "$HOME"
        expect 0 validate_file ./log
        mock_rc=37
        expect 1 validate_dir .
        expect 1 validate_dir "$HOME"
        expect 1 validate_dir missing
        expect 1 validate_file ./missing
        validate_dir() { return 0; }
        expect 1 validate_file ./missing
        confirm_continue_or_exit() { :; }
        # Indirectly invoked by validate_root_file.
        # shellcheck disable=SC2329
        isroot() { return 1; }
        expect 3 validate_root_file missing/file
        isroot() { return 0; }
        expect 0 validate_root_file ./log

        # root operations must execute directly without sudo;
        # guard against unexpected privilege escalation warning in root tests
        # shellcheck disable=SC2329
        sudo() { fail 'unexpected sudo in root branch'; }
        root_ops=''

        # Direct root-path test doubles, never invoked through sudo.
        # shellcheck disable=SC2032
        mkdir() { root_ops=${root_ops}m; return 37; }
        # shellcheck disable=SC2032
        touch() { root_ops=${root_ops}t; return 37; }

        expect 3 validate_root_file missing/file
        [ "$root_ops" = mt ] || fail 'root operations'

        # Restore the previous sudo double for subsequent tests.
        sudo() { return "$mock_rc"; }

        yn_prompt() { answer=n; }
        for initial in '' 0; do
            LOGGING=$initial logFile=log
            expect 0 validate_logfile
            [ "$LOGGING" = "$initial" ] || fail logging
            logFile=missing
            expect 1 validate_logfile
            [ "$LOGGING" = "$initial" ] || fail restoration
        done ;;
    config)
        # Rebase only the /etc paths of app_configure in this private copy.
        sed -n '/^app_configure()/,/^}/p' "$JOETOO_HEADER_DIR/script_header_joetoo" |
            sed 's@/etc/@./etc/@g' > config.sh || fail extraction
        grep -q '^app_configure()' config.sh || fail config
        # generated above from the integrated app_configure definition;
        # shellcheck source=/dev/null
        . ./config.sh || fail source
        initialize_vars() { :; }
        validate_dir() { :; }
        validate_file() { :; }
        validate_logfile() { :; }
        rotate_logfile() { :; }
        d_do() { :; }
        initialize_command_sequence() { return "$sequence_rc"; }
        is_utf8_terminal() { return 1; }
        mkdir -p etc/probe || fail mkdir
        echo BUILD=test > etc/probe/BUILD
        echo 'status_file=custom' > etc/probe/site.conf
        sequence_rc=0 sink_rc=42 LOGGING='' verbosity=5
        expect 0 app_configure
        [ "$status_file/$LOGGING/$UNICODE_CAPABLE/$ac_ret" = 'custom///0' ] || fail defaults
        echo 'return 37' >> etc/probe/site.conf
        sequence_rc=37
        expect 1 app_configure
        [ "$ac_ret" = 8454144 ] || fail "config mask $ac_ret" ;;
    wrappers)
        _j_msg_compat_warn() { :; }
        sink() {
            calls=$((calls+1))
            [ "$1" = "$want" ] || exit 92
            shift
            case $want in
                j_msg) [ "$#" = 4 ] && [ "$1" = "$flag" ] && [ "$2" = 'a b' ] &&
                       [ "$3" = '' ] && [ "$4" = '*' ] || exit 93 ;;
                right_status) [ "$#" = 2 ] && [ "$1/$2" = "37/$flag" ] || exit 94 ;;
                handle_result) [ "$#" = 4 ] && [ "$1/$2/$3/$4" = "37/a b//$flag" ] || exit 95 ;;
            esac
            return "$code"
        }
        j_msg() { sink j_msg "$@"; }
        right_status() { sink right_status "$@"; }
        handle_result() { sink handle_result "$@"; }
        check() {
            fn=$1 flag=$2 want=$3
            shift 3
            for code in 0 37 129; do
                calls=0 rc=0
                "$fn" "$@" || rc=$?
                [ "$calls/$rc" = "1/$code" ] || exit 96
            done
        }
        check emerg_msg -0 j_msg 'a b' '' '*'
        check alert_msg -1 j_msg 'a b' '' '*'
        check crit_msg -2 j_msg 'a b' '' '*'
        check error_msg -3 j_msg 'a b' '' '*'
        check warn_msg -4 j_msg 'a b' '' '*'
        check notice_msg -5 j_msg 'a b' '' '*'
        check info_msg -6 j_msg 'a b' '' '*'
        check debug_msg -7 j_msg 'a b' '' '*'
        check echo_e_msg -ue j_msg 'a b' '' '*'
        check echo_e_msg_n -uen j_msg 'a b' '' '*'
        check echo_msg -u j_msg 'a b' '' '*'
        check echo_msg_n -un j_msg 'a b' '' '*'
        check notice_echo_msg -5u j_msg 'a b' '' '*'
        check info_echo_msg -6u j_msg 'a b' '' '*'
        check debug_echo_msg -7u j_msg 'a b' '' '*'
        check info_echo_msg_n -6un j_msg 'a b' '' '*'
        check debug_echo_msg_n -7un j_msg 'a b' '' '*'
        check info_echo_e_msg_n -6uen j_msg 'a b' '' '*'
        check debug_echo_e_msg_n -7uen j_msg 'a b' '' '*'
        check notice_msg_n -5n j_msg 'a b' '' '*'
        check info_msg_n -6n j_msg 'a b' '' '*'
        check debug_msg_n -7n j_msg 'a b' '' '*'
        check info_right_status "$info" right_status 37
        check info_handle_result "$info" handle_result 37 'a b' ''
        check debug_right_status "$debug" right_status 37
        check debug_handle_result "$debug" handle_result 37 'a b' ''
        drs_ret=73
        check d_right_status "$debug" right_status 37 "$debug"
        [ "$drs_ret" = 73 ] || fail decoder ;;
    *) fail unknown ;;
esac
printf 'PASS %s\n' "$1"
