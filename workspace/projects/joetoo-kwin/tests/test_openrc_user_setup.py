#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Current OpenRC user configuration and packaged template regression tests.

No real OpenRC service is started, stopped, configured system-wide, or reloaded.
"""

import importlib.machinery
import importlib.util
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONFIG_TOOL = ROOT / "tools" / "joetoo-kwind-configure-openrc-user"


def load_config():
    loader = importlib.machinery.SourceFileLoader("joetoo_user_rc_config", str(CONFIG_TOOL))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class ConfigurationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config()

    def test_literal_openrc_assignment_from_empty(self):
        updated, names = self.config.parse_and_update("")
        self.assertEqual(updated, 'rc_env_allow="DBUS_SESSION_BUS_ADDRESS JOETOO_KWIND_EXEC DISPLAY XAUTHORITY"\n')
        self.assertEqual(names, ["DBUS_SESSION_BUS_ADDRESS", "JOETOO_KWIND_EXEC", "DISPLAY", "XAUTHORITY"])
        self.assertEqual(self.config.parse_and_update(updated)[0], updated)
        self.assertNotIn("case ", updated)

    def test_preserve_existing_literal_allowlist_and_unrelated_settings(self):
        original = 'rc_some_setting="yes"\nrc_env_allow="FOO DBUS_SESSION_BUS_ADDRESS"\n'
        updated, names = self.config.parse_and_update(original)
        self.assertEqual(updated, 'rc_some_setting="yes"\nrc_env_allow="FOO DBUS_SESSION_BUS_ADDRESS JOETOO_KWIND_EXEC DISPLAY XAUTHORITY"\n')
        self.assertEqual(names, ["FOO", "DBUS_SESSION_BUS_ADDRESS", "JOETOO_KWIND_EXEC", "DISPLAY", "XAUTHORITY"])
        self.assertEqual(self.config.parse_and_update(updated)[0], updated)

    def test_migrate_exact_broken_legacy_case_block(self):
        original = '''# BEGIN joetoo-kwind Step 1.2a environment
# Extend, never replace, other services' rc_env_allow entries.
case " ${rc_env_allow:-} " in
    *" DBUS_SESSION_BUS_ADDRESS "*) ;;
    *) rc_env_allow="${rc_env_allow:+${rc_env_allow} }DBUS_SESSION_BUS_ADDRESS" ;;
esac
case " ${rc_env_allow:-} " in
    *" JOETOO_KWIND_EXEC "*) ;;
    *) rc_env_allow="${rc_env_allow:+${rc_env_allow} }JOETOO_KWIND_EXEC" ;;
esac
# END joetoo-kwind Step 1.2a environment
'''
        updated, _ = self.config.parse_and_update(original)
        self.assertEqual(updated.strip(), 'rc_env_allow="DBUS_SESSION_BUS_ADDRESS JOETOO_KWIND_EXEC DISPLAY XAUTHORITY"')

    def test_reject_unknown_or_partial_managed_block(self):
        with self.assertRaises(self.config.ConfigurationError):
            self.config.parse_and_update("# BEGIN joetoo-kwind Step 1.2a environment\n")
        with self.assertRaises(self.config.ConfigurationError):
            self.config.parse_and_update('rc_env_allow="${OTHER} DBUS_SESSION_BUS_ADDRESS"\n')
        with self.assertRaises(self.config.ConfigurationError):
            self.config.parse_and_update('rc_env_allow="FOO"\nrc_env_allow="BAR"\n')

    def test_literal_assignment_not_shell_case_execution(self):
        literal, _ = self.config.parse_and_update('rc_env_allow="FOO"\n')
        assignment = [s for s in literal.splitlines() if s.startswith("rc_env_allow=")]
        self.assertEqual(len(assignment), 1)
        self.assertRegex(assignment[0], r'^rc_env_allow="[A-Z_ ]+"$')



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
