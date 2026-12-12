# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless checks of the real broker policy parser and CLI cadence function."""
import ast
import os
from pathlib import Path
import re
import subprocess
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class TimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tree = ast.parse((ROOT / 'libexec/joetoo-kwind').read_text())
        # Compile the actual policy declarations/function only; never start D-Bus.
        nodes = [n for n in tree.body if (
            isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and
                t.id.startswith('CORRELATION_SETTLE_') for t in n.targets)) or (
            isinstance(n, ast.FunctionDef) and n.name == 'correlation_settle_seconds')]
        assert len(nodes) == 4
        ns = {'os': os, 're': re}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), '<policy>', 'exec'), ns)
        cls.parse = staticmethod(ns['correlation_settle_seconds'])
        cls.cli = (ROOT / 'joetoo-kwin').read_text()

    def test_default_and_bounds(self):
        name = 'JOETOO_KWIND_CORRELATION_SETTLE_MS'
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.parse(), 0.5)
        for raw in ('100', '250', '500', '2000'):
            with self.subTest(raw=raw), patch.dict(os.environ, {name: raw}):
                self.assertEqual(self.parse(), int(raw) / 1000)

    def test_malformed_and_out_of_bounds(self):
        for raw in ('', '0', '99', '2001', '9999', '10000', '0250', '+250',
                    '250.0', ' 250', '250\n', '2*100', '٢٥٠'):
            with self.subTest(raw=raw), patch.dict(os.environ, {
                    'JOETOO_KWIND_CORRELATION_SETTLE_MS': raw}):
                with self.assertRaises(ValueError):
                    self.parse()

    def cadence(self, placement, registration):
        start = self.cli.index('configure_generic_polling()')
        end = self.cli.index('\n}\n', start) + 2
        defaults = '\n'.join(line for line in self.cli.splitlines() if re.match(
            r'^(placement_poll_budget_ms|launch_placement_poll_budget_ms|managed_registration_poll_budget_ms)=', line))
        script = defaults + '\n' + self.cli[start:end] + '\n' + r'''
bad_args() { printf '%s\n' "$1" >&2; }
placement_poll_interval_ms=$1
managed_registration_poll_interval_ms=$2
configure_generic_polling || exit $?
printf '%s\n' "$placement_poll_attempts $launch_placement_poll_attempts $managed_registration_poll_attempts $placement_poll_interval_s $managed_registration_poll_interval_s"
'''
        return subprocess.run(['bash', '-c', script, '_', placement, registration],
                              capture_output=True, text=True, check=False)

    def test_exact_sleep_budgets(self):
        for p, r, expected in [('100', '100', '50 150 150 0.100 0.100'),
                               ('50', '50', '100 300 300 0.050 0.050'),
                               ('10', '250', '500 1500 60 0.010 0.250')]:
            with self.subTest(p=p, r=r):
                result = self.cadence(p, r)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected)

    def test_invalid_cadence(self):
        for p, r in [('0', '50'), ('9', '50'), ('251', '50'), ('33', '50'),
                     ('50', '33'), ('050', '50'), ('50', ''), ('1+49', '50')]:
            with self.subTest(p=p, r=r):
                self.assertEqual(self.cadence(p, r).returncode, 2)


if __name__ == '__main__':
    unittest.main()
