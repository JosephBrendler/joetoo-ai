# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline build provenance checks; never contact a running compositor."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'libexec'))
import joetoo_kwin_build_info as info


class BuildInfoTests(unittest.TestCase):
    def setUp(self):
        self.data = {'schema': 1, 'compositor': 'kwin_wayland', 'sdk': 'KWin',
                     'sdk_version': '6.7.6', 'package': 'kde-plasma/kwin-6.7.6-r1'}

    def test_match(self):
        self.assertEqual(info.compare(self.data, self.data['package'], '6.7.6')[0], 0)

    def test_revision(self):
        self.assertEqual(info.compare(self.data, 'kde-plasma/kwin-6.7.6-r2', '6.7.6')[0], 1)

    def test_upstream(self):
        self.assertEqual(info.compare(self.data, 'kde-plasma/kwin-6.8.0', '6.7.6')[0], 2)

    def test_running_stale(self):
        self.assertEqual(info.compare(self.data, self.data['package'], '6.7.5')[0], 2)
        self.assertEqual(info.compare(self.data, self.data['package'], '6.7.6', True)[0], 2)

    def test_protected_comparison_is_warning_not_match(self):
        severity, message = info.compare(self.data, self.data['package'], '6.7.6', None)
        self.assertEqual(severity, 1)
        self.assertIn('Executable freshness unverified', message)
        self.assertNotIn(info.REBUILD, message)

    def test_protected_revision_warning_and_mismatches(self):
        severity, message = info.compare(self.data, 'kde-plasma/kwin-6.7.6-r2',
                                         '6.7.6', None)
        self.assertEqual(severity, 1)
        self.assertIn('revision changed', message)
        self.assertIn('freshness unverified', message)
        for cpv, version in (('kde-plasma/kwin-6.8.0', '6.8.0'),
                             (self.data['package'], '6.7.5')):
            with self.subTest(cpv=cpv, version=version):
                self.assertEqual(info.compare(self.data, cpv, version, None)[0], 2)

    def test_protected_report_warn_and_observation_failure_codes(self):
        for report in (False, True):
            args = ['checker', '--report'] if report else ['checker']
            result = info.compare(self.data, self.data['package'], '6.7.6', None)
            with patch.object(info, 'check', return_value=result), \
                    patch.object(sys, 'argv', args), redirect_stdout(StringIO()) as out, \
                    redirect_stderr(StringIO()) as err:
                self.assertEqual(info.main(), 0)
            self.assertIn('WARN:', out.getvalue() if report else err.getvalue())
            with patch.object(info, 'check', side_effect=PermissionError('restricted')), \
                    patch.object(sys, 'argv', args), redirect_stdout(StringIO()) as out, \
                    redirect_stderr(StringIO()) as err:
                self.assertEqual(info.main(), 2)
            message = out.getvalue() if report else err.getvalue()
            self.assertIn('ERROR:', message)
            self.assertNotIn(info.REBUILD, message)

    def test_other_package_and_ambiguous(self):
        for value in ('kde-plasma/kwin-x11-6.7.6', '', self.data['package'] + '\n' + self.data['package']):
            with self.subTest(value=value), self.assertRaises(ValueError):
                info.upstream('kde-plasma/kwin', value)

    def test_running_version(self):
        self.assertEqual(info.parse_running('Version\nKWin version: 6.8.0\nQt Version: 6.11.3\n'), '6.8.0')
        for text in ('', 'KWin version: 6.7.6\nKWin version: 6.8.0\n'):
            with self.assertRaises(ValueError):
                info.parse_running(text)

    def test_record_and_optional_x11(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            (path / 'kwin-wayland.json').write_text(json.dumps(self.data))
            with patch.object(info, 'running', return_value=('kwin_wayland', '6.7.6', False)), \
                    patch.object(info, 'installed', return_value=self.data['package']):
                self.assertEqual(info.check(path)[0], 0)
            with patch.object(info, 'running', return_value=('kwin_x11', '6.7.6', False)):
                with self.assertRaises(FileNotFoundError):
                    info.check(path)
            self.data.update(compositor='kwin_x11', sdk='KWinX11', package='kde-plasma/kwin-x11-6.7.6')
            (path / 'kwin-x11.json').write_text(json.dumps(self.data))
            with patch.object(info, 'running', return_value=('kwin_x11', '6.7.6', False)), \
                    patch.object(info, 'installed', return_value=self.data['package']) as query:
                self.assertEqual(info.check(path)[0], 0)
                query.assert_called_once_with('kde-plasma/kwin-x11')

    def test_report_exact_match_and_quiet_guard(self):
        result = info.compare(self.data, self.data['package'], '6.7.6')
        for args in ([], ['--report']):
            with self.subTest(args=args), patch.object(info, 'check', return_value=result), \
                    patch.object(sys, 'argv', ['checker', *args]), \
                    redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
                self.assertEqual(info.main(), 0)
            self.assertEqual(err.getvalue(), '')
            expected = ('KWin build-info: MATCH: ' + result[1] + '\n') if args else ''
            self.assertEqual(out.getvalue(), expected)

    def test_report_warn_and_error_preserve_guard_codes(self):
        for cpv, expected, label in (
                ('kde-plasma/kwin-6.7.6-r2', 0, 'WARN'),
                ('kde-plasma/kwin-6.8.0', 2, 'ERROR')):
            result = info.compare(self.data, cpv, '6.7.6')
            for report in (False, True):
                args = ['checker', '--report'] if report else ['checker']
                with self.subTest(cpv=cpv, report=report), \
                        patch.object(info, 'check', return_value=result), \
                        patch.object(sys, 'argv', args), \
                        redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
                    self.assertEqual(info.main(), expected)
                self.assertEqual(out.getvalue(),
                                 f'KWin build-info: {label}: {result[1]}\n' if report else '')
                self.assertEqual(err.getvalue(), '' if report else
                                 f'joetoo-kwin: {label}: {result[1]}\n')

    def test_report_development_missing_and_relative_records(self):
        with tempfile.TemporaryDirectory() as temp:
            for override, expected, label in (('', 0, 'UNVERIFIED'), ('relative', 2, 'ERROR')):
                with self.subTest(override=override), \
                        patch.object(info, 'BUILD_INFO', Path(temp) / 'absent'), \
                        patch.dict(os.environ, {'JOETOO_KWIN_BUILD_INFO_DIR': override}), \
                        patch.object(info, 'check') as check, \
                        patch.object(sys, 'argv', ['checker', '--development', '--report']), \
                        redirect_stdout(StringIO()) as out:
                    self.assertEqual(info.main(), expected)
                    check.assert_not_called()
                self.assertIn('KWin build-info: ' + label, out.getvalue())

    def test_production_report_ignores_override_and_reports_missing_record(self):
        with patch.dict(os.environ, {'JOETOO_KWIN_BUILD_INFO_DIR': '/untrusted'}), \
                patch.object(info, 'check', side_effect=FileNotFoundError('missing')) as check, \
                patch.object(sys, 'argv', ['checker', '--report']), redirect_stdout(StringIO()) as out:
            self.assertEqual(info.main(), 2)
            check.assert_called_once_with(info.BUILD_INFO)
        self.assertIn('KWin build-info: ERROR: Cannot establish', out.getvalue())

    def test_explicit_development_report_uses_selected_directory(self):
        with patch.dict(os.environ, {'JOETOO_KWIN_BUILD_INFO_DIR': '/staged'}), \
                patch.object(info, 'check', return_value=(0, 'match')) as check, \
                patch.object(sys, 'argv', ['checker', '--development', '--report']), \
                redirect_stdout(StringIO()):
            self.assertEqual(info.main(), 0)
            check.assert_called_once_with(Path('/staged'))

    def test_invalid_record(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            for bad in ({**self.data, 'schema': True}, {**self.data, 'sdk_version': '6.8.0'},
                        {**self.data, 'sdk': 'KWinX11'}, {'schema': 1}, []):
                (path / 'kwin-wayland.json').write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    info.record(path, 'kwin_wayland')


class RunningIdentityTests(unittest.TestCase):
    """Exercise the real checker with pinned D-Bus and procfs fault seams."""

    def setUp(self):
        self.owner = ':1.42'
        self.pid = 1688666
        self.daemon = Mock()
        self.daemon.GetNameOwner.return_value = self.owner
        self.daemon.GetConnectionUnixProcessID.return_value = self.pid
        self.daemon.GetConnectionUnixUser.return_value = os.getuid()
        self.kwin = Mock()
        self.kwin.supportInformation.return_value = (
            'KWin version: 6.7.6\nQt Version: 6.11.3\nOperation Mode: Wayland\n')
        self.bus = Mock()
        self.bus.get_object.side_effect = [self.daemon, self.kwin]
        fake_dbus = SimpleNamespace(SessionBus=lambda: self.bus,
                                    Interface=lambda proxy, _name: proxy,
                                    DBusException=type('DBusException', (Exception,), {}))
        self.enterContext(patch.dict(sys.modules, {'dbus': fake_dbus}))
        self.link = self.enterContext(patch.object(
            info.os, 'readlink', side_effect=PermissionError(13, 'Permission denied')))
        # Field 22 is 2000 ticks: 20 seconds since boot at HZ=100.
        self.proc_stat = f'{self.pid} (kwin_wayland) S ' + '0 ' * 18 + '2000\n'
        self.boot_stat = 'cpu  0 0 0 0\nbtime 1000\n'
        self.ctime = SimpleNamespace(st_ctime_ns=1010 * 10**9)
        self.read_text = self.enterContext(patch.object(
            info.Path, 'read_text', autospec=True, side_effect=self.proc_text))
        self.file_stat = self.enterContext(patch.object(
            info.Path, 'stat', autospec=True, return_value=self.ctime))
        self.enterContext(patch.object(info.os, 'sysconf', return_value=100))

    def proc_text(self, path, **_kwargs):
        """Supply only the two expected procfs reads."""
        values = {f'/proc/{self.pid}/stat': self.proc_stat, '/proc/stat': self.boot_stat}
        return values[str(path)]

    def test_wayland_denied_link_uses_pinned_owner(self):
        self.assertEqual(info.running(), ('kwin_wayland', '6.7.6', None))
        self.link.assert_called_once_with(f'/proc/{self.pid}/exe')
        self.daemon.GetConnectionUnixProcessID.assert_called_once_with(self.owner, timeout=2)
        self.daemon.GetConnectionUnixUser.assert_called_once_with(self.owner, timeout=2)
        self.assertEqual(self.daemon.GetNameOwner.call_args_list,
                         [call('org.kde.KWin', timeout=2)] * 2)
        self.assertEqual(self.bus.get_object.call_args_list, [
            call('org.freedesktop.DBus', '/org/freedesktop/DBus', introspect=False),
            call(self.owner, '/KWin', introspect=False)])
        self.kwin.supportInformation.assert_called_once_with(timeout=3)
        self.file_stat.assert_called_once_with(Path('/usr/bin/kwin_wayland'))

    def test_strict_production_report_with_denied_link(self):
        # Use the real check()/record()/compare()/main() path, not a mock result.
        data = {'schema': 1, 'compositor': 'kwin_wayland', 'sdk': 'KWin',
                'sdk_version': '6.7.6', 'package': 'kde-plasma/kwin-6.7.6'}
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            (directory / 'kwin-wayland.json').write_text(json.dumps(data))
            with patch.object(info, 'BUILD_INFO', directory), \
                    patch.object(info, 'installed', return_value=data['package']) as query, \
                    patch.object(sys, 'argv', ['checker', '--report']), \
                    redirect_stdout(StringIO()) as out:
                self.assertEqual(info.main(), 0)
            query.assert_called_once_with('kde-plasma/kwin')
            self.assertIn('KWin build-info: WARN:', out.getvalue())
            self.assertIn('Executable freshness unverified', out.getvalue())

    def test_denied_link_cannot_bypass_missing_production_record(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(info, 'BUILD_INFO', Path(temp)), \
                patch.object(info, 'installed') as query, \
                patch.object(sys, 'argv', ['checker', '--report']), \
                redirect_stdout(StringIO()) as out:
            self.assertEqual(info.main(), 2)
        query.assert_not_called()
        self.assertIn('KWin build-info: ERROR:', out.getvalue())
        self.assertIn('kwin-wayland.json', out.getvalue())

    def test_eperm_fallback(self):
        self.link.side_effect = PermissionError(1, 'Operation not permitted')
        self.assertEqual(info.running(), ('kwin_wayland', '6.7.6', None))

    def test_readable_x11_preserves_match_and_no_fallback(self):
        self.link.side_effect = None
        self.link.return_value = '/usr/bin/kwin_x11'
        self.kwin.supportInformation.return_value = 'KWin version: 6.7.6\n'
        self.assertEqual(info.running(), ('kwin_x11', '6.7.6', False))
        self.read_text.assert_not_called()
        self.file_stat.assert_not_called()

    def test_readable_wayland_preserves_match(self):
        self.link.side_effect = None
        self.link.return_value = '/usr/bin/kwin_wayland'
        self.assertEqual(info.running(), ('kwin_wayland', '6.7.6', False))
        self.read_text.assert_not_called()

    def test_readable_deleted_executable_preserves_stale_detection(self):
        self.link.side_effect = None
        self.link.return_value = '/usr/bin/kwin_wayland (deleted)'
        self.assertEqual(info.running(), ('kwin_wayland', '6.7.6', True))
        self.read_text.assert_not_called()

    def test_other_link_error_remains_fatal(self):
        self.link.side_effect = FileNotFoundError('process vanished')
        with self.assertRaises(FileNotFoundError):
            info.running()
        self.read_text.assert_not_called()

    def test_unrecognized_readable_executable_is_rejected(self):
        self.link.side_effect = None
        self.link.return_value = '/usr/bin/other'
        with self.assertRaisesRegex(ValueError, 'unrecognized'):
            info.running()
        self.read_text.assert_not_called()

    def test_denied_x11_or_missing_operation_mode_is_rejected(self):
        for mode in ('X11 Only', '', 'Wayland\nOperation Mode: Wayland', 'Waylandish'):
            with self.subTest(mode=mode):
                self.bus.get_object.side_effect = [self.daemon, self.kwin]
                self.kwin.supportInformation.return_value = (
                    f'KWin version: 6.7.6\nOperation Mode: {mode}\n')
                with self.assertRaisesRegex(ValueError, 'operation mode'):
                    info.running()
        self.read_text.assert_not_called()

    def test_denied_mode_and_process_name_disagreement(self):
        self.proc_stat = self.proc_stat.replace('kwin_wayland', 'kwin_x11')
        with self.assertRaisesRegex(ValueError, 'process identity'):
            info.running()

    def test_denied_process_stat_malformed(self):
        self.proc_stat = f'{self.pid} (kwin_wayland) S 0'
        with self.assertRaisesRegex(ValueError, 'process identity'):
            info.running()

    def test_denied_boot_time_missing_or_ambiguous(self):
        for text in ('cpu 0\n', 'btime 1000\nbtime 1001\n'):
            with self.subTest(text=text):
                self.bus.get_object.side_effect = [self.daemon, self.kwin]
                self.boot_stat = text
                with self.assertRaisesRegex(ValueError, 'start time'):
                    info.running()

    def test_denied_installed_executable_newer_is_rejected(self):
        self.ctime.st_ctime_ns = 1022 * 10**9
        with self.assertRaisesRegex(ValueError, 'restart graphical session'):
            info.running()

    def test_denied_owner_change_is_rejected(self):
        self.daemon.GetNameOwner.side_effect = [self.owner, ':1.43']
        with self.assertRaisesRegex(ValueError, 'owner changed'):
            info.running()

    def test_wrong_uid_is_rejected_before_lookup(self):
        self.daemon.GetConnectionUnixUser.return_value = os.getuid() + 1
        with self.assertRaisesRegex(ValueError, 'not a local graphical user process'):
            info.running()
        self.link.assert_not_called()

    def test_denied_malformed_version_is_rejected(self):
        self.kwin.supportInformation.return_value = 'Operation Mode: Wayland\n'
        with self.assertRaisesRegex(ValueError, 'running KWin version'):
            info.running()

if __name__ == '__main__':
    unittest.main()
