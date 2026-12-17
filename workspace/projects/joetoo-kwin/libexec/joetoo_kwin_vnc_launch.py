#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# intentionally waive pylint's default 1000-line module limit;
# extensive docstrings and inline comments support novice-maintainer
# comprehension of viewer registration, SSH tunnel supervision,
# process ownership and cleanup qualification;
# reconsider structural decomposition during the version 2 review
# pylint: disable=too-many-lines
"""supervise a dedicated SSH tunnel and TigerVNC viewer for one managed launch

joetoo-kwin's Bash launch_configured_window() invokes this helper with a
JSON job on stdin; launch() is the short-lived frontend; it validates the
job, starts a detached Python worker and reports local registration and
placement results as JSON to the Bash caller

Supervisor owns the SSH master and viewer Popen handles in the worker;
joetoo-kwind arms the X11/XWayland identity observer before viewer startup,
correlates the actual viewer PID with desktop-role and KWin UUID evidence,
and manages registration and placement; the broker does not own the SSH
or viewer child processes; restarting the broker does not stop them

use a dedicated noninteractive SSH master and loopback forward, not a
shared master, SSH backgrounding or TigerVNC's own -via tunnel; no password
or remote authentication result is supplied by the job; normal SSH
configuration, agent and host trust can still affect startup

use a private runtime directory for the control socket, JSON status and
cancel/ack/worker-exited markers; retain the worker after a successful
frontend return to supervise the viewer and its tunnel until viewer exit
or explicit worker interruption; an exception during cancellation
reconciliation protects an existing viewer rather than assuming that a
missing reply authorizes destruction

local desktop readiness and placement do not prove remote authentication
or session usability; continuation after a failed launch requires both
worker cleanup evidence and a fresh, compatible broker snapshot
"""
import json  # encode/decode jobs, broker replies and worker status
import secrets  # generate a per-launch random correlation nonce
import os  # environment, PIDs, descriptors and process groups
import re  # recognize local DISPLAY and D-Bus reply syntax
from pathlib import Path  # construct runtime directory and marker paths
import select  # poll the frontend pidfd for process exit
import shutil  # discover programs and remove private runtime trees
import signal  # handle frontend and worker interruption signals
import socket  # ask the kernel for an available loopback port
import stat  # inspect runtime directory and status file metadata
import subprocess  # spawn, wait for and stop owned processes
import sys  # Python executable, argv, stdin and exit status
import tempfile  # create a private per-launch runtime directory
import time  # monotonic deadlines and polling intervals
# validate endpoint and policy offline
from joetoo_kwin_vnc_target import target, settings
# locate libxcb for the prerequisite check
from joetoo_kwin_vnc_identity import ctypes_library

# D-Bus well-known service name and interface share the same string; PATH is
# the object path, not a filesystem pathname; individual transactions pin the
# unique service owner, while method names retain the stable interface
BUS = 'org.joetoo.KWinBridge'
PATH = '/org/joetoo/KWinBridge'


def dbus(method, *args, timeout, destination=BUS):
    """invoke one broker method through qdbus6 with a bounded subprocess wait

    Args:
        method: unqualified method name on org.joetoo.KWinBridge
        *args: method arguments converted individually to strings
        timeout: subprocess timeout in seconds; keyword-only
        destination: well-known service name or pinned unique owner

    Returns:
        str: stripped stdout; caller interprets JSON, status text or an
            empty reply

    Raises:
        RuntimeError: nonzero qdbus6 status, with selected diagnostic text
        OSError, subprocess.TimeoutExpired: execution or timeout failure

        do not interpret a successful D-Bus call as successful registration
        or placement; inspect the method-specific reply separately
    """
    # construct a literal argv list, not a shell command; map(str, args)
    # converts each positional argument and * expands the iterator into
    # separate argv elements; the interface prefix remains BUS even for a
    # unique owner; capture both streams as text; check=False allows controlled
    # interpretation of a nonzero exit instead
    # of automatically raising CalledProcessError
    r = subprocess.run(
        ['qdbus6', destination, PATH, BUS + '.' + method, *map(str, args)],
        capture_output=True, text=True, timeout=timeout, check=False)
    if r.returncode:
        # stderr may contain untrusted argument echoes or remote diagnostic
        # text; extract only a recognized error-name pattern and select a fixed
        # local message rather than returning the complete stderr or traceback
        # search for the broker or standard D-Bus error namespace followed by a
        # single alphanumeric/underscore component; the regex is a pattern
        # filter, not a complete allowlist of specific error names
        name = re.search(
            r'org\.(?:joetoo\.KWinBridge|freedesktop\.DBus\.Error)\.'
            r'[A-Za-z0-9_]+',
            r.stderr)
        # these are recognized substrings from broker rejection messages;
        # return a fixed copy from this tuple,
        # not the surrounding received text
        details = (
            'Broker requires a local DISPLAY for the X11/XWayland '
            'identity observer',
            'X11 identity observer startup timed out',
            'X11 identity observer exited',
            'X11 identity observer pipe closed',
            'Resident cannot resolve X11/XWayland viewer identity',
            'Managed desktop/slot conflict',
            'Viewer readiness or cleanup is pending',
            'Previous request has not completed',
            'Initial layout is still active',
            'diagnostic correlation is still active',
            'managed correlation is still active',
            'Invalid VNC operational bounds', 'Invalid viewer layout',
            'Identity startup bound must be below the D-Bus bound')
        # the generator yields matching messages in tuple order; next() selects
        # the first match or its supplied fallback when none match; this is a
        # presentation classification, not a machine-readable recovery receipt
        detail = next(
            (message for message in details if message in r.stderr),
            'Unclassified broker rejection; inspect the broker log')
        # group(0) returns the complete regex match; use a fixed label when
        # there was no match; report the method
        # and selected detail as RuntimeError
        raise RuntimeError(
            'Broker call failed: ' + method + ' ['
            + (name.group(0) if name else 'D-Bus error') + ']: ' + detail)
    # remove surrounding whitespace only; do not parse or validate the
    # method-specific content here
    return r.stdout.strip()


def broker_owner(timeout):
    """resolve the broker's well-known name to its current unique bus owner

    Args:
        timeout: qdbus6 subprocess timeout in seconds

    Returns:
        str: unique name in colon-number-dot-number form, e.g. :1.20

    Raises:
        RuntimeError: malformed reply
        OSError, subprocess.SubprocessError: execution failure or timeout
    """
    # ask the session bus daemon itself for the current owner; unlike dbus(),
    # check=True propagates nonzero exit as CalledProcessError; no owner is
    # accepted on command failure
    r = subprocess.run(
        ['qdbus6', 'org.freedesktop.DBus', '/org/freedesktop/DBus',
         'org.freedesktop.DBus.GetNameOwner', BUS],
        capture_output=True, text=True, timeout=timeout, check=True)
    # fullmatch requires the entire stripped reply to match the unique-name
    # form used by this implementation; a well-known name is insufficient for
    # pinning a transaction to one broker process
    name = r.stdout.strip()
    if not re.fullmatch(r':[0-9]+\.[0-9]+', name):
        raise RuntimeError('Broker owner unavailable')
    return name


def read_status(folder):
    """read one private worker status file and check its basic envelope

    Args:
        folder: Path to the per-launch private runtime directory

    Returns:
        dict: JSON object with a recognized state; not a complete schema check

    Raises:
        OSError: open, metadata, read or close failure (including absent file)
        RuntimeError: unsafe file metadata or exceeded byte budget
        ValueError: invalid JSON or basic state schema

        launch() separately checks nonce, worker PID and cleanup evidence;
        this helper does not establish broker ownership or remote usability
    """
    # open read-only and refuse a final-component symbolic link; O_NONBLOCK
    # avoids blocking on a FIFO before fstat can reject it; checks apply to the
    # opened object, not a separate pathname lookup; this is not an ancestor
    # path validation mechanism
    fd = os.open(folder / 'status',
                 os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        # inspect the descriptor's actual file type, effective-user ownership,
        # exact owner-only read/write mode, single hard link and 64 KiB size
        # ceiling; S_IMODE extracts permission/special bits from the combined
        # mode field; reject nonregular or unexpected
        # objects before reading their contents
        st = os.fstat(fd)
        if (not stat.S_ISREG(st.st_mode)
                or st.st_uid != os.geteuid()
                or stat.S_IMODE(st.st_mode) != 0o600
                or st.st_nlink != 1 or st.st_size > 65536):
            raise RuntimeError('Unsafe VNC status')
        # read one byte beyond the accepted size to detect overflow even if the
        # file changed after fstat; this is a
        # single bounded read, not a retry loop
        raw = os.read(fd, 65537)
        if len(raw) > 65536:
            raise RuntimeError('VNC status budget exceeded')
        # json.loads accepts bytes and decodes JSON; require a dict before
        # using its get() method; an absent state yields None and is rejected
        # by membership; other fields are interpreted later by the frontend
        value = json.loads(raw)
        if (not isinstance(value, dict) or value.get('state') not in
                ('pending', 'completed', 'failed', 'cancelled', 'unresolved')):
            raise ValueError('Invalid VNC status schema')
        return value
    # the raw descriptor belongs to this helper; close even if decoding or
    # schema validation raises; no file-object ownership transfer is involved
    finally:
        os.close(fd)


def ssh_argv(endpoint, control):
    """construct the argv for a dedicated, noninteractive SSH control master

    Args:
        endpoint: dict returned by joetoo_kwin_vnc_target.target(); host,
            optional user and SSH port; remote VNC port is used later
        control: private control-socket Path or string

    Returns:
        list[str]: literal SSH argument vector; no subprocess started here

        ordinary SSH configuration remains in effect except for the options
        explicitly overridden below; no password is included in this argv
    """
    # -N: no remote command; -T: no pseudo-terminal; -M: master mode;
    # -S selects this transaction's private multiplexing socket
    args = ['ssh', '-N', '-T', '-M', '-S', str(control),
            '-oControlMaster=yes',
            # keep the master in the foreground as an owned child;
            # no persistence after master exit or post-authentication fork;
            # fail if requested forwarding setup cannot be established
            '-oControlPersist=no', '-oForkAfterAuthentication=no',
            '-oExitOnForwardFailure=yes',
            # do not expose local forwards on wildcard interfaces or
            # inherit configured forwards; require already trusted hosts
            '-oGatewayPorts=no', '-oClearAllForwardings=yes',
            '-oStrictHostKeyChecking=yes',
            # no interactive SSH password/confirmation prompts; no agent
            # or X11 forwarding; no configured local or remote commands
            '-oBatchMode=yes', '-oForwardAgent=no', '-oForwardX11=no',
            '-oPermitLocalCommand=no', '-oRemoteCommand=none']
    # an omitted SSH port is represented by None; omit -p in that case so
    # OpenSSH selects its configured/default port; an explicit port is a
    # separate decimal argv element
    if endpoint['ssh_port'] is not None:
        args += ['-p', str(endpoint['ssh_port'])]
    # conditional expression prefixes user@ only when supplied; otherwise let
    # SSH resolve the configured/default user; -- ends option parsing; return a
    # new list by concatenation without launching a shell
    destination = ((endpoint['user'] + '@' if endpoint['user'] else '')
                   + endpoint['host'])
    return args + ['--', destination]


def control_argv(control, endpoint, command, forwarding=None):
    """construct one control request for the already owned SSH master

    Args:
        control: path of this transaction's control socket
        endpoint: validated endpoint mapping; host supplies destination operand
        command: OpenSSH -O control command, e.g. check or forward
        forwarding: optional -L argument for the requested loopback forward

    Returns:
        list[str]: literal argv for subprocess.run; no request issued here
    """
    # -F /dev/null excludes ordinary SSH config from these control requests; -S
    # selects the private master socket and -O requests a multiplex operation
    # rather than a new independent SSH session; this relies on the per-launch
    # socket path, not discovery of a shared master
    args = ['ssh', '-F', '/dev/null', '-S', str(control), '-O', command]
    # only a forwarding request carries -L; require its setup to succeed;
    # control check does not request a forward; -- ends option parsing
    if forwarding:
        args += ['-L', forwarding, '-oExitOnForwardFailure=yes']
    return args + ['--', endpoint['host']]


def free_port():
    """obtain a candidate IPv4 loopback port for the local SSH forward

    Returns:
        int: port selected by the kernel; the temporary socket is closed
            before the caller requests forwarding, so the port is not reserved

    Raises:
        OSError: socket creation, bind or address lookup failed
    """
    # AF_INET selects IPv4; SOCK_STREAM selects TCP; binding to port zero asks
    # the kernel to allocate a free port on 127.0.0.1; getsockname returns
    # (host, port), so index 1 supplies the number; the with block closes the
    # socket even on return or exception; start_tunnel() handles forward races
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def stop_owned(process, timeout):
    """stop and reap only a child session created by this supervisor

    Args:
        process: owned subprocess.Popen handle or None if not created
        timeout: seconds allowed for each bounded wait on a live child

    Returns:
        None: no child, or signal/wait sequence returned normally

    Raises:
        OSError, subprocess.SubprocessError: signal or wait failure

        callers must pass only children created with start_new_session=True;
        this function does not search for or select processes by name
    """
    # None means no owned child was acquired; there is nothing to stop
    if process is None:
        return
    # poll() returns None while the child is running; otherwise it returns its
    # exit status; start_new_session=True makes the new child a session and
    # process-group leader, so its PID identifies the owned group here; signal
    # the group rather than unrelated viewer or SSH processes
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGTERM)
        # allow normal termination and collect the exit status with wait(); on
        # TimeoutExpired escalate to SIGKILL for this same owned group and wait
        # again; a second timeout propagates
        # instead of declaring cleanup successful
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=timeout)
    else:
        # the child already exited according to poll(); collect its exit status
        # without signalling a terminated process group
        process.wait()


def write_status(folder, payload):
    """publish a JSON worker status using same-directory name replacement

    Args:
        folder: private transaction directory containing the status files
        payload: JSON-serializable status mapping

    Returns:
        None: serialization, closure and replacement returned normally

    Raises:
        OSError, TypeError, ValueError: file or serialization failure

        publication is a name replacement, not a durable fsync checkpoint;
        the fixed status.tmp entry may remain after failure; readers open
        only status, never the staging filename
    """
    # stage beside the final file so replacement stays on the same filesystem;
    # this is the worker's private fixed
    # staging pathname, not a shared temp file
    temporary = folder / 'status.tmp'
    # open writable, creating with owner read/write permissions if absent;
    # truncate an existing staging file and reject a final-component symlink;
    # the creation mode is subject to umask and does not reset existing mode
    fd = os.open(temporary,
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    # retain raw descriptor ownership independently of Python's file wrapper;
    # closefd=False means the wrapper's context manager closes the wrapper, not
    # the descriptor; the outer finally releases the fd even if fdopen() fails
    # before returning a wrapper; this preserves the F1 correction
    try:
        with os.fdopen(fd, 'w', closefd=False) as stream:
            json.dump(payload, stream)
    finally:
        os.close(fd)
    # only after serialization and both close operations succeed, replace the
    # published name; readers see the old or new named file, not a partially
    # written staging file; no fsync or directory durability claim is made
    temporary.replace(folder / 'status')


# the worker retains one transaction's broker identity, owned children and
# frontend lifetime state together across registration and cleanup
# pylint: disable-next=too-many-instance-attributes
class Supervisor:
    """own one worker's SSH/viewer lifecycle and broker registration attempt

    run() arms the broker observer, starts a dedicated tunnel and viewer,
    reports readiness and placement, reconciles cancellation when necessary,
    and retains enrolled or potentially enrolled viewers until ordinary exit
    or explicit worker interruption

    instance attributes keep process handles, request IDs, broker owner/source,
    frontend lifetime evidence and cleanup state together; do not detach
    these into independent transactions merely to reduce the attribute count
    """
    def __init__(self, job, folder):
        """initialize one worker from the frontend job and private directory

        Args:
            job: mapping with target, layout, bounds, optional restore
                intent, frontend_pid and nonce supplied by launch()
            folder: Path to the already created private runtime directory

        Raises:
            ValueError, KeyError, OSError: input or pidfd acquisition
                failure; no SSH or viewer child is started here
        """

        # retain the input mapping and private directory; settings() produces
        # the validated operational bounds; target() parses and normalizes the
        # SSH/VNC endpoint without making a connection
        self.job = job
        self.folder = folder
        self.bounds = settings(job)
        self.endpoint = target(job['target'])
        # None means that the corresponding Popen handle has not been acquired;
        # these handles are assigned immediately on successful child creation
        self.ssh = None
        self.viewer = None
        # registration and placement are different broker request IDs; empty
        # strings mean the worker has not yet obtained those IDs; registered
        # records positive broker enrollment,
        # not the completion of local placement
        self.registration = ''
        self.placement = ''
        self.registered = False
        # worker signal handlers set interrupted for explicit cancellation;
        # owner and source are pinned later from the broker; protected is set
        # when a viewer exists but cancellation evidence
        # is unavailable, so it must be retained
        self.interrupted = False
        self.owner = None
        self.source = None
        self.protected = False
        # the master socket lives only within this transaction's directory;
        # pidfd_open obtains a Linux process descriptor for the frontend PID;
        # readability later indicates process exit without relying on PID
        # reuse; this does not independently
        # authenticate the frontend job or its PID
        self.control = folder / 'ssh'
        self.parent_fd = os.pidfd_open(job['frontend_pid'])

    def cancelled(self):
        """return whether pre-handoff cancellation has been requested

        Returns:
            bool: explicit worker interruption, frontend cancel marker or
                readable frontend pidfd; a descriptor polling error propagates

            called before lifetime supervision releases parent_fd
        """
        # short-circuit the or expression: check explicit signal state, then
        # the private cancel marker, then poll the frontend pidfd;
        # select.select returns (readable, writable, exceptional) lists; index
        # 0 selects the readable list; timeout zero makes this a nonblocking
        # check; bool(list) is true when the frontend descriptor is readable
        return (self.interrupted or (self.folder / 'cancel').exists()
                or bool(select.select([self.parent_fd], [], [], 0)[0]))

    def pause(self):
        """reject pre-handoff cancellation before sleeping

        Raises:
            RuntimeError: cancellation detected; no sleep is performed

            convert the configured millisecond interval to seconds for sleep()
        """
        # every retry pauses through this helper so cancellation can terminate
        # startup or registration polling without waiting for the full deadline
        if self.cancelled():
            raise RuntimeError('Launch cancelled before handoff')
        time.sleep(self.bounds['vnc_supervisor_poll_interval_ms'] / 1000)

    def call(self, method, *args):
        """call the broker while the pinned unique owner remains current

        Args:
            method: unqualified broker method name
            *args: positional arguments forwarded to dbus()

        Returns:
            str: stripped method reply

        Raises:
            RuntimeError: missing/replaced owner or broker rejection
            OSError, subprocess.SubprocessError: failed bounded subprocess call
        """
        # convert the configured D-Bus milliseconds to seconds; reject before
        # sending if no owner was pinned or the current well-known owner
        # differs; short-circuit avoids an
        # unnecessary lookup when owner is None
        timeout = self.bounds['vnc_dbus_timeout_ms'] / 1000
        if self.owner is None or broker_owner(timeout) != self.owner:
            raise RuntimeError('Broker owner changed or unavailable')
        # send to the unique destination even if the well-known name changes
        # after the lookup; *args preserves the positional method arguments
        return dbus(method, *args, timeout=timeout, destination=self.owner)

    def start_tunnel(self):
        """start the owned SSH master and establish its loopback forward

        Returns:
            int: local TCP port on which the master accepted the forward

        Raises:
            RuntimeError: startup, cancellation or forwarding failure
            OSError, subprocess.SubprocessError: child or control-call failure

            retain self.ssh across both phases and later viewer supervision;
            one monotonic deadline covers master readiness and forwarding;
            a successful forward does not prove remote VNC readiness
        """
        # spawn the literal SSH argv without a shell; DEVNULL prevents
        # inherited terminal I/O and discards raw diagnostics;
        # start_new_session establishes an independently owned group for
        # stop_owned(); close_fds prevents inheritance of unrelated
        # descriptors, including the frontend pidfd
        # keep the master alive until viewer supervision ends; do not wait
        # at the end of the startup scope
        # pylint: disable-next=consider-using-with
        self.ssh = subprocess.Popen(
            ssh_argv(self.endpoint, self.control), stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True, close_fds=True)
        # time.monotonic is independent of wall-clock adjustment; convert the
        # configured millisecond budget to seconds once; readiness is
        # established by a successful control
        # check, not just the appearance of a socket
        deadline = (time.monotonic()
                    + self.bounds['vnc_ssh_start_timeout_ms'] / 1000)
        ready = False
        while time.monotonic() < deadline:
            # a terminated master cannot supply a tunnel; the exit alone does
            # not identify the actual authentication,
            # trust or transport failure
            if self.ssh.poll() is not None:
                raise RuntimeError(
                    'SSH exited; key/agent, host trust or transport '
                    'may be incompatible with noninteractive mode')
            # the control socket may not yet exist; once present, ask that
            # exact master to respond to -O check; do
            # not infer readiness from existence alone
            if self.control.exists():
                try:
                    # cap this individual wait by both the D-Bus-derived call
                    # bound and remaining SSH startup time; max(.001, ...)
                    # avoids a zero/negative timeout if the deadline was
                    # crossed after the loop test; capture output without
                    # reporting it; check=False lets a
                    # nonzero result trigger another poll
                    r = subprocess.run(
                        control_argv(self.control, self.endpoint, 'check'),
                        capture_output=True, check=False,
                        timeout=min(self.bounds['vnc_dbus_timeout_ms'] / 1000,
                                    max(.001, deadline - time.monotonic())))
                    if r.returncode == 0:
                        ready = True
                        break
                # a timed-out readiness check can be retried within the startup
                # budget; other subprocess errors propagate to run() for
                # cancellation reconciliation
                except subprocess.TimeoutExpired:
                    pass
            self.pause()
        # if no successful check was obtained, do not attempt a forward
        if not ready:
            raise RuntimeError(
                'SSH startup timed out; authentication/transport '
                'outcome unverified')
        # limit candidate ports by both count and the original startup
        # deadline; the underscore loop variable is unused because only the
        # attempt count matters
        for _ in range(self.bounds['vnc_local_port_attempts']):
            if time.monotonic() >= deadline:
                break
            # free_port() releases its temporary bind before SSH can claim the
            # port; -L syntax is local bind address:local port:remote
            # host:remote port; both addresses are loopback, but the
            # destination is interpreted on the SSH server; the f-string
            # inserts the kernel-selected local port and the validated remote
            # VNC port; the viewer will use the local port only
            port = free_port()
            forwarding = (f'127.0.0.1:{port}:127.0.0.1:'
                          f'{self.endpoint["vnc_port"]}')
            # request the forward on the existing master; bound this subprocess
            # by remaining startup time, with a one-millisecond minimum;
            # returncode zero means the forwarding request succeeded; nonzero
            # may indicate a bind race or forwarding restriction, so retry
            # another port after cancellation check; a forwarding
            # TimeoutExpired is not caught here
            r = subprocess.run(
                control_argv(self.control, self.endpoint, 'forward',
                             forwarding),
                capture_output=True, check=False,
                timeout=max(.001, deadline - time.monotonic()))
            if r.returncode == 0:
                return port
            self.pause()
        # no accepted forward within the attempts/deadline; report a fixed
        # possible-cause diagnostic rather than
        # claiming a verified remote failure
        raise RuntimeError('SSH forwarding failed; local port collision or '
                           'forwarding restriction possible')

    # retain the transaction ordering and cancellation reconciliation for V1;
    # decomposition is a separate architectural change
    # pylint: disable-next=too-many-locals,too-many-branches,too-many-statements
    def run(self):
        """register, place and supervise the viewer for one configured launch

        Returns:
            None: worker lifecycle reached its normal end; the terminal
                launch result is published separately in the status file

            arm the broker observer before starting the viewer; pin owner
            and observation source for registration/cancellation; supply
            the actual viewer PID, never a launcher-selected KWin UUID

            separate registration from placement and worker lifetime; preserve
            enrolled or potentially enrolled viewers despite lost replies or
            status-publication failure; report unresolved cleanup rather than
            allowing subsequent configured entries on uncertain evidence

        Raises:
            failures from status publication, teardown or other operations
            outside the handled launch exceptions may reach the entry point
        """
        # initialize a conservative failure result before acquiring any broker
        # or child resources; handed_off is a local terminal-placement flag,
        # not proof that the frontend has read or acknowledged the status file
        outcome = {
            'state': 'failed',
            'detail': 'Viewer did not start',
            'registration_request_id': '',
            'placement_request_id': '',
        }
        handed_off = False
        # registration, polling and cancellation reconciliation share state;
        # keep the nested transaction guards in their original order
        # pylint: disable-next=too-many-nested-blocks
        try:
            # resolve the broker's unique bus owner before using transaction
            # methods; RegistryStatus supplies current observation facts;
            # require actual Boolean True synchronization and retain its source
            # identifier for later cleanup reconciliation; an observation
            # source can change even across broker work
            self.owner = broker_owner(
                self.bounds['vnc_dbus_timeout_ms'] / 1000)
            initial = json.loads(self.call('RegistryStatus'))
            if initial['observation']['synchronized'] is not True:
                raise RuntimeError('Observation unavailable')
            self.source = initial['observation']['source']
            # construct only the layout fields needed for
            # SubmitManagedViewerLaunch; the dictionary comprehension iterates
            # the listed keys and copies values from the job; update adds
            # validated bounds; the optional restore intent is separately
            # validated, not treated as arbitrary job metadata
            spec = {key: self.job[key] for key in
                    ('desktop', 'slot', 'x', 'y', 'width', 'height')}
            spec.update(self.bounds)
            # ordinary launches have no restore intent; avoid loading
            # persistence validation unless this job includes one; intent()
            # validates the recipe and returns the
            # data sent with the broker request
            if 'intent' in self.job:
                # ordinary launches do not need restore-intent validation
                # pylint: disable-next=import-outside-toplevel
                from joetoo_kwin_persistence import intent
                spec['intent'] = intent(self.job['intent'])
            # serialize the specification as one JSON argument; the broker
            # creates the observation and private registration/placement
            # requests before viewer startup; the reply supplies two IDs, not a
            # managed-window UUID or proof of enrollment; retain both for
            # subsequent polling and cancellation
            ids = json.loads(
                self.call('SubmitManagedViewerLaunch', json.dumps(spec)))
            self.registration = ids['registration_request_id']
            self.placement = ids['placement_request_id']
            # publish progress for the frontend before attempting the SSH
            # startup; pending records do not claim a final outcome and need
            # not contain the terminal correlation fields; start_tunnel returns
            # only after a forward request is accepted by the owned master
            write_status(self.folder, {
                'state': 'pending',
                'detail': 'Starting dedicated noninteractive SSH tunnel',
            })
            port = self.start_tunnel()
            # the viewer itself owns the windows; provide its PID, not the
            # worker or SSH master's PID; TigerVNC 1.16.2 DesktopWindow/tunnel
            # behavior requires an explicit empty -via argument to override
            # saved viewer tunnel settings; its mktunnel() is called only when
            # strlen(via) > 0; keep that empty argv item to avoid a second
            # tunnel; -Fullcolor and -QualityLevel 9 select color and
            # image-quality settings; -FullScreen=0 requests a windowed viewer;
            # host::port selects an explicit TCP port, not a VNC display
            # number; 127.0.0.1 connects to the local forward returned by
            # start_tunnel(); stdin DEVNULL and close_fds isolate inherited
            # input/extra descriptors; output inherits the worker's private
            # log or DEVNULL. Start a new session so this worker owns the child
            # group; retain the Popen handle beyond frontend handoff rather
            # than waiting at the end of this creation scope
            # pylint: disable-next=consider-using-with
            self.viewer = subprocess.Popen(
                ['vncviewer', '-via', '', '-Fullcolor', '-QualityLevel', '9',
                 '-FullScreen=0', f'127.0.0.1::{port}'],
                stdin=subprocess.DEVNULL, stdout=None, stderr=None,
                start_new_session=True, close_fds=True)
            # associate the freshly spawned viewer PID with the already armed
            # broker request; KWin UUID selection and actual
            # desktop-role/lifetime correlation remain the broker's
            # responsibility; start a separate viewer readiness budget after
            # the PID submission; it includes possible authentication UI
            self.call('SetManagedLaunchPid', self.registration,
                      self.viewer.pid)
            deadline = (time.monotonic()
                        + self.bounds['vnc_viewer_ready_timeout_ms'] / 1000)
            while time.monotonic() < deadline:
                # before asking the broker to correlate windows, require both
                # owned children to still be running and check
                # frontend/explicit cancellation; viewer exit is not by itself
                # proof of cancellation or authentication failure
                if self.viewer.poll() is not None:
                    raise RuntimeError(
                        'Viewer exited before desktop readiness; '
                        'cancellation versus connection failure unverified')
                if self.ssh.poll() is not None:
                    raise RuntimeError('Owned SSH tunnel exited')
                if self.cancelled():
                    raise RuntimeError('Launch cancelled before handoff')
                # invoke the resident KWin viewer-correlation shortcut through
                # KGlobalAccel, then poll the pinned broker for its
                # managed-launch result; check=True means failure to invoke the
                # shortcut raises; discard raw I/O; a successful shortcut call
                # does not itself verify a window or placement
                subprocess.run(
                    ['qdbus6', 'org.kde.kglobalaccel', '/component/kwin',
                     'org.kde.kglobalaccel.Component.invokeShortcut',
                     'joetoo_bridge_viewer'],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    check=True,
                    timeout=self.bounds['vnc_dbus_timeout_ms'] / 1000)
                status = json.loads(
                    self.call('PollManagedLaunch', self.registration))
                # registered means the broker has accepted identity evidence;
                # switch from the viewer readiness budget to the placement
                # budget only on the first such reply, not on every iteration;
                # latch registered before querying placement so a lost later
                # reply cannot authorize killing this viewer
                if status['state'] == 'registered':
                    if not self.registered:
                        deadline = (
                            time.monotonic()
                            + self.bounds['vnc_placement_timeout_ms'] / 1000)
                    self.registered = True
                    # Status reports the separate placement request as text; OK
                    # and ERROR prefixes mark terminal placement outcomes;
                    # either may describe an already registered viewer; copy
                    # its managed ID and UUID from the broker reply; handed_off
                    # means this terminal placement
                    # result was assembled locally
                    placement = self.call('Status', self.placement)
                    if placement.startswith(('OK', 'ERROR')):
                        outcome = {
                            'state': ('completed' if placement.startswith('OK')
                                      else 'failed'),
                            'detail': placement,
                            'window_uuid': status['window_uuid'],
                            'managed_id': status['managed_id'],
                        }
                        handed_off = True
                        break
                # any registration state other than pending or registered
                # terminates this attempt; use the broker's detail when
                # present, otherwise a fixed fallback; the finally block will
                # reconcile ownership and cleanup
                elif status['state'] != 'pending':
                    raise RuntimeError(
                        status.get('detail', 'Viewer identity failed'))
                # pending registration or placement continues within its
                # current budget; report progress without claiming
                # authentication success; pause() checks cancellation before
                # sleeping; failure to obtain terminal placement also enters
                # reconciliation rather than returning a successful handoff
                write_status(self.folder, {
                    'state': 'pending',
                    'detail': ('SSH forward established; waiting for '
                               'TigerVNC desktop readiness '
                               '(authentication may be pending)'),
                })
                self.pause()
            # a loop that ended at its deadline without terminal placement is a
            # failure; keep registered latched
            # if identity was already established
            if not handed_off:
                raise RuntimeError('Viewer readiness/placement timed out; '
                                   'remote outcome unverified')
        except (OSError, RuntimeError, ValueError, KeyError,
                subprocess.SubprocessError) as exc:
            # the selected exception types cover normal launch, parsing and
            # subprocess failures; RuntimeError text is retained as the
            # implementation's controlled diagnostic path; other caught
            # exceptions use a fixed message; this is not a universal
            # sanitization guarantee for arbitrary RuntimeError text
            outcome = {
                'state': 'failed',
                'detail': (str(exc) if isinstance(exc, RuntimeError)
                           else 'VNC launch operation failed'),
            }
        # execute reconciliation even if a launch operation raised; the receipt
        # starts with all cleanup claims false and may become eligible only
        # after broker terminal evidence and
        # both owned child reaping checks succeed
        finally:
            cleanup = {
                'eligible': False,
                'broker_terminal': False,
                'children_reaped': False,
            }
            # only an unregistered attempt is eligible for cancellation
            # reconciliation; absence of a positive reply alone does not prove
            # the viewer is unregistered
            if not self.registered:
                cleanup_known = False
                try:
                    # require an owned registration ID before issuing a
                    # cancellation; request the broker to cancel, then query
                    # the terminal registration state rather than treating a
                    # successful cancellation call as proof of cleanup
                    if not self.registration:
                        raise RuntimeError('No owned broker request')
                    self.call('CancelManagedViewerLaunch', self.registration)
                    terminal = json.loads(
                        self.call('PollManagedLaunch', self.registration))
                    if terminal.get('state') == 'registered':
                        # registration may have completed before cancellation
                        # or a lost reply; latch that positive result and enter
                        # the protective path; do not kill an enrolled viewer
                        # merely because cancellation raced enrollment
                        self.registered = True
                        raise RuntimeError(
                            'Cancellation raced viewer registration')
                    # collect placement status, current registry snapshot and
                    # managed windows from the pinned owner; these are separate
                    # calls, not an atomic snapshot; the frontend will obtain
                    # fresh evidence before authorizing continuation
                    status = self.call('Status', self.placement)
                    snapshot = json.loads(self.call('RegistryStatus'))
                    windows = json.loads(self.call('ListManaged'))['windows']
                    # all of the following must hold before the worker can
                    # attest broker cleanup; match the registration ID and
                    # allow only the failed/timeout states and two exact broker
                    # cancellation/readiness diagnostic strings; require
                    # terminal placement ERROR, synchronized observation from
                    # the original source, explicit False cleanup/layout
                    # activity flags, zero pending/running requests and
                    # uncertain windows, a nonactive placement state and no
                    # remaining managed record at the intended desktop/slot;
                    # chained equality requires both request counters to equal
                    # zero; any() iterates managed records and stops at the
                    # first matching intended dictionary; not any() requires
                    # that none match; preserve the existing short-circuit
                    # order and exact dictionary equality; do not infer cleanup
                    # from a generic failure or a missing field
                    cleanup_known = (
                        terminal.get('request_id') == self.registration
                        and terminal.get('state') in ('failed', 'timeout')
                        and terminal.get('detail') in (
                            'Viewer launch cancelled or exited before '
                            'readiness; cause unverified',
                            'Viewer readiness timed out; '
                            'authentication outcome unknown')
                        and status.startswith('ERROR')
                        and snapshot['observation']['synchronized'] is True
                        and snapshot['observation']['source'] == self.source
                        and snapshot.get('viewer_cleanup_uncertain') is False
                        and snapshot.get('initial_layout_active') is False
                        and snapshot['request_counts']['pending'] ==
                        snapshot['request_counts']['running'] == 0
                        and snapshot['presence_counts']['uncertain'] == 0
                        and snapshot['placement_transaction']['state'] in
                        ('IDLE', 'OK', 'ERROR')
                        and not any(w['intended'] == {
                            'desktop': self.job['desktop'],
                            'slot': self.job['slot'],
                        } for w in windows))
                    # record the evidence and the original IDs, owner and
                    # source in the receipt; eligibility remains provisional
                    # until child cleanup is evaluated; update() modifies the
                    # existing cleanup mapping in place
                    cleanup.update(
                        broker_terminal=cleanup_known, terminal=terminal,
                        registration_request_id=self.registration,
                        placement_request_id=self.placement,
                        broker_owner=self.owner, source=self.source)
                except (OSError, RuntimeError, ValueError, KeyError,
                        subprocess.SubprocessError):
                    # failed reconciliation with a viewer handle means it could
                    # be enrolled; set protected to retain it; if no viewer was
                    # created, this protection is not needed for the absent
                    # viewer; cleanup_known remains false unless the full
                    # qualification expression was successfully evaluated
                    self.protected = self.viewer is not None
                # attempt both owned children only when neither registered nor
                # protected; loss of broker evidence does not authorize
                # stopping a possibly enrolled viewer; when stopping is
                # permitted, viewer first and tunnel second are independent
                # attempts, so failure of one does not prevent the other
                reaped = True
                if not self.registered and not self.protected:
                    for process in (self.viewer, self.ssh):
                        try:
                            # stop_owned accepts None for an absent child;
                            # otherwise require a recorded returncode after its
                            # signal/wait sequence; any handled failure makes
                            # reaped false, even if the other child is
                            # successfully collected
                            stop_owned(
                                process,
                                self.bounds['vnc_cleanup_timeout_ms'] / 1000)
                            if (process is not None
                                    and process.returncode is None):
                                reaped = False
                        except (OSError, RuntimeError,
                                subprocess.SubprocessError):
                            reaped = False
                    # both attempts finished; discard the SSH handle even
                    # when teardown was uncertain; the receipt remains false
                    self.ssh = None
                else:
                    # registered/protected viewers remain under lifetime
                    # supervision; child reaping
                    # cannot be claimed at this stage
                    reaped = False
                # eligible requires both independent facts, not merely one of
                # them; if either is missing replace the provisional failure
                # with unresolved so subsequent configured
                # launches cannot rely on unproved cleanup
                cleanup.update(children_reaped=reaped,
                               eligible=cleanup_known and reaped)
                if not cleanup['eligible']:
                    outcome = {
                        'state': 'unresolved',
                        'detail': ('Owned VNC cleanup or broker cancellation '
                                   'is uncertain'),
                    }
            elif not handed_off:
                # when identity was established but no terminal placement was
                # assembled, retain the viewer and report unresolved
                # finalization; a placement failure or lost reply does not
                # revoke the already registered identity
                outcome = {
                    'state': 'unresolved',
                    'detail': ('Registered viewer retained; layout '
                               'finalization uncertain'),
                }
            # attach the correlation nonce and actual worker PID, both request
            # IDs, child PIDs when handles remain, and the cleanup receipt to
            # the final status; only registered establishes the
            # desktop_readiness field as verified here; remote authentication
            # and usability are always explicitly unverified; conditional
            # expressions supply None when the relevant handle is absent
            outcome.update(
                cleanup=cleanup, nonce=self.job.get('nonce'),
                worker_pid=os.getpid(),
                registration_request_id=self.registration,
                placement_request_id=self.placement,
                viewer_pid=self.viewer.pid if self.viewer else None,
                ssh_pid=self.ssh.pid if self.ssh else None,
                desktop_readiness=("verified" if self.registered
                                   else "not_verified"),
                vnc_authentication="unverified",
                remote_session_usability="unverified")
            # terminal status publication can fail even after enrollment;
            # regardless of publication success, enter the same owned-child
            # lifetime supervision and resource-release path; preserve the F3a
            # correction; an exception may propagate after supervision, without
            # inventing a published result or receipt
            try:
                write_status(self.folder, outcome)
            finally:
                self._finish_owned_children()
        # mark normal completion of the worker's supervision code; the file is
        # not by itself proof that the worker process has exited; launch() also
        # waits for actual exit when qualifying a clean failure; an exception
        # from the preceding block can prevent this marker from being written
        (self.folder / 'worker-exited').touch()
        # the frontend may still be consuming the terminal status; remove the
        # private runtime tree only after an acknowledgement is visible here;
        # otherwise leave it for the frontend's complementary cleanup path;
        # rmtree(ignore_errors=True) is best
        # effort, not verified directory removal
        if (self.folder / 'ack').exists():
            shutil.rmtree(self.folder, ignore_errors=True)

    def _finish_owned_children(self):
        """finish the owned child lifetime phase and release the frontend pidfd

            invoked from the terminal publication finally block, including when
            status publication failed; retain enrolled/protected viewers
            and their SSH master until exit or explicit worker interruption

        Raises:
            OSError, subprocess.SubprocessError: unhandled signal, wait or
                close failure

            always attempt frontend descriptor release even if tunnel cleanup
            raises; no new broker calls or clean-failure receipt here
        """
        try:
            if (self.registered or self.protected) and self.viewer is not None:
                # after enrollment or protective retention, do not depend on a
                # live frontend or broker for the viewer lifetime; close the
                # frontend pidfd and clear the field; worker signal state, not
                # a later broker restart, requests explicit
                # viewer cancellation during this phase
                os.close(self.parent_fd)
                self.parent_fd=None
                # wait for normal viewer exit in bounded polling intervals;
                # TimeoutExpired means the viewer is still running, not a
                # failed remote session; loop so an explicit worker
                # interruption can be noticed between waits
                while not self.interrupted:
                    try:
                        self.viewer.wait(
                            timeout=self.bounds[
                                'vnc_supervisor_poll_interval_ms'] / 1000)
                        break
                    except subprocess.TimeoutExpired:
                        pass
                # only explicit worker interruption authorizes stopping the
                # retained viewer here; the frontend's earlier cancel marker is
                # not consulted in this post-registration lifetime loop
                if self.interrupted:
                    stop_owned(self.viewer,
                               self.bounds['vnc_cleanup_timeout_ms'] / 1000)
        finally:
            # release the tunnel after viewer supervision or when an earlier
            # phase left an owned tunnel handle; the nested finally ensures the
            # frontend pidfd close is attempted even if tunnel teardown raises;
            # this does not turn a failed teardown
            # into a successful cleanup receipt
            try:
                if self.ssh is not None:
                    stop_owned(self.ssh,
                               self.bounds['vnc_cleanup_timeout_ms'] / 1000)
            finally:
                # a None field means the pidfd was released above; otherwise
                # this path still owns it and must close it; no descriptor
                # retry is attempted here
                if self.parent_fd is not None:
                    os.close(self.parent_fd)


def preflight():
    """check local prerequisites without establishing a remote session

    Returns:
        None: executable discovery, library name lookup, local DISPLAY syntax
            and a real self-pidfd open/close succeeded

    Raises:
        RuntimeError: missing prerequisite or unsupported local display
        OSError: pidfd acquisition or release failed

        does not connect to SSH, X11 or VNC, authenticate, or create a broker
        registration; later launch operations can still fail
    """
    # look for the three required executables using PATH lookup; this checks
    # availability, not their versions or ability to connect; ctypes_library()
    # locates the libxcb library name without creating an X connection
    for command in ('ssh', 'vncviewer', 'qdbus6'):
        if not shutil.which(command):
            raise RuntimeError('Missing VNC prerequisite: ' + command)
    ctypes_library()
    # require the local DISPLAY form :N or unix:N, with optional .screen;
    # fullmatch rejects a remote hostname or arbitrary suffix; this is syntax
    # validation, not proof that the display is reachable or authorized
    if not re.fullmatch(r'(?:unix)?:[0-9]+(?:\.[0-9]+)?',
                        os.environ.get('DISPLAY', '')):
        raise RuntimeError('A local X11/XWayland DISPLAY is required')
    # require Python's Linux pidfd_open interface and verify it actually works
    # for the current process; close the probe descriptor immediately
    if not hasattr(os, 'pidfd_open'):
        raise RuntimeError('VNC supervisor requires Linux pidfd support')
    descriptor = os.pidfd_open(os.getpid())
    os.close(descriptor)


def open_application_log():
    """Open the CLI-prepared private diagnostic destination, or use DEVNULL.

    This runs in the frontend, so an open failure can be reported on stderr
    without altering its machine-readable JSON stdout or worker status.
    """
    path = os.environ.get('JOETOO_KWIN_APPLICATION_LOG', '')
    if not path:
        return subprocess.DEVNULL
    descriptor = None
    try:
        if not os.path.isabs(path):
            raise ValueError('absolute diagnostic path required')
        descriptor = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW
                             | os.O_NONBLOCK | os.O_CLOEXEC)
        info = os.fstat(descriptor)
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o600):
            raise ValueError('private diagnostic file required')
    except (OSError, ValueError):
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError:
                # Do not retry a possibly released descriptor.
                pass
        print('joetoo-kwin: VNC application log unavailable; using DEVNULL',
              file=sys.stderr)
        return subprocess.DEVNULL
    return descriptor


def start_worker(folder):
    """Spawn the existing detached supervisor with optional diagnostic output."""
    log_fd = open_application_log()
    try:
        # Only the worker's standard streams inherit the opened destination.
        # The frontend keeps its JSON stdout and closes its own log FD below.
        # pylint: disable-next=consider-using-with
        return subprocess.Popen(
            [sys.executable, __file__, '--worker', str(folder)],
            stdin=subprocess.PIPE, stdout=log_fd,
            stderr=(subprocess.STDOUT if log_fd != subprocess.DEVNULL
                    else subprocess.DEVNULL),
            start_new_session=True, close_fds=True, text=True)
    finally:
        if log_fd != subprocess.DEVNULL:
            try:
                os.close(log_fd)
            except OSError:
                # A reporting descriptor must not orphan a spawned worker.
                print('joetoo-kwin: VNC log descriptor close failed',
                      file=sys.stderr)


# keep frontend polling, cancellation and fresh cleanup proof together for V1
# pylint: disable-next=too-many-branches,too-many-statements
def launch(job):
    """run the configured frontend, emit JSON and return an exit status

    Args:
        job: mapping with target, desktop/slot/geometry, operational settings
            and optional restore intent; mutated with frontend_pid and nonce

    Returns:
        int: 0 for completed local placement; 2 for unresolved outcome;
            1 for other terminal states (failed or cancelled)

        the detached worker owns the SSH and viewer processes; the frontend
        owns job transfer, polling, cancellation requests and qualification of
        continuation after a clean failure; it must not wait for a successful
        viewer to exit before returning its managed placement result

        continuation_eligible is false unless the receipt, worker exit and
        fresh broker checks all qualify; the Bash caller additionally requires
        nonzero status and a failed/cancelled state before continuation

    Raises:
        uncaught preflight, input, runtime-directory, spawn, status or other
        failures may propagate to the CLI boundary; no global cleanup guarantee
    """
    # validate prerequisites, operational settings and target before acquiring
    # worker resources; settings() and target() return normalized data, but the
    # frontend discards those first results because the worker validates its
    # own job and this frontend obtains its bounds again below
    preflight()
    settings(job)
    target(job['target'])
    # XDG_RUNTIME_DIR supplies the intended user-private base path; Path turns
    # the string into a filesystem path and stat follows symlinks; require an
    # absolute directory owned by the real UID with exact mode 0700; an empty
    # environment value becomes a relative Path and fails the absolute check;
    # this is not a no-symlink ancestor walk
    runtime = Path(os.environ.get('XDG_RUNTIME_DIR', ''))
    info = runtime.stat()
    if (not runtime.is_absolute() or info.st_uid != os.getuid()
            or not stat.S_ISDIR(info.st_mode)
            or stat.S_IMODE(info.st_mode) != 0o700):
        raise RuntimeError('Private user runtime directory required')
    # mkdtemp creates a unique private subdirectory and returns its pathname;
    # convert to Path for control/status marker operations; put the current
    # frontend PID and a random 16-byte nonce encoded as 32 hex characters into
    # the job; the nonce correlates status
    # to this launch, not remote credentials
    folder = Path(tempfile.mkdtemp(prefix='joetoo-vnc-', dir=runtime))
    job['frontend_pid'] = os.getpid()
    job['nonce'] = secrets.token_hex(16)
    bounds = settings(job)
    # invoke this same Python file using sys.executable and --worker plus the
    # private directory; stdin=PIPE with text=True permits JSON text transfer;
    # close unrelated descriptors and isolate the worker in its own session;
    # stdout/stderr go to the shared private diagnostic log or DEVNULL;
    # status is still exchanged through the separate runtime files;
    # retain the handle without a Popen context manager, which would wait for
    # the worker and therefore could wait for the entire viewer lifetime
    # the detached worker must survive a successful frontend return
    worker = start_worker(folder)
    # send one complete JSON object through the owned stdin pipe; close signals
    # EOF to json.load() in the worker and may flush buffered data; a write or
    # close exception does not prove that the worker received no valid job;
    # protect both operations with the F3b cancellation/cleanup handler
    try:
        worker.stdin.write(json.dumps(job))
        worker.stdin.close()
    except (OSError, ValueError, TypeError, RuntimeError, KeyboardInterrupt):
        # request cancellation before a retry of close can flush remaining
        # input; the marker is checked by the worker before handoff;
        # independently attempt marker creation, pipe closure and a bounded
        # wait; no direct worker or viewer signal is sent because registration
        # may have already occurred
        try:
            (folder / 'cancel').touch()
        # a marker-creation failure must not prevent the remaining cleanup
        # attempts; do not represent its failure as a successful cancellation
        except OSError:
            pass
        # close only if the text stream still reports open; a write failure can
        # leave the pipe open, while a failed close can already have closed it;
        # this second close may also fail, but
        # the bounded wait must still be tried
        try:
            if not worker.stdin.closed:
                worker.stdin.close()
        except (OSError, ValueError):
            pass
        # allow two cleanup timeout intervals plus one D-Bus interval for the
        # worker to exit; TimeoutExpired is a SubprocessError; ignore the
        # handled wait/OS failure here because even successful exit alone
        # cannot prove the broker and child
        # cleanup receipt required for continuation
        try:
            worker.wait(timeout=(bounds['vnc_cleanup_timeout_ms'] * 2
                                 + bounds['vnc_dbus_timeout_ms']) / 1000)
        except (OSError, subprocess.SubprocessError):
            pass
        # return a conservative unresolved result and exit status 2; retain the
        # private record and do not acknowledge or delete it here; the frontend
        # has not qualified a cleanup receipt
        # regardless of the bounded wait outcome
        print(json.dumps({
            'state': 'unresolved',
            'detail': 'VNC worker job transfer failed; cleanup unverified',
            'continuation_eligible': False,
        }))
        return 2
    # construct one frontend polling envelope from SSH startup, viewer
    # readiness, two cleanup intervals, twenty D-Bus intervals and placement;
    # the extra D-Bus allowance accounts for owner checks, startup/poll and
    # terminal RPCs; convert the total from milliseconds to seconds; this is a
    # polling deadline, not a hard upper bound on every cleanup call
    deadline = time.monotonic() + (
        bounds['vnc_ssh_start_timeout_ms']
        + bounds['vnc_viewer_ready_timeout_ms']
        + bounds['vnc_cleanup_timeout_ms'] * 2
        + bounds['vnc_dbus_timeout_ms'] * 20
        + bounds['vnc_placement_timeout_ms']) / 1000
    # None means no usable final outcome has been received; install local
    # signal handlers for the polling phase; Python passes signum and frame to
    # a handler even when neither value is used; convert those signals to
    # KeyboardInterrupt so they enter the same marker-based cancellation path;
    # these handlers are not restored because the frontend is a short-lived CLI
    result = None
    def interrupt(signum, frame):
        """route frontend interruption into the polling exception handler"""
        raise KeyboardInterrupt
    for signal_number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signal_number, interrupt)
    # poll the private status until the frontend envelope expires; each read
    # checks file metadata and basic JSON state before interpreting the outcome
    try:
        while time.monotonic() < deadline:
            try:
                result = read_status(folder)
            # status may not yet exist while the worker starts; absence is a
            # pending observation, unlike a malformed or unsafe status record
            except FileNotFoundError:
                result = None
            # other handled read/schema failures produce an unresolved outcome
            # and stop polling; this path does not
            # claim that the worker failed to launch
            except (OSError, ValueError, RuntimeError):
                result = {
                    'state': 'unresolved',
                    'detail': 'VNC status unavailable or invalid',
                }
                break
            # a nonpending status is usable only if both correlation fields
            # match this job and the actual Popen PID; discard foreign terminal
            # evidence and leave polling so the missing-result cancellation
            # path can run; pending records are not
            # required to carry terminal identity fields
            if result and result['state'] != 'pending':
                if (result.get('nonce') != job['nonce']
                        or result.get('worker_pid') != worker.pid):
                    result = None
                break
            # if no terminal outcome and the worker exited, stop polling; an
            # exit status alone is not a placement or cleanup receipt;
            # otherwise sleep for the validated polling interval in seconds
            if worker.poll() is not None:
                break
            time.sleep(bounds['vnc_supervisor_poll_interval_ms'] / 1000)
    # on frontend interruption create the private cancellation marker instead
    # of killing the detached worker; allow a bounded wait for worker cleanup;
    # a timeout does not establish failure or authorize terminating its viewer
    except KeyboardInterrupt:
        (folder / 'cancel').touch()
        try:
            worker.wait(timeout=(bounds['vnc_cleanup_timeout_ms'] * 2
                                 + bounds['vnc_dbus_timeout_ms']) / 1000)
        except subprocess.TimeoutExpired:
            pass
        # try to recover a final outcome even after the bounded wait expired;
        # check nonce and worker PID again before accepting the record; a
        # foreign record raises a local ValueError
        # with explicit context display suppression
        try:
            final = read_status(folder)
            if (final.get('nonce') != job['nonce']
                    or final.get('worker_pid') != worker.pid):
                raise ValueError('Foreign VNC outcome') from None
            # dict(final, ...) makes a shallow copy and overrides only
            # state/detail; retain its original receipt and IDs for later
            # qualification; the ternary accepts terminal outcomes other than
            # unresolved, otherwise yields None; this cancelled presentation
            # does not itself prove the viewer was stopped
            result = (
                dict(final, state='cancelled',
                     detail='Configured launch interrupted; consult '
                            'registration and cleanup evidence')
                if final['state'] not in ('pending', 'unresolved') else None)
        # handled file/JSON/foreign-outcome failures leave no usable final
        # record; other exceptions such as RuntimeError from unsafe metadata
        # are not caught by this particular nested handler
        except (OSError, ValueError):
            result = None
    # if a usable final status is absent or still pending, request cancellation
    # and synthesize unresolved; do not turn a deadline or worker exit into an
    # unverified failed-but-clean result
    if not result or result['state'] == 'pending':
        (folder / 'cancel').touch()
        result = {
            'state': 'unresolved',
            'detail': ('VNC supervisor final outcome unavailable; '
                       'subsequent launches must stop'),
        }
    # overwrite any worker-supplied continuation_eligible value with False;
    # only the checks below may grant it; cleanup defaults to an empty dict; a
    # non-dict cleanup object is malformed, so replace the result and discard
    # that receipt rather than attempting to inspect its keys
    result['continuation_eligible'] = False
    c = result.get('cleanup', {})
    if not isinstance(c, dict):
        result = {
            'state': 'unresolved',
            'detail': 'Invalid VNC cleanup schema',
            'continuation_eligible': False,
        }
        c = {}
    # only actual Boolean True eligibility in the worker receipt requests
    # further qualification; a truthy non-Boolean value cannot grant it; t is
    # the nested terminal registration reply, defaulting to an empty dict
    if c.get('eligible') is True:
        try:
            t = c.get('terminal', {})
            # first require a failed/cancelled frontend outcome and explicit
            # True broker_terminal and children_reaped fields; any() rejects if
            # either required receipt flag is absent or not exactly True; match
            # terminal and cleanup registration IDs and placement ID against
            # the published result; require allowed terminal state and exact
            # diagnostic strings, nonempty source and unchanged broker owner;
            # these are selected receipt predicates rather than a complete JSON
            # schema; short-circuit or avoids later
            # lookups after an earlier rejection
            # preserve short-circuit order
            # pylint: disable-next=too-many-boolean-expressions
            if (result.get('state') not in ('failed', 'cancelled')
                    or any(c.get(k) is not True
                           for k in ('broker_terminal', 'children_reaped'))
                    or t.get('request_id') !=
                    result.get('registration_request_id')
                    or c.get('registration_request_id') !=
                    result.get('registration_request_id')
                    or c.get('placement_request_id') !=
                    result.get('placement_request_id')
                    or t.get('state') not in ('failed', 'timeout')
                    or t.get('detail') not in (
                        'Viewer launch cancelled or exited before readiness; '
                        'cause unverified',
                        'Viewer readiness timed out; '
                        'authentication outcome unknown')
                    or not c.get('source') or c.get('broker_owner') !=
                    broker_owner(bounds['vnc_dbus_timeout_ms'] / 1000)):
                raise RuntimeError('Invalid VNC cleanup receipt')
            # independently wait for actual worker exit and require return
            # status 0; then require the worker-exited marker as evidence it
            # reached the normal lifetime cleanup boundary; neither a file
            # marker nor an exit code alone is enough
            # to establish a clean broker failure
            if worker.wait(
                    timeout=bounds['vnc_cleanup_timeout_ms'] / 1000) != 0:
                raise RuntimeError('Worker cleanup exit failed')
            if not (folder / 'worker-exited').is_file():
                raise RuntimeError('Worker exit unavailable')
            # query current RegistryStatus and ListManaged through the
            # receipt's unique broker destination; decode their JSON replies;
            # this fresh pair of calls is separate from the worker's earlier
            # receipt and is not atomic
            snapshot = json.loads(dbus(
                'RegistryStatus', timeout=bounds['vnc_dbus_timeout_ms'] / 1000,
                destination=c['broker_owner']))
            windows = json.loads(dbus(
                'ListManaged', timeout=bounds['vnc_dbus_timeout_ms'] / 1000,
                destination=c['broker_owner']))['windows']
            # require the same observation source and exact synchronized True;
            # reject uncertain viewer cleanup or active initial layout unless
            # their flags are exactly False; reject nonzero
            # pending/running/uncertain counts, active placement state or any
            # remaining record with the intended desktop and slot; compare the
            # current well-known owner again after reading state; all
            # predicates must be satisfied before
            # this frontend permits continuation
            # pylint: disable-next=too-many-boolean-expressions
            if (snapshot['observation']['source'] != c['source']
                    or snapshot['observation']['synchronized'] is not True
                    or snapshot.get('viewer_cleanup_uncertain') is not False
                    or snapshot.get('initial_layout_active') is not False
                    or snapshot['request_counts']['pending']
                    or snapshot['request_counts']['running']
                    or snapshot['presence_counts']['uncertain']
                    or snapshot['placement_transaction']['state'] not in
                    ('IDLE', 'OK', 'ERROR')
                    or any(w['intended'] == {
                        'desktop': job['desktop'],
                        'slot': job['slot'],
                    } for w in windows)
                    or broker_owner(bounds['vnc_dbus_timeout_ms'] / 1000) !=
                    c['broker_owner']):
                raise RuntimeError('VNC cleanup session unavailable')
            # only here has this frontend obtained the required receipt and
            # fresh broker evidence; the Bash caller still treats the original
            # launch as failed or cancelled, and decides
            # whether to continue remaining entries
            result['continuation_eligible'] = True
        # handled lookup, parse, timeout or qualification failures leave
        # cleanup unproved; replace the result with
        # unresolved and explicitly deny continuation
        except (OSError, RuntimeError, ValueError, KeyError,
                subprocess.SubprocessError):
            result = {
                'state': 'unresolved',
                'detail': 'VNC cleanup receipt unavailable',
                'continuation_eligible': False,
            }
    # ack is a private consumption marker for the worker; either side can
    # remove the runtime tree once the other side's marker is visible; the
    # worker-exited marker denotes its normal supervision boundary, not by
    # itself actual process exit; ignore_errors makes removal best effort
    (folder / 'ack').touch()
    if (folder / 'worker-exited').exists():
        shutil.rmtree(folder, ignore_errors=True)
    # emit one JSON object for the Bash caller; nested conditional expression
    # maps completed to 0, unresolved to 2 and all other states to 1; local
    # placement status is not remote connection usability, and a nonzero status
    # can still have continuation_eligible True after verified cleanup
    print(json.dumps(result))
    return (0 if result['state'] == 'completed'
            else (2 if result['state'] == 'unresolved' else 1))


# only direct execution dispatches the helper modes; import for tests or other
# Python callers defines functions/classes without launching anything
if __name__ == '__main__':
    try:
        # private worker invocation supplies a directory argument and a JSON
        # job on stdin; json.load consumes the input stream until EOF;
        # construct the worker with its own parsed
        # endpoint/bounds and frontend process descriptor
        if len(sys.argv) > 1 and sys.argv[1] == '--worker':
            supervisor = Supervisor(json.load(sys.stdin), Path(sys.argv[2]))
            # worker interruption differs from frontend interruption: set the
            # flag used by cancelled() and the post-registration supervision
            # loop instead of raising immediately; the two unused callback
            # parameters are supplied by Python's signal API; underscore
            # prefixes mark them intentionally unused
            def cancel_worker(_signum, _frame):
                """record explicit worker interruption for supervision"""
                supervisor.interrupted = True
            # register the worker handler for SIGINT, SIGTERM and SIGHUP; run
            # the worker through its lifetime phase; normal run return means
            # exit status 0, not successful registration or placement (reported
            # separately in status)
            for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                signal.signal(sig, cancel_worker)
            supervisor.run()
            sys.exit(0)
        # preflight mode performs local prerequisite checks only; success exits
        # zero without a launch JSON result;
        # no broker request or viewer created
        if len(sys.argv) > 1 and sys.argv[1] == '--preflight':
            preflight()
            sys.exit(0)
        # ordinary invocation reads the job from stdin and returns launch()'s
        # frontend status; unrecognized first arguments also reach this branch
        sys.exit(launch(json.load(sys.stdin)))
    # selected validation, filesystem and runtime exceptions at the CLI
    # boundary emit a fixed redacted failure message and exit 1; the unused
    # exception object is not interpolated; this is not a universal exception
    # catch or independent proof that all cleanup completed
    except (ValueError, KeyError, OSError, RuntimeError) as exc:
        print(json.dumps({
            'state': 'failed',
            'detail': 'VNC helper preflight/start failed (input redacted)',
        }))
        sys.exit(1)
