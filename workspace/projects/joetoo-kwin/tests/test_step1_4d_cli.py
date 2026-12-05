#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Version 1 retires historical CLI probes; normal launch tests remain separate."""
import re
import unittest
from pathlib import Path

from test_step1_5a_plan import PlannerHarness

CLIENT = Path(__file__).resolve().parents[1] / 'joetoo-kwin'


class RetiredProbeTests(PlannerHarness, unittest.TestCase):
    def test_legacy_single_probe_rejected_before_bus_or_launch(self):
        self.run_cli('test-launch', 'konsole', '1', '10', '10', '800', '600',
                     '--', 'konsole', expected=2)

    def test_legacy_multi_probe_rejected_before_bus_or_launch(self):
        self.run_cli('test-multi-launch', expected=2)

    def test_production_launch_and_help_no_longer_expose_probes(self):
        source = CLIENT.read_text()
        for removed in ('launch_one_window()', 'test_multi_launch()', 'PY_LIST_MANAGED'):
            self.assertNotIn(removed, source)
        self.assertIn('launch_managed_window()', source)
        self.assertIn('        open_plan "$@" ;;', source)
        output = self.run_cli('-h')
        self.assertNotIn('test-launch', output)
        self.assertNotIn('test-multi-launch', output)
        self.assertIn('4|konsole|ssh|user@host|panel', output)
        self.assertIn('trustworthy, valid Bash', output)
        self.assertIn('substituting spaces for pipes', output)
        # Joetoo's fixture strips presentation colors; all dotted colon
        # delimiters must still occupy one visible column.
        columns = {match.start() + len(match.group()) - 1
                   for line in output.splitlines()
                   if (match := re.search(r'\.{2,}:', line))}
        self.assertEqual(len(columns), 1, output)
        self.assertIn('Notes and safety --', output)
