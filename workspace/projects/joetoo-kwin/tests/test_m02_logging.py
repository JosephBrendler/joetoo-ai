"""Headless M02 checks: real files/FDs and isolated VNC spawn helpers."""
import ast
import contextlib
import io
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CLI = (ROOT / 'joetoo-kwin').read_text()
VNC = (ROOT / 'libexec/joetoo_kwin_vnc_launch.py').read_text()


def shell_definition(name):
    """Extract a complete top-level CLI function without executing its footer."""
    start = CLI.index('\n' + name + '() ') + 1
    end = CLI.index('\n}\n', start) + 3
    return CLI[start:end]


class ShellLoggingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.env = dict(os.environ, HOME=str(self.home), XDG_STATE_HOME='relative')
        self.env.pop('LOGGING', None)
        self.log = self.home / '.local/state/joetoo-kwin.log'
        self.app = self.home / '.local/state/joetoo-kwin-applications.log'

    def run_shell(self, commands):
        # Actual default assignments and functions; no installed header or GUI.
        initial = CLI[CLI.index('_jk_default_logging='):CLI.index('# shellcheck source=./script_header_joetoo.shellcheck_filtered_stub')]
        start = CLI.index('_jk_state_dir=${XDG_STATE_HOME')
        end = CLI.index('#-----[ variables ]', start)
        defaults = CLI[start:end]
        functions = '\n'.join(shell_definition(name) for name in
                              ('prepare_private_log', 'initialize_cli_logging'))
        script = (initial + "TRUE=0; FALSE=''; debug=7; notice=5; verbosity=5\n"
                  + defaults + functions + '\n' + commands + '\n')
        result = subprocess.run(['bash', '-e', '-c', script], env=self.env,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_default_paths_and_private_append(self):
        out = self.run_shell('unset LOGGING; initialize_cli_logging; '
                             'printf "%s:%s:%s\\n" "$LOGGING" "$loglevel" "$verbosity"; '
                             'printf first >> "$logFile"; initialize_cli_logging; '
                             'printf second >> "$logFile"')
        self.assertEqual(out.stdout, '0:7:5\n')
        self.assertEqual(self.log.read_text(), 'firstsecond')
        self.assertEqual(stat.S_IMODE(self.log.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.log.parent.stat().st_mode), 0o700)
        self.assertFalse(self.app.exists())

    def test_absolute_xdg_and_config_override(self):
        self.env['XDG_STATE_HOME'] = str(self.home / 'state space')
        out = self.run_shell('unset LOGGING; logFile="$XDG_STATE_HOME/override"; '
                             'LOGGING=$TRUE; loglevel=3; verbosity=6; initialize_cli_logging; '
                             'printf "%s:%s:%s\\n" "$LOGGING" "$loglevel" "$verbosity"')
        self.assertEqual(out.stdout, '0:3:6\n')
        self.assertTrue((self.home / 'state space/override').is_file())
        self.assertFalse((self.home / 'state space/joetoo-kwin.log').exists())

    def test_explicit_false_and_environment_opt_out(self):
        self.run_shell('LOGGING=$FALSE; initialize_cli_logging; [[ ! $LOGGING ]]')
        self.env['LOGGING'] = ''
        self.run_shell('unset LOGGING; initialize_cli_logging; [[ ! $LOGGING ]]')
        self.assertFalse(self.log.exists())
        self.run_shell('LOGGING=$TRUE; initialize_cli_logging; [[ $LOGGING == 0 ]]')
        self.assertTrue(self.log.exists())

    def test_invalid_destination_warns_without_modifying_existing_file(self):
        self.log.parent.mkdir(parents=True)
        self.log.write_text('keep')
        self.log.chmod(0o644)
        out = self.run_shell('unset LOGGING; initialize_cli_logging; [[ ! $LOGGING ]]')
        self.assertIn('continuing without logging', out.stderr)
        self.assertEqual(self.log.read_text(), 'keep')
        self.assertEqual(stat.S_IMODE(self.log.stat().st_mode), 0o644)

    def test_symlink_and_nonregular_are_rejected(self):
        self.log.parent.mkdir(parents=True)
        target = self.home / 'target'
        target.write_text('keep')
        target.chmod(0o600)
        self.log.symlink_to(target)
        self.run_shell('unset LOGGING; initialize_cli_logging; [[ ! $LOGGING ]]')
        self.assertEqual(target.read_text(), 'keep')
        self.log.unlink()
        os.mkfifo(self.log, 0o600)
        self.run_shell('unset LOGGING; initialize_cli_logging; [[ ! $LOGGING ]]')

    def run_generic(self, prefix=''):
        start = CLI.index('    local _lm_log_fd _lm_log=')
        end = CLI.index('    if [[ $_lm_class == konsole ]]; then', start)
        block = CLI[start:end]
        command = ('exec 9>"$HOME/lock"\n' + prefix + '\n'
                   + 'child() {\n local _lm_pid\n' + block
                   + ' wait "$_lm_pid"\n printf "parent-pid:%s\\n" "$_lm_pid"\n'
                   + ' [[ -e /proc/$$/fd/9 ]]\n}\n'
                   + 'child bash -c \'[[ ! -e /proc/$$/fd/9 ]] || exit 23; '
                   + 'printf "child-pid:%s\\n" "$$"; printf "child-stderr\\n" >&2\'')
        return self.run_shell(command)

    def test_generic_pid_fd9_and_diagnostics(self):
        out = self.run_generic()
        pid = out.stdout.strip().split(':')[1]
        self.assertEqual(out.stderr, '')
        self.assertEqual(self.app.read_text(), f'child-pid:{pid}\nchild-stderr\n')
        self.assertEqual(stat.S_IMODE(self.app.stat().st_mode), 0o600)

    def test_generic_open_failure_preserves_original_streams(self):
        out = self.run_generic('application_log="$HOME"')
        lines = out.stdout.splitlines()
        self.assertEqual(lines[0].split(':')[1], lines[1].split(':')[1])
        self.assertIn('retaining terminal output', out.stderr)
        self.assertIn('child-stderr', out.stderr)

    def test_generic_opt_out(self):
        out = self.run_generic('application_log=""')
        self.assertIn('child-stderr', out.stderr)
        self.assertNotIn('unavailable', out.stderr)
        self.assertFalse(self.app.exists())


class VncLoggingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.path = self.folder / 'shared.log'
        self.path.touch(mode=0o600)
        # Compile the actual two helpers in isolation. No VNC/SSH/D-Bus
        # dependencies or worker main are run by these tests.
        tree = ast.parse(VNC)
        selected = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                    and node.name in ('open_application_log', 'start_worker')]
        self.assertEqual(len(selected), 2)
        self.ns = dict(os=os, stat=stat, sys=sys, subprocess=subprocess,
                       __file__=str(self.folder / 'fake-worker.py'))
        exec(compile(ast.Module(body=selected, type_ignores=[]), '<vnc-helpers>', 'exec'), self.ns)

    def test_worker_and_child_append_and_frontend_keeps_streams(self):
        fake = Path(self.ns['__file__'])
        fake.write_text('import sys,subprocess\n'
                        'print("worker stdout", flush=True)\n'
                        'print("worker stderr", file=sys.stderr, flush=True)\n'
                        'subprocess.run([sys.executable,"-c",'
                        '"import sys;print(\'viewer stdout\');print(\'viewer stderr\',file=sys.stderr)"],check=True)\n')
        self.path.write_text('existing\n')
        with patch.dict(os.environ, {'JOETOO_KWIN_APPLICATION_LOG': str(self.path)}):
            worker = self.ns['start_worker'](self.folder)
            try:
                worker.communicate(timeout=10)
            finally:
                if worker.poll() is None:
                    worker.kill()
                    worker.wait()
        self.assertEqual(worker.returncode, 0)
        self.assertEqual(set(self.path.read_text().splitlines()),
                         {'existing', 'worker stdout', 'worker stderr',
                          'viewer stdout', 'viewer stderr'})

    def test_invalid_path_falls_back_without_stdout(self):
        self.path.chmod(0o644)
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {'JOETOO_KWIN_APPLICATION_LOG': str(self.path)}), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(self.ns['open_application_log'](), subprocess.DEVNULL)
        self.assertEqual(out.getvalue(), '')
        self.assertIn('using DEVNULL', err.getvalue())
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o644)

    def test_vnc_symlink_and_fifo_are_rejected(self):
        link = self.folder / 'link'
        link.symlink_to(self.path)
        fifo = self.folder / 'fifo'
        os.mkfifo(fifo, 0o600)
        for path in (link, fifo):
            with self.subTest(path=path), \
                    patch.dict(os.environ, {'JOETOO_KWIN_APPLICATION_LOG': str(path)}), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(self.ns['open_application_log'](), subprocess.DEVNULL)

    def test_frontend_closes_fd_after_spawn_error(self):
        descriptors = []
        def fail_spawn(*_args, **kwargs):
            descriptors.append(kwargs['stdout'])
            self.assertEqual(kwargs['stderr'], subprocess.STDOUT)
            self.assertTrue(kwargs['close_fds'])
            self.assertTrue(kwargs['start_new_session'])
            raise OSError('synthetic spawn failure')
        with patch.dict(os.environ, {'JOETOO_KWIN_APPLICATION_LOG': str(self.path)}), \
                patch.object(subprocess, 'Popen', side_effect=fail_spawn):
            with self.assertRaises(OSError):
                self.ns['start_worker'](self.folder)
        self.assertEqual(len(descriptors), 1)
        with self.assertRaises(OSError):
            os.fstat(descriptors[0])

    def test_disabled_log_keeps_worker_devnull(self):
        with patch.dict(os.environ, {'JOETOO_KWIN_APPLICATION_LOG': ''}), \
                patch.object(subprocess, 'Popen') as spawn:
            self.ns['start_worker'](self.folder)
        self.assertEqual(spawn.call_args.kwargs['stdout'], subprocess.DEVNULL)
        self.assertEqual(spawn.call_args.kwargs['stderr'], subprocess.DEVNULL)
        self.assertTrue(spawn.call_args.kwargs['start_new_session'])
        self.assertTrue(spawn.call_args.kwargs['close_fds'])


if __name__ == '__main__':
    unittest.main()
