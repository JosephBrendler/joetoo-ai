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
from unittest.mock import patch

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


if __name__ == '__main__':
    unittest.main()
