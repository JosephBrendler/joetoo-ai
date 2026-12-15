#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate local launch paths and manage KWin virtual desktop capacity.

This module has two distinct communication responsibilities:

1. KWin communication uses D-Bus. Desktops.__init__() reads XML returned
   by KWin's standard D-Bus Introspect() method to verify the existing
   VirtualDesktopManager interface and its createDesktop method signature.
   Actual desktop inventory and creation use D-Bus properties and methods,
   not XML messages.

2. joetoo-kwin communication uses JSON. main() accepts resource-operation
   requests through command-line arguments and returns JSON-encoded results
   on stdout for the Bash launch orchestrator to consume.

The local_path() helper performs filesystem validation only; it does not
communicate with KWin or use XML. Its returned path is JSON-encoded by main().

This module validates launch resources and may append virtual desktops;
it does not own managed-window identity, placement, or broker policy.
"""
import errno
import json
import os
from pathlib import Path
import sys
import time
import xml.etree.ElementTree as ET    # <-- Note: XML

# D-Bus interface providing desktop inventory and the createDesktop method
INTERFACE = 'org.kde.KWin.VirtualDesktopManager'


# Linux exposes this limit as a nonnegative integer bounded by INT_MAX.
# This is a validation bound, not an application-imposed resource limit.
INOTIFY_LIMIT_PATH = Path('/proc/sys/fs/inotify/max_user_instances')
INOTIFY_LIMIT_MAX = 2**31 - 1


def inotify_limit():
    """Read a validated kernel instance limit, or None if it is unavailable."""
    try:
        value = INOTIFY_LIMIT_PATH.read_text(encoding='ascii').strip()
    except (OSError, UnicodeError):
        return None
    if not value.isascii() or not value.isdecimal() or len(value) > 10:
        return None
    limit = int(value)
    return limit if limit <= INOTIFY_LIMIT_MAX else None


def inotify_instance_advisory():
    """Describe probable UID instance exhaustion without changing any limit."""
    limit = inotify_limit()
    warning = ('Inotify instance capacity probably exhausted; KDE filesystem '
               'monitoring may fail. Close unused applications. ')
    suggested = None
    if limit is None:
        warning += 'Current fs.inotify.max_user_instances unavailable; inspect as administrator.'
    else:
        warning += f'Current fs.inotify.max_user_instances=[{limit}]. '
        if 0 < limit < INOTIFY_LIMIT_MAX:
            # Twice the observed limit is a suggestion, not an automatic repair;
            # clamp to the kernel's supported integer range.
            suggested = min(2 * limit, INOTIFY_LIMIT_MAX)
            warning += ('Administrator may consider: sysctl -w '
                        f'fs.inotify.max_user_instances={suggested} '
                        '(temporary; choose an appropriate value). '
                        f'For persistence, add/update fs.inotify.max_user_instances = {suggested} '
                        'in /etc/sysctl.conf or a local /etc/sysctl.d/*.conf file.')
        else:
            # Zero cannot usefully be doubled, and the upper bound cannot increase.
            warning += 'No useful doubled value; administrator must assess the limit.'
    return {'state': 'instance-limit', 'warning': warning + ' Launch continues.',
            'current_limit': limit, 'suggested_limit': suggested}


def inotify_emfile():
    """Distinguish EMFILE's two meanings using an ordinary FD allocation.

    The probe runs in a short-lived CLI helper under the launch user's identity.
    Successful ordinary allocation establishes available FD capacity in this
    process at that instant, not in every application or for future launches.
    """
    try:
        # An unavailable optional diagnostic module must not affect other modes.
        # pylint: disable-next=import-outside-toplevel
        import resource
        soft, _ = resource.getrlimit(resource.RLIMIT_NOFILE)
    except (ImportError, OSError, ValueError):
        return {'state': 'ambiguous', 'warning': (
            'Inotify returned EMFILE; process descriptor limit unavailable. '
            'Instance exhaustion not established. Launch continues.')}
    # Unlike inotify_init1(), a plain open does not allocate an inotify instance.
    # This checks actual FD headroom even with sparse or high numbered FDs.
    try:
        descriptor = os.open('/dev/null', os.O_RDONLY | os.O_CLOEXEC)
    except OSError as exc:
        if exc.errno == errno.EMFILE:
            return {'state': 'process-fd-limit', 'warning': (
                f'Inotify returned EMFILE and ordinary FD allocation also failed '
                f'(RLIMIT_NOFILE soft=[{soft}]). Inspect process descriptor limits; '
                'instance exhaustion not established. Launch continues.')}
        return {'state': 'ambiguous', 'warning': (
            'Inotify returned EMFILE; ordinary FD allocation could not establish headroom. '
            'Instance exhaustion not established. Launch continues.')}
    try:
        os.close(descriptor)
    except OSError:
        return {'state': 'ambiguous', 'warning': (
            'Inotify returned EMFILE; ordinary FD probe cleanup could not be verified. '
            'Instance exhaustion not established. Launch continues.')}
    return inotify_instance_advisory()


def inotify_probe():
    """Attempt one empty inotify instance; always release a successful FD.

    No watches, polling, sysctl writes or D-Bus calls. A positive result is
    point-in-time availability only; it is not a reservation for the child.
    All results are advisory, including unavailable or ambiguous probes.
    """
    try:
        # Import only for this advisory; desktop/local-path modes do not need ctypes.
        # pylint: disable-next=import-outside-toplevel
        import ctypes
        # use_errno preserves the calling thread's errno across the libc call;
        # O_CLOEXEC prevents a descriptor leaking across an exec boundary.
        init = ctypes.CDLL(None, use_errno=True).inotify_init1
        init.argtypes = [ctypes.c_int]
        init.restype = ctypes.c_int
        ctypes.set_errno(0)
        descriptor = init(os.O_CLOEXEC)
    except (AttributeError, ImportError, OSError):
        return {'state': 'unavailable', 'warning': (
            'Inotify instance probe unavailable. Launch continues.')}
    if descriptor >= 0:
        try:
            os.close(descriptor)
        except OSError:
            # Do not retry close: on Linux the FD may already have been released.
            return {'state': 'unavailable', 'warning': (
                'Inotify probe cleanup could not be verified. Launch continues.')}
        return {'state': 'available', 'warning': None}
    failure = ctypes.get_errno()
    if failure == errno.EMFILE:
        return inotify_emfile()
    if failure == errno.ENFILE:
        state = 'system-fd-limit'
        warning = ('Inotify returned ENFILE: system-wide open-file capacity unavailable. '
                   'Inspect system file limits.')
    elif failure == errno.ENOMEM:
        state = 'memory'
        warning = 'Inotify returned ENOMEM: kernel memory unavailable.'
    else:
        state = 'unavailable'
        warning = (
            'Inotify instance probe unavailable '
            f'({errno.errorcode.get(failure, "unknown errno")}).'
        )
    return {'state': state, 'warning': warning + ' Launch continues.'}


# config is a retained positional argument in the Bash caller's interface;
# path resolution is deliberately HOME-relative, not config-relative
# pylint: disable-next=unused-argument
def local_path(target, config):
    """Resolve a local Dolphin target to an existing, accessible directory.

    Args:
        target: path from the launch recipe; empty means the user's home;
            relative paths are interpreted beneath HOME, not the config file
        config: retained positional argument from the Bash caller; unused for
            resolution so moving the config does not change its target paths

    Returns:
        absolute string path, with filesystem symlinks resolved

    Raises:
        ValueError: invalid syntax or inaccessible/non-directory path
        OSError: filesystem resolution fails, including a nonexistent target
    """
    # paths are literal data, not shell commands;
    # ord() returns the Unicode code point of each character;
    # reject ASCII C0 controls (U+0000..U+001F) and DEL (U+007F);
    # also reject '://' since URI-like targets are handled elsewhere
    if (
        any(ord(char) < 32 or ord(char) == 127 for char in target)
        or '://' in target
    ):
        raise ValueError(
            'Dolphin local target must be a local directory, '
            'without controls or URL schemes'
        )
    path = Path(target) if target else Path.home()
    if not path.is_absolute():
        # relative targets are resolved beneath HOME, not the config directory;
        # an empty target already selected Path.home() above
        path = Path.home() / path
    # resolve symlinks and require existence before testing the final target;
    # neither Path() nor this function executes target text
    path = path.resolve(strict=True)

    # require a directory with read and search permission, then return its
    # resolved pathname as a plain string
    # (R_OK and X_OK request directory read/search access at preflight time;
    # this is not a guarantee that permissions stay unchanged before launch)
    if not path.is_dir() or not os.access(path, os.R_OK | os.X_OK):
        raise ValueError(
            'Dolphin local target must be an existing readable directory'
        )
    return str(path)


class Desktops:
    """Operate on KWin desktops through one pinned D-Bus connection owner.

    The well-known org.kde.KWin service name may change owners on a restart;
    self.owner stores the unique connection name observed at initialization
    Subsequent snapshots refuse a different owner rather than silently using
    a replacement KWin session; this is not a transaction or a desktop lock
    """

    def __init__(self, bus):
        """Select KWin's desktop manager and verify the required method shape.

        Args:
            bus: dbus-python session-bus connection (supplied by main)

        Raises:
            ValueError: KWin does not expose createDesktop with input types
                'u' (D-Bus uint32 position) and 's' (string name)
            D-Bus/XML exceptions: owner, introspection or proxy setup fails
        """
        # local import keeps path validation independent of dbus-python
        # pylint: disable-next=import-outside-toplevel
        import dbus
        self.bus = bus

        # obtain the current KWin owner's unique D-Bus name (e.g. :1.42);
        # address that owner directly, so a KWin restart cannot silently
        # redirect subsequent requests to a different process
        self.owner = str(bus.get_name_owner('org.kde.KWin'))
        proxy = bus.get_object(
            self.owner, '/VirtualDesktopManager', introspect=False
        )

        # proxy creation disabled automatic introspection; explicitly request
        # XML with a three-second timeout to inspect createDesktop arguments
        xml = dbus.Interface(
            proxy, 'org.freedesktop.DBus.Introspectable'
        ).Introspect(timeout=3)
        root = ET.fromstring(str(xml))

        # ElementTree XPath selects createDesktop within the named interface;
        # a missing <arg> direction defaults to "in"; exclude "out" arguments
        method = root.find(
            f"./interface[@name='{INTERFACE}']/method[@name='createDesktop']"
        )
        if (
            method is None
            or [
                arg.get('type')
                for arg in method.findall('arg')
                if arg.get('direction', 'in') == 'in'
            ] != ['u', 's']
        ):
            raise ValueError(
                'supported KWin createDesktop interface unavailable'
            )

        # expose the same proxy through two D-Bus interface views:
        # Properties reads inventory; INTERFACE provides createDesktop;
        # neither interface launches nor owns managed application windows
        self.properties = dbus.Interface(
            proxy, 'org.freedesktop.DBus.Properties'
        )
        self.manager = dbus.Interface(proxy, INTERFACE)

    def snapshot(self):
        """Return the current owner's ordered desktop inventory as plain data.

        Returns:
            {'owner': unique_bus_owner, 'ids': [desktop_id, ...],
             'count': desktop_count}; IDs are ordered by zero-based position

        Raises:
            ValueError: KWin owner changed, or inventory is noncontiguous,
                incorrectly sized, missing IDs, duplicated or out of bounds
            D-Bus/data conversion exceptions: the property query is invalid
        """
        # each read verifies the well-known name still points to this owner;
        # the proxy itself remains directed at the pinned unique owner
        if str(self.bus.get_name_owner('org.kde.KWin')) != self.owner:
            raise ValueError('KWin session owner changed')
        values = self.properties.GetAll(INTERFACE, timeout=3)
        # KWin 'desktops' entries begin with (position, persistent ID, ...);
        # sorted() orders pairs by position regardless of D-Bus array order
        entries = sorted(
            (int(item[0]), str(item[1]))
            for item in values['desktops']
        )
        count = int(values['count'])
        # enforce a bounded, exact 0..count-1 position sequence and one
        # distinct nonempty ID per desktop; do not trust count alone
        # this 256 guard validates the API inventory, not plan_defaults' limit
        if (not 1 <= count <= 256 or len(entries) != count or
                [item[0] for item in entries] != list(range(count)) or
                len({item[1] for item in entries if item[1]}) != count):
            raise ValueError('inconsistent KWin desktop inventory')
        return {
            'owner': self.owner,
            'ids': [item[1] for item in entries],
            'count': count,
        }

    def append_desktop(self):
        """Request one more KWin desktop; do not remove, rename or switch any.

        Uses the dbus-python UInt32 wrapper to preserve the method's 'u' wire
        type; KWin clamps an oversized position to the current desktop count
        The empty name requests KWin's default desktop name
        """
        # dbus-python is needed only for KWin desktop operations
        # pylint: disable-next=import-outside-toplevel
        import dbus
        # uint32 maximum requests an append even if a concurrent actor added
        # a desktop since the last snapshot; no desktop ID is guessed here
        self.manager.createDesktop(
            dbus.UInt32(0xffffffff), '', timeout=3
        )

    def ensure(self, required, baseline, create=False):
        """Verify capacity or append desktops without losing baseline identity.

        Args:
            required: minimum desktop count requested by the launch plan
            baseline: prior snapshot of {'owner', 'ids', 'count'};
                captured before confirmation and reused for consistency
            create: False verifies without changes (including between
                launches); True permits provisioning after confirmation

        Returns:
            latest validated inventory in the same form as snapshot()

        Raises:
            ValueError: owner/prefix changed, creation was disallowed, the
                desktop API failed or a requested addition made no progress

        Side effects:
            create=True may append desktops; all successful additions remain
            even if this or a later attempt fails; this is not atomic rollback
        """
        # bound requested capacity independently of the configured plan limit
        if not 1 <= required <= 256:
            raise ValueError('invalid required desktop count')
        if baseline['owner'] != self.owner:
            raise ValueError(
                'KWin session changed since confirmation preflight'
            )
        current = self.snapshot()
        original = baseline['ids']
        # preserve the entire pre-confirmation ID sequence as a prefix;
        # concurrent appends are allowed, but deletion/reordering is refused
        if current['ids'][:len(original)] != original:
            raise ValueError(
                'existing desktops removed or reordered since preflight'
            )
        while current['count'] < required:
            # verify is deliberately read-only; provision is the sole mode
            # permitted to change KWin desktop capacity after confirmation
            if not create:
                raise ValueError(
                    f"required {required}, "
                    f"observed {current['count']} desktops"
                )
            before = current
            # KWin supplies the name and placement; a failed D-Bus request
            # retains any desktops already appended on preceding iterations
            try:
                self.append_desktop()
            except Exception as exc:
                # chain the original exception for debugging without claiming
                # that any previous successful addition was rolled back
                raise ValueError(
                    f"desktop creation failed: required {required}, "
                    f"observed {before['count']}; "
                    f"partial additions retained: {exc}"
                ) from exc
            # D-Bus create may return before inventory reflects a new desktop;
            # poll with a two-second monotonic deadline to avoid clock jumps;
            # D-Bus reads have separate timeouts, so wall time may exceed it
            deadline = time.monotonic() + 2
            while True:
                current = self.snapshot()
                # even while polling, previously observed IDs must be stable;
                # a concurrent append may increase count, never replace old IDs
                if current['ids'][:len(before['ids'])] != before['ids']:
                    raise ValueError(
                        'desktop inventory changed during append'
                    )
                if current['count'] > before['count']:
                    break
                if time.monotonic() >= deadline:
                    raise ValueError(
                        "desktop creation made no progress "
                        "(capacity/API limit); "
                        f"required {required}, observed {current['count']}; "
                        "partial additions retained"
                    )
                # avoid a busy loop while waiting for KWin property updates
                time.sleep(.05)
        return current


def main():
    """Dispatch the launch-resource CLI and emit exactly one JSON result.

    Modes/arguments:
        inotify: JSON object containing point-in-time instance advisory
        local-path TARGET CONFIG: JSON string containing normalized directory
        snapshot: JSON object containing current KWin desktop inventory
        provision REQUIRED BASELINE_JSON: append desktops only after
            confirmation
        verify REQUIRED BASELINE_JSON: check capacity without adding desktops

    Returns:
        0 on success, with JSON on stdout; 1 on failure, with a diagnostic
        on stderr and no success JSON; failures do not trigger desktop rollback
    """
    try:
        # argument access and JSON decoding are inside the common error path;
        # a missing/malformed argument returns a controlled nonzero status
        mode = sys.argv[1]
        if mode == 'local-path':
            # no session bus or KWin connection is needed for local paths;
            # CONFIG is a compatibility argument, not the relative-path base
            result = local_path(sys.argv[2], sys.argv[3])
        elif mode == 'inotify':
            result = inotify_probe()
        else:
            # D-Bus is imported only in desktop modes; resolve the KWin owner
            # and validate createDesktop before dispatching the requested mode
            # keep the local-path CLI usable without dbus-python installed
            # pylint: disable-next=import-outside-toplevel
            import dbus
            desktops = Desktops(dbus.SessionBus())
            if mode == 'snapshot':
                result = desktops.snapshot()
            elif mode in ('provision', 'verify'):
                # argv arrives as strings from the Bash wrapper; int validates
                # capacity and json.loads decodes the earlier snapshot;
                # only provision enables mutation, never verify
                result = desktops.ensure(
                    int(sys.argv[2]),
                    json.loads(sys.argv[3]),
                    mode == 'provision',
                )
            else:
                raise ValueError('unknown resource action')
        # JSON quoting preserves path characters and desktop IDs as data;
        # stdout is reserved for the machine-readable result
        print(json.dumps(result))
        return 0
    # convert all CLI errors into stderr and status 1 without a traceback;
    # this boundary includes D-Bus and unexpected runtime failures
    # pylint: disable-next=broad-exception-caught
    except Exception as exc:
        # uniform stderr/status contract for failed validation or D-Bus calls;
        # no automatic undo is attempted for desktops already created
        print(
            f'Launch resource check failed: {exc}; '
            'no automatic desktop rollback',
            file=sys.stderr,
        )
        return 1


if __name__ == '__main__':
    # direct execution returns the status of main() to the Bash caller
    sys.exit(main())
