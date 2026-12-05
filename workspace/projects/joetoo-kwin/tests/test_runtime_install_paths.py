#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise CLI layouts without installing a package or contacting KWin."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RuntimeLayoutTests(unittest.TestCase):
    """Copy only shipped runtime files; replace external services with doubles."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.home = self.folder / 'home'
        self.home.mkdir()
        self.header = self.folder / 'header'
        shutil.copyfile(ROOT / 'tests/fixtures/step1_5a_header.bash', self.header)
        self.bin = self.folder / 'mock-bin'
        self.bin.mkdir()
        # No real D-Bus call is permitted, even on a graphical test host.
        bus = self.bin / 'qdbus6'
        bus.write_text('#!/bin/sh\ncase "$3" in *.ExportManagedSnapshot) echo "{}";; '
                       '*) exit 1;; esac\n')
        bus.chmod(0o755)
        self.config = self.folder / 'plan.conf'
        self.config.write_text("screen_width=1920\nscreen_height=1080\n"
                               "desktop_session_list=('1|dolphin|sftp|sftp://joe@example.org/home/joe/')\n")
        self.trace = self.folder / 'trace'
        self.env = dict(os.environ, HOME=str(self.home),
                        XDG_CONFIG_HOME=str(self.home / '.config'),
                        XDG_RUNTIME_DIR=str(self.folder), XDG_STATE_HOME=str(self.home / '.state'),
                        PATH=str(self.bin) + os.pathsep + os.environ['PATH'],
                        TRACE=str(self.trace), verbosity='5', INTERACTIVE='', QUIET='',
                        DEBUG='', LOGGING='', TERM='dumb', PYTHONDONTWRITEBYTECODE='1')
        self.env.pop('PYTHONPATH', None)
        self.env.pop('PYTHONHOME', None)

    def make_layout(self, kind):
        """Relocate only the two absolute production path literals for testing."""
        if kind == 'source':
            bin_dir = self.folder / 'source'
            private = bin_dir / 'libexec'
        elif kind == 'poc':
            bin_dir = self.home / '.local/bin'
            private = self.home / '.local/libexec'
        else:
            bin_dir = self.folder / 'image/usr/bin'
            private = self.folder / 'image/usr/libexec/joetoo-kwin'
        bin_dir.mkdir(parents=True)
        private.mkdir(parents=True)
        for item in (ROOT / 'libexec').iterdir():
            if item.is_file():
                shutil.copy2(item, private / item.name)
        source = (ROOT / 'joetoo-kwin').read_text()
        source = source.replace('source /usr/sbin/script_header_joetoo',
                                f'source "{self.header}"', 1)
        source = source.replace('/etc/joetoo-kwin/', str(self.folder / 'etc') + '/')
        if kind == 'production':
            source = source.replace('$_rl_dir == /usr/bin', f'$_rl_dir == {bin_dir}')
            source = source.replace('/usr/libexec/joetoo-kwin', str(private))
        cli = bin_dir / 'joetoo-kwin'
        cli.write_text(source)
        cli.chmod(0o755)
        return cli, private

    def run_cli(self, cli, *args):
        return subprocess.run(['bash', str(cli), *args], cwd=self.folder,
                              env=self.env, capture_output=True, text=True, timeout=20)

    def test_source_poc_and_production_dry_run_sftp(self):
        """The actual planner and SFTP target parser work from all three layouts."""
        for kind in ('source', 'poc', 'production'):
            with self.subTest(kind=kind):
                cli, private = self.make_layout(kind)
                self.assertEqual(len([p for p in private.iterdir() if p.is_file()]), 21)
                result = self.run_cli(cli, '-c', '-f', str(self.config))
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn('DRY RUN', result.stdout)
                self.assertIn('dolphin', result.stdout)

    def test_production_missing_helper_never_uses_poc(self):
        """An incomplete production installation cannot borrow user-owned code."""
        self.make_layout('poc')
        cli, private = self.make_layout('production')
        (private / 'joetoo-kwin-plan-functions').unlink()
        result = self.run_cli(cli, '-c', '-f', str(self.config))
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(str(private), result.stderr)

    def test_build_info_uses_selected_mode_before_mutation(self):
        """Production uses strict checks; source and POC retain development mode."""
        for kind in ('source', 'poc', 'production'):
            with self.subTest(kind=kind):
                cli, private = self.make_layout(kind)
                (private / 'joetoo_kwin_build_info.py').write_text(
                    'import os, sys\nfrom pathlib import Path\n'
                    'Path(os.environ["TRACE"]).write_text(" ".join(sys.argv[1:]))\n'
                    'raise SystemExit(2)\n')
                result = self.run_cli(cli, '-o', '-f', str(self.config))
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                expected = '' if kind == 'production' else '--development'
                self.assertEqual(self.trace.read_text(), expected)

    def test_snapshot_save_passes_actual_cli_path(self):
        """Snapshot validation receives the actual installed CLI, not libexec."""
        for kind in ('source', 'poc', 'production'):
            with self.subTest(kind=kind):
                cli, private = self.make_layout(kind)
                (private / 'joetoo_kwin_persistence.py').write_text(
                    'import os, sys\nfrom pathlib import Path\n'
                    'assert sys.argv[1] == "--save"\n'
                    'Path(os.environ["TRACE"]).write_text(sys.argv[2])\n'
                    'print(\'{"snapshot":"fixture"}\')\n')
                # -S is read-only to the compositor and does not run the build gate.
                result = self.run_cli(cli, '-S')
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(self.trace.read_text(), str(cli))

    def test_installed_production_sftp_restore_intent(self):
        """Validate SFTP persistence imports using only the installed modules."""
        _, private = self.make_layout('production')
        program = """
import sys
sys.path.insert(0, sys.argv[1])
from joetoo_kwin_persistence import SETTING_NAMES, intent
settings = dict.fromkeys(SETTING_NAMES, '1000')
settings.update(rdp_windowing_backend='auto', rdp_x11_renderer='auto',
                rdp_security_protocol='nla', rdp_certificate_policy='strict',
                RDP_SMART_SIZING='0', SFTP_ADVISORY_ENABLED='0')
request = dict(desktop=2, slot=1, program='dolphin', mode='sftp',
               target='sftp://joe@example.org/home/joe/', layer='under',
               settings=settings)
assert intent(request)['target'] == request['target']
"""
        result = subprocess.run(['python3', '-I', '-B', '-c', program, str(private)],
                                cwd=self.folder, env=self.env, capture_output=True,
                                text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cli_symlink_resolves_to_actual_installation(self):
        """A CLI symlink does not change which installation owns its helpers."""
        cli, _ = self.make_layout('production')
        link = self.folder / 'joetoo-kwin-link'
        link.symlink_to(cli)
        result = self.run_cli(link, '-c', '-f', str(self.config))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
