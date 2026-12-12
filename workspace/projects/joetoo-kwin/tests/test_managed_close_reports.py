# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Large broker reports through the actual frontend; no live D-Bus or closes."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'libexec'))
import joetoo_kwin_managed_close as mc


class ManagedCloseReportTests(unittest.TestCase):
    @staticmethod
    def reports(count, *, partial=False):
        """Build realistic reports using the actual broker report serializer."""
        targets = [dict(managed_id=f'win-{n:03d}',
                        window_uuid=f'00000000-0000-4000-8000-{n:012x}',
                        request_id=f'{n:032x}', desktop=(n-1)//4+1,
                        slot=(n-1)%4+1, backend='x11' if n % 3 == 0 else 'wayland',
                        state='queued', action='close', retired=False)
                   for n in range(1, count+1)]
        job = dict(id='f'*32, state='prepared', targets=targets, excluded=[],
                   records=[types.SimpleNamespace(managed_id=t['managed_id'])
                            for t in targets], self_terminal='excluded')
        if partial:
            # A positively uncloseable native window must remain reserved.
            target = targets.pop()
            job['excluded'].append(dict(managed_id=target['managed_id'],
                                        presence='present', state='failed',
                                        retired=False, reason='native_not_closeable'))
        prepared = mc.CloseRuntime.report(None, job)
        job['state'] = 'running'
        targets[0]['state'] = 'waiting'
        running = mc.CloseRuntime.report(None, job)
        # Exercise more than one status reply, including a progressing sweep.
        targets[0].update(state='closed', retired=True, reason='verified')
        targets[1]['state'] = 'waiting'
        progressing = mc.CloseRuntime.report(None, job)
        for target in targets:
            target.update(state='closed', retired=True, reason='verified')
            if target['backend'] == 'x11':
                target.update(helper_exit_code=0, helper_exit_status='normal',
                              helper_receipt_ok=True)
        job.update(state='partial' if partial else 'succeeded',
                   reason='incomplete' if partial else 'verified')
        finished = mc.CloseRuntime.report(None, job)
        return prepared, running, progressing, finished

    @staticmethod
    def fake_bus(replies):
        """Replace transports/identity objects, not frontend or JSON decoding."""
        prepared, running, progressing, finished = replies
        api = Mock()
        api.PrepareManagedClose.return_value = prepared
        api.CommitManagedClose.return_value = running
        api.ManagedCloseStatus.side_effect = [progressing, finished]
        daemon = Mock()
        daemon.GetNameOwner.return_value = ':1.42'
        daemon.GetConnectionCredentials.return_value = {'test': 'synthetic'}
        bus = Mock()

        def get_object(name, path, **_kwargs):
            if (name, path) == ('org.freedesktop.DBus', '/org/freedesktop/DBus'):
                return daemon
            if (name, path) == (':1.42', '/org/joetoo/KWinBridge'):
                return api
            raise AssertionError('frontend must use pinned broker owner')

        bus.get_object.side_effect = get_object
        identity = Mock()
        identity.alive.return_value = True
        poller = Mock()
        poller.poll.return_value = []
        dbus = types.ModuleType('dbus')
        dbus.SessionBus = Mock(return_value=bus)
        dbus.Interface = lambda proxy, _iface: proxy
        mainloop = types.ModuleType('dbus.mainloop')
        glib = types.ModuleType('dbus.mainloop.glib')
        glib.DBusGMainLoop = Mock()
        caller = types.ModuleType('joetoo_kwin_rdp_launch')
        caller.CallerIdentity = Mock(return_value=identity)
        modules = {'dbus': dbus, 'dbus.mainloop': mainloop,
                   'dbus.mainloop.glib': glib, 'joetoo_kwin_rdp_launch': caller}
        return modules, api, bus, identity, poller

    def run_frontend(self, replies, confirmation='CONFIRM\n', error=None):
        modules, api, bus, identity, poller = self.fake_bus(replies)
        output = io.StringIO()
        # Temporary file supplies a real descriptor for select.poll.register;
        # the poller is mocked so EOF/HUP timing cannot affect this test.
        with tempfile.TemporaryFile(mode='w+t') as stdin:
            stdin.write(confirmation)
            stdin.seek(0)
            with patch.dict(sys.modules, modules), patch.object(sys, 'stdin', stdin), \
                    patch.object(mc.select, 'poll', return_value=poller), \
                    patch.object(mc.time, 'sleep'), redirect_stdout(output):
                if error is None:
                    result = mc.frontend('all', '', {})
                else:
                    with self.assertRaisesRegex(ValueError, error):
                        mc.frontend('all', '', {})
                    result = None
        bus.close.assert_called_once_with()
        identity.close.assert_called_once_with()
        api.PrepareManagedClose.assert_called_once()
        self.assertEqual(json.loads(api.PrepareManagedClose.call_args.args[0])['scope'], 'all')
        return result, [json.loads(line) for line in output.getvalue().splitlines()], api

    def test_large_reports_cross_all_frontend_responses(self):
        # Reproduces the 58-record failure, and exercises the supported
        # 512-record durable-arrangement scale with terminal diagnostics.
        for count in (58, 512):
            with self.subTest(count=count):
                replies = self.reports(count)
                self.assertTrue(all(len(raw) > 8192 for raw in replies))
                rc, printed, api = self.run_frontend(replies)
                self.assertEqual(rc, 0)
                self.assertEqual(printed, [json.loads(replies[0]), json.loads(replies[-1])])
                self.assertEqual(len(printed[-1]['targets']), count)
                self.assertFalse(printed[-1]['registration_retained'])
                self.assertTrue(all(t['retired'] for t in printed[-1]['targets']))
                api.CommitManagedClose.assert_called_once_with('f'*32, timeout=3.0)
                self.assertEqual(api.ManagedCloseStatus.call_count, 2)

    def test_large_preview_decline_never_commits(self):
        replies = self.reports(58)
        rc, printed, api = self.run_frontend(replies, confirmation='')
        self.assertEqual(rc, 1)
        self.assertEqual(printed, [json.loads(replies[0])])
        api.CommitManagedClose.assert_not_called()
        api.ManagedCloseStatus.assert_not_called()

    def test_large_partial_result_preserves_exclusion_and_nonzero_status(self):
        replies = self.reports(58, partial=True)
        rc, printed, api = self.run_frontend(replies)
        self.assertEqual(rc, 1)
        self.assertTrue(printed[-1]['reservations_retained'])
        self.assertEqual(len(printed[-1]['targets']), 57)
        self.assertEqual(printed[-1]['excluded'][0]['managed_id'], 'win-058')
        api.CommitManagedClose.assert_called_once()
        self.assertEqual(api.ManagedCloseStatus.call_count, 2)

    def test_small_bound_unchanged_and_large_bound_finite(self):
        self.assertEqual(mc.CLOSE_MESSAGE_MAX_CHARS, 8192)
        self.assertEqual(mc.CLOSE_REPORT_MAX_CHARS, 1024*1024)
        for bound, kwargs in ((8192, {}), (1024*1024, {'max_chars': 1024*1024})):
            with self.subTest(bound=bound):
                raw = '"' + 'x'*(bound-2) + '"'
                self.assertEqual(len(mc.payload(raw, **kwargs)), bound-2)
                with self.assertRaisesRegex(ValueError, 'invalid close payload'):
                    mc.payload(raw + ' ', **kwargs)
                with self.assertRaisesRegex(ValueError, 'duplicate field'):
                    mc.payload('{"nested":{"key":1,"key":2}}', **kwargs)
                with self.assertRaisesRegex(ValueError, 'invalid close payload'):
                    mc.payload(b'{}', **kwargs)
        # The small decoder remains incapable of accepting an aggregate report.
        with self.assertRaisesRegex(ValueError, 'invalid close payload'):
            mc.payload(self.reports(58)[0])

    def test_oversized_or_duplicate_large_preview_never_commits(self):
        reports = self.reports(58)
        oversized = reports[0] + ' '*(1024*1024 - len(reports[0]) + 1)
        duplicate = reports[0].replace('"protocol": 1', '"protocol": 1, "protocol": 1', 1)
        for raw, reason in ((oversized, 'invalid close payload'), (duplicate, 'duplicate field')):
            with self.subTest(reason=reason):
                _, printed, api = self.run_frontend((raw, *reports[1:]), error=reason)
                self.assertEqual(printed, [])
                api.CommitManagedClose.assert_not_called()
                api.ManagedCloseStatus.assert_not_called()

    def test_duplicate_large_status_does_not_recommit_or_report_success(self):
        reports = self.reports(58)
        duplicate = reports[-1].replace('"protocol": 1', '"protocol": 1, "protocol": 1', 1)
        _, printed, api = self.run_frontend((*reports[:3], duplicate), error='duplicate field')
        self.assertEqual(printed, [json.loads(reports[0])])
        api.CommitManagedClose.assert_called_once()
        self.assertEqual(api.ManagedCloseStatus.call_count, 2)


if __name__ == '__main__':
    unittest.main()
