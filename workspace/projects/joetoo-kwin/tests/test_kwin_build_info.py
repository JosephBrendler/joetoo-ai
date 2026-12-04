# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline build provenance checks; never contact a running compositor."""
import json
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
