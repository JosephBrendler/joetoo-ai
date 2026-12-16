#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Packaged OpenRC user service and configuration template regression test.

No real OpenRC service is started, stopped, configured system-wide, or reloaded.
"""

from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TemplateTests(unittest.TestCase):
    def test_packaged_global_entry_point_and_user_override_contract(self):
        global_config = ROOT / "conf.d/joetoo-kwind"
        user_config = ROOT / "user-conf.d/joetoo-kwind"
        service = ROOT / "user-init.d/joetoo-kwind"
        self.assertIn('JOETOO_KWIND_EXEC="/usr/libexec/joetoo-kwin/joetoo-kwind"', global_config.read_text())
        self.assertIn('[ -r /etc/user/conf.d/joetoo-kwind ]', global_config.read_text())
        self.assertIn('. /etc/user/conf.d/joetoo-kwind', global_config.read_text())
        self.assertIn('. /etc/conf.d/joetoo-kwind', service.read_text())
        self.assertNotIn('. /etc/conf.d/joetoo-kwind', user_config.read_text())
        subprocess.run(["sh", "-n", str(global_config)], check=True)
        subprocess.run(["sh", "-n", str(user_config)], check=True)



if __name__ == '__main__':
    unittest.main()
