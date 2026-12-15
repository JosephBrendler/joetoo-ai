# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""M05 resource probe and advisory tests; no live KWin or sysctl writes."""
import ctypes
import errno
import importlib.util
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / 'libexec/joetoo_kwin_launch_resources.py'
LAUNCH = ROOT / 'libexec/joetoo-kwin-launch-functions'
SPEC = importlib.util.spec_from_file_location('m05_resources', HELPER)
resources = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(resources)


class ProbeTests(unittest.TestCase):
    def probe(self, result, failure=0):
        init = Mock(return_value=result)
        with patch.object(ctypes, 'CDLL', return_value=Mock(inotify_init1=init)), \
                patch.object(ctypes, 'get_errno', return_value=failure):
            response = resources.inotify_probe()
        init.assert_called_once_with(os.O_CLOEXEC)
        self.assertEqual(init.argtypes, [ctypes.c_int])
        self.assertIs(init.restype, ctypes.c_int)
        return response

    def test_success_closes_descriptor_even_zero(self):
        for descriptor in (0, 37):
            with self.subTest(descriptor=descriptor), patch.object(resources.os, 'close') as close:
                self.assertEqual(self.probe(descriptor), {'state': 'available', 'warning': None})
                close.assert_called_once_with(descriptor)

    def test_probe_close_error_not_retried(self):
        with patch.object(resources.os, 'close', side_effect=OSError(errno.EINTR, 'test')) as close:
            self.assertEqual(self.probe(37)['state'], 'unavailable')
        close.assert_called_once_with(37)

    def test_emfile_with_fd_headroom_and_valid_limit(self):
        with patch.object(resource, 'getrlimit', return_value=(1024, 4096)), \
                patch.object(resources.os, 'open', return_value=31) as opened, \
                patch.object(resources.os, 'close') as close, \
                patch.object(resources, 'inotify_limit', return_value=128):
            response = self.probe(-1, errno.EMFILE)
        opened.assert_called_once_with('/dev/null', os.O_RDONLY | os.O_CLOEXEC)
        close.assert_called_once_with(31)
        self.assertEqual(response['state'], 'instance-limit')
        self.assertEqual(response['current_limit'], 128)
        self.assertEqual(response['suggested_limit'], 256)
        for fragment in ('=[128]', 'sysctl -w fs.inotify.max_user_instances=256',
                         'temporary', '/etc/sysctl.conf', '/etc/sysctl.d/', 'Launch continues'):
            self.assertIn(fragment, response['warning'])

    def test_process_fd_exhaustion_has_no_inotify_sysctl_recommendation(self):
        with patch.object(resource, 'getrlimit', return_value=(32, 64)), \
                patch.object(resources.os, 'open', side_effect=OSError(errno.EMFILE, 'test')), \
                patch.object(resources, 'inotify_limit') as limit:
            response = self.probe(-1, errno.EMFILE)
        limit.assert_not_called()
        self.assertEqual(response['state'], 'process-fd-limit')
        self.assertIn('soft=[32]', response['warning'])
        self.assertNotIn('sysctl -w', response['warning'])

    def test_ambiguous_fd_probe_has_no_recommendation(self):
        with patch.object(resource, 'getrlimit', return_value=(32, 64)), \
                patch.object(resources.os, 'open', side_effect=OSError(errno.EACCES, 'test')), \
                patch.object(resources, 'inotify_limit') as limit:
            response = self.probe(-1, errno.EMFILE)
        self.assertEqual(response['state'], 'ambiguous')
        self.assertNotIn('sysctl -w', response['warning'])
        limit.assert_not_called()

    def test_missing_rlimit_and_fd_close_failure_are_ambiguous(self):
        with patch.object(resource, 'getrlimit', side_effect=ValueError):
            self.assertEqual(self.probe(-1, errno.EMFILE)['state'], 'ambiguous')
        with patch.object(resource, 'getrlimit', return_value=(1024, 4096)), \
                patch.object(resources.os, 'open', return_value=31), \
                patch.object(resources.os, 'close', side_effect=OSError(errno.EINTR, 'test')) as close:
            self.assertEqual(self.probe(-1, errno.EMFILE)['state'], 'ambiguous')
        close.assert_called_once_with(31)

    def test_other_errno_does_not_check_or_recommend_instance_limit(self):
        for code, expected in ((errno.ENFILE, 'system-fd-limit'), (errno.ENOMEM, 'memory'),
                               (errno.ENOSYS, 'unavailable'), (errno.EPERM, 'unavailable')):
            with self.subTest(code=code), patch.object(resources, 'inotify_emfile') as emfile:
                response = self.probe(-1, code)
                self.assertEqual(response['state'], expected)
                self.assertNotIn('sysctl -w', response['warning'])
                emfile.assert_not_called()

    def test_missing_libc_or_symbol(self):
        for error in (OSError, AttributeError):
            with self.subTest(error=error), patch.object(ctypes, 'CDLL', side_effect=error):
                self.assertEqual(resources.inotify_probe()['state'], 'unavailable')

    def test_missing_optional_imports_are_advisory_only(self):
        with patch.dict(sys.modules, {'ctypes': None}):
            self.assertEqual(resources.inotify_probe()['state'], 'unavailable')
        with patch.dict(sys.modules, {'resource': None}):
            self.assertEqual(resources.inotify_emfile()['state'], 'ambiguous')

    def test_limit_validation(self):
        for text, expected in [('128\n', 128), ('0', 0), ('2147483647', 2147483647),
                               ('2147483648', None), ('-1', None), ('12a', None),
                               ('', None), ('١٢', None), ('1' * 100, None)]:
            with self.subTest(text=text), patch.object(resources, 'INOTIFY_LIMIT_PATH') as path:
                path.read_text.return_value = text
                self.assertEqual(resources.inotify_limit(), expected)
        with patch.object(resources, 'INOTIFY_LIMIT_PATH') as path:
            path.read_text.side_effect = OSError(errno.EACCES, 'test')
            self.assertIsNone(resources.inotify_limit())

    def test_suggestion_bound_and_unknown_limit(self):
        for limit, suggestion in [(1, 2), (512, 1024), (2**30, 2**31 - 1),
                                  (2**31 - 1, None), (0, None), (None, None)]:
            with self.subTest(limit=limit), patch.object(resources, 'inotify_limit', return_value=limit):
                response = resources.inotify_instance_advisory()
                self.assertEqual(response['current_limit'], limit)
                self.assertEqual(response['suggested_limit'], suggestion)
                self.assertEqual('sysctl -w' in response['warning'], suggestion is not None)

    def test_cli_json_dispatch_needs_no_dbus(self):
        expected = {'state': 'available', 'warning': None}
        with patch.object(resources, 'inotify_probe', return_value=expected) as probe, \
                patch.object(resources.sys, 'argv', ['helper', 'inotify']), \
                patch('builtins.print') as output:
            self.assertEqual(resources.main(), 0)
        probe.assert_called_once_with()
        self.assertEqual(json.loads(output.call_args.args[0]), expected)
        output.assert_called_once()


class AdvisoryTests(unittest.TestCase):
    def run_advisory(self, commands):
        script = r'''
set -euo pipefail
source "$1"
warn=4
_op_inotify_seen=()
exec 9</dev/null
launch_resource() {
    [[ $1 == inotify ]] || return 9
    if [[ -e /proc/self/fd/9 ]]; then return 8; fi
    printf '%s\n' "$PROBE_JSON"
    return "${PROBE_RC:-0}"
}
j_msg() {
    printf '%s|%s|%s\n' "$1" "$2" "$3"
    return "${MSG_RC:-0}"
}
''' + commands
        result = subprocess.run(['bash', '-c', script, 'test', str(LAUNCH)],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stderr, '')
        return result.stdout.splitlines()

    def test_healthy_silent_and_deduplicate_distinct_warnings(self):
        output = self.run_advisory(r'''
PROBE_JSON='{"state":"available","warning":null}'
inotify_launch_advisory
PROBE_JSON='{"state":"instance-limit","warning":"capacity 128"}'
inotify_launch_advisory
inotify_launch_advisory
PROBE_JSON='{"state":"instance-limit","warning":"capacity 256"}'
inotify_launch_advisory
PROBE_JSON='{"state":"available","warning":null}'
inotify_launch_advisory
PROBE_JSON='{"state":"instance-limit","warning":"capacity 128"}'
inotify_launch_advisory
''')
        self.assertEqual(output, ['-4|-p|capacity 128', '-4|-p|capacity 256'])

    def test_invalid_or_failed_helper_and_reporting_are_fail_open(self):
        output = self.run_advisory(r'''
MSG_RC=1
PROBE_JSON='not JSON'
inotify_launch_advisory
PROBE_JSON='{"state":"available","warning":null} {"state":"available","warning":null}'
inotify_launch_advisory
PROBE_JSON='{"state":"bogus","warning":"raw payload"}'
inotify_launch_advisory
PROBE_JSON='{"state":"available","warning":null}'
PROBE_RC=1
inotify_launch_advisory
printf 'continued\n'
''')
        self.assertEqual(output, ['-4|-p|Inotify resource advisory unavailable. Launch continues.',
                                  'continued'])


if __name__ == '__main__':
    unittest.main()
