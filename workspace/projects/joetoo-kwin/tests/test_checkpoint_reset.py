# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless administrative reset tests; no live D-Bus or OpenRC actions."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'libexec'))
import joetoo_kwin_recovery as recovery


def fingerprint(pid):
    return {'bus': 'a' * 32, 'owner': ':1.10', 'pid': pid, 'start': 12345,
            'uid': os.geteuid()}


def checkpoint_data(count=0):
    data = {'protocol': 1, 'source': 'old-source', 'session': fingerprint(222),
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


def status(count, state='different_compositor_session'):
    return {'recovery': state, 'managed_count': count,
            'observation': {'synchronized': True},
            'presence_counts': {'present': 0, 'missing': count, 'uncertain': 0},
            'placement_transaction': {'state': 'IDLE'},
            'managed_close_active': False, 'initial_layout_active': False,
            'viewer_cleanup_uncertain': False, 'request_counts': {'pending': 0, 'running': 0}}


class CheckpointResetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.runtime = root / 'runtime'
        self.runtime.mkdir(mode=0o700)
        self.checkpoint = self.runtime / 'managed-windows.json'
        self.archive = root / 'state' / 'joetoo-kwin' / 'checkpoint-archive'
        self.archive.mkdir(parents=True, mode=0o700)
        self.snapshot = self.archive.parent / 'last-session.conf'
        self.snapshot.write_bytes(b'untouched snapshot\n')
        self.session = Mock()
        self.session.session = fingerprint(333)
        self.identity = Mock()
        self.identity.alive.return_value = False
        self.session.pin.return_value = (':1.20', self.identity)
        self.session.broker_present.return_value = False
        self.proc = self.start_patch('joetoo_kwin_rdp_launch._proc_info',
                                     side_effect=FileNotFoundError)
        self.processes = self.start_patch('joetoo_kwin_recovery.reset_processes',
                                          return_value=False)
        self.service = self.start_patch('joetoo_kwin_recovery.reset_service',
                                        side_effect=[0, 0, 3, 3, 0])
        self.wait = self.start_patch('joetoo_kwin_recovery.reset_wait_ready')

    def start_patch(self, target, **kwargs):
        replacement = patch(target, **kwargs)
        self.addCleanup(replacement.stop)
        return replacement.start()

    def prepare(self, count=0):
        raw = (json.dumps(checkpoint_data(count), indent=2) + '\r\n').encode()
        self.checkpoint.write_bytes(raw)
        self.checkpoint.chmod(0o600)
        self.session.status.return_value = status(count)
        return raw

    def reset(self, confirm=lambda count: True):
        return recovery.reset_checkpoint(self.session, self.checkpoint, self.archive, confirm)

    def assert_preserved(self, raw):
        self.assertEqual(self.checkpoint.read_bytes(), raw)
        self.assertEqual(self.snapshot.read_bytes(), b'untouched snapshot\n')

    def test_empty_and_nonempty_checkpoint_validation(self):
        for count in (0, 1):
            with self.subTest(count=count):
                raw = self.prepare(count)
                self.assertEqual(recovery.reset_checkpoint_data(raw.decode(), self.session.session),
                                 count)

    def test_confirmed_nonempty_archive_exact_bytes_and_restart(self):
        raw = self.prepare(1)
        confirm = Mock(return_value=True)
        self.assertTrue(self.reset(confirm))
        confirm.assert_called_once_with(1)
        self.assertFalse(self.checkpoint.exists())
        backups = list(self.archive.iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), raw)
        self.assertEqual(backups[0].stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.snapshot.read_bytes(), b'untouched snapshot\n')
        self.assertEqual([call.args[0] for call in self.service.call_args_list],
                         ['status', 'stop', 'status', 'status', 'start'])
        self.wait.assert_called_once_with(self.session, ':1.20')

    def test_confirmed_empty_archive(self):
        raw = self.prepare()
        self.assertTrue(self.reset())
        self.assertEqual(next(self.archive.iterdir()).read_bytes(), raw)

    def test_decline_preserves_service_and_file(self):
        raw = self.prepare(1)
        self.assertFalse(self.reset(lambda count: False))
        self.assert_preserved(raw)
        self.service.assert_called_once_with('status')
        self.assertEqual(list(self.archive.iterdir()), [])

    def test_current_compositor_refuses_even_if_bus_name_differs(self):
        raw = self.prepare(1)
        self.session.session = {**fingerprint(222), 'owner': ':1.99'}
        with self.assertRaisesRegex(ValueError, 'current compositor'):
            self.reset()
        self.assert_preserved(raw)
        self.service.assert_not_called()

    def test_other_live_compositor_refuses(self):
        raw = self.prepare(1)
        self.proc.side_effect = None
        self.proc.return_value = {'start': 12345, 'uid': os.geteuid()}
        with self.assertRaisesRegex(ValueError, 'still alive'):
            self.reset()
        self.assert_preserved(raw)

    def test_invalid_json_duplicate_and_record(self):
        cases = ('{', '{"protocol":1,"protocol":1}',
                 json.dumps({**checkpoint_data(), 'records': [{}]}))
        for data in cases:
            with self.subTest(data=data), self.assertRaises((ValueError, KeyError)):
                recovery.reset_checkpoint_data(data, self.session.session)

    def test_unknown_or_active_state_refuses(self):
        raw = self.prepare(1)
        for bad in ({'recovery': 'checkpoint_invalid'}, {'managed_count': 0},
                    {'managed_close_active': True}, {'initial_layout_active': True},
                    {'presence_counts': {'present': 1, 'missing': 0, 'uncertain': 0}},
                    {'observation': {'synchronized': False}},
                    {'request_counts': {'pending': 1, 'running': 0}}):
            self.service.side_effect = None
            self.service.return_value = 0
            self.session.status.return_value = {**status(1), **bad}
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'does not confirm'):
                self.reset()
            self.assert_preserved(raw)
        self.assertEqual(list(self.archive.iterdir()), [])

    def test_checkpoint_change_during_confirmation(self):
        self.prepare(1)
        def change(count):
            self.checkpoint.write_bytes(b'changed')
            return True
        with self.assertRaisesRegex(ValueError, 'evidence changed'):
            self.reset(change)
        self.assert_preserved(b'changed')
        self.service.assert_called_once_with('status')

    def test_failed_stop_preserves_checkpoint(self):
        raw = self.prepare()
        self.service.side_effect = [0, 1]
        with self.assertRaisesRegex(ValueError, 'stop failed'):
            self.reset()
        self.assert_preserved(raw)

    def test_remaining_process_refuses(self):
        raw = self.prepare()
        self.processes.return_value = True
        with self.assertRaisesRegex(ValueError, 'still active'):
            self.reset()
        self.assert_preserved(raw)

    def test_archive_failure_preserves_checkpoint(self):
        raw = self.prepare(1)
        self.archive.chmod(0o755)
        with self.assertRaises((ValueError, OSError)):
            self.reset()
        self.assert_preserved(raw)

    def test_changed_checkpoint_after_archive_is_preserved(self):
        raw = self.prepare(1)
        parent = os.open(self.runtime, os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, parent)
        def change():
            self.checkpoint.write_bytes(b'new bytes')
        with self.assertRaisesRegex(ValueError, 'changed after confirmation'):
            recovery.archive_checkpoint(parent, self.checkpoint.name, raw.decode(),
                                        self.archive, change)
        self.assert_preserved(b'new bytes')
        self.assertEqual(next(self.archive.iterdir()).read_bytes(), raw)

    def test_failed_restart_retains_archive(self):
        raw = self.prepare(1)
        self.service.side_effect = [0, 0, 3, 3, 1]
        with self.assertRaisesRegex(ValueError, 'restart failed'):
            self.reset()
        self.assertFalse(self.checkpoint.exists())
        self.assertEqual(next(self.archive.iterdir()).read_bytes(), raw)

    def test_failed_readiness_retains_archive(self):
        raw = self.prepare()
        self.wait.side_effect = ValueError('readiness timeout')
        with self.assertRaisesRegex(ValueError, 'readiness timeout'):
            self.reset()
        self.assertFalse(self.checkpoint.exists())
        self.assertEqual(next(self.archive.iterdir()).read_bytes(), raw)

    def test_no_checkpoint_does_not_create_archive(self):
        with self.assertRaisesRegex(ValueError, 'not found'):
            self.reset()
        self.service.assert_not_called()
        self.assertEqual(list(self.archive.iterdir()), [])

    def test_permission_denied_old_process_is_not_assumed_dead(self):
        raw = self.prepare()
        self.proc.side_effect = PermissionError('protected')
        with self.assertRaises(PermissionError):
            self.reset()
        self.assert_preserved(raw)
        self.service.assert_not_called()

    def test_symlink_checkpoint_refuses(self):
        self.checkpoint.symlink_to(self.snapshot)
        with self.assertRaisesRegex(ValueError, 'not found'):
            self.reset()
        self.assertTrue(self.checkpoint.is_symlink())
        self.assertEqual(self.snapshot.read_bytes(), b'untouched snapshot\n')

    def test_wait_ready_new_owner_and_timeout(self):
        self.session.broker_present.return_value = True
        self.session.status.return_value = status(0, 'ready')
        # setUp mocks the public wait entry; use the saved original function.
        with patch.object(recovery.time, 'monotonic', side_effect=[0, 1]), \
                patch.object(recovery, 'reset_wait_ready', wraps=ORIGINAL_WAIT):
            recovery.reset_wait_ready(self.session, ':1.19')
        with patch.object(recovery.time, 'monotonic', side_effect=[0, 16]):
            with self.assertRaisesRegex(ValueError, 'did not reach'):
                ORIGINAL_WAIT(self.session, ':1.19')


ORIGINAL_WAIT = recovery.reset_wait_ready


class ResetSessionTests(unittest.TestCase):
    def test_pinned_owner_change_refuses(self):
        daemon = Mock()
        daemon.GetNameOwner.return_value = ':1.10'
        daemon.GetId.return_value = 'a' * 32
        identity = Mock(pid=333, start=12345)
        identity.alive.return_value = True
        session = recovery.ResetSession(Mock(), Mock(return_value=daemon),
                                        Mock(return_value=identity))
        self.addCleanup(session.close)
        self.assertEqual(session.session, fingerprint(333))
        daemon.GetNameOwner.return_value = ':1.11'
        with self.assertRaisesRegex(ValueError, 'owner changed'):
            session.ensure_kwin()

    def test_owner_replacement_during_pin_releases_processfd(self):
        daemon = Mock()
        daemon.GetNameOwner.side_effect = [':1.10', ':1.11']
        identity = Mock()
        with self.assertRaisesRegex(ValueError, 'owner changed'):
            recovery.ResetSession(Mock(), Mock(return_value=daemon),
                                  Mock(return_value=identity))
        identity.close.assert_called_once()

    def test_status_from_pinned_broker_and_duplicate_refusal(self):
        daemon = Mock()
        broker = Mock()
        daemon.GetNameOwner.side_effect = lambda name, **kw: (
            ':1.10' if name == 'org.kde.KWin' else ':1.20')
        daemon.GetId.return_value = 'a' * 32
        identity = Mock(pid=333, start=12345)
        identity.alive.return_value = True
        interface = Mock(side_effect=lambda proxy, name: (
            daemon if name == 'org.freedesktop.DBus' else broker))
        bus = Mock()
        session = recovery.ResetSession(bus, interface, Mock(return_value=identity))
        self.addCleanup(session.close)
        data = status(0)
        data.update(request_count=0, managed_close_protocol=1,
                    recovery_snapshot_protocol=1, viewer_protocol=1,
                    initial_layout_protocol=1, single_raise_protocol=1,
                    single_lower_protocol=1)
        data['request_counts'].update(succeeded=0, failed=0, timeout=0, ambiguous=0)
        data['observation'].update(source='source', revision=0, observed_count=0)
        data['placement_transaction']['id'] = None
        broker.RegistryStatus.return_value = json.dumps(data)
        self.assertEqual(session.status(':1.20', identity), data)
        bus.get_object.assert_called_with(':1.20', '/org/joetoo/KWinBridge', introspect=False)
        broker.RegistryStatus.return_value = '{"recovery":"ready","recovery":"ready"}'
        with self.assertRaisesRegex(ValueError, 'duplicate key'):
            session.status(':1.20', identity)

    def test_noninteractive_confirmation_refused(self):
        with patch.object(recovery.sys.stdin, 'isatty', return_value=False):
            with self.assertRaisesRegex(ValueError, 'interactive'):
                recovery.confirm_reset(1)


class ResetCliTests(unittest.TestCase):
    def test_parser(self):
        cli = (ROOT / 'joetoo-kwin').read_text()
        start = cli.index('parse_cmdline()')
        end = cli.index('\n# @usage parse_cmdline', start)
        shell = ('TRUE=yes; FALSE=; bad_args() { :; };\n' + cli[start:end]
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
