# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise Bash reset with real private files/procfs and fake OpenRC/D-Bus."""
import fcntl
import json
import os
from pathlib import Path
import pty
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

SERVICE = r'''#!/bin/bash
printf 'service:%s\n' "$3" >> "$TRACE"
[[ ! -e /proc/$$/fd/9 ]] || exit 9
case "$3" in
    status) [[ $(cat "$SERVICE_STATE") == stopped ]] && exit 3; exit 0 ;;
    stop) [[ ${FAIL_STOP:-} != yes ]] || exit 1
          printf stopped > "$SERVICE_STATE"
          if [[ ${CHANGE_ON_STOP:-} == yes ]]; then printf changed > "$CHECKPOINT"; fi ;;
    start) [[ ${FAIL_START:-} != yes ]] || exit 1
           printf started > "$SERVICE_STATE" ;;
    *) exit 9 ;;
esac
'''
BUS = r'''#!/bin/bash
case "$3" in
    org.freedesktop.DBus.NameHasOwner)
        printf 'bus:owner\n' >> "$TRACE"
        if [[ ${OWNER_REMAINS:-} == yes ]]; then echo true; else echo false; fi ;;
    *.RegistryStatus)
        printf 'bus:ready\n' >> "$TRACE"
        [[ $(cat "$SERVICE_STATE") == started && ! -e "$CHECKPOINT" ]] || exit 9
        case ${NOT_READY:-} in
            transient) [[ $(grep -c '^bus:ready$' "$TRACE") -gt 1 ]] || exit 1 ;;
            yes) echo '{"recovery":"awaiting_authenticated_inventory","managed_count":0,"observation":{"synchronized":true}}'; exit 0 ;;
            nonempty) echo '{"recovery":"ready","managed_count":1,"observation":{"synchronized":true}}'; exit 0 ;;
            unsynced) echo '{"recovery":"ready","managed_count":0,"observation":{"synchronized":false}}'; exit 0 ;;
        esac
        echo '{"recovery":"ready","managed_count":0,"observation":{"synchronized":true}}' ;;
    *) exit 9 ;;
esac
'''
HEADER = r'''
TRUE=0; FALSE=''; notice=5; err=3; PN=joetoo-kwin
bus=org.joetoo.KWinBridge; path=/org/joetoo/KWinBridge; iface=$bus
j_msg() { printf '%s\n' "${*: -1}"; }
handle_result() {
    if [[ ${REPORT_FAIL:-} == yes ]]; then return "$(( 2 | ($1 != 0) ))"; fi
    (( $1 == 0 ))
}
decode_right_status() { printf 'report:%s\n' "$1" >> "$TRACE"; }
milli_sleep() { :; }
confirm_continue_or_exit() {
    printf 'confirm\n' >> "$TRACE"
    [[ ${DECLINE:-} != yes ]] || exit 1
    if [[ ${CHANGE_ON_CONFIRM:-} == yes ]]; then printf changed > "$CHECKPOINT"; fi
    return 0
}
# The reset body must not use Python, even via an accidental helper call.
python3() { printf 'python called\n' >> "$TRACE"; return 99; }
'''


def extract(source, name):
    start = source.index('\n' + name + '()') + 1
    end = source.index('\n# @usage ' + name, start)
    return source[start:end]


def defaults(source):
    start = source.index('#-----[ pending configuration disposition ]')
    end = source.index('#-----[ functions ]', start)
    return source[start:end]


class ResetWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        runtime = root / 'runtime'
        runtime.mkdir(mode=0o700)
        (runtime / 'joetoo-kwin').mkdir(mode=0o700)
        self.checkpoint = runtime / 'joetoo-kwin/managed-windows.json'
        self.archive_dir = root / 'state/joetoo-kwin/checkpoint-archive'
        self.snapshot = root / 'state/joetoo-kwin/last-session.conf'
        self.snapshot.parent.mkdir(parents=True, mode=0o700)
        self.snapshot.write_bytes(b'untouched snapshot\n')
        self.trace = root / 'trace'
        self.state = root / 'service-state'
        self.state.write_text('started')
        self.env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ['PATH'],
                        TRACE=str(self.trace), SERVICE_STATE=str(self.state),
                        CHECKPOINT=str(self.checkpoint), HOME=str(root),
                        XDG_STATE_HOME=str(root / 'state'),
                        DBUS_SESSION_BUS_ADDRESS='test-only', XDG_RUNTIME_DIR=str(runtime),
                        JOETOO_KWIN_RESET_POLL_MS='50', JOETOO_KWIN_RESET_MAX_ATTEMPTS='3')
        for name, source in (('rc-service', SERVICE), ('qdbus6', BUS)):
            f = root / name
            f.write_text(source)
            f.chmod(0o755)
        cli = (ROOT / 'joetoo-kwin').read_text()
        self.script = HEADER + defaults(cli) + '\n'.join(extract(cli, name) for name in (
            'validate_obsolete_checkpoint', 'reset_broker_stopped',
            'archive_obsolete_checkpoint', 'reset_obsolete_checkpoint')) + '\nreset_obsolete_checkpoint\n'
        self.prepare()

    def prepare(self, count=1, pid=2147483647, start=12345, uid=None):
        self.raw = (json.dumps({'protocol': 1, 'session': {'pid': pid, 'start': start,
                     'uid': os.geteuid() if uid is None else uid},
                     'records': [{'fixture': 'opaque historical record'}] * count},
                     indent=2) + '\r\n').encode()
        self.checkpoint.write_bytes(self.raw)
        self.checkpoint.chmod(0o600)

    def run_reset(self, rc, tty=True, **values):
        master, slave = pty.openpty()
        try:
            result = subprocess.run(['bash', '-c', self.script],
                                    stdin=slave if tty else subprocess.DEVNULL,
                                    env={**self.env, **values}, capture_output=True,
                                    text=True, timeout=15, check=False)
        finally:
            os.close(slave)
            os.close(master)
        self.assertEqual(result.returncode, rc, result.stdout + result.stderr)
        self.assertEqual(self.snapshot.read_bytes(), b'untouched snapshot\n')
        lines = self.trace.read_text().splitlines() if self.trace.exists() else []
        self.assertNotIn('python called', lines)
        return lines

    def archives(self):
        return list(self.archive_dir.glob('managed-windows-abandoned-*.json'))

    def assert_preserved(self, raw=None):
        self.assertEqual(self.checkpoint.read_bytes(), self.raw if raw is None else raw)
        self.assertFalse(self.archives())

    def assert_archived(self):
        self.assertFalse(self.checkpoint.exists())
        files = self.archives()
        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].read_bytes(), self.raw)
        self.assertEqual(files[0].stat().st_mode & 0o777, 0o600)

    def test_success_no_pre_reset_registry_query(self):
        lines = self.run_reset(0)
        self.assertEqual(lines[0], 'confirm')
        self.assertLess(lines.index('service:stop'), lines.index('service:start'))
        self.assertEqual(lines[-1], 'bus:ready')
        self.assert_archived()

    def test_empty_checkpoint(self):
        self.prepare(count=0)
        self.run_reset(0)
        self.assert_archived()

    def test_initially_stopped(self):
        self.state.write_text('stopped')
        self.assertNotIn('service:stop', self.run_reset(0))
        self.assert_archived()

    def test_transient_readiness(self):
        self.assertEqual(self.run_reset(0, NOT_READY='transient')[-2:], ['bus:ready'] * 2)
        self.assert_archived()

    def test_decline(self):
        self.assertEqual(self.run_reset(1, DECLINE='yes'), ['confirm'])
        self.assert_preserved()

    def test_noninteractive(self):
        self.assertEqual(self.run_reset(2, tty=False), [])
        self.assert_preserved()

    def test_missing(self):
        self.checkpoint.unlink()
        self.assertEqual(self.run_reset(2), [])
        self.assertFalse(self.archives())

    def test_invalid_json(self):
        self.checkpoint.write_bytes(b'{')
        self.assertEqual(self.run_reset(2), [])
        self.assert_preserved(b'{')

    def test_wrong_uid(self):
        self.prepare(uid=os.geteuid() + 1)
        self.assertEqual(self.run_reset(2), [])
        self.assert_preserved()

    def test_current_process(self):
        start = int(Path('/proc/self/stat').read_text().rsplit(') ', 1)[1].split()[19])
        self.prepare(pid=os.getpid(), start=start)
        self.assertEqual(self.run_reset(2), [])
        self.assert_preserved()

    def test_reused_pid(self):
        start = int(Path('/proc/self/stat').read_text().rsplit(') ', 1)[1].split()[19])
        self.prepare(pid=os.getpid(), start=start + 1)
        self.run_reset(0)
        self.assert_archived()

    def test_symlink(self):
        other = self.checkpoint.with_suffix('.other')
        self.checkpoint.rename(other)
        self.checkpoint.symlink_to(other)
        self.assertEqual(self.run_reset(2), [])
        self.assertEqual(other.read_bytes(), self.raw)
        self.assertFalse(self.archives())

    def test_nonprivate(self):
        self.checkpoint.chmod(0o644)
        self.assertEqual(self.run_reset(2), [])
        self.assert_preserved()

    def test_concurrent_lock(self):
        fd = os.open(self.checkpoint.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertEqual(self.run_reset(2), ['confirm'])
        finally:
            os.close(fd)
        self.assert_preserved()

    def test_changed_on_confirm(self):
        self.assertEqual(self.run_reset(2, CHANGE_ON_CONFIRM='yes'), ['confirm'])
        self.assert_preserved(b'changed')

    def test_changed_on_stop(self):
        lines = self.run_reset(2, CHANGE_ON_STOP='yes')
        self.assertIn('service:start', lines)
        self.assertNotIn('bus:ready', lines)
        self.assert_preserved(b'changed')

    def test_stop_failure(self):
        self.assertEqual(self.run_reset(2, FAIL_STOP='yes')[-1], 'service:stop')
        self.assert_preserved()

    def test_owner_remaining(self):
        self.assertNotIn('service:start', self.run_reset(2, OWNER_REMAINS='yes'))
        self.assert_preserved()

    def test_archive_failure_restarts_preserving_original(self):
        self.archive_dir.mkdir(mode=0o755)
        # establish the deliberately nonprivate mode regardless of inherited umask
        self.archive_dir.chmod(0o755)
        self.assertEqual(self.run_reset(2)[-1], 'service:start')
        self.assert_preserved()

    def test_volatile_archive_refuses(self):
        self.assertIn('service:start', self.run_reset(2, XDG_STATE_HOME=self.env['XDG_RUNTIME_DIR']))
        self.assert_preserved()

    def test_restart_failure_keeps_archive(self):
        self.assertEqual(self.run_reset(2, FAIL_START='yes')[-1], 'service:start')
        self.assert_archived()

    def test_readiness_failure_keeps_archive(self):
        for state in ('yes', 'nonempty', 'unsynced'):
            with self.subTest(state=state):
                self.state.write_text('started')
                self.prepare()
                for f in self.archives():
                    f.unlink()
                self.trace.unlink(missing_ok=True)
                lines = self.run_reset(2, NOT_READY=state)
                self.assertEqual(lines.count('bus:ready'), 3)
                self.assert_archived()

    def test_invalid_poll_bounds(self):
        self.assertEqual(self.run_reset(2, JOETOO_KWIN_RESET_POLL_MS='0'), [])
        self.assert_preserved()

    def test_reporting_fault_does_not_skip_restart(self):
        lines = self.run_reset(2, REPORT_FAIL='yes')
        self.assertIn('service:start', lines)
        self.assertIn('bus:ready', lines)
        self.assertIn('report:2', lines)
        self.assert_archived()


class ResetCliTests(unittest.TestCase):
    def test_parser(self):
        cli = (ROOT / 'joetoo-kwin').read_text()
        shell = ('TRUE=0; FALSE=; bad_args() { :; };\n' + extract(cli, 'parse_cmdline')
                 + '\nparse_cmdline "$@" || exit $?\nprintf "%s" "$cli_operation"')
        for args, expected in ((['-z'], 0), (['-v', '-z'], 0), (['-z', 'extra'], 2),
                               (['-z', '-s'], 2), (['-f', 'plan', '-z'], 2)):
            with self.subTest(args=args):
                result = subprocess.run(['bash', '-c', shell, 'test', *args],
                                        capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected == 0:
                    self.assertEqual(result.stdout, '-z')


class AARWrapperTests(unittest.TestCase):
    """Preserve the wrapper's established aggregate result and argument policy."""
    def test_action_and_report_statuses(self):
        cli = (ROOT / 'joetoo-kwin').read_text()
        name = 'announce_act_report' if '\nannounce_act_report()' in cli else 'plan_stage'
        shell = r'''
notice=5; err=3; PN=joetoo-kwin
j_msg() { printf '%s\n' "${*: -1}"; }
handle_result() { return "$REPORT_RC"; }
decode_right_status() { printf 'decoded:%s\n' "$1"; }
action() { printf 'arg:%s\n' "$1"; return "$ACTION_RC"; }
''' + extract(cli, name) + '\n' + extract(cli, 'report_action') + '\n' + name + ' 5 label action "two words"\n'
        for action, report, expected in ((0, 0, 0), (7, 1, 7), (7, 3, 7), (0, 2, 1), (7, 0, 7), (0, 1, 1)):
            with self.subTest(action=action, report=report):
                result = subprocess.run(['bash', '-c', shell], text=True, capture_output=True,
                                        env=dict(os.environ, ACTION_RC=str(action), REPORT_RC=str(report)))
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertIn('arg:two words\n', result.stdout)
                self.assertEqual('decoded:' in result.stdout, report != int(action != 0))
                if report != int(action != 0):
                    self.assertIn(f'result reporting failed [{report}]', result.stdout)
                    self.assertIn(f'action status [{action}]', result.stdout)

    def test_default_policy(self):
        cli = (ROOT / 'joetoo-kwin').read_text()
        expected = dict(placement_poll_attempts='50', launch_placement_poll_attempts='150',
                        placement_poll_interval_s='0.1', managed_registration_poll_attempts='150',
                        managed_registration_poll_interval_s='0.1', readonly_detail_max_chars='65536')
        for name, value in expected.items():
            self.assertIn(f'\n{name}={value}\n', cli)
