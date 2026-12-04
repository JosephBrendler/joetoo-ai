# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact primitive types and isolated sibling import contracts."""
import enum
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

LIB = Path(__file__).resolve().parents[1] / 'libexec'
with patch.object(sys, 'path', [str(LIB), *sys.path]):
    from joetoo_python import is_exact_int


class DerivedInt(int):
    """An int subclass with different numerical behavior."""

    def __neg__(self):
        raise AssertionError('a strict type predicate must not negate this value')


class Number(enum.IntEnum):
    ONE = 1


class PretendInt:
    @property
    def __class__(self):
        return int


class ExactIntTests(unittest.TestCase):
    def test_ordinary_integers(self):
        for value in (-42, 0, 1, 42, 10 ** 200):
            with self.subTest(value=value):
                self.assertIs(is_exact_int(value), True)

    def test_non_exact_integers(self):
        for value in (True, False, 42.0, '42', None, Number.ONE,
                      DerivedInt(42), PretendInt(), b'42', [], {}):
            with self.subTest(actual_type=type(value)):
                self.assertIs(is_exact_int(value), False)

    def test_parity_with_original_predicate(self):
        for value in (0, -1, 42, False, True, 1.0, '1', None, Number.ONE,
                      DerivedInt(1), PretendInt(), object()):
            self.assertIs(is_exact_int(value), type(value) is int)

    def test_standalone_import(self):
        # An isolated interpreter receives only this module's directory;
        # it does not need the KWin broker, D-Bus or another Joetoo module.
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'joetoo_python.py').write_bytes((LIB / 'joetoo_python.py').read_bytes())
            program = ('import sys; from pathlib import Path; '
                       'sys.path.insert(0, sys.argv[1]); '
                       'import joetoo_python as j; '
                       'assert Path(j.__file__).parent == Path(sys.argv[1]); '
                       'assert j.is_exact_int(42) and not j.is_exact_int(True)')
            result = subprocess.run([sys.executable, '-I', '-S', '-c', program, tmp],
                                    cwd=tmp, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
