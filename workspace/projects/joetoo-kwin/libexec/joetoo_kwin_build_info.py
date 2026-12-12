#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check packaged native effect provenance against the current KWin session."""

import argparse  #........# select development record policy and explicit reporting
import json  #............# bounded build records are data, never executable config
import os  #..............# local UID, procfs link and child environment
from pathlib import Path  # build record directories and compositor basename
import re  #..............# strict CPV/version and KWin supportInformation field matching
import subprocess  #......# bounded installed-package query
import sys  #.............# stderr diagnostics and process exit status

# Package-owned provenance is shared by all accounts, separate from config.
BUILD_INFO = Path('/usr/share/joetoo-kwin/build-info')
# Resolve the SDK, installed package and record from the actual compositor.
VARIANTS = {'kwin_wayland': ('KWin', 'kde-plasma/kwin', 'kwin-wayland.json'),
            'kwin_x11': ('KWinX11', 'kde-plasma/kwin-x11', 'kwin-x11.json')}
VERSION = r'[0-9]+\.[0-9]+\.[0-9]+(?:\.[0-9]+)?'
REBUILD = 'Rebuild from source: emerge -av --usepkg=n dev-util/joetoo-kwin'


def upstream(package, cpv):
    """Return the upstream version of one exact Gentoo package identity."""
    # Anchor the entire CPV; an optional Gentoo revision is not an SDK version.
    match = re.fullmatch(re.escape(package) + r'-(' + VERSION + r')(?:-r[0-9]+)?', cpv)
    if match is None:
        raise ValueError('missing, ambiguous or unsupported installed package: ' + package)
    return match[1]


def installed(package):
    """Read the host installed package database without matching related names."""
    # Query the host root, not an inherited build/dependency root. A finite
    # timeout and C locale keep this observation bounded and parseable.
    result = subprocess.run(['qlist', '-IveC', '--root', '/', package],
                            capture_output=True, text=True, timeout=3, check=False,
                            env=dict(os.environ, LC_ALL='C'))
    # One exact CPV is required; related names or multiple lines fail upstream().
    value = result.stdout.strip()
    if result.returncode:
        raise ValueError('cannot query installed package: ' + package)
    upstream(package, value)
    return value


def record(directory, compositor):
    """Validate a bounded build record; never source it as shell code."""
    # Select only the active backend; XWayland is not the native X11 SDK.
    sdk, package, filename = VARIANTS[compositor]
    with (directory / filename).open('rb') as stream:
        raw = stream.read(4097)
    # Read at most one byte beyond the limit before parsing untrusted JSON.
    if len(raw) > 4096:
        raise ValueError('build record exceeds size limit')
    # Reject missing or extra fields before trusting any recorded identity.
    data = json.loads(raw)
    if not isinstance(data, dict) or set(data) != {
            'schema', 'compositor', 'sdk', 'sdk_version', 'package'}:
        raise ValueError('invalid build record: ' + filename)
    # JSON booleans are Python integers by inheritance, not schema numbers.
    schema = data['schema']
    if not isinstance(schema, int) or isinstance(schema, bool) or schema != 1:
        raise ValueError('invalid build record: ' + filename)
    # Require consistent SDK and CPV/version fields, not just valid JSON.
    if (data['compositor'] != compositor or data['sdk'] != sdk
            or not isinstance(data['package'], str)
            or not isinstance(data['sdk_version'], str)
            or upstream(package, data['package']) != data['sdk_version']):
        raise ValueError('invalid build record: ' + filename)
    return data


def parse_running(text):
    """Read only the untranslated version field from KWin supportInformation."""
    # Exactly one version field is required; unrelated Qt data is ignored.
    versions = re.findall(r'^KWin version: (' + VERSION + r')\s*$', text, re.M)
    if len(versions) != 1:
        raise ValueError('cannot determine running KWin version')
    return versions[0]


# Linux /proc/stat reports boot time in whole seconds; /proc/PID/stat field
# 22 reports start time in clock ticks since boot. Use the upper end of that
# precision interval, rather than treating a rounded timestamp as an inode.
def wayland_start_bound(pid):
    """Estimate the latest process start time from readable procfs metadata."""
    raw = Path(f'/proc/{pid}/stat').read_text(encoding='ascii')
    prefix, separator, tail = raw.rpartition(')')
    fields = tail.split()
    # Field 2 is the parenthesized command name; field 3 starts the tail.
    if not separator or prefix != f'{pid} (kwin_wayland' or len(fields) < 20:
        raise ValueError('cannot corroborate protected Wayland process identity')
    ticks = int(fields[19])
    boot = re.findall(r'^btime[ \t]+([0-9]+)$',
                      Path('/proc/stat').read_text(encoding='ascii'), re.M)
    hz = os.sysconf('SC_CLK_TCK')
    if len(boot) != 1 or ticks <= 0 or hz <= 0:
        raise ValueError('cannot determine protected Wayland process start time')
    # Round up both kernel time units; wall-clock changes remain a limitation.
    return (int(boot[0]) + 1) * 10**9 + ((ticks + 1) * 10**9 + hz - 1) // hz


def protected_wayland(pid, text):
    """Corroborate Wayland identity without requiring a readable exe link."""
    # The caller queried the pinned same-user KWin D-Bus owner. Its reported
    # operation mode must agree with the process name in /proc/PID/stat.
    modes = re.findall(r'^Operation Mode:[ \t]*([^\r\n]*)$', text, re.M)
    if modes != ['Wayland']:
        raise ValueError('cannot corroborate protected Wayland operation mode')
    latest_start = wayland_start_bound(pid)
    # Gentoo installs the compositor here. ctime is metadata-change time, not
    # creation time; a newer value is a conservative restart signal only.
    installed_ctime = Path('/usr/bin/kwin_wayland').stat().st_ctime_ns
    if installed_ctime >= latest_start:
        raise ValueError('installed KWin executable metadata postdates the running '
                         'process; restart graphical session before retrying')
    # Older metadata cannot prove inode continuity (e.g. clock changes or
    # same-version replacement). Report that limitation even on a version match.


def executable_identity(pid, text):
    """Return compositor and replacement state (None means unverified)."""
    try:
        executable = os.readlink(f'/proc/{pid}/exe')
    except PermissionError:
        # KWin Wayland may hold CAP_SYS_NICE; same UID does not grant ptrace
        # access. Only the specific permission denial has a bounded fallback.
        protected_wayland(pid, text)
        return 'kwin_wayland', None
    # A running executable replaced by emerge may retain the old inode.
    replaced = executable.endswith(' (deleted)')
    compositor = Path(executable.removesuffix(' (deleted)')).name
    if compositor not in VARIANTS:
        raise ValueError('unrecognized running KWin executable')
    return compositor, replaced


def running():
    """Identify the actual session-bus KWin owner, not a new executable."""
    # dbus-python is already a broker dependency; offline policy tests need not import it.
    import dbus  # pylint: disable=import-outside-toplevel
    try:
        bus = dbus.SessionBus()
        daemon = dbus.Interface(bus.get_object('org.freedesktop.DBus',
                                '/org/freedesktop/DBus', introspect=False),
                                'org.freedesktop.DBus')
        # Bind the version request to this unique owner, not a moving bus name.
        owner = daemon.GetNameOwner('org.kde.KWin', timeout=2)
        pid = int(daemon.GetConnectionUnixProcessID(owner, timeout=2))
        # Bind the procfs lookup to the session bus's reported local UID.
        if pid <= 0 or int(daemon.GetConnectionUnixUser(owner, timeout=2)) != os.getuid():
            raise ValueError('KWin owner is not a local graphical user process')
        # Query the pinned unique owner and recheck ownership afterwards.
        proxy = bus.get_object(owner, '/KWin', introspect=False)
        text = str(dbus.Interface(proxy, 'org.kde.KWin').supportInformation(timeout=3))
        version = parse_running(text)
        compositor, replaced = executable_identity(pid, text)
        if daemon.GetNameOwner('org.kde.KWin', timeout=2) != owner:
            raise ValueError('KWin owner changed during version check')
    except dbus.DBusException as exc:
        raise ValueError('cannot query running KWin on the session bus') from exc
    return compositor, version, replaced


def compare(data, current, version, replaced=False):
    """Return severity and diagnostic; do not claim ABI proof on a match."""
    package = VARIANTS[data['compositor']][1]
    current_version = upstream(package, current)
    identity = f"built={data['package']}; installed={current}; running={version}"
    # Upstream version drift requires a rebuild; revision-only drift warns.
    if current_version != data['sdk_version']:
        return 2, f'KWin SDK mismatch ({identity}). {REBUILD}; restart graphical session.'
    # A matching installed CPV is insufficient if the old process still runs.
    if version != current_version or replaced:
        suffix = (' ' + REBUILD + ' before restarting.' if current != data['package'] else '')
        return 2, f'Running KWin is stale ({identity}). Restart graphical session.{suffix}'
    # A protected executable is not a proven match or a proven mismatch.
    # Preserve version/CPV checks above; expose the remaining freshness limit.
    freshness = (' Executable freshness unverified (protected /proc/PID/exe); '
                 'restart graphical session after KWin package changes.'
                 if replaced is None else '')
    # Revision-only drift is advisory, not evidence of a new upstream ABI.
    if current != data['package']:
        message = f'KWin package revision changed ({identity}). {REBUILD} recommended.'
        return 1, message + freshness
    if freshness:
        return 1, identity + ';' + freshness
    return 0, identity


def check(directory):
    """Check only the active compositor, including its actual running version."""
    # Choose the record only after establishing the real running backend.
    compositor, version, replaced = running()
    data = record(directory, compositor)
    current = installed(VARIANTS[compositor][1])
    return compare(data, current, version, replaced)


def emit_result(severity, message, report, unverified=False):
    """Render a comparison without changing the checker exit-status contract."""
    # Report mode is an explicit operator request, independent of verbosity.
    # Reuse compare()'s validated identities and diagnostics; do not parse them.
    # A development omission is not a match, even though it permits startup.
    if report:
        label = 'UNVERIFIED' if unverified else ('MATCH', 'WARN', 'ERROR')[severity]
        print(f'KWin build-info: {label}: {message}')
    elif severity:
        # Preserve the existing quiet-success and stderr-only guard behavior.
        print(f"joetoo-kwin: {'ERROR' if severity == 2 else 'WARN'}: {message}", file=sys.stderr)
    # The caller decides whether to enforce this result or merely report it.
    return 2 if severity == 2 else 0


def main():
    """CLI guard or explicit status report; warnings still return success."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--development', action='store_true',
                        help='use a development record directory; warn if none installed')
    parser.add_argument('--report', action='store_true',
                        help='report the result even on a match; same checker exit codes')
    args = parser.parse_args()
    directory = BUILD_INFO
    # Only the development caller may override or omit the package records.
    if args.development:
        override = os.environ.get('JOETOO_KWIN_BUILD_INFO_DIR')
        if override:
            directory = Path(override)
            if not directory.is_absolute():
                return emit_result(2, 'development build-info path must be absolute', args.report)
        elif not directory.exists():
            return emit_result(1, 'development build-info absent; native loader checks still apply',
                               args.report, unverified=True)
    try:
        severity, message = check(directory)
    except (OSError, ValueError, ImportError, subprocess.SubprocessError) as exc:
        # Observation failures are not proof that rebuilding would help.
        severity, message = 2, f'Cannot establish KWin build compatibility: {exc}'
    return emit_result(severity, message, args.report)


if __name__ == '__main__':
    sys.exit(main())
