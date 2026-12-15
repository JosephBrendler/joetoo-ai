#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional move intent and exact-UUID verification with fake IPC imports."""
import copy
import json
import unittest
from unittest.mock import patch
from test_step1_3a import load_broker_without_real_dbus, observation, WINDOW_ID

SOURCE = 'move-resident'
OTHER = 'd848c4c9-64ed-48bf-b083-40230314d5ac'


class OptionalBrokerTests(unittest.TestCase):
    def setUp(self):
        self.module = load_broker_without_real_dbus()
        self.broker = self.module.Broker(object())
        self.now = 100
        clock = patch.object(self.module.time, 'monotonic', side_effect=lambda: self.now)
        clock.start(); self.addCleanup(clock.stop)
        self.window = json.loads(observation(desktops=[1]))['window']
        self.revision = 0
        self.sync()

    def sync(self, protocol=1, source=SOURCE):
        self.revision += 1
        self.broker.SyncInventory(json.dumps({'source': source, 'revision': self.revision,
            'windows': [self.window], 'move_protocol': protocol}))

    def arm(self, values=(2, 0, 0, 0, 0, False, True, True)):
        rid = self.broker.SubmitMove(*values)
        self.assertEqual(self.broker.Take(), '')
        request = json.loads(self.broker.TakeMove(SOURCE, WINDOW_ID))
        self.assertEqual(request['id'], rid)
        return rid

    def details(self):
        r = self.broker.request
        captured = {key: copy.deepcopy(self.window[key]) for key in ('geometry', 'desktops', 'on_all_desktops')}
        resolved = copy.deepcopy(captured)
        if not r['preserve_desktop']:
            resolved.update(desktops=[r['desktop']], on_all_desktops=False)
        for key in ('x', 'y', 'width', 'height'):
            flag = 'preserve_position' if key in ('x', 'y') else 'preserve_size'
            if not r[flag]: resolved['geometry'][key] = r[key]
        return {'window_uuid': WINDOW_ID, 'source': SOURCE, 'before': 'test frame',
                'tiled': False, 'fullscreen': False, 'captured': captured, 'resolved': resolved}

    def test_all_independent_flag_combinations(self):
        import itertools
        for pd, pp, ps in itertools.product((False, True), repeat=3):
            with self.subTest(flags=(pd, pp, ps)):
                self.broker.request = None
                self.window.update(desktops=[1, 2] if pd else [1], on_all_desktops=pd)
                self.sync()
                rid = self.arm((0 if pd else 2, 0 if pp else -40, 0 if pp else -50,
                                0 if ps else 800, 0 if ps else 900, pd, pp, ps))
                payload = self.details()
                self.broker.Complete(rid, 'VERIFY', json.dumps(payload))
                self.window.update(payload['resolved'])
                self.sync()
                self.assertTrue(self.broker.Status(rid).startswith('OK'), self.broker.Status(rid))
                self.assertEqual(len(self.broker.registry.managed_windows), 0)

    def test_wrong_uuid_and_changed_explicit_or_preserved_values_rejected(self):
        rid = self.arm()
        for change in ('uuid', 'explicit', 'preserved', 'nan', 'source', 'membership'):
            value = self.details()
            if change == 'uuid': value['window_uuid'] = OTHER
            if change == 'explicit': value['resolved']['desktops'] = [1]
            if change == 'preserved': value['resolved']['geometry']['width'] += 1
            if change == 'nan': value['captured']['geometry']['width'] = float('nan')
            if change == 'source': value['source'] = 'stale'
            if change == 'membership': value['captured']['desktops'] = [0]
            with self.subTest(change=change), self.assertRaises(self.module.dbus.DBusException):
                self.broker.Complete(rid, 'VERIFY', json.dumps(value))
        with self.assertRaises(self.module.dbus.DBusException):
            self.broker.Complete(rid, 'OK', 'unverified')

    def test_unrelated_uuid_cannot_complete_verification(self):
        rid = self.arm()
        value = self.details()
        self.broker.Complete(rid, 'VERIFY', json.dumps(value))
        self.window.update(value['resolved']); self.window['uuid'] = OTHER
        self.sync()
        self.assertEqual(self.broker.Status(rid), 'VERIFYING')
        self.now += 16
        self.assertTrue(self.broker.Status(rid).startswith('ERROR'))

    def test_stale_and_changed_source_requests(self):
        rid = self.broker.SubmitMove(2, 0, 0, 0, 0, False, True, True)
        self.now += 16
        self.assertEqual(self.broker.TakeMove(SOURCE, WINDOW_ID), '')
        self.assertTrue(self.broker.Status(rid).startswith('ERROR'))
        self.broker.request = None
        rid = self.arm()
        value = self.details()
        self.sync(source='replacement')
        with self.assertRaises(self.module.dbus.DBusException):
            self.broker.Complete(rid, 'VERIFY', json.dumps(value))

    def test_unsupported_resident_and_legacy_compatibility(self):
        self.sync(protocol=0)
        with self.assertRaises(self.module.dbus.DBusException):
            self.broker.SubmitMove(2, 0, 0, 0, 0, False, True, True)
        rid = self.broker.Submit(2, -5, -6, 800, 900)
        self.assertEqual(json.loads(self.broker.Take())['id'], rid)
        self.broker.Complete(rid, 'OK', 'legacy')
        with self.assertRaises(self.module.dbus.DBusException):
            self.broker.SubmitLaunch('konsole', 0, 0, 0, 0, 0)

    def test_placeholders_bounds_busy_and_duplicate_claim(self):
        for args in ((0, 0, 0, 0, 0, False, True, True),
                     (257, 0, 0, 0, 0, False, True, True),
                     (2, 1, 0, 0, 0, False, True, True),
                     (2, 0, 0, 1, 0, False, False, False)):
            with self.assertRaises(self.module.dbus.DBusException): self.broker.SubmitMove(*args)
        rid = self.arm()
        self.assertEqual(self.broker.TakeMove(SOURCE, OTHER), '')
        self.assertEqual(self.broker.request['placement_uuid'], WINDOW_ID)
        with self.assertRaises(self.module.dbus.DBusException): self.broker.Submit(1, 0, 0, 1, 1)
        with self.assertRaises(self.module.dbus.DBusException): self.broker.Complete('stale', 'ERROR', '')

    def test_delayed_success_and_fractional_preserved_frame(self):
        self.window['geometry'].update(x=-10.5, width=850.5)
        self.sync()
        rid = self.arm()
        value = self.details()
        self.broker.Complete(rid, 'VERIFY', json.dumps(value))
        self.assertEqual(self.broker.Status(rid), 'VERIFYING')
        self.window.update(value['resolved']); self.sync()
        self.assertTrue(self.broker.Status(rid).startswith('OK'))

    def test_missing_target_and_observer_replacement_fail_closed(self):
        rid = self.broker.SubmitMove(2, 0, 0, 0, 0, False, True, True)
        self.assertEqual(self.broker.TakeMove(SOURCE, OTHER), '')
        self.assertTrue(self.broker.Status(rid).startswith('ERROR'))
        self.broker.request = None
        rid = self.arm()
        self.broker.Complete(rid, 'VERIFY', json.dumps(self.details()))
        self.sync(source='new-observer')
        self.assertTrue(self.broker.Status(rid).startswith('ERROR'))

    def test_verified_membership_report_never_uses_placeholder(self):
        for desktops, sticky, expected in [([2], False, '[2]'),
                                           ([2, 1], False, '[1,2]'),
                                           ([], True, '[all desktops]')]:
            with self.subTest(desktops=desktops, sticky=sticky):
                self.broker.request = None
                self.window.update(desktops=desktops, on_all_desktops=sticky)
                self.sync()
                rid = self.arm((0, 19, 54, 816, 918, True, False, False))
                value = self.details()
                self.broker.Complete(rid, 'VERIFY', json.dumps(value))
                self.window.update(value['resolved']); self.sync()
                status = self.broker.Status(rid)
                self.assertTrue(status.startswith('OK'), status)
                self.assertIn('after=' + expected + ' ', status)
                self.assertNotIn('after=[0]', status)

    def verify_frame(self, expected, actual, *, success, desktops=None, sticky=None):
        # Start away from the requested rectangle so VERIFY must await evidence.
        self.broker.request = None
        self.window.update(desktops=[1], on_all_desktops=False,
                           geometry=dict(x=535, y=76, width=700, height=700))
        self.sync()
        rid = self.arm((0, *expected, True, False, False))
        value = self.details()
        self.broker.Complete(rid, 'VERIFY', json.dumps(value))
        self.assertEqual(self.broker.Status(rid), 'VERIFYING')
        self.window.update(value['resolved'])
        self.window['geometry'].update(actual)
        if desktops is not None:
            self.window['desktops'] = desktops
        if sticky is not None:
            self.window['on_all_desktops'] = sticky
        self.sync()
        status = self.broker.Status(rid)
        if success:
            self.assertTrue(status.startswith('OK '), status)
            # Report actual values, not normalized or requested geometry.
            frame = self.window['geometry']
            self.assertIn(f'({frame["x"]},{frame["y"]}) {frame["width"]}x{frame["height"]}', status)
        else:
            self.assertEqual(status, 'VERIFYING')
            self.now += 16
            terminal = self.broker.Status(rid)
            self.assertIn('ERROR placement confirmation timed out', terminal)
            self.window.update(desktops=[1], on_all_desktops=False,
                               geometry=dict(zip(('x', 'y', 'width', 'height'), expected)))
            self.sync()
            self.assertEqual(self.broker.Status(rid), terminal)

    def test_geometry_tolerance_is_inclusive_per_component(self):
        expected = (0, 0, 816, 918)
        for key, target in zip(('x', 'y', 'width', 'height'), expected):
            for delta in (0, .500000000001, -.500000000001,
                          .999999999999999, -.999999999999999, 1, -1, 1.0001, -1.0001):
                with self.subTest(key=key, delta=delta):
                    self.verify_frame(expected, {key: target + delta}, success=abs(delta) <= 1)

    def test_native_fractional_frames_and_genuine_displacement(self):
        for expected, actual in (
                ((19, 54, 816, 918), {'width': 816.0000000000002}),
                ((19, 54, 816, 993), {'height': 992.9999999999999}),
                ((911, 21, 854, 1015), {'width': 853.8333333333335, 'height': 1015.1666666666667}),
                ((38, 21, 854, 1015), {'width': 853.8333333333334, 'height': 1015.1666666666667})):
            with self.subTest(expected=expected, actual=actual):
                self.verify_frame(expected, actual, success=True)
        self.verify_frame((19, 54, 816, 918),
                          {'x': 921.7951127814015, 'y': 76.30364413909359}, success=False)
        self.verify_frame((19, 54, 816, 918), {'x': 20, 'width': 817.0001}, success=False)

    def test_tolerance_does_not_accept_wrong_membership_or_invalid_frame(self):
        expected = (19, 54, 816, 918)
        self.verify_frame(expected, {'x': 19.5}, success=False, desktops=[2])
        self.verify_frame(expected, {'x': 19.5}, success=False, sticky=True)
        for value in (float('nan'), float('inf'), float('-inf'), 10 ** 400):
            with self.subTest(value=value):
                self.verify_frame(expected, {'width': value}, success=False)
        self.verify_frame((19, 54, 1, 918), {'width': 0}, success=False)

    def test_legacy_verified_desktop_report_unchanged(self):
        rid = self.broker.Submit(2, 19, 54, 816, 918)
        self.broker.Take()
        self.broker.Complete(rid, 'VERIFY', json.dumps({
            'window_uuid': WINDOW_ID, 'before': '[1] old frame',
            'tiled': False, 'fullscreen': False}))
        self.window.update(desktops=[2], on_all_desktops=False)
        self.window['geometry'].update(x=19, y=54, width=816, height=918)
        self.sync()
        status = self.broker.Status(rid)
        self.assertTrue(status.startswith('OK move:'), status)
        self.assertIn('after=[2] (19,54) 816x918', status)
