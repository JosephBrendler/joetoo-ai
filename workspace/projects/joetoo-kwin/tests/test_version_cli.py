# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the CLI version mission with disposable records and no live GUI."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which('jq'), 'jq required for version query')
class VersionCliTests(unittest.TestCase):
    """Run the actual parser, dispatch and version function in a private copy."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.records = self.folder / 'build-info'
        self.records.mkdir()
        self.trace = self.folder / 'forbidden'
        self.client = self.folder / 'joetoo-kwin'
        self.header = self.folder / 'header'
        # Reuse the existing headless header double unchanged. It models the
        # notice-level verbosity gate but does not model terminal decoration
        # or backslash rendering. Installed-header tests remain independent.
        shutil.copyfile(ROOT / 'tests/fixtures/step1_5a_header.bash', self.header)
        source = (ROOT / 'joetoo-kwin').read_text()
        # Only redirect the package file locations and header in the copy;
        # refuse unexpected source layouts instead of silently testing host data.
        build = self.folder / 'BUILD'
        build.write_text('BUILD=0.1.3-test\n')
        for old, new, count in (
                ('source /usr/sbin/script_header_joetoo', f'source "{self.header}"', 1),
                ('/usr/share/${PN}/BUILD', str(build), 2),
                ('/usr/share/joetoo-kwin/build-info', str(self.records), 1)):
            self.assertEqual(source.count(old), count, old)
            source = source.replace(old, new)
        # Replace the entry points to forbidden operations with recording spies.
        # A spy writes a trace even if the caller catches its failure, so the
        # test detects attempted focus/plan/build checks, not just their success.
        marker = '#-----[ main script ]'
        self.assertEqual(source.count(marker), 1)
        spies = ''.join(f'{name}() {{ echo {name} >> "$TRACE"; return 99; }}\n'
                        for name in ('control_focus_capture', 'control_focus_restore',
                                     'check_native_build_info', 'prepare_config_sources',
                                     'select_config', 'readonly_managed_query'))
        self.client.write_text(source.replace(marker, spies + marker, 1))
        # A second fence records direct external calls if future dispatch changes
        # bypass the current helper functions. No real broker, GUI or service.
        for name in ('qdbus6', 'gdbus', 'busctl', 'rc-service', 'konsole',
                     'sdl-freerdp', 'qlist'):
            path = self.folder / name
            path.write_text('#!/bin/sh\necho "${0##*/}" >> "$TRACE"\nexit 99\n')
            path.chmod(0o755)
        self.env = dict(os.environ, PATH=str(self.folder) + os.pathsep + os.environ['PATH'],
                        TRACE=str(self.trace), HOME=str(self.folder), TERM='dumb',
                        XDG_CONFIG_HOME=str(self.folder / 'config'), verbosity='5',
                        INTERACTIVE='', QUIET='', DEBUG='', LOGGING='')

    def record(self, backend):
        compositor, package, sdk = {
            'wayland': ('kwin_wayland', 'kde-plasma/kwin-6.7.6', 'KWin'),
            'x11': ('kwin_x11', 'kde-plasma/kwin-x11-6.7.6', 'KWinX11'),
        }[backend]
        return dict(schema=1, compositor=compositor, package=package,
                    sdk=sdk, sdk_version='6.7.6')

    def write_record(self, backend, data=None):
        path = self.records / f'kwin-{backend}.json'
        path.write_text(json.dumps(self.record(backend) if data is None else data))
        return path

    def run_version(self, *args, expected=0):
        result = subprocess.run(['bash', str(self.client), *args], env=self.env,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertFalse(self.trace.exists(),
                         self.trace.read_text() if self.trace.exists() else '')
        return result.stdout, result.stderr

    def test_both_records_and_quiet_version(self):
        for backend in ('wayland', 'x11'):
            self.write_record(backend)
        for args in (('-V',), ('-vV',)):
            with self.subTest(args=args):
                out, _ = self.run_version(*args)
                self.assertIn('Version: 0.1.3-test', out)
                self.assertIn('KWin build info:', out)
                # Assert every displayed field, in backend and field order.
                lines = out.splitlines()
                expected = [f'{backend}_{key}: {self.record(backend)[key]}'
                            for backend in ('wayland', 'x11')
                            for key in ('compositor', 'package', 'sdk', 'sdk_version')]
                self.assertEqual([line.strip() for line in lines if
                                  line.strip().startswith(('wayland_', 'x11_'))], expected)
        # The maintainer's current CLI intentionally honors notice verbosity.
        # The fixture suppresses the startup separator, so quiet success has
        # no stdout. The installed CLI may still display its startup banner.
        for args in (('-qV',), ('-qqqqqqV',)):
            with self.subTest(args=args):
                out, err = self.run_version(*args)
                self.assertEqual(out, '')
                self.assertEqual(err, '')

    def test_optional_backend_records(self):
        for present in ((), ('wayland',), ('x11',)):
            with self.subTest(present=present):
                for path in self.records.iterdir():
                    path.unlink()
                for backend in present:
                    self.write_record(backend)
                out, _ = self.run_version('-V')
                for backend in ('wayland', 'x11'):
                    if backend in present:
                        self.assertIn(f'{backend}_sdk_version: 6.7.6', out)
                    else:
                        self.assertIn(f'[{backend}]: no packaged build-info record', out)

    def test_invalid_records_never_emit_partial_fields(self):
        self.write_record('x11')
        bad = self.records / 'kwin-wayland.json'
        record = self.record('wayland')
        invalid = ('{', '', '[]', '{}', json.dumps(record) + '\n' + json.dumps(record),
                   json.dumps(dict(record, schema=2)), json.dumps(dict(record, sdk=None)),
                   json.dumps(dict(record, sdk='')), json.dumps(dict(record, sdk='bad\nfield')))
        for value in invalid:
            with self.subTest(value=value):
                bad.write_text(value)
                out, err = self.run_version('-V', expected=1)
                self.assertIn('Cannot parse KWin build-info record', out + err)
                self.assertNotIn('wayland_compositor:', out)
                self.assertIn('x11_sdk_version: 6.7.6', out)

    def test_broken_symlink_and_nonregular_record(self):
        bad = self.records / 'kwin-wayland.json'
        bad.symlink_to(self.records / 'missing')
        for kind in ('link', 'directory'):
            with self.subTest(kind=kind):
                if kind == 'directory':
                    bad.unlink()
                    bad.mkdir()
                out, err = self.run_version('-V', expected=1)
                self.assertIn('Cannot read KWin build-info record', out + err)

        # A non-directory ancestor is an inaccessible location, not an
        # absent optional record. This check is independent of test UID.
        bad.rmdir()
        self.records.rmdir()
        self.records.write_text('not a directory')
        out, err = self.run_version('-V', expected=1)
        self.assertIn('Configuration location inaccessible', out + err)
        self.assertNotIn('no packaged build-info record', out)

    def test_parser_rejects_operands_config_and_other_operations(self):
        for args in (('-V', 'extra'), ('-V', '-f', 'missing'),
                     ('-f', 'missing', '-V'), ('-Vs',), ('-VV',), ('-V', '-m', '2')):
            with self.subTest(args=args):
                out, _ = self.run_version(*args, expected=2)
                self.assertNotIn('KWin build info:', out)

    def test_json_strings_are_data_not_shell_expressions(self):
        record = self.record('wayland')
        record['sdk'] = 'KWin $(echo unexpected)'
        self.write_record('wayland', record)
        out, _ = self.run_version('-V')
        self.assertIn('wayland_sdk: KWin $(echo unexpected)', out)

    def test_manual_includes_version_operation(self):
        manual = (ROOT / 'docs/joetoo-kwin_user_manual.md').read_text()
        self.assertIn('| `-V` |', manual)
        self.assertIn('not live KWin compatibility', manual)


if __name__ == '__main__':
    unittest.main()
