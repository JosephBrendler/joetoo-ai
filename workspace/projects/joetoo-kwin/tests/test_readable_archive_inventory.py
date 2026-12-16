#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the read-only inventory CLI using disposable state directories."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / 'tools/readable_archive_inventory.py'


class ArchiveInventoryTests(unittest.TestCase):
    """Test selection, formatting and failure without touching a live archive."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.env = dict(os.environ, HOME=str(self.home), XDG_STATE_HOME='')
        self.root = self.home / '.local/state/joetoo-kwin/runtime-transitions'
        self.root.mkdir(parents=True)
        self.entries = [{'backup': 'input-00', 'mode': 0o755,
                         'original': '/home/test user/.local/bin/joetoo-kwin'}]
        self.expected = 'input-00  0755  /home/test user/.local/bin/joetoo-kwin\n'

    def create(self, name, mtime, entries=None, root=None):
        """Create a transition with a controlled timestamp and manifest."""
        path = (self.root if root is None else root) / name
        path.mkdir(parents=True)
        manifest = path / 'inputs.json'
        manifest.write_text(json.dumps(self.entries if entries is None else entries),
                            encoding='utf-8')
        os.utime(path, ns=(mtime, mtime))
        return manifest

    def run_tool(self, *args):
        """Invoke the actual CLI with an isolated HOME and captured streams."""
        return subprocess.run([sys.executable, '-B', str(TOOL), *map(str, args)],
                              env=self.env, capture_output=True, text=True,
                              timeout=10, check=False)

    def assert_success(self, result, manifest, expected=None):
        """Verify exact inventory output and independently reported source."""
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, self.expected if expected is None else expected)
        self.assertEqual(result.stderr, f'Archive manifest: {manifest}\n')

    def test_default_uses_mtime_not_name(self):
        self.create('transition-z', 1_000_000_000, [])
        latest = self.create('transition-a', 2_000_000_000)
        self.assert_success(self.run_tool(), latest)

    def test_tie_is_deterministic(self):
        self.create('transition-a', 1_000_000_000, [])
        latest = self.create('transition-z', 1_000_000_000)
        self.assert_success(self.run_tool(), latest)

    def test_explicit_directory_and_file(self):
        old = self.create('transition-old', 1_000_000_000)
        self.create('transition-new', 2_000_000_000, [])
        before = old.read_bytes(), old.stat().st_mtime_ns, old.stat().st_mode
        for path in (old.parent, old):
            with self.subTest(path=path):
                self.assert_success(self.run_tool(path), old)
        self.assertEqual((old.read_bytes(), old.stat().st_mtime_ns, old.stat().st_mode), before)

    def test_xdg_override(self):
        self.create('transition-home', 3_000_000_000, [])
        state = self.home / 'alternate state'
        self.env['XDG_STATE_HOME'] = str(state)
        manifest = self.create('transition-xdg', 1_000_000_000,
                               root=state / 'joetoo-kwin/runtime-transitions')
        self.assert_success(self.run_tool(), manifest)

    def test_relative_xdg_refused(self):
        self.env['XDG_STATE_HOME'] = 'relative'
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn('must be absolute', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_ignore_non_directories_and_symlinks(self):
        manifest = self.create('transition-real', 1_000_000_000)
        (self.root / 'transition-file').touch()
        (self.root / 'transition-link').symlink_to(manifest.parent, target_is_directory=True)
        self.assert_success(self.run_tool(), manifest)

    def test_empty_archive_list(self):
        manifest = self.create('transition-empty', 1_000_000_000, [])
        self.assert_success(self.run_tool(), manifest, '')

    def test_no_transitions(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn('no transition directories', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_newest_incomplete_does_not_fall_back(self):
        self.create('transition-old', 1_000_000_000)
        new = self.root / 'transition-new'
        new.mkdir()
        os.utime(new, ns=(2_000_000_000, 2_000_000_000))
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn(str(new / 'inputs.json'), result.stderr)
        self.assertEqual(result.stdout, '')

    def test_malformed_manifest_rejects_before_output(self):
        manifest = self.create('transition-malformed', 1_000_000_000)
        invalid = [b'{', b'\xff', b'{}', b'[null]',
                   json.dumps(self.entries + [{'backup': 'input-01', 'mode': True,
                                               'original': '/a'}]).encode(),
                   b'[{"backup":"x","mode":-1,"original":"/a"}]',
                   b'[{"backup":"x","mode":4096,"original":"/a"}]',
                   b'[{"backup":"x","original":"/a"}]']
        for content in invalid:
            with self.subTest(content=content):
                manifest.write_bytes(content)
                result = self.run_tool(manifest)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')
                self.assertIn('Archive inventory:', result.stderr)
                self.assertNotIn('Traceback', result.stderr)


if __name__ == '__main__':
    unittest.main()
