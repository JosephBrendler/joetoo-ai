# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""P6 native startup and mission housekeeping, entirely headless."""
import contextlib
import io
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'libexec'))
import joetoo_kwin_rdp_launch as rdp
from test_step1_5a_plan import PlannerHarness


class NativeEffectTests(unittest.TestCase):
    """Execute the actual service helper with no OpenRC or live D-Bus calls."""

    def run_effect(self, mode):
        source = (ROOT / 'user-init.d/joetoo-kwind').read_text()
        start = source.index('#-----[ pending service configuration disposition ]')
        stop = source.index('\nstatus() {', start)
        helper = source[start:stop]
        with tempfile.TemporaryDirectory() as temp:
            trace = Path(temp) / 'trace'
            # Stub timeout so it checks the expected bounded invocation and
            # then runs the mock qdbus function; no real session is contacted.
            stub = r'''
einfo() { printf '%s\n' "$*"; }
eerror() { printf '%s\n' "$*" >&2; }
sleep() { :; }
timeout() {
    [ "$1" = -k ] && [ "$2" = 0.25s ] || return 90
    [ "$3" = 1s ] || [ "$3" = 2s ] || return 91
    shift 3
    "$@"
}
qdbus6() {
    printf '%s %s %s\n' "$1" "$3" "$4" >> "$TRACE"
    case $3 in
        *.GetNameOwner)
            case $4 in
                org.kde.KWin)
                    [ "$MODE" != missing ] || return 1
                    if [ "$MODE" = replaced ] && [ -f "$TRACE.native" ]; then
                        printf ':1.88\n'
                    else
                        printf ':1.9\n'
                    fi ;;
                org.joetoo.KWinCloseNative)
                    if [ "$MODE" = wrong_owner ]; then printf ':1.8\n'; return; fi
                    if [ "$MODE" = load_failed ] || [ "$MODE" = no_owner ]; then return 1; fi
                    if [ "$MODE" = delayed ] && [ ! -f "$TRACE.delay" ]; then
                        : > "$TRACE.delay"; return 1
                    fi
                    : > "$TRACE.native"
                    printf ':1.9\n' ;;
                *) return 99 ;;
            esac ;;
        *.isEffectSupported)
            [ "$1" = :1.9 ] && [ "$4" = joetoo_managed_close ] || return 99
            if [ "$MODE" = unsupported ]; then printf 'false\n'; else printf 'true\n'; fi ;;
        *.isEffectLoaded)
            [ "$1" = :1.9 ] || return 99
            if [ "$MODE" = already ] || [ "$MODE" = wrong_owner ] ||
               [ "$MODE" = replaced ] || [ "$MODE" = no_owner ] ||
               [ -f "$TRACE.loaded" ]; then printf 'true\n'; else printf 'false\n'; fi ;;
        *.loadEffect)
            [ "$1" = :1.9 ] || return 99
            [ "$MODE" != load_failed ] || { printf 'false\n'; return; }
            : > "$TRACE.loaded"
            if [ "$MODE" = lost_reply ]; then return 124; fi
            printf 'true\n' ;;
        *) return 99 ;;
    esac
}
'''
            run = subprocess.run(['sh', '-c', stub + '\n' + helper + '\nensure_native_close_effect'],
                                 env=dict(os.environ, MODE=mode, TRACE=str(trace)),
                                 capture_output=True, text=True, timeout=5, check=False)
            return run, trace.read_text().splitlines() if trace.exists() else []

    def test_already_loaded_never_reloads(self):
        run, calls = self.run_effect('already')
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertFalse(any('.loadEffect ' in line for line in calls))

    def test_activation_delayed_and_lost_reply_are_verified(self):
        for mode in ('new', 'delayed', 'lost_reply'):
            with self.subTest(mode=mode):
                run, calls = self.run_effect(mode)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertEqual(sum('.loadEffect ' in line for line in calls), 1)
                self.assertIn('available and owned by KWin', run.stdout)

    def test_missing_unsupported_wrong_owner_replacement_and_failed_load(self):
        for mode in ('missing', 'unsupported', 'wrong_owner', 'replaced',
                     'load_failed', 'no_owner'):
            with self.subTest(mode=mode):
                run, calls = self.run_effect(mode)
                self.assertNotEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn('Native managed-close effect:', run.stderr)
                self.assertFalse(any('unloadEffect' in line for line in calls))
                self.assertLessEqual(sum('.loadEffect ' in line for line in calls), 1)

    def test_start_pre_requires_build_then_native_effect(self):
        source = (ROOT / 'user-init.d/joetoo-kwind').read_text().split('start_pre() {', 1)[1]
        self.assertLess(source.index('check_native_build_info || return 1'),
                        source.index('ensure_native_close_effect || return 1'))


class PackageBuildTests(PlannerHarness, unittest.TestCase):
    """Exercise the actual CLI banner with a disposable package BUILD file."""

    def test_package_build_and_missing_file_fallback(self):
        build = self.folder / 'BUILD'
        source = self.client.read_text()
        marker = '/usr/share/${PN}/BUILD'
        self.assertEqual(source.count(marker), 2)
        self.client.write_text(source.replace(marker, shlex.quote(str(build))))
        with self.mock_header.open('a') as stream:
            stream.write('\nseparator() { printf "PACKAGE:%s %s\\n" "$1" "$2"; }\n')
        self.assertIn('PACKAGE:joetoo-kwin-0.0.0 (Starting)', self.run_cli('-h'))
        build.write_text('BUILD="0.1.2-r1"\n')
        self.assertIn('PACKAGE:joetoo-kwin-0.1.2-r1 (Starting)', self.run_cli('-h'))


class MissionRetentionTests(unittest.TestCase):
    """Use real private files and PID/start evidence, never a GUI or broker."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.runtime = Path(tmp.name)
        self.runtime.chmod(0o700)
        self.pid = os.getpid()
        self.start = rdp._proc_info(self.pid, include_executable=False)['start']
        # A different start time at the current numerical PID proves reuse
        # without guessing an unused PID or depending on system PID allocation.
        self.ended_start = self.start + 1

    def mission(self, *, normal=False, done=True, completed=False, released=True,
                live=False, age=0):
        folder = Path(tempfile.mkdtemp(prefix='joetoo-rdp-', dir=self.runtime))
        folder.chmod(0o700)
        envelope = dict(nonce='a' * 32, frontend_pid=self.pid, frontend_start=self.start)
        identity = dict(nonce=envelope['nonce'], worker_pid=self.pid,
                        worker_start=self.start if live else self.ended_start)
        rdp._private_json(folder / 'job', dict(envelope, job={}))
        rdp._private_json(folder / 'status', dict(identity, state='completed' if normal else 'unresolved'))
        if done:
            rdp._private_json(folder / 'frontend_done', dict(envelope, completed=completed))
        if released:
            rdp._private_json(folder / 'worker_exited', identity)
            rdp._private_json(folder / 'mission_resolved', dict(identity, normal=normal))
            timestamp = time.time() - age
            os.utime(folder / 'mission_resolved', (timestamp, timestamp))
        return folder, envelope, identity

    def sweep(self, age=86400, count=20):
        with contextlib.redirect_stderr(io.StringIO()) as output:
            rdp._prune_resolved_missions(self.runtime, (age, count))
        return output.getvalue()

    def test_live_identity_and_positive_reuse_evidence(self):
        self.assertFalse(rdp._mission_process_gone(self.pid, self.start))
        self.assertTrue(rdp._mission_process_gone(self.pid, self.ended_start))
        with patch.object(rdp.os, 'pidfd_open', side_effect=PermissionError()):
            self.assertIsNone(rdp._mission_process_gone(self.pid, self.ended_start))
        with patch.object(rdp.os, 'pidfd_open', side_effect=ProcessLookupError()):
            self.assertTrue(rdp._mission_process_gone(self.pid, self.start))

    def test_normal_worker_cleanup_only_after_frontend_consumed(self):
        folder, envelope, identity = self.mission(normal=True, completed=True, live=True)
        other, _, _ = self.mission(live=True)
        rdp._finish_worker_mission(folder, envelope, identity, True, 0, 0.01)
        self.assertFalse(folder.exists())
        self.assertTrue(other.exists())

    def test_fast_exit_waits_for_frontend_completion_record(self):
        folder, envelope, identity = self.mission(normal=True, done=False, live=True)
        def finish(_interval):
            self.assertTrue(folder.exists())
            rdp._private_json(folder / 'frontend_done', dict(envelope, completed=True))
        with patch.object(rdp.time, 'sleep', side_effect=finish) as wait:
            rdp._finish_worker_mission(folder, envelope, identity, True, 1, 0.01)
        wait.assert_called_once()
        self.assertFalse(folder.exists())

    def test_unconsumed_receipt_is_not_normal_success(self):
        folder, envelope, identity = self.mission(normal=True, done=False, live=True)
        rdp._finish_worker_mission(folder, envelope, identity, True, 0, 0.01)
        self.assertTrue(folder.exists())
        self.assertTrue((folder / 'mission_resolved').is_file())
        self.sweep(0, 0)
        self.assertTrue(folder.exists())

    def test_prunes_resolved_success_and_bounds_failed_diagnostics(self):
        success, _, _ = self.mission(normal=True, completed=True)
        oldest, _, _ = self.mission(age=100000)
        older, _, _ = self.mission(age=20)
        newest, _, _ = self.mission(age=1)
        self.sweep(86400, 1)
        self.assertFalse(success.exists())
        self.assertFalse(oldest.exists())
        self.assertFalse(older.exists())
        self.assertTrue(newest.exists())
        self.sweep(0, 20)
        self.assertFalse(newest.exists())

    def test_age_and_count_never_remove_active_or_unproved_missions(self):
        active, _, _ = self.mission(live=True, age=100000)
        frontend_active, _, _ = self.mission(done=False, age=100000)
        no_release, _, _ = self.mission(released=False, age=100000)
        corrupt, _, _ = self.mission(age=100000)
        rdp._private_json(corrupt / 'mission_resolved', {'nonce': 'b' * 32})
        output = self.sweep(0, 0)
        self.assertTrue(all(p.exists() for p in (active, frontend_active, no_release, corrupt)))
        self.assertIn('retained without verifiable final lifecycle evidence', output)

    def test_frontend_that_never_spawned_is_resolved(self):
        folder, envelope, _ = self.mission(released=False)
        (folder / 'status').unlink()
        rdp._private_json(folder / 'mission_resolved',
                          dict(envelope, frontend_only=True, normal=False))
        self.sweep(0, 0)
        self.assertFalse(folder.exists())

    def test_symlink_or_foreign_entry_is_never_removed(self):
        outside = self.runtime / 'unrelated'
        outside.write_text('keep')
        folder, _, _ = self.mission(normal=True, completed=True)
        (folder / 'unexpected').symlink_to(outside)
        self.sweep(0, 0)
        self.assertTrue(folder.exists())
        self.assertEqual(outside.read_text(), 'keep')

    def test_policy_defaults_overrides_and_rejection(self):
        age = 'JOETOO_RDP_MISSION_RETENTION_SECONDS'
        count = 'JOETOO_RDP_MISSION_RETENTION_LIMIT'
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(rdp.mission_retention_policy(), (86400, 20))
        with patch.dict(os.environ, {age: '0', count: '5'}):
            self.assertEqual(rdp.mission_retention_policy(), (0, 5))
        for value in ('-1', '01', '', '9999999999999', 'not-a-number'):
            with self.subTest(value=value), patch.dict(os.environ, {age: value}):
                with self.assertRaises(rdp.ConfiguredError):
                    rdp.mission_retention_policy()


if __name__ == '__main__':
    unittest.main()
