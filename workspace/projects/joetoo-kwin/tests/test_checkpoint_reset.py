# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless reset data and Bash workflow tests; no live D-Bus/OpenRC actions."""
import fcntl
import hashlib
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
import pty
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'libexec'))


def checkpoint_data(count=0):
    data = {'protocol': 1, 'source': 'old-source',
            'session': {'bus': 'a' * 32, 'owner': ':1.10', 'pid': 222,
                        'start': 12345, 'uid': os.geteuid()},
            'next_id': count + 1, 'records': []}
    if count:
        uuid = '12345678-1234-1234-1234-123456789abc'
        data['records'].append({'managed_id': 'win-001', 'window_uuid': uuid,
                                'request_id': 'request-1', 'run_id': None,
                                'recipe': {'desktop': 1, 'slot': 1},
                                'observation': {'uuid': uuid, 'pid': 456,
                                                'resource_class': 'konsole'},
                                'presence': 'missing', 'placement': 'succeeded',
                                'connection': 'unknown', 'application_sessions': [],
                                'restore_intent': None})
    return data


class CheckpointDataTests(unittest.TestCase):
    def setUp(self):
        # Import only for data tests; isolated Bash tests use a fake helper.
        import joetoo_kwin_recovery as recovery
        self.recovery = recovery
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.runtime = root / 'runtime' / 'joetoo-kwin'
        self.runtime.mkdir(mode=0o700, parents=True)
        self.checkpoint = self.runtime / 'managed-windows.json'
        self.archive = root / 'state' / 'checkpoint-archive'
        self.archive.mkdir(parents=True, mode=0o700)
        self.snapshot = self.archive.parent / 'last-session.conf'
        self.snapshot.write_bytes(b'untouched snapshot\n')
        self.proc = self.enterContext(patch('joetoo_kwin_rdp_launch._proc_info',
                                            side_effect=FileNotFoundError))
        self.processes = self.enterContext(patch.object(recovery, 'reset_processes',
                                                       return_value=False))

    def prepare(self, count=0):
        raw = (json.dumps(checkpoint_data(count), indent=2) + '\r\n').encode()
        self.checkpoint.write_bytes(raw)
        self.checkpoint.chmod(0o600)
        return raw

    def validate(self):
        return self.recovery.reset_checkpoint_file(self.checkpoint)

    def archive_file(self, digest):
        return self.recovery.reset_checkpoint_file(self.checkpoint, self.archive, digest)

    def assert_preserved(self, raw):
        self.assertEqual(self.checkpoint.read_bytes(), raw)
        self.assertEqual(self.snapshot.read_bytes(), b'untouched snapshot\n')

    def test_empty_and_nonempty_exact_byte_archive(self):
        for count in (0, 1):
            with self.subTest(count=count):
                raw = self.prepare(count)
                digest = self.validate()
                self.assertEqual(digest, hashlib.sha256(raw).hexdigest())
                self.assert_preserved(raw)
                dest = self.archive_file(digest)
                self.assertEqual(dest.read_bytes(), raw)
                self.assertEqual(dest.stat().st_mode & 0o777, 0o600)
                self.assertFalse(self.checkpoint.exists())
                self.assertEqual(self.snapshot.read_bytes(), b'untouched snapshot\n')
        self.assertEqual(len(list(self.archive.iterdir())), 2)

    def test_matching_live_process_refuses_current_or_historical(self):
        raw = self.prepare(1)
        self.proc.side_effect = None
        self.proc.return_value = {'start': 12345, 'uid': os.geteuid()}
        with self.assertRaisesRegex(ValueError, 'live compositor'):
            self.validate()
        self.assert_preserved(raw)
        self.assertFalse(list(self.archive.iterdir()))

    def test_reused_pid_is_not_old_process(self):
        raw = self.prepare()
        self.proc.side_effect = None
        self.proc.return_value = {'start': 12346, 'uid': os.geteuid()}
        self.assertEqual(self.validate(), hashlib.sha256(raw).hexdigest())

    def test_permission_denied_is_not_proof_of_death(self):
        raw = self.prepare()
        self.proc.side_effect = PermissionError('protected')
        with self.assertRaises(PermissionError):
            self.validate()
        self.assert_preserved(raw)

    def test_invalid_json_duplicate_and_record(self):
        for data in ('{', '{"protocol":1,"protocol":1}',
                     json.dumps({**checkpoint_data(), 'records': [{}]})):
            with self.subTest(data=data), self.assertRaises((ValueError, KeyError)):
                self.recovery.reset_checkpoint_data(data)

    def test_missing_checkpoint_refuses(self):
        with self.assertRaisesRegex(ValueError, 'not found'):
            self.validate()
        self.assertFalse(list(self.archive.iterdir()))

    def test_symlink_and_nonprivate_file_refuse(self):
        self.checkpoint.symlink_to(self.snapshot)
        with self.assertRaisesRegex(ValueError, 'not found'):
            self.validate()
        self.checkpoint.unlink()
        raw = self.prepare()
        self.checkpoint.chmod(0o644)
        with self.assertRaises(ValueError):
            self.validate()
        self.assert_preserved(raw)

    def test_digest_change_preserves_new_bytes(self):
        self.prepare()
        digest = self.validate()
        raw = self.prepare(1)
        with self.assertRaisesRegex(ValueError, 'changed after confirmation'):
            self.archive_file(digest)
        self.assert_preserved(raw)
        self.assertFalse(list(self.archive.iterdir()))

    def test_revalidate_process_before_archive(self):
        raw = self.prepare()
        digest = self.validate()
        self.proc.side_effect = None
        self.proc.return_value = {'start': 12345, 'uid': os.geteuid()}
        with self.assertRaisesRegex(ValueError, 'live compositor'):
            self.archive_file(digest)
        self.assert_preserved(raw)

    def test_surviving_broker_refuses(self):
        raw = self.prepare()
        digest = self.validate()
        self.processes.return_value = True
        with self.assertRaisesRegex(ValueError, 'still active'):
            self.archive_file(digest)
        self.assert_preserved(raw)
        self.assertFalse(list(self.archive.iterdir()))

    def test_archive_failure_preserves_checkpoint(self):
        raw = self.prepare(1)
        digest = self.validate()
        self.archive.chmod(0o755)
        with self.assertRaises((ValueError, OSError)):
            self.archive_file(digest)
        self.assert_preserved(raw)

    def test_helper_dispatch_and_no_obsolete_client_flag(self):
        # Exercise the new private helper CLI boundary without host state.
        digest = 'a' * 64
        with patch.object(self.recovery.os, 'geteuid', return_value=1000), \
                patch.object(self.recovery, 'runtime_path', return_value=self.checkpoint), \
                patch.object(self.recovery, 'snapshot_path', return_value=self.snapshot), \
                patch.object(self.recovery, 'reset_checkpoint_file', return_value=digest) as file_op:
            with patch.object(sys, 'argv', ['helper', '--validate-reset-checkpoint']), \
                    redirect_stdout(StringIO()) as out:
                self.assertEqual(self.recovery.reset_main(), 0)
                self.assertEqual(out.getvalue().strip(), digest)
                file_op.assert_called_once_with(self.checkpoint)
            file_op.reset_mock()
            with patch.object(sys, 'argv', ['helper', '--archive-reset-checkpoint', digest]):
                self.assertEqual(self.recovery.reset_main(), 0)
                file_op.assert_called_once_with(self.checkpoint, self.archive, digest)
            file_op.reset_mock()
            with patch.object(sys, 'argv', ['helper', '--reset-checkpoint']), \
                    redirect_stderr(StringIO()):
                self.assertEqual(self.recovery.reset_main(), 2)
                file_op.assert_not_called()

    def test_changed_checkpoint_after_archive_is_preserved(self):
        raw = self.prepare(1)
        parent = os.open(self.runtime, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, parent)

        def change():
            self.checkpoint.write_bytes(b'new bytes')

        with self.assertRaisesRegex(ValueError, 'changed after confirmation'):
            self.recovery.archive_checkpoint(parent, self.checkpoint.name, raw.decode(),
                                             self.archive, change)
        self.assert_preserved(b'new bytes')
        self.assertEqual(next(self.archive.iterdir()).read_bytes(), raw)

    def test_reappearing_broker_after_archive_preserves_both(self):
        raw = self.prepare()
        digest = self.validate()
        self.processes.side_effect = [False, True]
        with self.assertRaisesRegex(ValueError, 'still active'):
            self.archive_file(digest)
        self.assert_preserved(raw)
        self.assertEqual(next(self.archive.iterdir()).read_bytes(), raw)


# The actual Bash function, plan_stage and report_action are extracted from
# the candidate source. Every service/bus/helper action is a local test double.
# No live header, installed package, /run directory or real OpenRC is touched.
FAKE_SERVICE = r'''#!/bin/bash
printf 'service:%s\n' "$3" >> "$TRACE"
# The service/supervisor must never inherit the reset directory lock.
[[ ! -e /proc/$$/fd/9 ]] || exit 9
case "$3" in
    status) [[ $(cat "$STATE") == stopped ]] && exit 3; exit 0 ;;
    stop) [[ ${FAIL_STOP:-} != yes ]] || exit 1
          printf stopped > "$STATE"
          if [[ ${CHANGE_ON_STOP:-} == yes ]]; then printf changed > "$CHECKPOINT"; fi ;;
    start) [[ ${FAIL_START:-} != yes ]] || exit 1
           printf started > "$STATE" ;;
    *) exit 9 ;;
esac
'''
FAKE_BUS = r'''#!/bin/bash
case "$3" in
    org.freedesktop.DBus.NameHasOwner)
        printf 'bus:owner\n' >> "$TRACE"
        if [[ ${OWNER_REMAINS:-} == yes ]]; then echo true; else echo false; fi ;;
    *.RegistryStatus)
        printf 'bus:ready\n' >> "$TRACE"
        [[ $(cat "$STATE") == started && -f "$ARCHIVE" ]] || exit 9
        case ${NOT_READY:-} in
            transient)
                [[ $(grep -c '^bus:ready$' "$TRACE") -gt 1 ]] || exit 1
                echo '{"recovery":"ready","managed_count":0,"observation":{"synchronized":true}}' ;;
            yes) echo '{"recovery":"awaiting_authenticated_inventory","managed_count":0,"observation":{"synchronized":true}}' ;;
            nonempty) echo '{"recovery":"ready","managed_count":1,"observation":{"synchronized":true}}' ;;
            unsynced) echo '{"recovery":"ready","managed_count":0,"observation":{"synchronized":false}}' ;;
            *) echo '{"recovery":"ready","managed_count":0,"observation":{"synchronized":true}}' ;;
        esac ;;
    *) exit 9 ;;
esac
'''
FAKE_HELPER = r'''import hashlib, os, pathlib, sys
p = pathlib.Path(os.environ['CHECKPOINT'])
with open(os.environ['TRACE'], 'a') as trace:
    trace.write('helper:' + sys.argv[1] + '\n')
if not p.is_file() or os.environ.get('INVALID') == 'yes':
    sys.exit(2)
digest = hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1:] == ['--validate-reset-checkpoint']:
    print(digest)
elif sys.argv[1:] == ['--archive-reset-checkpoint', digest]:
    if pathlib.Path(os.environ['STATE']).read_text() != 'stopped':
        sys.exit(9)
    if os.environ.get('FAIL_ARCHIVE') == 'yes':
        sys.exit(2)
    p.rename(os.environ['ARCHIVE'])
else:
    sys.exit(2)
'''
HEADER = r'''
TRUE=0; FALSE=''; notice=5; err=3; PN=joetoo-kwin
bus=org.joetoo.KWinBridge; path=/org/joetoo/KWinBridge; iface=$bus
j_msg() { printf '%s\n' "${*: -1}"; }
handle_result() { return "$1"; }
decode_right_status() { :; }
milli_sleep() { :; }
runtime_libexec_dir() { printf '%s\n' "$FAKE_LIBEXEC"; }
confirm_continue_or_exit() {
    printf 'confirm\n' >> "$TRACE"
    [[ ${DECLINE:-} != yes ]] || exit 1
    if [[ ${CHANGE_ON_CONFIRM:-} == yes ]]; then printf changed > "$CHECKPOINT"; fi
    return 0
}
'''


class ResetWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        runtime = root / 'runtime'
        (runtime / 'joetoo-kwin').mkdir(parents=True)
        self.checkpoint = runtime / 'joetoo-kwin/managed-windows.json'
        self.checkpoint.write_bytes(b'old checkpoint\n')
        self.archive = root / 'archive.json'
        self.trace = root / 'trace'
        self.state = root / 'state'
        self.state.write_text('started')
        self.env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ['PATH'],
                        TRACE=str(self.trace), STATE=str(self.state),
                        CHECKPOINT=str(self.checkpoint), ARCHIVE=str(self.archive),
                        FAKE_LIBEXEC=str(root), DBUS_SESSION_BUS_ADDRESS='test-only',
                        XDG_RUNTIME_DIR=str(runtime), JOETOO_KWIN_RESET_POLL_MS='50',
                        JOETOO_KWIN_RESET_MAX_ATTEMPTS='3')
        for name, source in (('rc-service', FAKE_SERVICE), ('qdbus6', FAKE_BUS)):
            f = root / name
            f.write_text(source)
            f.chmod(0o755)
        (root / 'joetoo_kwin_recovery.py').write_text(FAKE_HELPER)
        cli = (ROOT / 'joetoo-kwin').read_text()
        functions = []
        for name in ('plan_stage', 'report_action', 'reset_obsolete_checkpoint'):
            start = cli.index(name + '()')
            end = cli.index('\n# @usage ' + name, start)
            functions.append(cli[start:end])
        self.script = HEADER + '\n'.join(functions) + '\nreset_obsolete_checkpoint\n'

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
        return self.trace.read_text().splitlines() if self.trace.exists() else []

    def assert_no_archive(self):
        self.assertTrue(self.checkpoint.exists())
        self.assertFalse(self.archive.exists())

    def test_success_no_pre_reset_registry_query(self):
        lines = self.run_reset(0)
        self.assertEqual(lines, ['helper:--validate-reset-checkpoint', 'confirm',
                                 'helper:--validate-reset-checkpoint', 'service:status',
                                 'service:stop', 'service:status', 'bus:owner',
                                 'helper:--archive-reset-checkpoint', 'service:start', 'bus:ready'])
        self.assertFalse(self.checkpoint.exists())
        self.assertEqual(self.archive.read_bytes(), b'old checkpoint\n')

    def test_initially_stopped_broker(self):
        self.state.write_text('stopped')
        lines = self.run_reset(0)
        self.assertNotIn('service:stop', lines)
        self.assertEqual(lines[-2:], ['service:start', 'bus:ready'])

    def test_transient_post_restart_bus_unavailable(self):
        lines = self.run_reset(0, NOT_READY='transient')
        self.assertEqual(lines[-3:], ['service:start', 'bus:ready', 'bus:ready'])
        self.assertTrue(self.archive.is_file())

    def test_concurrent_reset_lock_refuses_before_stop(self):
        fd = os.open(self.checkpoint.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertEqual(self.run_reset(2),
                             ['helper:--validate-reset-checkpoint', 'confirm'])
        finally:
            os.close(fd)
        self.assert_no_archive()

    def test_decline_header_status_and_no_mutation(self):
        self.assertEqual(self.run_reset(1, DECLINE='yes'),
                         ['helper:--validate-reset-checkpoint', 'confirm'])
        self.assert_no_archive()
        self.assertEqual(self.state.read_text(), 'started')

    def test_noninteractive_refusal(self):
        self.assertEqual(self.run_reset(2, tty=False), ['helper:--validate-reset-checkpoint'])
        self.assert_no_archive()

    def test_invalid_checkpoint_refuses_before_confirmation(self):
        self.assertEqual(self.run_reset(2, INVALID='yes'), ['helper:--validate-reset-checkpoint'])
        self.assert_no_archive()

    def test_change_during_confirmation_refuses_before_stop(self):
        lines = self.run_reset(2, CHANGE_ON_CONFIRM='yes')
        self.assertNotIn('service:stop', lines)
        self.assertEqual(self.checkpoint.read_bytes(), b'changed')
        self.assertFalse(self.archive.exists())

    def test_change_during_stop_preserves_new_bytes(self):
        lines = self.run_reset(2, CHANGE_ON_STOP='yes')
        self.assertEqual(lines[-1], 'helper:--archive-reset-checkpoint')
        self.assertEqual(self.checkpoint.read_bytes(), b'changed')
        self.assertFalse(self.archive.exists())

    def test_stop_failure_preserves_checkpoint(self):
        lines = self.run_reset(2, FAIL_STOP='yes')
        self.assertEqual(lines[-1], 'service:stop')
        self.assert_no_archive()

    def test_owner_remaining_blocks_archive(self):
        lines = self.run_reset(2, OWNER_REMAINS='yes')
        self.assertEqual(lines[-1], 'bus:owner')
        self.assert_no_archive()

    def test_archive_failure_preserves_checkpoint(self):
        lines = self.run_reset(2, FAIL_ARCHIVE='yes')
        self.assertEqual(lines[-1], 'helper:--archive-reset-checkpoint')
        self.assert_no_archive()
        self.assertEqual(self.state.read_text(), 'stopped')

    def test_restart_failure_keeps_archive(self):
        lines = self.run_reset(2, FAIL_START='yes')
        self.assertEqual(lines[-1], 'service:start')
        self.assertTrue(self.archive.is_file())
        self.assertFalse(self.checkpoint.exists())

    def test_readiness_failure_keeps_archive(self):
        for state in ('yes', 'nonempty', 'unsynced'):
            with self.subTest(state=state):
                self.state.write_text('started')
                self.checkpoint.write_bytes(b'old checkpoint\n')
                self.archive.unlink(missing_ok=True)
                self.trace.unlink(missing_ok=True)
                lines = self.run_reset(2, NOT_READY=state)
                self.assertIn('bus:ready', lines)
                self.assertLessEqual(lines.count('bus:ready'), 3)
                self.assertTrue(self.archive.is_file())
                self.assertFalse(self.checkpoint.exists())

    def test_invalid_poll_bounds(self):
        self.assertEqual(self.run_reset(2, JOETOO_KWIN_RESET_POLL_MS='0'), [])
        self.assert_no_archive()


class ResetCliTests(unittest.TestCase):
    def test_parser(self):
        cli = (ROOT / 'joetoo-kwin').read_text()
        start = cli.index('parse_cmdline()')
        end = cli.index('\n# @usage parse_cmdline', start)
        shell = ('TRUE=0; FALSE=; bad_args() { :; };\n' + cli[start:end]
                 + '\nparse_cmdline "$@" || exit $?\nprintf "%s" "$cli_operation"')
        for args, expected in ((['-z'], 0), (['-v', '-z'], 0), (['-z', 'extra'], 2),
                               (['-z', '-s'], 2), (['-f', 'plan', '-z'], 2)):
            with self.subTest(args=args):
                result = subprocess.run(['bash', '-c', shell, 'test', *args],
                                        capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected == 0:
                    self.assertEqual(result.stdout, '-z')


if __name__ == '__main__':
    unittest.main()
