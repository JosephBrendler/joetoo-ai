# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Maintenance tool contracts; never contact the real session or OpenRC."""
import errno
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
LOADER = importlib.machinery.SourceFileLoader('maintenance_runtime',
    str(ROOT / 'tools/joetoo-kwind-select-runtime'))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
runtime = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(runtime)


def registry():
    """One managed association, known-ready state."""
    return ({'managed_count': 1, 'recovery': 'ready',
             'presence_counts': {'present': 1, 'missing': 0, 'uncertain': 0},
             'request_counts': {'pending': 0, 'running': 0, 'ambiguous': 0},
             'observation': {'synchronized': True, 'source': 'source-A'},
             'placement_transaction': {'state': 'OK'}, 'initial_layout_active': False,
             'managed_close_active': False, 'viewer_cleanup_uncertain': False},
            {'count': 1, 'windows': [{'managed_id': 'win-001', 'window_uuid': 'uuid-A',
                                     'intended': {'desktop': 3, 'slot': 2}}]})


class PureContractTests(unittest.TestCase):
    def test_account_bytes_preserved_and_switch_idempotent(self):
        original = b'# account policy\nJOETOO_KWIND_CORRELATION_SETTLE_MS=650\n'
        selected = runtime.revise_account(original, '/path with spaces/broker', '/a/resident')
        self.assertTrue(selected.startswith(original))
        self.assertEqual(runtime.revise_account(selected, '/path with spaces/broker',
                                               '/a/resident'), selected)
        prod = runtime.revise_account(selected, '/p/broker', '/p/resident')
        self.assertEqual(prod, original + runtime.selection_block('/p/broker', '/p/resident'))

    def test_unknown_account_block_refused(self):
        bad = (runtime.BEGIN + '\nJOETOO_KWIND_EXEC=$(touch /tmp/never)\n'
               'JOETOO_KWIND_RESIDENT_JS=/a\n' + runtime.END + '\n').encode()
        for original in (bad, bad + b'# trailing\n', runtime.BEGIN.encode()):
            with self.subTest(original=original), self.assertRaises(runtime.Refusal):
                runtime.revise_account(original, '/p/broker', '/p/resident')

    def test_literal_paths_are_shell_data(self):
        value = "/a space/$(not-executed)/o'ne"
        text = runtime.selection_block(value, '/a/resident').decode()
        result = subprocess.run(['sh', '-c', text + 'printf "%s" "$JOETOO_KWIND_EXEC"'],
                                check=True, capture_output=True, text=True)
        self.assertEqual(result.stdout, value)

    def test_registry_accepts_exact_association(self):
        status, listing = registry()
        self.assertEqual(runtime.registry_identity(status, listing), listing['windows'])

    def test_registry_refuses_busy_missing_or_uncertain(self):
        for key in ('initial_layout_active', 'managed_close_active', 'viewer_cleanup_uncertain'):
            status, listing = registry()
            status[key] = True
            with self.subTest(key=key), self.assertRaises(runtime.Refusal):
                runtime.registry_identity(status, listing)
        for key in ('pending', 'running', 'ambiguous'):
            status, listing = registry()
            status['request_counts'][key] = 1
            with self.subTest(key=key), self.assertRaises(runtime.Refusal):
                runtime.registry_identity(status, listing)
        status, listing = registry()
        status['presence_counts'] = {'present': 0, 'missing': 1, 'uncertain': 0}
        with self.assertRaises(runtime.Refusal):
            runtime.registry_identity(status, listing)

    def test_registry_refuses_count_mismatch(self):
        status, listing = registry()
        listing['count'] = 0
        with self.assertRaises(runtime.Refusal):
            runtime.registry_identity(status, listing)

    def test_resident_reuse_and_empty_only_replacement(self):
        self.assertFalse(runtime.resident_policy(True, [1], 'a', 'a', False))
        self.assertTrue(runtime.resident_policy(True, [], 'a', 'b', True))
        self.assertFalse(runtime.resident_policy(False, [], 'a', 'b', False))
        for values in ((True, [1], 'a', 'b', False), (True, [1], 'a', 'a', True),
                       (False, [1], 'a', 'a', False)):
            with self.subTest(values=values), self.assertRaises(runtime.Refusal):
                runtime.resident_policy(*values)

    def test_atomic_write_fdopen_failure_releases_descriptor(self):
        """The descriptor and temporary pathname belong to atomic_write."""
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'account'
            target.write_bytes(b'original')
            target.chmod(0o640)
            acquired = []

            def fail_open(fd, *_args, **_kwargs):
                acquired.append(fd)
                raise OSError('injected fdopen failure')

            with patch.object(runtime.os, 'fdopen', side_effect=fail_open):
                with self.assertRaisesRegex(OSError, 'injected fdopen failure'):
                    runtime.atomic_write(target, b'revised', 0o640)
            self.assertEqual(len(acquired), 1)
            try:
                with self.assertRaises(OSError) as closed:
                    os.fstat(acquired[0])
                self.assertEqual(closed.exception.errno, errno.EBADF)
            finally:
                # Avoid leaking the descriptor if the regression reappears.
                try:
                    os.close(acquired[0])
                except OSError:
                    pass
            self.assertEqual(target.read_bytes(), b'original')
            self.assertEqual(target.stat().st_mode & 0o777, 0o640)
            self.assertEqual(list(Path(directory).iterdir()), [target])

    def test_regular_file_identity_and_no_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / 'file'
            file.write_bytes(b'data')
            file.chmod(0o600)
            self.assertEqual(runtime.file_identity(file, os.getuid(), 0o600), (b'data', 0o600))
            with self.assertRaises(runtime.Refusal):
                runtime.file_identity(file, os.getuid(), 0o644)
            link = file.with_name('link')
            link.symlink_to(file)
            with self.assertRaises(runtime.Refusal):
                runtime.file_identity(link)


class ReportingTests(unittest.TestCase):
    """Exercise actual wrapper policy with a disposable header/action stub."""

    def test_action_and_reporting_status_matrix(self):
        # No real header, Python regression, JS regression, service or D-Bus
        # action is run. Only replace the source line in a temporary copy.
        header = """notice=5
err=3
checknotroot() { :; }
j_msg() { printf '%s\\n' "$*"; }
handle_result() {
    case "$1" in
        11) return 1 ;;
        *) return "$REPORT_RC" ;;
    esac
}
decode_right_status() { printf 'DECODE:%s\\n' "$1"; return "$1"; }
python3() { printf 'ACTION:python\\n'; return "$ACTION_RC"; }
node() { printf 'ACTION:node\\n'; return "$NODE_RC"; }
"""
        cases = ((0, 0, 0), (7, 1, 7), (0, 4, 1), (7, 5, 7), (7, 0, 7))
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            tools = project / 'tools'
            tools.mkdir()
            (project / 'header').write_text(header)
            for name in ('regression_test', 'restart_joetoo-kwind'):
                source = (ROOT / 'tools' / name).read_text()
                original = 'source /usr/sbin/script_header_joetoo'
                self.assertEqual(source.count(original), 1)
                wrapper = tools / name
                wrapper.write_text(source.replace(original, 'source "$STUB_HEADER"'))
                for action, report, expected in cases:
                    with self.subTest(name=name, action=action, report=report):
                        env = {'PATH': os.environ['PATH'], 'STUB_HEADER': str(project / 'header'),
                               'ACTION_RC': str(action), 'REPORT_RC': str(report),
                               'NODE_RC': '0'}
                        result = subprocess.run(['bash', str(wrapper), 'development'],
                                                env=env, capture_output=True, text=True,
                                                check=False)
                        self.assertEqual(result.returncode, expected, result.stdout)
                        self.assertIn('ACTION:python', result.stdout)
                        self.assertEqual('DECODE:' in result.stdout,
                                         report != int(action != 0))
                        if name == 'regression_test':
                            self.assertEqual('ACTION:node' in result.stdout, expected == 0)
                        if action == 0 and report:
                            self.assertIn('Action succeeded; reporting failed', result.stdout)
            # A separate JS failure after successful Python must not be lost.
            result = subprocess.run(['bash', str(tools / 'regression_test')],
                                    env={**env, 'ACTION_RC': '0', 'REPORT_RC': '0',
                                         'NODE_RC': '11'}, capture_output=True,
                                    text=True, check=False)
            self.assertEqual(result.returncode, 11, result.stdout)
            self.assertIn('ACTION:node', result.stdout)
            self.assertNotIn('DECODE:', result.stdout)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.obj = runtime.Runtime.__new__(runtime.Runtime)
        self.obj.uid = os.getuid()
        self.obj.home = self.root
        self.obj.state = self.root / 'state'
        self.obj.runtime = self.root
        self.obj.account = self.root / 'account'
        self.obj.local_cli = self.root / 'old-cli'
        self.obj.local_service = self.root / 'old-service'
        self.obj.evidence = None
        self.resident = self.root / 'resident'
        self.resident.write_bytes(b'same-script')
        self.target = ('/new/cli', '/new/broker', self.resident)
        self.obj.target = Mock(return_value=self.target)
        self.config = ['/old/broker', str(self.resident), runtime.SCRIPT, '500']
        self.ids = {str(self.resident): runtime.digest(b'same-script')}
        self.status, listing = registry()
        self.records = listing['windows']
        self.plan = runtime.SelectionPlan((b'', 0o600), b'new', {}, self.ids,
                                          self.config, self.config)
        self.obj.plan = Mock(return_value=self.plan)
        self.obj.service_status = Mock(return_value=0)
        self.obj.has_owner = Mock(return_value=True)
        self.obj.owner = Mock(side_effect=lambda name: ':1.1' if name == runtime.BUS else ':1.2')
        self.obj.process = Mock()
        self.obj.snapshot = Mock(return_value=(self.status, self.records))
        self.obj.loaded = Mock(return_value=True)
        self.obj.archive = Mock()
        self.obj.record = Mock()
        self.obj.read_config = Mock(return_value=self.config)
        self.obj.runtime_files = Mock(return_value=self.ids)
        self.obj.service = Mock()
        self.obj.stopped = Mock()
        self.obj.apply_selection = Mock()
        self.obj.wait_ready = Mock()
        self.obj.query = Mock()
        self.args = SimpleNamespace(replace_resident=False)

    def test_failed_regression_never_stops_service(self):
        with patch.object(runtime.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'tests')):
            with self.assertRaises(subprocess.CalledProcessError):
                self.obj.restart(self.args, 'development')
        self.obj.service.assert_not_called()
        self.obj.apply_selection.assert_not_called()

    def test_changed_registry_never_stops_service(self):
        self.obj.snapshot.side_effect = [(self.status, self.records), (self.status, [])]
        with self.assertRaises(runtime.Refusal):
            self.obj.restart_locked(self.args, 'development', self.plan)
        self.obj.service.assert_not_called()

    def test_live_resident_replacement_refused_before_stop(self):
        self.args.replace_resident = True
        with self.assertRaises(runtime.Refusal):
            self.obj.restart_locked(self.args, 'development', self.plan)
        self.obj.service.assert_not_called()
        self.obj.query.assert_not_called()

    def test_restart_order_and_no_unload_for_matching_resident(self):
        order = []
        self.obj.archive.side_effect = lambda *_: order.append('archive')
        self.obj.service.side_effect = lambda action: order.append(action)
        self.obj.apply_selection.side_effect = lambda *_: order.append('select')
        self.obj.wait_ready.side_effect = lambda *_: order.append('ready')
        self.obj.restart_locked(self.args, 'development', self.plan)
        self.assertEqual(order, ['archive', 'stop', 'select', 'start', 'ready'])
        self.obj.query.assert_not_called()
        self.obj.wait_ready.assert_called_once_with(':1.2', ':1.1', 'development',
                                                   self.records, 'source-A', False)

    def test_stop_failure_prevents_selection_and_start(self):
        self.obj.service.side_effect = runtime.Refusal('stop failed')
        with self.assertRaises(runtime.Refusal):
            self.obj.restart_locked(self.args, 'development', self.plan)
        self.obj.service.assert_called_once_with('stop')
        self.obj.apply_selection.assert_not_called()

    def test_real_archive_and_selection_preserve_nonshadow_helper(self):
        helper = self.root / 'private-helper'
        legacy = {}
        for path in (self.obj.local_cli, self.obj.local_service, helper, self.obj.account):
            path.write_bytes(path.name.encode())
            # model the original POC override and its verified shadows
            path.chmod(0o755 if path in (self.obj.local_cli, self.obj.local_service)
                       else 0o644)
            legacy[path] = runtime.file_identity(path, os.getuid())
        self.obj.resolved_service = Mock(return_value=runtime.SERVICE)
        plan = self.plan._replace(original=legacy[self.obj.account], revised=b'revised', legacy=legacy)
        runtime.Runtime.archive(self.obj, plan.original, legacy)
        # record() was mocked by the harness; the payload bytes still must match.
        backups = list(self.obj.evidence.glob('input-*'))
        self.assertEqual({p.read_bytes() for p in backups}, {v[0] for v in legacy.values()})
        runtime.Runtime.apply_selection(self.obj, plan)
        self.assertFalse(self.obj.local_cli.exists())
        self.assertFalse(self.obj.local_service.exists())
        self.assertEqual(helper.read_bytes(), legacy[helper][0])
        self.assertEqual(self.obj.account.read_bytes(), b'revised')
        self.assertEqual(self.obj.account.stat().st_mode & 0o777, 0o600)
        # recovery records describe the superseded mode, not the private copy
        entries = self.obj.record.call_args_list[0].args[1]
        original = next(item for item in entries
                        if item['original'] == str(self.obj.account))
        self.assertEqual(original['mode'], 0o644)
        self.assertEqual((self.obj.evidence / original['backup']).stat().st_mode
                         & 0o777, 0o600)
        self.obj.record.assert_called_with('account-after.json', {
            'path': str(self.obj.account), 'sha256': runtime.digest(b'revised'),
            'mode': 0o600})

    def test_account_selection_permission_policy(self):
        """Exercise ordinary selection and both explicit migration dispositions."""
        prior = b'# personal policy\nexport JOETOO_KWIND_CORRELATION_SETTLE_MS=100\n'
        backup = self.root / 'prior-account'
        backup.write_bytes(prior)
        backup.chmod(0o640)
        self.obj.installed_contract = Mock()
        self.obj.resolved_service = Mock(return_value=runtime.SERVICE)
        # use the real plan and writer, with only the loader/runtime boundary
        # substituted; the preview itself must have the private mode
        selected_config = [str(self.target[1]), str(self.resident), runtime.SCRIPT, '100']
        for scenario, original_mode in (('absent', None), ('ordinary', 0o644),
                                        ('private', 0o600), ('restore', 0o644),
                                        ('no-prior', 0o644)):
            with self.subTest(scenario=scenario):
                self.obj.account.unlink(missing_ok=True)
                if original_mode is not None:
                    self.obj.account.write_bytes(prior if scenario in ('ordinary', 'private')
                                                 else b'# legacy policy\n')
                    self.obj.account.chmod(original_mode)
                before = (runtime.file_identity(self.obj.account, self.obj.uid)
                          if original_mode is not None else None)
                migration = scenario in ('restore', 'no-prior')
                self.obj.legacy_files = Mock(return_value={self.obj.account: before})
                args = SimpleNamespace(legacy_from='a' * 40 if migration else None,
                    restore_account=backup if scenario == 'restore' else None,
                    restore_sha256=runtime.digest(prior), no_prior_account=scenario == 'no-prior')
                expected_base = prior if scenario in ('ordinary', 'private', 'restore') else b''
                expected = expected_base + runtime.selection_block(self.target[1], self.resident)

                def read_config(env=None):
                    if env is not None:
                        candidate = Path(env['XDG_CONFIG_HOME']) / 'rc/conf.d/joetoo-kwind'
                        self.assertEqual(runtime.file_identity(candidate, self.obj.uid, 0o600),
                                         (expected, 0o600))
                    return selected_config

                self.obj.read_config = Mock(side_effect=read_config)
                with patch.object(runtime.shutil, 'which', return_value=None):
                    plan = runtime.Runtime.plan(self.obj, args, 'development')
                self.assertEqual(plan.revised, expected)
                if before is None:
                    self.assertFalse(self.obj.account.exists())
                else:
                    self.assertEqual(runtime.file_identity(self.obj.account, self.obj.uid), before)
                runtime.Runtime.apply_selection(self.obj, plan)
                self.assertEqual(runtime.file_identity(self.obj.account, self.obj.uid, 0o600),
                                 (expected, 0o600))
                self.obj.record.assert_called_with('account-after.json', {
                    'path': str(self.obj.account), 'sha256': runtime.digest(expected),
                    'mode': 0o600})
                self.assertEqual(runtime.file_identity(backup, self.obj.uid, 0o640),
                                 (prior, 0o640))

    def test_bad_published_mode_prevents_shadow_retirement(self):
        """A wrong output mode must fail before removing verified shadows."""
        shadow = self.obj.local_cli
        shadow.write_bytes(b'old cli')
        shadow.chmod(0o755)
        plan = self.plan._replace(legacy={shadow: runtime.file_identity(shadow, self.obj.uid)})
        writer = runtime.atomic_write
        with patch.object(runtime, 'atomic_write',
                          side_effect=lambda path, data, mode: writer(path, data, 0o644)):
            with self.assertRaisesRegex(runtime.Refusal, 'Unexpected mode'):
                runtime.Runtime.apply_selection(self.obj, plan)
        self.assertTrue(shadow.exists())
        self.obj.record.assert_not_called()

    def test_selection_refuses_changed_account_before_writing(self):
        self.obj.account.write_bytes(b'user changed')
        with self.assertRaises(runtime.Refusal):
            runtime.Runtime.apply_selection(self.obj, self.plan)
        self.assertEqual(self.obj.account.read_bytes(), b'user changed')

    def test_ready_rejects_changed_identity(self):
        self.obj.owner = Mock(side_effect=lambda name: ':1.3' if name == runtime.BUS else ':1.2')
        self.obj.snapshot.return_value = (self.status, [])
        with self.assertRaisesRegex(runtime.Refusal, 'identity/association'):
            runtime.Runtime.wait_ready(self.obj, ':1.2', ':1.1', 'development', self.records,
                                       'source-A', False)

    def test_ready_rejects_changed_source_when_reusing(self):
        self.obj.owner = Mock(side_effect=lambda name: ':1.3' if name == runtime.BUS else ':1.2')
        with self.assertRaisesRegex(runtime.Refusal, 'generation changed'):
            runtime.Runtime.wait_ready(self.obj, ':1.2', ':1.1', 'development', self.records,
                                       'source-B', False)

    def test_check_never_calls_service_action(self):
        self.obj.check(self.args, 'development')
        self.obj.service.assert_not_called()
        self.obj.apply_selection.assert_not_called()


if __name__ == '__main__':
    unittest.main()
