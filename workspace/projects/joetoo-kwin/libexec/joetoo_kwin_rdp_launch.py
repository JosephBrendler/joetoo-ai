#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# intentionally waive pylint's default 1000-line module limit;
# retain related RDP identity, registration, placement and supervision code;
# extensive docstrings and adjacent comments support novice-maintainer
# comprehension; physical length is not a measure of executable complexity;
# preserve resource ownership and transaction ordering rather than split the
# module merely to satisfy a line limit; reconsider decomposition in version 2
# pylint: disable=too-many-lines
"""managed SDL FreeRDP launcher and supervision infrastructure for joetoo-kwin

implement the production RDP frontend and persistent worker responsible
for validating configured launch parameters, establishing the native
windowing backend, coordinating broker registration and placement,
and supervising the actual SDL FreeRDP child process;

provide reusable process, descriptor and backend-log identity validation
classes and functions used by both the broker and the launcher;

establish the broker registration transaction before spawning the viewer;
bind the actual direct child and its private log descriptor to that
transaction so the broker can establish positive window identity;

coordinate placement of the positively registered window through the
broker's managed placement interface; successful registration and local
placement do not establish successful remote authentication or usability;

retain worker ownership of registered viewers independently of frontend
completion; distinguish verified cleanup from unresolved registration,
placement, supervision and resource-management outcomes;

exchange bounded private JSON control, status and handoff records between
the frontend and worker; protect process identity, transaction ownership
and credential confidentiality throughout these operations;

support native Wayland and native X11 registration profiles without
assuming the windowing backend from inherited session environment variables;

remain safe to import as a library; importing this module does not
launch a viewer, establish a D-Bus connection or initiate a registration
or placement transaction
"""
import fcntl                  # inspect file descriptor access/status flags
import ipaddress              # validate and normalize IPv4/IPv6 addresses
import os                     # process, descriptor, filesystem and environment operations
import re                     # validate identifiers and parse bounded evidence
import stat                   # inspect filesystem object types and permission bits
import select                 # poll process descriptors and wait for child exit
import time                   # monotonic deadlines, polling intervals and boot time
import argparse               # parse executable frontend/worker command-line options
import json                   # encode/decode broker messages and private control records
import secrets                # generate unpredictable temporary filenames and nonces
import uuid                   # generate unique placement action identifiers
from pathlib import Path      # construct and manipulate filesystem pathnames
import signal                 # handle cancellation signals and signal owned processes
import subprocess             # spawn and reap direct viewer/worker processes
import sys                    # arguments, streams, module references and exception state
import tempfile               # create private temporary evidence/control directories
import shutil                 # remove verified private mission directories
import xml.etree.ElementTree as ET  # parse D-Bus interface introspection XML

from joetoo_python import is_exact_int  # shared strict numerical type validation


# default registration timeout, polling interval and resource budgets;
# used when corresponding configuration overrides are not supplied
DEFAULTS = {
    'rdp_registration_timeout_ms': 300000,
    'rdp_registration_poll_ms': 100,
    'rdp_registration_event_limit': 4096,
    'rdp_registration_window_limit': 64,
    'rdp_backend_log_byte_limit': 65536,
}

# inclusive (minimum, maximum) limits for registration settings;
# reject configuration values outside these supported ranges
BOUNDS = {
    'rdp_registration_timeout_ms': (1000, 3600000),
    'rdp_registration_poll_ms': (10, 1000),
    'rdp_registration_event_limit': (16, 65536),
    'rdp_registration_window_limit': (1, 512),
    'rdp_backend_log_byte_limit': (1024, 1048576),
}

# expected SDL FreeRDP application identifier used in window identity validation
APPLICATION = 'com.freerdp.client.sdl3'

# versioned broker/launcher registration profile for native X11 operation
X11_PROFILE = 'sdl-x11-a1c-v1'

# additional native X11 defaults; renderer selection and identity settling interval
X11_DEFAULTS = {'rdp_x11_renderer': 'auto', 'rdp_x11_identity_settle_ms': 500}


def expected_backend(profile=None):
    """map a supported registration profile to its required native backend

    Args:
        profile: None for the standard Wayland registration protocol,
            or X11_PROFILE for the native X11 registration protocol

    Returns:
        str: required native backend ('wayland' or 'x11')

    Raises:
        ValueError: if the registration profile is unsupported

    determine the required backend from the registration protocol;
    this is a policy determination, not detection or verification
    of the actual windowing backend
    """
    # absence of an explicit profile selects the original Wayland protocol;
    # native X11 requires an explicitly recognized registration profile
    if profile is None:
        return 'wayland'
    if profile == X11_PROFILE:
        return 'x11'
    raise ValueError('Unsupported SDL registration profile')

def settings(data, profile=None):
    """validate and normalize SDL FreeRDP registration settings

    Args:
        data: dictionary of configuration overrides for registration
            timing, resource budgets and backend-specific behavior
        profile: registration profile accepted by expected_backend()

    Returns:
        dict: complete effective registration settings, including
            defaults for omitted values and normalized integer values;
            include native X11 settings only for the X11 profile

    Raises:
        ValueError: if the profile, setting name, setting value or
            relationship between timing parameters is unsupported

    establish a common registration settings contract for the launcher
    and broker; validate configuration without modifying the supplied
    dictionary, launching a process or contacting the broker
    """
    # determine the required backend and corresponding permitted settings;
    # the common registration settings apply to both native backends
    backend = expected_backend(profile)

    # construct a set of permitted configuration keys;
    # the | operator forms the union of the two sets;
    # include additional X11 settings only for the native X11 profile
    allowed = set(DEFAULTS) | (set(X11_DEFAULTS) if backend == 'x11' else set())

    # set subtraction identifies supplied keys absent from the allowlist;
    # a nonempty difference indicates one or more unsupported settings
    if set(data) - allowed:
        raise ValueError('Unknown SDL registration setting')

    # construct a new dictionary rather than modifying the supplied data;
    # populate every common setting with its override or default value
    result = {}
    for name, default in DEFAULTS.items():
        value = data.get(name, default)

        # accept decimal strings supplied through shell configuration;
        # fullmatch() requires the entire string to contain one nonzero
        # digit followed by zero to seven additional decimal digits;
        # reject signs, whitespace, leading zeroes and fractional values
        if isinstance(value, str) and re.fullmatch(r'[1-9][0-9]{0,7}', value):
            value = int(value)

        # retrieve the inclusive lower and upper limits for this setting;
        # require an exact built-in integer, excluding bool and subclasses
        # of int, before performing the numerical range comparison
        low, high = BOUNDS[name]
        if not is_exact_int(value) or not low <= value <= high:
            raise ValueError('Invalid RDP registration bounds')

        # retain the validated, normalized value in the effective settings
        result[name] = value

    # require the watchdog polling interval to be shorter than the
    # overall registration timeout; individual range validation alone
    # does not establish a valid relationship between these settings
    if result['rdp_registration_poll_ms'] >= result['rdp_registration_timeout_ms']:
        raise ValueError('RDP watchdog must be shorter than registration timeout')

    # validate additional renderer and identity-settling policy
    # only when the native X11 registration profile is selected
    if backend == 'x11':
        # auto leaves renderer selection to SDL;
        # software explicitly selects the software-rendering policy
        renderer = data.get('rdp_x11_renderer', X11_DEFAULTS['rdp_x11_renderer'])
        if renderer not in ('auto', 'software'):
            raise ValueError('Invalid X11 renderer')

        # obtain the X11 identity-settling interval in milliseconds;
        # normalize decimal configuration strings as for common settings
        settle = data.get('rdp_x11_identity_settle_ms', X11_DEFAULTS['rdp_x11_identity_settle_ms'])
        if isinstance(settle, str) and re.fullmatch(r'[1-9][0-9]{0,7}', settle):
            settle = int(settle)

        # require an exact integer between 1 ms and 30 seconds inclusive;
        # also require the settling interval to be shorter than the
        # complete registration timeout so qualification is not prevented
        # by the configured timing relationship alone
        if (not is_exact_int(settle) or not 1 <= settle <= 30000
                or settle >= result['rdp_registration_timeout_ms']):
            raise ValueError('Invalid X11 identity interval')

        # add both validated X11 settings to the effective configuration;
        # update() modifies result, not the supplied configuration dictionary
        result.update(rdp_x11_renderer=renderer, rdp_x11_identity_settle_ms=settle)

    return result

def development_argv(host, port, username, marker, client_settings=None):
    """construct a restricted SDL FreeRDP command argument list

    Args:
        host: DNS hostname or unbracketed IPv4/IPv6 address
        port: integer TCP port number
        username: remote account name
        marker: broker-issued temporary window-title identity marker
        client_settings: optional dictionary of RDP client settings;
            None selects the default security policy

    Returns:
        list: SDL FreeRDP executable name and individual command-line
            arguments, including validated security policy switches

    Raises:
        ValueError: if the endpoint, account name, marker or client
            configuration fails validation

    provide the common restricted argument-construction mechanism for
    both development and production configured launches;

    use fixed development sizing arguments here; configured_argv()
    subsequently replaces those arguments with validated configured sizes;

    construct arguments without launching a process, invoking a shell,
    accepting arbitrary client switches or including passwords
    """
    # require a nonempty ASCII hostname/address string before parsing;
    # short-circuit evaluation prevents string operations on nonstrings
    if not isinstance(host, str) or not host or not host.isascii():
        raise ValueError('Invalid development endpoint (redacted)')

    try:
        # recognize and normalize numerical IPv4 and IPv6 addresses;
        # enclose IPv6 addresses in brackets to distinguish their embedded
        # colons from the colon separating the address and TCP port
        address = ipaddress.ip_address(host)
        host = '[' + str(address) + ']' if address.version == 6 else str(address)
    except ValueError:
        # if the host is not recognized as an IP address, validate it
        # against the permitted hostname syntax;
        # limit the complete hostname to 253 characters and require each
        # dot-separated label to contain 1..63 characters;
        # labels must begin and end with an ASCII letter or digit;
        # interior characters may additionally include hyphens
        if (len(host) > 253 or not all(re.fullmatch(
                r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?', label)
                                       for label in host.split('.'))):
            # suppress display of the original parser exception because
            # its diagnostic may contain the supplied endpoint
            raise ValueError('Invalid development endpoint (redacted)') from None

    # require an exact built-in integer within the valid TCP port range;
    # reject bool, integer subclasses and unnormalized configuration strings
    if not is_exact_int(port) or not 1 <= port <= 65535:
        raise ValueError('Invalid development port')

    # restrict the remote account name to 1..128 permitted ASCII characters;
    # require an initial letter, digit or underscore;
    # subsequently permit periods, @ characters and hyphens as well;
    # reject whitespace, password syntax and arbitrary command-line switches
    if (not isinstance(username, str)
            or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.@-]{0,127}', username)):
        raise ValueError('Invalid development username (redacted)')

    # require the expected broker launch-marker format;
    # a fixed prefix followed by exactly 64 lowercase hexadecimal digits;
    # validate syntax here, not the marker's authenticity or ownership
    if not isinstance(marker, str) or not re.fullmatch(r'joetoo-rdp-[0-9a-f]{64}', marker):
        raise ValueError('Invalid broker launch marker')

    # load the target policy only when constructing client arguments; keep
    # launcher and offline target imports independent until their helpers are called
    # pylint: disable-next=import-outside-toplevel
    from joetoo_kwin_rdp_target import security_arguments

    # obtain security switches from the shared validated policy mapper;
    # an empty settings dictionary selects the default NLA authentication
    # and strict certificate policy; configured callers may select other
    # explicitly supported policies
    policy = security_arguments({} if client_settings is None else client_settings)

    # construct the argument vector (argv), with each list element
    # representing one separate command-line argument;
    # append the validated security switches using list concatenation
    return [
        'sdl-freerdp',                            # executable name
        '/v:' + host + ':' + str(port),           # remote endpoint
        '/u:' + username,                         # remote account
        '/t:' + marker,                           # temporary window-title marker
        # SDL3 3.32.1 saves /size for the local window and uses
        # /smart-sizing dimensions for the remote desktop (see sizing_arguments).
        '/size:800x600',                          # initial client display dimensions
        '/smart-sizing:1024x768',                 # remote desktop dimensions
        '/log-level:INFO',                        # general FreeRDP logging threshold
        '/log-filters:com.freerdp.client.SDL:DEBUG',  # SDL-specific backend evidence
    ] + policy

def development_environment(environment, profile=None, bounds=None):
    """construct the child-specific SDL FreeRDP execution environment

    Args:
        environment: mapping of inherited environment variable names
            and values, normally supplied from os.environ
        profile: registration profile accepted by expected_backend()
        bounds: optional dictionary of registration settings, including
            native X11 renderer policy where applicable

    Returns:
        dict: independent environment dictionary containing the required
            SDL backend selection, applicable renderer policy and
            normalized FreeRDP logging configuration

    Raises:
        ValueError: if the registration profile or applicable X11
            settings fail validation

    provide the common environment-construction mechanism for both
    development and production configured RDP launches;

    select the required native windowing backend without modifying
    the parent process environment; observed backend evidence is
    still required to establish the actual backend used by the child;

    FreeRDP 3.32.1 consumes these WLOG overrides before its SDL main;
    a redirected appender, custom prefix or inherited filter can defeat
    the bounded parser; restore the known console layout, not a logging
    attestation or a libc flush guarantee
    """
    # construct an independent dictionary from the inherited environment;
    # subsequent additions and removals affect only this local copy
    result = dict(environment)

    # remove the legacy SDL video-driver environment variable;
    # pop(key, None) removes the key if present without raising KeyError
    # when the variable is absent
    result.pop('SDL_VIDEODRIVER', None)

    # explicitly select the required native SDL video backend;
    # this is a configuration request, not proof of actual backend use
    result['SDL_VIDEO_DRIVER'] = expected_backend(profile)

    # apply additional renderer policy only for native X11 registration
    if profile == X11_PROFILE:
        # validate and normalize the supplied registration settings;
        # use an empty override dictionary when bounds is absent or empty
        limits = settings(bounds or {}, profile)

        # remove inherited renderer and framebuffer acceleration overrides;
        # prevent the parent environment from influencing the explicitly
        # selected X11 renderer policy
        for key in ('SDL_RENDER_DRIVER', 'SDL_FRAMEBUFFER_ACCELERATION'):
            result.pop(key, None)

        # explicitly request software rendering and disable framebuffer
        # acceleration when the software renderer policy is selected;
        # otherwise leave both variables absent so SDL selects its defaults
        if limits['rdp_x11_renderer'] == 'software':
            result.update(SDL_RENDER_DRIVER='software', SDL_FRAMEBUFFER_ACCELERATION='0')

    # remove inherited FreeRDP logging overrides that could redirect,
    # reformat, filter or suppress the backend evidence required for
    # registration; the launcher supplies its own command-line log policy
    for name in ('WLOG_APPENDER', 'WLOG_PREFIX', 'WLOG_FILTER', 'WLOG_LEVEL'):
        result.pop(name, None)

    # select the console logging appender; the launcher redirects the
    # child's output to its private regular log file for bounded inspection
    result['WLOG_APPENDER'] = 'CONSOLE'

    # return the prepared environment for the child process;
    # the caller's environment remains unchanged
    return result


# retain the bounded log reader state together; identity, offset, buffer
# and descriptor lifetime belong to the same reader
# pylint: disable-next=too-many-instance-attributes
class BackendEvidence:
    """inspect private SDL FreeRDP log evidence to establish backend identity

    provide a bounded reader for the private regular log file containing
    output from the owned SDL FreeRDP child process;

    the launcher redirects child output to this private 0600 regular file;
    the reader examines the log for evidence of the actual native backend
    initialized by the expected child process;

    retain an independent duplicate of the supplied file descriptor;
    use pread() to read at explicit offsets without changing the shared
    file offset used by the writer;

    retain incomplete log lines between successive reads so that evidence
    arriving in multiple writes can be recognized when complete;

    closing the reader's duplicate descriptor does not close the
    original descriptor, interrupt the child's regular-file output
    or signal the child process;

    the launcher owns log retention and child process lifetime;
    this reader owns only its duplicate descriptor and associated
    parsing state; it neither launches nor terminates a process;

    return only recognized backend evidence, never raw log contents
    """

    def __init__(self, process, log, bounds, profile=None):
        """initialize a bounded backend-evidence reader

        Args:
            process: child process object providing its numerical PID
            log: open file object referring to the child's private log
            bounds: dictionary of registration settings
            profile: registration profile accepted by expected_backend()

        Raises:
            ValueError: if the registration settings or initial log
                metadata fail validation
            OSError: if descriptor inspection or duplication fails

        validate the initial log metadata before acquiring a duplicate
        descriptor; initialize the expected identity, reading budget
        and incremental parser state
        """
        # determine which native backend must be established by the evidence;
        # normalize the registration settings and retrieve the maximum
        # cumulative number of log bytes permitted for inspection
        self.expected_backend = expected_backend(profile)
        self.limit = settings(bounds, profile)['rdp_backend_log_byte_limit']

        # retain the expected child PID for comparison with the PID
        # appearing in FreeRDP's backend initialization log records
        self.pid = process.pid

        # inspect the actual open file through its descriptor;
        # fileno() returns the numerical file descriptor;
        # fstat() obtains metadata without resolving a filesystem pathname
        info = os.fstat(log.fileno())

        # require a regular file owned by the effective user;
        # the octal mask 0o077 selects all group and other permission bits;
        # reject any such permissions and require exactly one hard link;
        # reject pipes, sockets, devices and other nonregular objects
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or
                info.st_mode & 0o077 or info.st_nlink != 1):
            raise ValueError('SDL evidence requires a private regular log')

        # duplicate the validated descriptor so the reader has its own
        # descriptor lifetime independent of the supplied file object;
        # both descriptors still refer to the same open file description
        self.fd = os.dup(log.fileno())

        # retain the filesystem device number and inode number together;
        # this pair identifies the expected filesystem object for
        # subsequent log integrity checks
        self.inode = info.st_dev, info.st_ino

        # initialize incremental parsing state;
        # retain incomplete log lines as bytes between successive reads
        self.buffer = b''

        # cumulative bytes read; also the explicit offset for the next pread()
        self.total = 0

        # no positive backend evidence has yet been established
        self.driver = None

        # track descriptor lifetime to prevent reads after closure
        # and repeated attempts to close the same descriptor
        self.closed = False

    def read_backend(self):
        """inspect newly available child log evidence for the required backend

        Returns:
            str: previously or newly established native backend
                ('wayland' or 'x11')
            None: if no matching backend evidence has yet been established

        Raises:
            ValueError: if the reader is closed, log integrity is lost,
                the byte budget is exceeded, or a recognized backend
                record contradicts the expected process or backend
            OSError: if descriptor inspection or reading fails

        incrementally inspect the private child log without disturbing
        the writer's file offset; retain incomplete lines for subsequent
        reads and enforce a cumulative byte budget;

        continue validating the log even after positive backend evidence
        has been established; later contradictory evidence must not be
        ignored merely because an earlier record was acceptable;

        expose only the recognized backend identifier, never raw log data
        """
        # reject attempts to use a reader whose descriptor has been closed
        if self.closed:
            raise ValueError('SDL backend evidence reader closed')

        # revalidate the open log descriptor on every invocation;
        # reject truncation below the previously consumed byte count,
        # changed ownership, permissions other than exactly 0600,
        # changed hard-link count or changed filesystem object identity;
        # previously established backend evidence does not bypass these checks
        info = os.fstat(self.fd)
        if (info.st_size < self.total or info.st_uid != os.geteuid() or
                stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1 or
                (info.st_dev, info.st_ino) != self.inode):
            raise ValueError('SDL backend log integrity lost')

        # reject a log already larger than the configured total byte budget;
        # this limits evidence inspection, not the child's ability to write
        if info.st_size > self.limit:
            raise ValueError('SDL backend log budget exhausted')

        # reading a regular file at its current end does not wait for the
        # child to supply additional data as reading a pipe might;
        # pread(fd, count, offset) reads at an explicit byte offset without
        # changing the shared file offset used by the writer;
        #
        # request the remaining byte budget plus one additional byte;
        # the extra byte detects budget exhaustion if the child extends
        # the log after the preceding metadata inspection
        chunk = os.pread(self.fd, self.limit - self.total + 1, self.total)

        # advance the cumulative byte count and next-read offset;
        # reject excess data before adding it to the parsing buffer
        self.total += len(chunk)
        if self.total > self.limit:
            raise ValueError('SDL backend log budget exhausted')

        # append newly read bytes to any previously retained partial line;
        # split on newline bytes without decoding or exporting raw log data
        self.buffer += chunk
        lines = self.buffer.split(b'\n')

        # pop() removes and returns the final list element;
        # this element contains either an unfinished line or empty bytes
        # when the accumulated data ends with a newline;
        # retain it for the next invocation and examine only complete lines
        self.buffer = lines.pop()

        for line in lines:
            # FreeRDP's own SDL main log includes the originating process PID;
            # recognize the expected component, severity and backend message;
            #
            # capture group 1 contains the numerical process PID;
            # the thread identifier is matched but not captured;
            # the noncapturing group (?:DEBUG|INFO) permits either severity;
            # capture group 2 contains the reported backend identifier;
            # \r?$ permits an optional carriage return before the line ends
            #
            # adjacent raw byte-string literals form one regular expression;
            # re.search() permits the preceding FreeRDP timestamp prefix
            match = re.search(
                rb"\[(\d+):[^\]]+\] \[(?:DEBUG|INFO)\]\[com\.freerdp\.client\.SDL\] - "
                rb"\[main\]: client is using backend '([^']+)'\r?$", line)

            if match:
                # require both the expected child PID and required backend;
                # convert the captured PID bytes to an integer;
                # encode the expected backend as ASCII bytes for comparison;
                # reject contradictory evidence rather than ignore it
                if int(match[1]) != self.pid or match[2] != self.expected_backend.encode('ascii'):
                    raise ValueError('SDL native-Wayland backend not established'
                                     if self.expected_backend == 'wayland'
                                     else 'SDL native-X11 backend not established')

                # retain positive backend evidence for subsequent invocations;
                # continue examining all remaining complete lines because
                # another record may contradict this evidence
                self.driver = self.expected_backend

        # return the retained backend identifier, or None if no positive
        # evidence has yet been encountered; unrelated log lines do not
        # invalidate previously established evidence
        return self.driver

    def close(self):
        """release this reader's duplicate descriptor without signalling the child

        discard any retained incomplete log line and mark the reader closed;
        do not close the caller's original descriptor, remove the log file,
        terminate the child or otherwise interfere with its execution;

        repeated calls are harmless after the initial closure attempt

        Raises:
            OSError: if closing the duplicate descriptor fails
        """
        # perform descriptor release only once;
        # repeated closure of a numerical descriptor could accidentally
        # close an unrelated resource if that descriptor number is reused
        if not self.closed:
            # mark the reader closed before attempting descriptor release;
            # prevent subsequent reads or repeated closure attempts even
            # if os.close() reports an error
            self.closed = True

            # discard retained partial log data from the reader's state
            self.buffer = b''

            # release only the duplicate descriptor owned by this reader
            os.close(self.fd)


# shared Linux process, descriptor and executable identity helpers;
# used by the production launcher and broker to establish and revalidate
# process identity without launching, signalling or reaping processes


def _pidfd_pid(fd):
    """retrieve the process identifier associated with a Linux pidfd

    Args:
        fd: numerical file descriptor expected to reference a process

    Returns:
        int: PID reported by the kernel for the supplied descriptor

    Raises:
        ValueError: if the descriptor metadata exceeds the read budget
            or does not contain a recognized numerical PID record
        OSError: if the descriptor metadata cannot be opened or read

    inspect kernel-provided descriptor metadata rather than trusting
    a separately supplied numerical PID
    """
    # /proc/self/fdinfo/ exposes kernel-maintained information about
    # descriptors held by the current process;
    # open the metadata file in binary mode and bound the read to
    # 8192 bytes plus one additional byte for overflow detection;
    # the context manager closes the metadata file automatically
    with open('/proc/self/fdinfo/' + str(fd), 'rb') as info:
        data = info.read(8193)

    # reject metadata exceeding the supported inspection budget
    if len(data) > 8192:
        raise ValueError('Invalid process descriptor')

    # search for the kernel's Pid: record;
    # re.M enables multiline matching so ^ and $ identify individual
    # line boundaries rather than only the complete byte string;
    # capture the sequence of decimal digits following Pid: and whitespace
    match = re.search(rb'^Pid:\s+([0-9]+)$', data, re.M)

    # absence of a recognized PID record prevents identity verification;
    # this also rejects negative PID values reported for exited processes
    if not match:
        raise ValueError('Invalid process descriptor')

    # convert the captured PID bytes to an integer;
    # callers compare this value with the expected process identifier
    return int(match[1])


def _exited(fd):
    """check whether a held process descriptor reports a poll event

    Args:
        fd: numerical file descriptor referencing the tracked process

    Returns:
        bool: True if polling reports an event on the descriptor;
            False if no event is presently available

    use the held process descriptor to detect process exit without
    relying on a potentially reused numerical PID;

    do not block waiting for exit, signal the process or reap it
    """
    # create a Linux descriptor polling object;
    # this object can monitor descriptor readiness without reading data
    poller = select.poll()

    # register interest in readable events;
    # a Linux pidfd becomes readable when its associated process exits
    poller.register(fd, select.POLLIN)

    # poll(0) performs an immediate, nonblocking readiness check;
    # an empty event list converts to False and a nonempty list to True;
    # error or hangup events also produce a conservative True result
    return bool(poller.poll(0))


def _proc_info(pid, *, include_executable=True):
    """retrieve Linux process identity metadata

    Args:
        pid: numerical process identifier
        include_executable: whether to retrieve the filesystem identity
            of the process's executable; required by default

    Returns:
        dict: process metadata containing:
            parent: numerical PID of the parent process
            start: process start time in clock ticks since boot
            uid: owner UID of the process's /proc directory
            exe: (filesystem device, inode) pair identifying the
                executable, included only when requested

    Raises:
        ValueError: if process metadata exceeds the inspection budget
            or a required numerical field cannot be converted
        IndexError: if the expected process metadata fields are absent
        OSError: if required process metadata cannot be accessed

    D-Bus caller identity uses its supplied pidfd, UID and start time;
    reading an unused exe symlink can fail for KWin Wayland under
    /proc access policy;

    permit callers that do not require executable identity to omit
    that lookup; SDL child validators still require executable
    identity by default and propagate lookup failures;

    retrieve identity attributes for comparison by the caller;
    this metadata lookup alone does not pin a process's lifetime
    """
    # construct the kernel-provided directory for the specified process
    base = '/proc/' + str(pid)

    # read bounded process statistics in binary mode;
    # the context manager closes the metadata file automatically
    with open(base + '/stat', 'rb') as stream:
        raw = stream.read(8193)

    # reject process metadata exceeding the supported inspection budget
    if len(raw) > 8192:
        raise ValueError('Invalid process identity')

    # /proc/PID/stat begins with the PID and a parenthesized process name;
    # the process name may itself contain spaces and closing parentheses;
    # rsplit(b')', 1) separates the record at its final closing parenthesis;
    # select the remaining fields and split them on whitespace
    fields = raw.rsplit(b')', 1)[1].split()

    # the remaining list begins with original /proc/PID/stat field 3
    # (process state), at Python list index 0;
    # index 1 therefore contains field 4 (parent PID);
    # index 19 contains field 22 (process start time);
    #
    # obtain the owner UID separately from the process directory metadata
    info = {'parent': int(fields[1]), 'start': int(fields[19]), 'uid': os.stat(base).st_uid}

    # executable identity is required unless explicitly omitted;
    # os.stat() within _inode() follows the kernel's exe symbolic link
    # to obtain the filesystem identity of the actual executable
    if include_executable:
        info['exe'] = _inode(base + '/exe')

    # return the requested identity attributes for caller-side comparison
    return info


def _inode(path):
    """retrieve the filesystem identity of an object

    Args:
        path: filesystem pathname, optionally referring to a symbolic link

    Returns:
        tuple: (filesystem device number, inode number)

    Raises:
        OSError: if the filesystem object cannot be inspected

    follow symbolic links to identify their target objects;
    use both device and inode numbers because inode numbers alone
    are not globally unique across filesystems
    """
    # retrieve metadata for the filesystem object referenced by path;
    # os.stat() follows symbolic links by default
    info = os.stat(path)

    # return the device/inode pair for subsequent identity comparisons
    return info.st_dev, info.st_ino


def executable_identity():
    """retrieve the identity of the trusted SDL FreeRDP executable

    Returns:
        tuple: (filesystem device number, inode number) identifying
            the executable selected by the fixed installation pathname

    Raises:
        ValueError: if executable type, ownership or permissions
            fail the trust requirements
        OSError: if the executable metadata cannot be inspected

    use the fixed installation pathname for both development and
    production SDL launches, never a caller-supplied executable path
    or arbitrary command-line switch;

    establish the expected executable identity for subsequent
    comparison with the actual spawned child process
    """
    # inspect the fixed installed executable rather than resolve a
    # caller-supplied pathname or search the inherited PATH
    info = os.stat('/usr/bin/sdl-freerdp')

    # require a regular file owned by root (UID 0);
    # the octal mask 0o022 detects group or other write permission;
    # the octal mask 0o111 selects the three executable permission bits;
    # reject files writable by group/other or lacking all execute bits
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or
            info.st_mode & 0o022 or not info.st_mode & 0o111):
        raise ValueError('Untrusted development executable')

    # retain the expected executable's filesystem identity;
    # subsequent process validation compares this pair with the
    # identity obtained through the child's /proc/PID/exe link
    return info.st_dev, info.st_ino

def boot_ticks():
    """retrieve elapsed boot time in Linux process start-time units

    Returns:
        int: elapsed time since system boot, including suspended time,
            expressed in system clock ticks

    Raises:
        OSError: if the system clock or configuration query fails

    provide a temporal reference against which the start time of a
    candidate child process can be compared; help distinguish newly
    launched processes from processes that existed before registration
    """
    # CLOCK_BOOTTIME measures elapsed time since boot, including suspend;
    # /proc process start times use the same elapsed-time basis;
    # registration deadlines intentionally use a separate monotonic clock
    #
    # clock_gettime() returns elapsed time in seconds;
    # sysconf('SC_CLK_TCK') returns the number of clock ticks per second;
    # multiply to convert seconds to ticks and use int() to discard
    # the fractional part
    #
    # multiple events can occur within the same clock tick;
    # tick equality alone cannot establish that a process is newly launched;
    # the independent prelaunch UUID baseline and unpredictable launch
    # marker provide additional identity evidence
    return int(time.clock_gettime(time.CLOCK_BOOTTIME) * os.sysconf('SC_CLK_TCK'))


class CallerIdentity:
    """establish and retain the identity of an authenticated D-Bus caller

    require the caller's bus-supplied process descriptor (pidfd),
    numerical process identifier and Unix user credentials;

    establish that the caller belongs to the same non-root effective
    user as the receiving process; retain the caller's process start
    time and descriptor for subsequent identity and lifetime checks;

    a bus-supplied ProcessFD is optional in D-Bus but mandatory for
    this registration path; absence raises NotImplementedError;

    numeric credentials are NOT upgraded into equivalent proof by
    opening a fresh pidfd for a possibly reused PID;

    assume ownership of the descriptor received from D-Bus and release
    it upon construction failure or explicit closure;

    observe caller identity and lifetime without launching, signalling
    or reaping the caller process
    """

    def __init__(self, credentials):
        """validate and retain the caller's process identity

        Args:
            credentials: dictionary of caller credentials obtained
                from the D-Bus daemon, including ProcessFD, ProcessID
                and UnixUserID

        Raises:
            PermissionError: if the caller UID is unacceptable or
                the receiving process is running as root
            NotImplementedError: if required process credentials or
                platform pidfd support are unavailable
            ValueError: if the caller's process identity fails validation
            OSError: if required process metadata cannot be accessed
            IndexError: if expected process metadata fields are absent

        acquire ownership of the supplied process descriptor before
        validating the remaining credentials; release the descriptor
        if construction fails
        """
        # initialize descriptor ownership before any acquisition;
        # None indicates that there is no owned descriptor to release
        self.fd = None

        # retrieve the optional D-Bus process descriptor wrapper;
        # get() returns None when ProcessFD is absent
        received = credentials.get('ProcessFD')

        try:
            # take() transfers ownership of the underlying numerical
            # descriptor from the D-Bus wrapper to this identity object;
            # subsequent cleanup is now this object's responsibility
            if received is not None:
                self.fd = received.take()

            # require the bus-supplied caller UID to match our effective UID;
            # use -1 as a deliberately unacceptable default for a missing UID;
            # prohibit root operation even when both UIDs match
            if int(credentials.get('UnixUserID', -1)) != os.geteuid() or os.geteuid() == 0:
                raise PermissionError('Caller UID rejected')

            # require the actual bus-supplied process descriptor, numerical
            # process identifier and platform pidfd support;
            # never substitute a newly opened pidfd based on numeric
            # credentials alone because that PID might have been reused
            if self.fd is None or 'ProcessID' not in credentials or not hasattr(os, 'pidfd_open'):
                raise NotImplementedError('Bus ProcessFD unavailable')

            # normalize the numerical PID supplied by D-Bus
            self.pid = int(credentials['ProcessID'])

            # require a positive PID matching the kernel's descriptor metadata;
            # also require that the retained descriptor has not reported exit;
            # short-circuit evaluation avoids unnecessary subsequent checks
            if self.pid <= 0 or _pidfd_pid(self.fd) != self.pid or _exited(self.fd):
                raise ValueError('Caller process identity rejected')

            # retrieve the caller's process metadata without inspecting its
            # executable; caller authentication does not require executable
            # identity and the unnecessary lookup may fail under /proc policy
            info = _proc_info(self.pid, include_executable=False)

            # retain the original process start time for later comparisons;
            # this provides additional protection against numeric PID reuse
            self.start = info['start']

            # independently verify the owner UID of the caller's /proc directory;
            # repeat the lifetime and identity checks through alive() to detect
            # changes occurring during initial credential validation
            if info['uid'] != os.geteuid() or not self.alive():
                raise ValueError('Caller process identity rejected')

        except Exception:
            # release any descriptor acquired during partial construction;
            # catch broadly because cleanup is required regardless of which
            # credential conversion, metadata lookup or validation failed;
            # propagate the original exception if cleanup succeeds
            self.close()
            raise

    def alive(self):
        """revalidate the retained caller's process identity and lifetime

        Returns:
            bool: True if the retained descriptor has not reported exit
                and the caller's UID and start time remain consistent;
                False if identity or lifetime cannot be established

        check the retained descriptor before and after retrieving
        numerical process metadata; do not treat the continued existence
        of the numerical PID alone as evidence of caller continuity;

        treat expected metadata access and parsing failures conservatively
        as inability to establish continued caller identity
        """
        try:
            # reject a released descriptor or a descriptor reporting exit;
            # short-circuit evaluation prevents polling an absent descriptor
            if self.fd is None or _exited(self.fd):
                return False

            # retrieve current process metadata without requiring
            # executable identity for the caller
            info = _proc_info(self.pid, include_executable=False)

            # compare the current start time with the original retained value;
            # require continued same-user ownership of the /proc directory;
            # check the held descriptor again to detect exit occurring
            # during the intervening metadata inspection
            return (info['start'] == self.start and info['uid'] == os.geteuid()
                    and not _exited(self.fd))

        except (OSError, ValueError, IndexError):
            # unavailable or malformed process metadata cannot establish
            # continued identity; return False rather than assume validity
            return False

    def close(self):
        """release the owned caller process descriptor, if present

        relinquish descriptor ownership before attempting closure;
        repeated calls do not attempt to close the same descriptor again;

        release only the identity reference, without signalling or
        terminating the associated caller process

        Raises:
            OSError: if descriptor closure fails
        """
        # release only a descriptor currently owned by this object
        if self.fd is not None:
            # simultaneous assignment preserves the descriptor in a local
            # variable and clears the instance's ownership reference;
            # prevent an unsafe repeated close if closure reports an error
            fd, self.fd = self.fd, None

            # release the retained process descriptor
            os.close(fd)

# retain process, caller, executable, log and backend identity together;
# attribute grouping alone would not simplify the identity contract
# pylint: disable-next=too-many-instance-attributes
class ChildIdentity:
    """establish and retain the identity of the actual SDL FreeRDP child

    establish that the candidate process is a direct child of the
    authenticated caller, belongs to the same effective user, satisfies
    the prelaunch start-time boundary and is executing the expected
    SDL FreeRDP executable;

    verify that the supplied private log descriptor refers to the same
    filesystem object as the child's standard output descriptor;

    acquire and retain a Linux process descriptor (pidfd) to associate
    subsequent lifetime checks with the particular child process rather
    than rely solely on its potentially reusable numerical PID;

    revalidate process identity, parentage, executable identity,
    log identity and required SDL environment settings during polling;

    distinguish requested backend configuration from actual backend
    initialization; BackendEvidence independently examines the child's
    log for evidence of the native backend actually initialized;

    own only the retained child process descriptor;
    do not assume ownership of the caller identity object or supplied
    log descriptor; do not launch, signal, terminate or reap the child;
    the persistent launcher retains responsibility for child lifetime
    management
    """

    # preserve the existing broker/adapter constructor contract; keep each
    # input explicit rather than introduce a parameter object for lint
    # pylint: disable-next=too-many-arguments,too-many-positional-arguments
    def __init__(self, caller, pid, log_fd, floor, executable, byte_limit,
                 profile=None, bounds=None):
        """acquire and validate the candidate child's process identity

        Args:
            caller: authenticated CallerIdentity object representing
                the expected direct parent of the child
            pid: numerical PID of the candidate child process
            log_fd: supplied descriptor for the child's private log
            floor: earliest permissible child start time, expressed
                in Linux process start-time clock ticks
            executable: expected executable identity, expressed as
                a (filesystem device, inode) pair
            byte_limit: maximum permitted log size and environment
                inspection budget, in bytes
            profile: registration profile accepted by expected_backend()
            bounds: optional registration settings and X11 renderer policy

        Raises:
            ValueError: if registration settings, process identity,
                log evidence or backend configuration fail validation
            OSError: if process descriptors or required metadata
                cannot be acquired or inspected
            IndexError: if required process metadata fields are absent

        acquire an owned pidfd for the candidate child and establish
        its identity through independent process, caller, executable,
        temporal, log and environment checks;

        release the acquired process descriptor if construction fails
        """

        # initialize descriptor ownership before any acquisition;
        # None indicates that there is no owned descriptor to release
        self.fd = None

        # retain the authenticated caller as the expected direct parent;
        # this is a reference to the caller identity object, not a
        # transfer of ownership of its process descriptor
        self.caller = caller

        # retain the candidate numerical PID and expected executable identity
        self.pid = pid
        self.executable = executable

        # retain the supplied resource budget and registration profile;
        # derive the required native backend and normalize registration settings
        self.byte_limit = byte_limit
        self.profile = profile
        self.backend = expected_backend(profile)
        self.bounds = settings(bounds or {}, profile)

        # require an exact positive integer PID and a currently valid caller;
        # reject bool, integer subclasses and invalid caller identity
        # before acquiring a child process descriptor
        if not is_exact_int(pid) or pid <= 0 or not caller.alive():
            raise ValueError('Invalid child identity')

        try:
            # acquire a process descriptor for the candidate child;
            # this object assumes responsibility for releasing that descriptor
            self.fd = os.pidfd_open(pid)

            # require agreement between the requested PID and kernel-reported
            # descriptor identity; reject a descriptor reporting process exit
            if _pidfd_pid(self.fd) != pid or _exited(self.fd):
                raise ValueError('Child already exited')

            # retrieve process metadata, including executable identity;
            # retain the observed start time for subsequent revalidation
            info = _proc_info(pid)
            self.start = info['start']

            # establish the filesystem identity of the child's standard output;
            # descriptor 1 is the conventional standard output descriptor;
            # _inode() follows the /proc descriptor link to its actual target
            self.log_inode = _inode('/proc/' + str(pid) + '/fd/1')

            # inspect the supplied log descriptor independently;
            # fstat() retrieves filesystem metadata;
            # F_GETFL retrieves the descriptor's file access mode and
            # open file status flags
            log = os.fstat(log_fd)
            mode = fcntl.fcntl(log_fd, fcntl.F_GETFL)

            # require consistent log access, filesystem identity and timing;
            # reject a write-only descriptor because evidence must be readable;
            # reject append mode under the established private log contract;
            # require a regular file owned by the effective user, exactly
            # 0600 permissions, one hard link and a size within the byte budget;
            # require the supplied log to match the child's standard output;
            # reject a child whose start time precedes the prelaunch boundary
            #
            # reject any inconsistent child log identity, mode, access or start-time
            # evidence in the existing short-circuit order
            # pylint: disable-next=too-many-boolean-expressions
            if (mode & os.O_ACCMODE == os.O_WRONLY or mode & os.O_APPEND or
                    not stat.S_ISREG(log.st_mode) or log.st_uid != os.geteuid() or
                    stat.S_IMODE(log.st_mode) != 0o600 or log.st_nlink != 1 or
                    not 0 <= log.st_size <= byte_limit or
                    (log.st_dev, log.st_ino) != self.log_inode or self.start < floor):
                raise ValueError('Child log evidence rejected')

            # perform the complete ongoing identity check before accepting
            # construction; only None indicates a matching live child;
            # this also verifies parentage, executable and environment policy
            if self.poll() is not None:
                raise ValueError('Child identity rejected')

        except Exception:
            # release any pidfd acquired during partial construction;
            # cleanup is required regardless of which ordinary exception
            # interrupted validation;
            # propagate the original exception if cleanup succeeds
            self.close()
            raise

    # each rejected identity or exited-child case returns immediately;
    # only the final surviving check permits continued supervision
    # pylint: disable-next=too-many-return-statements
    def poll(self):
        """revalidate the retained child process identity and lifetime

        Returns:
            None: the child remains live and satisfies all identity
                and environment checks performed by this invocation
            int: 1 if process exit or an identity/configuration
                mismatch is detected

        Raises:
            OSError: if required process or descriptor metadata
                cannot be inspected
            ValueError: if required process metadata is invalid
            IndexError: if required process metadata fields are absent

        provide a process-like polling interface for broker supervision;
        the return value 1 represents exit or identity rejection,
        not the child's actual operating-system exit status;

        inspect process lifetime before and after the intervening
        identity and environment checks;

        inspect environment data only within the configured byte budget;
        never return or print raw environment or command-line contents
        """

        # no waitpid: the persistent launcher owns/reaps the child;
        # a pidfd becoming readable means exit even if its numerical
        # PID is subsequently reused;
        # reject a released descriptor, a descriptor reporting exit
        # or a caller whose identity is no longer valid
        if self.fd is None or _exited(self.fd) or not self.caller.alive():
            return 1

        # retrieve current process metadata and verify continuity;
        # require the same effective user, original direct parent,
        # retained start time and expected executable identity;
        # also require the child's standard output to continue referring
        # to the same filesystem object established during construction
        info = _proc_info(self.pid)
        if (info['uid'] != os.geteuid() or info['parent'] != self.caller.pid or
                info['start'] != self.start or info['exe'] != self.executable or
                _inode('/proc/' + str(self.pid) + '/fd/1') != self.log_inode):
            return 1

        # inspect only the relevant SDL driver and renderer settings
        # in bounded memory; never return or print the environment or
        # command line, which may contain secrets;
        # request one additional byte to detect a budget violation
        with open('/proc/' + str(self.pid) + '/environ', 'rb') as stream:
            data = stream.read(self.byte_limit + 1)

        # reject an environment exceeding the inspection budget;
        # a truncated environment cannot establish the required policy
        if len(data) > self.byte_limit:
            return 1

        # Linux /proc/PID/environ separates environment entries with NUL bytes;
        # extract every entry beginning with the required SDL driver key;
        # retain the complete key/value bytes for exact comparison
        drivers = [v for v in data.split(b'\0') if v.startswith(b'SDL_VIDEO_DRIVER=')]

        # require exactly one driver entry with the expected backend value;
        # reject missing, duplicate or conflicting driver assignments;
        # this verifies launch configuration, not actual SDL initialization
        if drivers != [b'SDL_VIDEO_DRIVER=' + self.backend.encode('ascii')]:
            return 1

        # perform additional environment checks for the native X11 profile
        if self.profile == X11_PROFILE:
            fields = data.split(b'\0')

            # reject any remaining legacy SDL video-driver assignment;
            # the X11 launcher environment must not retain this override
            if any(v.startswith(b'SDL_VIDEODRIVER=') for v in fields):
                return 1

            # validate each controlled X11 renderer environment variable;
            # software policy requires exactly the specified assignment;
            # auto policy requires the corresponding variable to be absent
            for key, value in ((b'SDL_RENDER_DRIVER=', b'software'),
                               (b'SDL_FRAMEBUFFER_ACCELERATION=', b'0')):

                # collect all assignments for the current variable;
                # retaining duplicates allows their detection
                actual = [v for v in fields if v.startswith(key)]

                # construct the exact list permitted by the renderer policy;
                # an empty list represents the required absence of the variable
                expected = [key + value] if self.bounds['rdp_x11_renderer'] == 'software' else []

                # reject missing, unexpected, duplicate or conflicting
                # renderer assignments
                if actual != expected:
                    return 1

        # check the retained process descriptor again after inspecting
        # process identity and environment metadata;
        # return None only if no exit event has been detected
        return 1 if _exited(self.fd) else None

    def close(self):
        """release the owned child process descriptor, if present

        relinquish descriptor ownership before attempting closure;
        repeated calls do not attempt to close the same descriptor again;

        do not release the caller's process descriptor or supplied
        log descriptor; do not signal, terminate or reap the child

        Raises:
            OSError: if descriptor closure fails
        """
        # release only a child process descriptor owned by this object
        if self.fd is not None:
            # retain the numerical descriptor locally and clear the
            # instance's ownership reference before attempting closure;
            # prevent an unsafe retry if closure reports an error
            fd, self.fd = self.fd, None
            os.close(fd)

# shared D-Bus client communication and transaction support routines;
# defer importing D-Bus itself until required by an executable path;
# permit offline use of registration and identity validation helpers

# D-Bus service name and object path for the joetoo-kwin broker
BUS = 'org.joetoo.KWinBridge'
PATH = '/org/joetoo/KWinBridge'

# default D-Bus method call timeout in milliseconds;
# also bounds each TERM/KILL child-process reap wait
DEFAULT_CALL_TIMEOUT_MS = 3000

def require(condition, reason):
    """enforce a required condition during transaction processing

    Args:
        condition: expression or value evaluated for truthiness
        reason: diagnostic message supplied by the caller

    Raises:
        RuntimeError: if condition evaluates to False

    provide a common explicit validation mechanism for operational
    prerequisites and transaction invariants
    """
    # reject an unsatisfied requirement with the supplied diagnostic;
    # unlike Python assert statements, this check remains active
    # when Python is executed with optimization enabled
    if not condition:
        raise RuntimeError(reason)


def dbus_error_name(error):
    """extract an allowlisted D-Bus error identifier

    Args:
        error: exception object potentially containing a D-Bus error name

    Returns:
        str: recognized broker or standard D-Bus error identifier
        None: if the identifier is unavailable, unrecognized or invalid

    provide a restricted diagnostic classification without exposing
    arbitrary remote exception messages, arguments or traceback contents;

    recognize both broker-specific and selected standard D-Bus error
    identifiers; treat all other diagnostic information as unavailable
    """
    try:
        # obtain the exception's D-Bus name accessor, if present;
        # getattr() returns None when the requested attribute is absent
        getter = getattr(error, 'get_dbus_name', None)

        # prefer the callable D-Bus name accessor;
        # otherwise attempt to obtain the exception's name attribute;
        # neither path uses the exception's unrestricted message text
        name = getter() if callable(getter) else getattr(error, 'name', None)

    # exception-provided diagnostic accessors may themselves raise;
    # unavailable diagnostic evidence must not escape this redaction helper
    # pylint: disable-next=broad-exception-caught
    except Exception:
        return None

    # construct the allowlist of recognized broker-specific error names;
    # prepend the broker's D-Bus service namespace to each permitted suffix
    allowed = {BUS + '.' + suffix for suffix in (
        'BadArguments', 'InvalidRequest', 'Busy', 'UnknownRequest')}

    # extend the same set with selected standard D-Bus error identifiers;
    # include recognized authorization, capability, communication,
    # service availability and interface/argument failures
    allowed.update('org.freedesktop.DBus.Error.' + suffix for suffix in (
        'AccessDenied', 'NotSupported', 'Timeout', 'NoReply', 'Disconnected',
        'ServiceUnknown', 'NameHasNoOwner', 'UnknownMethod', 'InvalidArgs'))

    # return only a string matching a complete allowlisted identifier;
    # short-circuit evaluation prevents set membership testing of nonstrings;
    # return None for all unsupported diagnostic names
    return name if isinstance(name, str) and name in allowed else None


class Connection:
    """establish and maintain a client interface to a specific broker instance

    use the supplied D-Bus connection to resolve the broker's well-known
    service name to its current unique bus owner;

    construct the broker interface using that unique owner rather than
    its well-known service name; prevent subsequent transaction calls
    from silently reaching a replacement broker instance;

    inspect the broker's published D-Bus interface and validate the
    required SDL registration method signatures before proceeding;

    verify connection continuity and broker ownership before each
    operational call; decode JSON replies and validate registration
    transaction identity and permitted result states;

    translate recognized D-Bus errors into restricted diagnostic
    messages without including unrestricted remote exception text;

    retain a reference to the supplied bus connection; responsibility
    for closing that connection remains with the surrounding caller
    """

    def __init__(self, bus, interface, timeout):
        """resolve the broker owner and validate its registration interface

        Args:
            bus: established D-Bus connection supplied by the caller
            interface: callable used to construct D-Bus interface proxies
            timeout: D-Bus method call timeout in seconds

        Raises:
            RuntimeError: if a required registration method is missing
                or its published signature does not match expectations

        allow D-Bus communication and XML parsing exceptions to
        propagate to the surrounding transaction handler
        """
        # retain the supplied connection and method call timeout;
        # construct an interface to the D-Bus daemon itself;
        # disable automatic proxy introspection because the required
        # interface is explicitly selected and inspected below
        self.bus, self.timeout = bus, timeout
        self.daemon = interface(bus.get_object('org.freedesktop.DBus',
                                '/org/freedesktop/DBus', introspect=False), 'org.freedesktop.DBus')

        # resolve the broker's well-known service name to its current
        # unique bus owner; retain that owner for the transaction lifetime
        self.owner = str(self.daemon.GetNameOwner(BUS, timeout=timeout))

        # address the broker object through its unique bus owner;
        # subsequent calls must not automatically follow a replacement
        # owner of the well-known service name
        proxy = bus.get_object(self.owner, PATH, introspect=False)
        self.api = interface(proxy, BUS)

        # explicitly request the broker's published introspection XML;
        # parse it into an ElementTree for interface and method inspection
        tree = ET.fromstring(
            interface(proxy, 'org.freedesktop.DBus.Introspectable').Introspect(timeout=timeout))

        # construct a dictionary indexed by method name;
        # inspect only methods belonging to the expected broker interface;
        # retain their XML elements for argument-signature verification
        methods = {m.get('name'): m for i in tree.findall('interface') if i.get('name') == BUS
                   for m in i.findall('method')}
        self.methods = methods

        # define the required registration methods and input signatures;
        # D-Bus type codes:
        #   s = string
        #   i = signed 32-bit integer
        #   h = Unix file descriptor
        #
        # require each method to return one string containing its JSON reply
        for name, sig in {
            'BeginSdlRegistration': 's',
            'BindSdlRegistration': 'sih',
            'PollSdlRegistration': 's',
            'CancelSdlRegistration': 's',
        }.items():

            # obtain the method's declared arguments;
            # an absent method produces an empty argument list and
            # consequently fails the required signature comparison
            args = methods[name].findall('arg') if name in methods else []

            # concatenate input and output type codes in declaration order;
            # an omitted argument direction defaults to input for methods;
            # require both the complete input signature and single-string
            # output signature to match the established registration contract
            require(''.join(a.get('type') for a in args if a.get('direction', 'in') == 'in') == sig
                    and ''.join(a.get('type') for a in args if a.get('direction') == 'out') == 's',
                    'SDL interface mismatch')

    def pinned(self):
        """require continued connection and original broker ownership

        Raises:
            RuntimeError: if the supplied bus connection is disconnected
                or the broker's well-known name has a different owner

        allow D-Bus name-resolution failures to propagate;
        do not reconnect, select a replacement owner or transfer
        an existing transaction to another broker instance
        """
        # require the original caller connection to remain established
        require(self.bus.get_is_connected(), 'Caller connection lost')

        # resolve the current owner of the well-known service name;
        # require it to match the unique owner retained during construction
        require(str(self.daemon.GetNameOwner(BUS, timeout=self.timeout)) == self.owner,
                'Broker owner changed')

    def call(self, name, *args):
        """invoke a method on the pinned broker and decode its JSON reply

        Args:
            name: broker interface method name
            *args: positional arguments to the selected D-Bus method

        Returns:
            decoded Python object obtained from the JSON reply

        Raises:
            RuntimeError: if connection continuity fails or a recognized
                D-Bus error is reported

        propagate other exceptions, including unexpected communication
        failures and malformed JSON, to the surrounding transaction handler
        """
        try:
            # verify connection and owner continuity before the method call
            self.pinned()

            # obtain the named method from the pinned broker interface;
            # expand args into individual method arguments;
            # apply the configured call timeout and decode the returned
            # JSON string into its corresponding Python representation
            return json.loads(getattr(self.api, name)(*args, timeout=self.timeout))

        except Exception as error:
            # attempt to classify the exception using the restricted
            # D-Bus error-name allowlist
            code = dbus_error_name(error)

            # replace recognized D-Bus errors with a controlled diagnostic
            # containing only the method name and allowlisted error code;
            # from None suppresses display of the original exception context
            if code is not None:
                raise RuntimeError(name + ' failed: ' + code) from None

            # preserve unrecognized exceptions for the surrounding handler;
            # this helper is not the final diagnostic redaction boundary
            raise

    def result(self, result, rid):
        """validate a reply belonging to an SDL registration transaction

        Args:
            result: decoded registration reply dictionary
            rid: expected registration request identifier

        Returns:
            dict: the original reply after successful validation

        Raises:
            RuntimeError: if a required transaction field, state or
                registered-window identity fails validation

        require registration replies to remain distinct from placement
        results and remote-session usability claims;

        apply additional managed-window identity checks when the broker
        reports successful registration
        """
        # require the supported protocol version and expected request ID;
        # registration does not request placement or verify remote usability;
        # accept only the defined pending and terminal registration states
        require(result.get('protocol') == 1 and result.get('request_id') == rid
                and result.get('placement') == 'not_requested'
                and result.get('remote_session') == 'unverified'
                and result.get('state') in (
                    'pending', 'registered', 'failed', 'ambiguous', 'timeout'),
                'Invalid SDL transaction reply')

        # positive registration requires additional identity evidence;
        # require the registered reason, a string-valued managed ID
        # and a window UUID in the expected lowercase hexadecimal format;
        # fullmatch() requires the entire UUID string to match the pattern
        if result['state'] == 'registered':
            require(result.get('reason') == 'registered'
                    and isinstance(result.get('managed_id'), str)
                    and re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',
                                     result.get('window_uuid', '')),
                    'Invalid registered UUID reply')

        # return the original validated reply without modifying its fields
        return result


def stop_child(child, pidfd, timeout):
    """terminate and reap an owned child through its retained pidfd

    Args:
        child: subprocess.Popen object representing the owned direct child
        pidfd: retained process descriptor for that same child
        timeout: maximum wait for each termination/reap attempt,
            expressed in seconds

    Raises:
        RuntimeError: if the child cannot be reaped within the bounded
            SIGTERM and SIGKILL termination attempts

    allow unexpected signalling and waiting failures to propagate;

    attempt normal termination before forced termination;
    use the retained process descriptor when signalling the child,
    never its potentially recycled numerical PID;

    require child reaping rather than assume that sending a signal
    establishes successful process termination;

    the caller determines whether termination is authorized;
    this function does not determine registration or placement state
    and does not close the supplied process descriptor
    """
    # poll the owned subprocess to determine whether it has already exited;
    # None indicates that the child has not yet reported termination
    if child.poll() is None:

        # attempt graceful termination first, then forced termination
        # if the child has not exited within the first bounded wait
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                # signal the particular process referenced by the retained
                # pidfd rather than perform a numerical PID lookup
                signal.pidfd_send_signal(pidfd, sig)

            except ProcessLookupError:
                # the process may have exited between polling and signalling;
                # still require the subprocess wait below to complete
                pass

            try:
                # wait for termination and collect the child's exit status;
                # successful wait completes the termination/reap operation
                child.wait(timeout=timeout)
                return

            except subprocess.TimeoutExpired:
                # advance to the next termination attempt if available;
                # expiration of a wait does not establish child termination
                continue

        # neither bounded termination attempt completed successfully;
        # report incomplete cleanup rather than claim that the child is gone
        raise RuntimeError('Owned child cleanup incomplete')

    # the initial poll already reported child termination;
    # ensure the subprocess wait/reap operation is complete
    child.wait(timeout=timeout)

def placement_available(status):
    """determine whether the broker status permits proceeding toward registration

    Args:
        status: broker RegistryStatus reply containing layout activity,
            viewer cleanup state and placement transaction state

    Returns:
        bool: True if the reported status contains no blocking layout,
            uncertain viewer cleanup or active placement transaction;
            False otherwise

    retained OK/ERROR IDs are history, not active placement work;

    this snapshot does not certify SDL cleanup; BeginSdlRegistration
    remains the authoritative active/uncertain-cleanup gate before
    child creation;

    this function performs a preliminary status check only;
    it does not reserve resources or authorize registration independently
    """
    # obtain the broker's current or most recently retained placement
    # transaction record
    transaction = status['placement_transaction']

    # require all three preliminary eligibility conditions:
    #   no active initial-layout operation
    #   no reported uncertain viewer cleanup
    #   no placement transaction currently requiring completion
    #
    # an idle transaction must match the explicit empty ID/IDLE record;
    # retained OK or ERROR transaction states represent terminal history
    # and do not by themselves prevent another registration
    return (not status['initial_layout_active'] and not status['viewer_cleanup_uncertain']
            and (transaction == {'id': None, 'state': 'IDLE'}
                 or transaction['state'] in ('OK', 'ERROR')))

def owned_logon_failure(log, identity, byte_limit, pid, minimum_size=0):
    """recognize an allowlisted FreeRDP logon failure from the owned private log

    Args:
        log: open file object referring to the owned child log
        identity: previously retained log filesystem metadata
        byte_limit: maximum permitted diagnostic log size, in bytes
        pid: expected numerical PID of the owned SDL FreeRDP child
        minimum_size: minimum acceptable log size, in bytes;
            reject evidence shorter than the supplied observation floor

    Returns:
        str: 'rdp_nla_logon_rejected' when the required diagnostic
            evidence is present and consistent
        None: when the diagnostic evidence is unavailable, incomplete,
            unsupported, contradictory or fails validation

    perform best-effort allowlisted diagnosis from the held mission
    descriptor, never by reopening a log pathname;

    verify log identity, ownership, permissions, size and metadata
    consistency before accepting diagnostic evidence;

    this is client-reported evidence inside the trusted same-user
    boundary, not independent attestation of authentication or
    authority to change cleanup;

    never return raw log contents, credentials, remote exception
    messages or arbitrary FreeRDP error records
    """
    try:
        # obtain the numerical descriptor from the retained file object;
        # inspect the actual open file rather than resolve a pathname
        fd = log.fileno()
        before = os.fstat(fd)

        def key(info):
            """construct the metadata tuple used to detect log changes

            Args:
                info: filesystem stat result for the held log descriptor

            Returns:
                tuple: filesystem identity, ownership, mode, hard-link
                    count, size and modification/change timestamps

            compare metadata observed before and after reading;
            use nanosecond timestamp fields where available through stat
            """
            # include object identity, access-related metadata, file size,
            # modification time and metadata change time;
            # exclude access time because reading may itself update it
            return (info.st_dev, info.st_ino, info.st_uid, info.st_mode,
                    info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)

        # require a valid positive child PID and a regular log file;
        # verify the previously retained device/inode identity;
        # require same-user ownership, exactly 0600 permissions,
        # one hard link and a size within the permitted range;
        # minimum_size also rejects evidence shorter than the supplied floor
        #
        # keep the held log identity, ownership, mode and byte-budget checks
        # together before reading diagnostic evidence
        # pylint: disable-next=too-many-boolean-expressions
        if (not is_exact_int(pid) or pid <= 0 or not stat.S_ISREG(before.st_mode)
                or (before.st_dev, before.st_ino) != (identity.st_dev, identity.st_ino)
                or before.st_uid != os.geteuid() or stat.S_IMODE(before.st_mode) != 0o600
                or before.st_nlink != 1 or not minimum_size <= before.st_size <= byte_limit):
            return None

        # read the complete observed log size from offset zero;
        # pread() preserves the shared file offset used by other readers
        # or the original writer; the preceding check bounds the read size
        data = os.pread(fd, before.st_size, 0)

        # require exactly the number of bytes reported before reading;
        # compare the current log metadata with the original snapshot;
        # reject detected concurrent modifications or incomplete reads;
        # require a terminating newline so the final record is complete
        if (len(data) != before.st_size or key(os.fstat(fd)) != key(before)
                or not data.endswith(b'\n')):
            return None

        # reject embedded NUL bytes, which are inconsistent with the
        # expected textual FreeRDP log representation
        if b'\x00' in data:
            return None

        # validate the complete byte sequence as UTF-8 text;
        # discard the decoded result because subsequent matching uses bytes;
        # malformed evidence is unavailable, never repaired
        data.decode('utf-8')

        # construct the required FreeRDP WLOG error-record prefix:
        #   timestamp in HH:MM:SS:mmm form
        #   exact originating child PID
        #   hexadecimal thread identifier
        #   ERROR severity and com.freerdp.core component
        #   C-style function identifier followed by a colon and space
        #
        # Fixed WLOG layout, originating child PID, complete ERROR record and
        # exact symbolic/numeric pair. Never forward the matched line itself.
        prefix = (rb'^\[[0-9]{2}:[0-9]{2}:[0-9]{2}:[0-9]{3}\] \[' + str(pid).encode() +
                  rb':[0-9A-Fa-f]+\] \[ERROR\]\[com\.freerdp\.core\] - '
                  rb'\[[A-Za-z_][A-Za-z0-9_]*\]: ')

        # collect symbolic and numerical error-code pairs from all records
        # matching the required prefix and complete error-message format;
        # re.M enables matching individual lines throughout the log;
        # permit an optional carriage return before each line ending
        errors = re.findall(
            prefix + rb'(ERRCONNECT_[A-Z_]+) \[(0x[0-9A-Fa-f]{8})\]\r?$', data, re.M)

        # require at least one recognized error record;
        # require every matched error-code pair to identify exactly
        # ERRCONNECT_LOGON_FAILURE and numerical code 0x00020014;
        # reject contradictory matched error records rather than select
        # a favorable diagnostic from conflicting evidence
        if errors and all(
                value == (b'ERRCONNECT_LOGON_FAILURE', b'0x00020014') for value in errors):
            # return only the fixed allowlisted diagnostic identifier;
            # never return the matched record or arbitrary error text
            return 'rdp_nla_logon_rejected'

    except (OSError, ValueError, AttributeError):
        # inaccessible descriptors, malformed textual evidence or missing
        # required object attributes make this optional diagnosis unavailable;
        # diagnostic failure must not replace the operational outcome
        pass

    # no acceptable logon-failure diagnosis could be established
    return None



# retain the existing injectable registration/supervision contract;
# keep the original connection, child lifetime, positive registration
# and cleanup ordering under one owner; review decomposition in version 2
# numeric IDs R0917/R0915 denote positional arguments and statements;
# use one immediate directive without exceeding the physical line limit
# pylint: disable-next=too-many-arguments,R0917,too-many-locals,too-many-branches,R0915
def launch_registration(
        bus, interface, unix_fd, adapter, host, port, username, desktop, slot,
        bounds, call_timeout=3., emit=print, spawn=subprocess.Popen,
        sleep=time.sleep, clock=time.monotonic, cancelled=lambda: False,
        profile=None, on_registered=None,
        argv_builder=None, connection_factory=None, on_cleanup=None,
        registered_cancelled=None, on_diagnostic=None, restore_intent=None,
        on_released=None):
    """coordinate SDL FreeRDP registration and persistent child supervision

    Args:
        bus: dedicated D-Bus connection used for the registration lifecycle
        interface: callable constructing D-Bus interface proxies
        unix_fd: callable constructing a transferable D-Bus UnixFd wrapper
        adapter: implementation providing SDL settings, argument construction,
            execution environment and process identity helpers
        host: remote RDP hostname or numerical address
        port: remote RDP TCP port
        username: remote account name
        desktop: intended virtual desktop number
        slot: intended managed window slot number
        bounds: registration timing, resource and backend settings
        call_timeout: D-Bus call and individual cleanup wait timeout,
            expressed in seconds
        emit: callable receiving JSON-formatted operational reports
        spawn: callable creating the direct SDL FreeRDP child process
        sleep: callable implementing normal polling delays
        clock: callable providing monotonic time in seconds
        cancelled: callable determining whether cancellation is requested
        profile: optional native X11 registration profile;
            None selects the standard Wayland registration profile
        on_registered: optional callback receiving positive registration
            evidence and the cancellation callable
        argv_builder: optional replacement for the default SDL argument builder
        connection_factory: optional replacement for the broker Connection class
        on_cleanup: optional callback receiving cleanup and reconciliation
            evidence
        registered_cancelled: optional cancellation callable used while
            retaining a registered or potentially registered child
        on_diagnostic: optional callback receiving an allowlisted diagnostic
            identifier
        restore_intent: optional persistence metadata identifying a restored
            managed launch intent
        on_released: optional callback receiving true only after the owned
            child was reaped (or never created) and resources released;
            this is local lifecycle evidence, not broker eligibility

    Returns:
        int: 0 after normal exit of a positively registered child;
            1 after a reported unsuccessful registration or completed
            degraded supervision

    Raises:
        RuntimeError: if required operational conditions cannot be established
        ValueError: if supplied settings or identity evidence are invalid
        KeyboardInterrupt: if foreground execution is interrupted

    allow other operational exceptions to propagate where the applicable
    registration and supervision state does not permit local recovery;

    validate local configuration and establish a broker registration intent
    before spawning the actual SDL FreeRDP child;

    retain the original broker connection, direct child process, process
    descriptor and private log throughout registration and supervision;

    bind the actual child PID and private log descriptor to the broker's
    registration intent; the broker independently enforces the applicable
    process, window, registration and ownership rules;

    report positive registration promptly through the optional callback
    and operational output; continue supervising the child afterward;

    do not interpret successful registration as successful placement,
    remote authentication or remote-session usability;

    distinguish pre-registration failure from post-registration supervision
    failure; preserve positively registered or potentially registered viewers
    when failure does not establish authority to terminate them;

    reconcile uncertain registration outcomes through the original broker;
    never transfer a transaction to a replacement broker or unregister a
    positively registered managed window;

    independently establish broker termination, child reaping, resource
    release and eligibility for continuation; do not infer successful
    cleanup from a local return code alone;

    support production configured launches and isolated development/testing
    callers through the same injectable orchestration contract
    """

    # ---------------------------------------------------------------
    # initialize collaborators, owned resources and transaction state
    # ---------------------------------------------------------------

    # select the default restricted SDL argument builder and pinned
    # broker connection implementation unless replacements were supplied;
    # injectable collaborators permit production configuration and
    # isolated regression testing without duplicating orchestration
    argv_builder = argv_builder or adapter.development_argv
    connection_factory = connection_factory or Connection

    # initialize resource references before any acquisition;
    # None indicates that the corresponding resource has not been acquired;
    # retain the raw log descriptor separately from its Python file object
    # so either resource can be released if partial construction fails
    api = child = pidfd = log = descriptor = None

    # retain the broker registration request ID once it becomes available
    active = None

    # initially no positive registration has been established;
    # during uncertain cleanup this flag may also protect a potentially
    # registered child without making a positive registration claim
    registered = False

    # track explicit authorization to stop the owned child independently
    # of registration state or operational failure
    termination_requested = False

    # identify the current operational stage for degraded supervision reports
    stage = 'registration'

    # retain the greatest private log size observed during supervision;
    # subsequent optional failure diagnosis must not accept a log shorter
    # than this observation floor
    diagnostic_log_floor = 0

    def check_log():
        """verify private log metadata and update the diagnostic size floor

        Raises:
            RuntimeError: if ownership, permissions, hard-link count
                or the configured log-size limit fails validation
            OSError: if the held log descriptor cannot be inspected

        inspect the retained open log rather than reopen its pathname;
        enforce the launcher-side metadata and size requirements;
        retain the greatest successfully observed size for later diagnosis
        """
        # permit this nested helper to update the enclosing function's
        # retained diagnostic observation floor
        nonlocal diagnostic_log_floor

        # inspect the current metadata of the actual open log descriptor
        current = os.fstat(log.fileno())

        # require exactly 0600 permissions, one hard link, same-user
        # ownership and a size within the configured log-byte budget
        require(stat.S_IMODE(current.st_mode) == 0o600 and current.st_nlink == 1
                and current.st_uid == os.geteuid()
                and current.st_size <= bounds['rdp_backend_log_byte_limit'],
                'Private log integrity/budget lost')

        # retain the largest successfully observed size;
        # a smaller subsequent observation does not reduce this floor
        diagnostic_log_floor = max(diagnostic_log_floor, current.st_size)

    def supervision_report(**fields):
        """report degraded supervision of a positively registered child

        Args:
            **fields: additional nonconflicting diagnostic fields,
                such as the eventual child exit status

        retain fixed registration and supervision identity fields;
        attempt ordinary reporting and then a restricted stderr fallback;

        reporting failure is not authority to terminate an enrolled child
        """
        # construct the degraded supervision report using the retained
        # transaction and registered-window identity;
        # preserve the distinction between successful registration and
        # unresolved supervision or remote-session usability
        #
        # reject conflicting keyword fields rather than let unpacking overwrite
        # fixed registration/supervision fields
        # pylint: disable-next=use-dict-literal
        value = dict(state='unresolved', phase='supervision', supervision='degraded',
            registration='registered', request_id=active, managed_id=result['managed_id'],
            window_uuid=result['window_uuid'], remote_session='unverified', reason=stage, **fields)

        try:
            # attempt the normal JSON reporting mechanism
            emit(json.dumps(value, sort_keys=True))

        # any injected reporting failure after enrollment is diagnostic only;
        # attempt a fixed fallback without changing child ownership
        # pylint: disable-next=broad-exception-caught
        except Exception:
            try:
                # emit only a fixed diagnostic and current operational stage;
                # do not include unrestricted exception or log contents
                print('joetoo-kwin: registered SDL supervision degraded stage=' + stage,
                      file=sys.stderr, flush=True)

            # even the fallback stderr report can fail; preserve enrolled supervision
            # pylint: disable-next=broad-exception-caught
            except Exception:
                pass

    try:
        # -----------------------------------------------------------
        # validate local launch prerequisites
        # -----------------------------------------------------------

        # normalize registration settings using the selected profile;
        # preserve the original adapter call contract for the standard
        # Wayland profile, which does not require a profile argument
        bounds = (adapter.settings(bounds, profile) if profile is not None
                  else adapter.settings(bounds))

        # validate the D-Bus and cleanup timeout;
        # convert seconds to milliseconds for the supported range comparison
        require(100 <= call_timeout * 1000 <= 30000, 'Call/cleanup timeout out of range')

        # require exact integer desktop and slot numbers within the
        # supported registration range; reject bool and integer subclasses
        require(is_exact_int(desktop) and is_exact_int(slot)
                and 1 <= desktop <= 256 and 1 <= slot <= 256,
                'Invalid desktop/slot')

        # validate local endpoint, account and argument construction before
        # creating a broker intent; use a syntactically valid placeholder
        # marker solely for argument validation;
        # discard this argument list and use the broker-issued marker later
        argv_builder(host, port, username, 'joetoo-rdp-' + '0' * 64)

        # establish the expected installed executable identity before spawn
        expected_exe = adapter.executable_identity()

        # -----------------------------------------------------------
        # establish the broker connection and preliminary availability
        # -----------------------------------------------------------

        # construct the client interface pinned to the current unique
        # broker owner and validate its required registration signatures
        api = connection_factory(bus, interface, call_timeout)

        # obtain the broker's current registry and observation state
        before = api.call('RegistryStatus')

        # require synchronized window inventory before establishing intent
        require(before['observation']['synchronized'] is True, 'Inventory is not synchronized')

        # retain the original observation source for subsequent continuity
        # and cleanup eligibility checks
        source = before['observation']['source']

        # require no pending or running requests and no blocking placement
        # or uncertain viewer-cleanup condition;
        # this is preliminary availability, not an acquired reservation
        require(before['request_counts']['pending'] == before['request_counts']['running'] == 0
                and placement_available(before), 'Broker is busy')

        # -----------------------------------------------------------
        # create the private child-output evidence file
        # -----------------------------------------------------------

        # create a dedicated temporary directory for this launch;
        # enforce private owner-only directory permissions;
        # retain the directory and log for subsequent evidence inspection
        folder = Path(tempfile.mkdtemp(prefix='joetoo-sdl-registration-'))
        os.chmod(folder, 0o700)

        # exclusively create a private regular log for child output;
        # O_CREAT creates the file;
        # O_EXCL rejects an existing pathname rather than overwrite it;
        # O_RDWR permits reading and writing through the held descriptor;
        # O_NOFOLLOW rejects a symbolic link at the final pathname component
        descriptor = os.open(folder / 'stdout.log',
                             os.O_CREAT | os.O_EXCL | os.O_RDWR | os.O_NOFOLLOW, 0o600)

        # retain ownership of the raw descriptor even if wrapping fails;
        # close the file object and descriptor independently during cleanup;
        # closefd=False prevents the wrapper from assuming ownership
        # of the underlying numerical descriptor
        log = os.fdopen(descriptor, 'w+b', closefd=False)

        # enforce exact private permissions independently of the inherited umask
        os.fchmod(log.fileno(), 0o600)

        # retain the original filesystem metadata for subsequent
        # descriptor identity and diagnostic evidence comparisons
        inode = os.fstat(log.fileno())

        # report the retained evidence-directory pathname, not its contents;
        # registration has not requested placement
        emit(json.dumps({'evidence_directory': str(folder), 'placement': 'not_requested'}))

        # -----------------------------------------------------------
        # establish the registration intent before spawning the child
        # -----------------------------------------------------------

        # establish a local monotonic registration deadline;
        # convert the configured millisecond timeout to seconds;
        # the local deadline includes the subsequent Begin, spawn,
        # Bind and registration polling operations
        deadline = clock() + bounds['rdp_registration_timeout_ms'] / 1000

        # construct the versioned registration request;
        # include intended desktop/slot and normalized registration settings
        payload = {'protocol': 1, 'desktop': desktop, 'slot': slot, 'bounds': bounds}

        # include the explicit registration profile only when supplied;
        # preserve the original Wayland request representation otherwise
        if profile is not None:
            payload['profile'] = profile

        if restore_intent is not None:
            # validate restore metadata only for a supplied restore intent;
            # keep ordinary registration independent of persistence imports
            # pylint: disable-next=import-outside-toplevel
            from joetoo_kwin_persistence import intent

            # include validated persistence intent metadata in the request
            payload["intent"] = intent(restore_intent)

        # establish the registration intent through the pinned broker;
        # the broker establishes the applicable prelaunch observation
        # boundary before the actual child process exists
        result = api.call('BeginSdlRegistration', json.dumps(payload))

        # retain a valid request ID even if another Begin field is invalid,
        # so cleanup can subsequently attempt to reconcile that request
        active = result.get('request_id')
        require(isinstance(active, str) and re.fullmatch(r'[0-9a-f]{32}', active),
                'Invalid request ID')

        # validate the registration reply and its transaction identity
        api.result(result, active)

        # require a newly pending transaction and unchanged effective bounds
        require(result['state'] == 'pending' and result.get('bounds') == bounds,
                'Unexpected Begin result')

        # require agreement with the requested registration profile
        require(result.get('profile') == profile, 'Unexpected SDL profile')

        # -----------------------------------------------------------
        # spawn the actual direct SDL FreeRDP child
        # -----------------------------------------------------------

        # construct the actual launch argument vector using the unique
        # title marker issued by the broker for this registration intent
        argv = argv_builder(host, port, username, result.get('title_marker'))

        # replace the executable name with the fixed installation pathname;
        # launch the same executable whose identity was validated earlier
        argv[0] = '/usr/bin/sdl-freerdp'  # Same fixed executable checked by broker.

        # revalidate the original broker connection immediately before spawn
        api.pinned()

        # do not create a child after cancellation or local deadline expiration
        require(not cancelled() and clock() < deadline, 'Cancelled/expired before spawn')

        # spawn the actual SDL process directly without shell interpretation;
        # inherit standard input and redirect both output streams to the
        # held private log; construct the child-specific SDL/WLOG environment;
        # close unrelated inherited descriptors in the child
        child = spawn(argv, stdin=None, stdout=log, stderr=subprocess.STDOUT,
                      env=(adapter.development_environment(os.environ, profile, bounds)
                           if profile is not None
                           else adapter.development_environment(os.environ)), close_fds=True)

        # POSIX Popen returns after exec's error pipe closes;
        # no shell/wrapper, sleep, log forwarder or intermediate process
        # supplies the bound PID;
        # retain a process descriptor for lifetime checks and authorized
        # signalling of this particular owned child
        pidfd = os.pidfd_open(child.pid)

        # obtain process identity through the injected adapter; retain the
        # internal helper interface exercised by the launcher and test fixtures
        # pylint: disable-next=protected-access
        info = adapter._proc_info(child.pid)

        # independently verify that the spawned process is our direct child
        # and is executing the previously validated installed executable
        require(info['parent'] == os.getpid() and info['exe'] == expected_exe,
                'Direct child executable mismatch')

        # report the child and request identities without exporting
        # launch credentials, raw log data or remote usability claims
        emit(json.dumps({
            'child_pid': child.pid,
            'child_start': info['start'],
            'request_id': active,
            'placement': 'not_requested',
            'remote_session': 'unverified',
        }))

        # -----------------------------------------------------------
        # bind the actual child and private log to the broker intent
        # -----------------------------------------------------------

        # require the child to remain live and the intent to remain within
        # its local deadline before transferring child identity evidence
        require(not cancelled() and clock() < deadline and child.poll() is None,
                'Cancelled/expired or exited before Bind')

        # use separate read-only access for broker evidence inspection;
        # dbus UnixFd duplicates the descriptor for transport;
        # the context manager releases the local read-only file object
        with open(folder / 'stdout.log', 'rb') as reader:

            # verify that the reopened pathname still refers to the
            # original log filesystem object rather than a replacement
            current = os.fstat(reader.fileno())
            require((current.st_dev, current.st_ino) == (inode.st_dev, inode.st_ino),
                    'Log substituted')

            # construct the transferable UnixFd wrapper from the verified
            # read-only descriptor
            fd = unix_fd(reader.fileno())

            try:
                # bind the active request ID, actual direct child PID
                # and transferable log descriptor;
                # validate the returned registration transaction reply
                result = api.result(api.call('BindSdlRegistration', active, child.pid, fd), active)

            finally:
                # reclaim and release the sender-side wrapper descriptor;
                # the broker retains responsibility for its received descriptor
                os.close(fd.take())

        # -----------------------------------------------------------
        # poll registration and subsequently supervise the owned child
        # -----------------------------------------------------------

        while True:
            # require continued agreement with the registration profile;
            # for an explicit profile also require unchanged returned bounds
            require(result.get('profile') == profile
                    and (profile is None or result.get('bounds') == bounds),
                    'SDL profile/settings changed')

            if not registered and result['state'] == 'registered':

                # a validated positive broker reply is the ownership boundary,
                # even if the next reporting/logging operation subsequently fails;
                # establish protection before invoking external callbacks
                registered = True
                stage = 'registration_notification'

                # opt-in notification precedes output/supervision waits;
                # the ordinary launcher still requests no placement;
                # configured callers may perform their separate placement
                # workflow through this callback
                if on_registered is not None:
                    on_registered(dict(result), cancelled)

                # report the original positive registration result
                emit(json.dumps(result, sort_keys=True))

            # check for explicit cancellation independently of registration;
            # retain authorization to stop the child before raising
            stage = 'cancellation_check'
            if cancelled():
                termination_requested = True
                raise RuntimeError('Operator cancellation')

            # revalidate private log metadata and the configured size budget
            # during both registration and subsequent supervision
            stage = 'private_log_integrity_or_budget'
            check_log()

            # continue broker registration polling only while registration
            # has not reached the positive ownership boundary
            if not registered:

                # a nonpending unsuccessful registration result terminates
                # the polling workflow; finally still reconciles cleanup
                if result['state'] != 'pending':
                    emit(json.dumps(result, sort_keys=True))
                    return 1

                # require the child to remain live and the local registration
                # deadline not to have expired
                require(child.poll() is None, 'Child exited before registration')
                require(clock() < deadline, 'Local registration deadline expired')

                # obtain and validate the next broker registration result
                result = api.result(api.call('PollSdlRegistration', active), active)

                # immediately process a newly terminal result at the top
                # of the loop rather than delay its handling
                if result['state'] != 'pending':
                    continue

            # after positive registration, continue owning the direct child
            # until its exit or an authorized termination request
            stage = 'child_supervision'

            if registered and child.poll() is not None:

                # report the actual child exit status separately from
                # successful registration and unverified remote usability;
                # the function's return value is not the child's exit status
                emit(json.dumps({
                    'child_exit': child.returncode,
                    'registration': 'registered',
                    'remote_session': 'unverified',
                    'placement': 'not_requested',
                }))
                return 0

            # broker loss/restart after success must not close the viewer;
            # only pending registration needs source/placement guards here
            if not registered:

                # require continued synchronization with the original
                # observation source while registration remains pending
                status = api.call('RegistryStatus')
                require(status['observation']['synchronized'] is True
                        and status['observation']['source'] == source, 'Observation source lost')

                # reject new blocking placement activity during registration
                require(placement_available(status), 'Placement became active')

            # wait for the configured registration/supervision polling interval;
            # convert milliseconds to seconds for the injected sleep callable
            stage = 'supervision_wait'
            sleep(bounds['rdp_registration_poll_ms'] / 1000)

    except KeyboardInterrupt:
        # foreground Ctrl-C remains an explicit owned-child stop request;
        # retain termination authorization for finally and propagate
        # the interruption to the surrounding caller
        termination_requested = True
        raise

    # before registration or on explicit stop, propagate failure; otherwise
    # retain the enrolled child and enter degraded supervision
    # pylint: disable-next=broad-exception-caught
    except Exception:

        # ordinary failures before positive registration enter cleanup;
        # explicit termination requests also enter cleanup;
        # other post-registration failures do not authorize termination
        if not registered or termination_requested:
            raise

        # report that supervision has degraded without revoking registration
        supervision_report()

        # -----------------------------------------------------------
        # preserve the registered child during degraded supervision
        # -----------------------------------------------------------

        # retain the original connection and direct-child ownership;
        # failed evidence is not reused for registration, placement
        # or success claims;
        # regular-file size is detected, not a kernel write quota;
        # a preserved client can still write beyond the budget;
        # report that unresolved state rather than terminate the viewer
        while child.poll() is None:

            try:
                # continue checking for an explicit cancellation request
                stop = cancelled()

            # a broken cancellation callback supplies no termination authority
            # pylint: disable-next=broad-exception-caught
            except Exception:
                stop = False  # Broken supervision is not termination authority.

            if stop:
                # a successful explicit stop request authorizes termination;
                # suppress display of the preceding degraded-supervision
                # exception as the context of this cancellation
                termination_requested = True
                raise RuntimeError('Operator cancellation') from None

            try:
                # continue checking log metadata and resource consumption
                check_log()

            # log checks may continue failing during degraded supervision;
            # do not convert diagnostic failure into permission to stop the viewer
            # pylint: disable-next=broad-exception-caught
            except Exception:
                pass  # Already degraded; keep checking without flooding output.

            # use the child's owned pidfd, not a broken injected reporting/wait
            # callback; wait for exit readiness or the configured interval;
            # no broker retry, registration transfer or placement occurs
            select.select([pidfd], [], [], bounds['rdp_registration_poll_ms'] / 1000)

        # report the eventual child exit while retaining the degraded
        # supervision outcome; do not convert it to normal success
        supervision_report(child_exit=child.returncode)
        return 1

    finally:
        # -----------------------------------------------------------
        # establish conservative cleanup and continuation evidence
        # -----------------------------------------------------------

        # a terminal broker reply and child reaping are separate facts;
        # never infer either from a failed local call, process exit
        # or a frontend return code

        # retrieve the exception currently being propagated, if any;
        # normal return paths may have no active exception
        local_error = sys.exc_info()[1]

        # preserve explicit interruption as authorization to stop the child
        if isinstance(local_error, KeyboardInterrupt):
            termination_requested = True

        # initialize the cleanup receipt conservatively;
        # no terminal, reaping, resource-release or continuation claim
        # is accepted until the corresponding checks have succeeded;
        # getattr()/locals().get() accommodate failures before the broker
        # interface or original observation source became available
        receipt = {
            'request_id': active,
            'broker_owner': getattr(api, 'owner', None),
            'source': locals().get('source'),
            'broker_terminal': False,
            'child_reaped': False,
            'resources_released': False,
            'eligible': False,
        }

        # classify local outcomes potentially compatible with clean continuation;
        # an accepted local reason is necessary but not sufficient;
        # subsequent broker, child, slot and resource checks remain mandatory
        clean_error = (local_error is None or isinstance(local_error, KeyboardInterrupt) or
            # only the exact RuntimeError class can supply these allowlisted reasons;
            # subclasses must not qualify cleanup through this branch
            # pylint: disable-next=unidiomatic-typecheck
            (type(local_error) is RuntimeError and str(local_error) in (
                'Operator cancellation', 'Local registration deadline expired',
                'Child exited before registration', 'Cancelled/expired or exited before Bind',
                'Cancelled/expired before spawn')))

        def notify_cleanup(value):
            """attempt private cleanup or retention reporting

            Args:
                value: cleanup or registration-reconciliation evidence

            attempt the configured cleanup callback and a restricted
            stderr fallback; reporting failure must not end protection
            of a retained child
            """
            try:
                on_cleanup(value)

            # private cleanup reporting must not end protection of a retained child
            # pylint: disable-next=broad-exception-caught
            except Exception:
                try:
                    print('joetoo-kwin: RDP cleanup reporting unavailable',
                          file=sys.stderr, flush=True)

                # fallback reporting can also fail; do not disturb child protection
                # pylint: disable-next=broad-exception-caught
                except Exception:
                    pass

        # -----------------------------------------------------------
        # reconcile pending or uncertain broker registration outcomes
        # -----------------------------------------------------------

        # distinguish proof of a nonregistered terminal result from
        # the stricter broker-terminal proof required for continuation
        terminal_not_registered = False

        # observe whether the child had already exited before attempting
        # broker cancellation; this is distinct from exit caused by cleanup
        exited_before_cancel = child is not None and child.poll() is not None
        receipt['natural_exit'] = exited_before_cancel

        # attempt cancellation only when the original broker interface
        # and a request identifier are available and the child has not
        # already acquired registration protection
        if api is not None and active and not registered:

            try:
                # cancel/reconcile the request through its original broker;
                # validate that the returned result belongs to this request
                reply = api.result(api.call('CancelSdlRegistration', active), active)

                # retain the terminal evidence for subsequent reporting
                receipt['terminal'] = reply

                # failed, timed-out or ambiguous results establish a
                # nonregistered terminal outcome for child-protection logic;
                # they do not all establish clean continuation eligibility
                terminal_not_registered = reply['state'] in ('failed', 'timeout', 'ambiguous')

                if reply['state'] == 'registered':

                    # cancellation raced successful enrollment;
                    # inform the owner before waiting;
                    # never kill/re-adopt this positively enrolled child
                    # merely because the earlier local operation failed
                    registered = True

                    if on_cleanup is not None:
                        # report the newly discovered positive registration
                        # with the available cleanup/reconciliation evidence
                        notify_cleanup(dict(receipt, registration=reply))

                    # retain the registered child until natural exit
                    # or an explicit registered-child cancellation request
                    while child is not None and child.poll() is None:

                        # use the registered-child cancellation policy when
                        # provided, otherwise the ordinary cancellation policy
                        if (registered_cancelled or cancelled)():
                            termination_requested = True
                            break

                        # wait on the retained child process descriptor
                        # without changing its registration or ownership
                        select.select([pidfd], [], [], bounds['rdp_registration_poll_ms'] / 1000)

                else:
                    # require a specifically recognized failed/timeout outcome;
                    # accept cancelled or expired reasons, or child identity
                    # rejection when child exit preceded cancellation;
                    # require the original profile and applicable bounds;
                    # an ambiguous result does not establish this proof
                    receipt['broker_terminal'] = (reply.get('state') in ('failed', 'timeout') and
                        (reply.get('reason') in ('cancelled', 'expired') or
                         (reply.get('reason') == 'child_identity_rejected'
                          and exited_before_cancel)) and
                        reply.get('profile') == profile and
                        (profile is None or reply.get('bounds') == bounds))

                # report the reconciled broker reply
                emit(json.dumps(reply, sort_keys=True))

            # any cancellation/verification failure leaves broker terminal proof false
            # pylint: disable-next=broad-exception-caught
            except Exception:
                # missing/ambiguous cancellation evidence cannot authorize continuation
                receipt['broker_terminal'] = False

        # -----------------------------------------------------------
        # protect a live child when broker completion remains uncertain
        # -----------------------------------------------------------

        # for a caller using the cleanup callback contract, retain a live
        # child when neither positive registration nor a nonregistered
        # terminal outcome can be established
        if (on_cleanup is not None and not registered and child is not None and
                child.poll() is None and not terminal_not_registered):

            # unknown broker completion is not permission to kill a possibly
            # enrolled viewer; keep this owned child and original connection
            notify_cleanup(dict(receipt, retained=True))

            # use registered as a cleanup-protection flag here;
            # this does not establish or report positive registration
            registered = True  # Cleanup protection only; no registration claim.

            # do not carry an earlier pending-registration stop request
            # into this uncertain potentially registered state;
            # require a subsequent applicable cancellation request
            termination_requested = False

            while child.poll() is None:

                # retain the potentially registered child until natural exit
                # or explicit cancellation under the applicable policy
                if (registered_cancelled or cancelled)():
                    termination_requested = True
                    break

                if pidfd is not None:
                    # prefer waiting on the retained process descriptor
                    select.select([pidfd], [], [], bounds['rdp_registration_poll_ms'] / 1000)

                else:
                    # if pidfd acquisition did not complete, retain the
                    # original Popen ownership and use a bounded child wait
                    try:
                        child.wait(timeout=bounds['rdp_registration_poll_ms'] / 1000)

                    except subprocess.TimeoutExpired:
                        # the child remains live; continue retaining it
                        pass

        # -----------------------------------------------------------
        # terminate only where authorized and establish child reaping
        # -----------------------------------------------------------

        # track successful process cleanup and subsequent resource release;
        # any recorded failure prevents a complete resource-release claim
        cleanup_okay = True

        try:
            # permit termination of an unprotected child or a child
            # for which explicit termination has been requested
            if child is not None and (not registered or termination_requested):

                if pidfd is None:
                    # before Bind, Popen still owns the unreaped direct child;
                    # use that subprocess object when no retained pidfd exists;
                    # attempt normal termination before forced termination
                    try:
                        child.terminate()
                        child.wait(timeout=call_timeout)

                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait(timeout=call_timeout)

                else:
                    # terminate and reap through the retained process identity;
                    # avoid signalling a potentially recycled numerical PID
                    stop_child(child, pidfd, call_timeout)

            elif child is not None and child.poll() is not None:
                # a protected child that has already exited still requires
                # completion of the subprocess wait/reap operation
                child.wait(timeout=call_timeout)

            # establish that either no child was created or the owned
            # subprocess has a collected return status
            receipt['child_reaped'] = child is None or child.returncode is not None

        # an unsuccessful stop or reap cannot establish complete resource cleanup
        # pylint: disable-next=broad-exception-caught
        except Exception:
            cleanup_okay = False

        # -----------------------------------------------------------
        # verify whether another managed launch may proceed
        # -----------------------------------------------------------

        # require an unregistered outcome, accepted broker terminal proof,
        # completed child reaping and an accepted local failure category
        # before attempting fresh continuation eligibility checks
        if (not registered and receipt['broker_terminal']
                and receipt['child_reaped'] and clean_error):

            try:
                # obtain fresh broker status through the pinned connection;
                # require synchronization with the original observation source,
                # no blocking placement/cleanup condition, no pending/running
                # requests and no uncertain managed-window presence
                status = api.call('RegistryStatus')

                require(status['observation']['synchronized'] is True and
                        status['observation']['source'] == source
                        and placement_available(status) and
                        status['request_counts']['pending'] == status['request_counts']['running']
                        == 0 and
                        status['presence_counts']['uncertain'] == 0, 'Cleanup state unavailable')

                # independently inspect managed-window records;
                # reject continuation if any retained record still reserves
                # the intended desktop/slot associated with this launch
                require(not any(w['intended'] == {'desktop': desktop, 'slot': slot}
                    for w in api.call('ListManaged')['windows']), 'Cleanup slot remains reserved')

                # establish preliminary continuation eligibility;
                # final eligibility still depends on successful cleanup
                # and resource release below
                receipt['eligible'] = True

            # any failed fresh broker/slot check leaves continuation ineligible
            # pylint: disable-next=broad-exception-caught
            except Exception:
                receipt['eligible'] = False

        # -----------------------------------------------------------
        # obtain optional allowlisted failure diagnosis
        # -----------------------------------------------------------

        # diagnose only a reaped, unregistered child with retained log evidence
        # and an available optional diagnostic consumer;
        # require original log identity metadata to have been acquired
        # before attempting diagnosis of a partially initialized launch
        # pylint: disable-next=too-many-boolean-expressions
        if (not registered and on_diagnostic is not None and child is not None
                and child.returncode is not None and log is not None and 'inode' in locals()):

            try:
                # inspect the retained private log before releasing it;
                # apply the original filesystem identity, configured byte
                # limit, expected child PID and observed size floor
                diagnosis = owned_logon_failure(log, inode, bounds['rdp_backend_log_byte_limit'],
                                               child.pid, diagnostic_log_floor)

                # notify the optional diagnostic consumer only when the
                # restricted evidence classifier returns an accepted identifier
                if diagnosis is not None:
                    on_diagnostic(diagnosis)

            # optional log diagnosis or its consumer cannot change cleanup evidence
            # pylint: disable-next=broad-exception-caught
            except Exception:
                pass  # Optional diagnostics never change terminal/cleanup evidence.

        # -----------------------------------------------------------
        # release owned resources and finalize the cleanup receipt
        # -----------------------------------------------------------

        # release the dedicated broker connection, retained child pidfd,
        # Python log file object and independently owned raw log descriptor;
        # resource/close pairs select the applicable release operation
        #
        # close the buffered file object before releasing its raw descriptor;
        # closefd=False means closing the wrapper does not close the descriptor;
        # either close failure makes the cleanup receipt ineligible
        for resource, close in ((bus, lambda b: b.close()), (pidfd, os.close),
                                (log, lambda f: f.close()), (descriptor, os.close)):

            # skip resources that were never acquired
            if resource is not None:

                try:
                    close(resource)

                # record a failed individual close but continue releasing other resources
                # pylint: disable-next=broad-exception-caught
                except Exception:
                    cleanup_okay = False

        # report successful process cleanup and resource release only if
        # none of the preceding cleanup operations recorded a failure
        receipt['resources_released'] = cleanup_okay

        # finalize continuation eligibility;
        # require preliminary broker/slot eligibility, successful cleanup
        # and absence of positive or protective registration state
        receipt['eligible'] = receipt['eligible'] and cleanup_okay and not registered

        # local resource completion applies to registered and unregistered
        # children; do not change the existing continuation receipt contract
        if on_released is not None:
            on_released(receipt['child_reaped'] and receipt['resources_released'])

        # deliver the final cleanup receipt for an unregistered outcome;
        # registered or protected-child reconciliation uses the earlier
        # notification paths rather than this clean-continuation receipt
        if on_cleanup is not None and not registered:
            on_cleanup(receipt)

# preserve explicit placement parameters and injected callbacks; keep
# submission, pinned result validation and cancellation/connection cleanup
# cohesive; revisit decomposition in version 2
# R0917 denotes too-many-positional-arguments
# pylint: disable-next=too-many-arguments,R0917,too-many-locals,too-many-statements
def release_placement(
        bus, interface, managed_id, desktop, slot, geometry, *, confirmed,
        timeout_ms, poll_ms, call_timeout_ms, emit=print, sleep=time.sleep, clock=time.monotonic,
        expected_window_uuid=None, cancelled=lambda: False, observe=None,
        connection_factory=None):
    """submit and supervise placement of a positively registered managed window

    Args:
        bus: dedicated D-Bus connection supplied for the placement operation
        interface: callable constructing D-Bus interface proxies
        managed_id: broker-assigned identity of the registered managed window
        desktop: intended virtual desktop number
        slot: intended managed window slot number
        geometry: dictionary containing intended window position and dimensions
        confirmed: explicit authorization to submit the placement request;
            must be the Boolean singleton True
        timeout_ms: mechanical placement timeout in milliseconds
        poll_ms: placement result polling interval in milliseconds
        call_timeout_ms: individual D-Bus method call timeout in milliseconds
        emit: callable receiving the final JSON-formatted placement result
        sleep: callable implementing polling delays
        clock: callable providing monotonic time in seconds
        expected_window_uuid: optional window UUID established during
            positive registration; require placement identity to match it
        cancelled: callable determining whether cancellation is requested
        observe: optional callback receiving diagnostic stage information,
            associated evidence and the broker connection interface
        connection_factory: optional replacement for the Connection class

    Returns:
        int: 0 for a validated successful placement result;
            1 for a validated unsuccessful placement result

    Raises:
        RuntimeError: if confirmation, cancellation, identity continuity
            or other required placement conditions fail validation

    allow unexpected communication, parsing and cleanup exceptions
    to propagate to the surrounding caller;

    submit placement using the broker-assigned managed ID rather than
    a caller-selected raw window UUID; the broker remains responsible
    for resolving managed identity and authorizing mechanical placement;

    associate the request with the current broker observation source
    and revision; retain the original broker connection and validate
    transaction and window identity throughout result polling;

    invoke the dedicated joetoo-kwin placement shortcut when the broker
    reports pending placement; never use a generic active-window move
    operation to place the registered viewer;

    distinguish mechanical placement success from positive registration
    and remote-session usability; this function neither registers nor
    terminates the associated viewer;

    attempt cancellation if a submitted request has not reached a
    validated terminal result; close the supplied bus when leaving
    the protected placement workflow
    """

    # ---------------------------------------------------------------
    # establish explicit authorization and initialize placement state
    # ---------------------------------------------------------------

    # require explicit Boolean confirmation rather than a merely truthy
    # value; reject an unauthorized invocation before submitting any request
    require(confirmed is True, 'Explicit --confirm required')

    # select the standard pinned broker connection implementation unless
    # an alternative was supplied for testing or another supported caller
    connection_factory = connection_factory or Connection

    # initialize broker interface and placement transaction references;
    # rid remains None until the submission reply supplies a request ID
    api = None
    rid = None

    # track whether a validated terminal placement result has been obtained;
    # an incomplete transaction requires a cancellation attempt during cleanup
    terminal = False

    # retain the operation's starting time for elapsed-time diagnostics;
    # this is distinct from the placement deadline established after submission
    started = clock()

    def diagnostic(stage, result):
        """emit a restricted operator diagnostic for a placement stage

        Args:
            stage: descriptive identifier of the current operational stage
            result: placement reply containing the associated window UUID

        report transaction identity and elapsed time without exporting
        arbitrary exception messages, remote credentials or raw log data;

        diagnostic reporting is best effort and does not establish
        placement authorization, success or cleanup
        """
        try:
            # construct a limited JSON diagnostic containing the stage,
            # retained request ID, associated window UUID and elapsed time;
            # convert elapsed seconds to whole milliseconds;
            # max() prevents negative elapsed values from being reported
            print("joetoo-kwin SDL operator diagnostic " + json.dumps({
                'stage': stage,
                'request_id': rid,
                'window_uuid': result['window_uuid'],
                'elapsed_ms': max(0, int((clock() - started) * 1000)),
            }, sort_keys=True), file=sys.stderr, flush=True)

        # optional placement diagnostics are not authorization or cleanup evidence
        # pylint: disable-next=broad-exception-caught
        except Exception:
            pass

    def notify(stage, value=None):
        """notify an optional placement diagnostic observer

        Args:
            stage: descriptive identifier of the current operational stage
            value: optional evidence associated with that stage

        provide the observer with stage information and the current
        broker connection interface; ignore observer exceptions rather
        than convert diagnostic reporting failure into operational failure
        """
        # optional diagnostic consumers cannot change authorization or cleanup
        if observe is not None:
            try:
                observe(stage, value, api)

            # a diagnostic observer must not determine placement or cleanup outcomes
            # pylint: disable-next=broad-exception-caught
            except Exception:
                pass

    try:
        # -----------------------------------------------------------
        # establish the pinned broker connection
        # -----------------------------------------------------------

        # reject cancellation before establishing the placement interface
        require(not cancelled(), 'Operator cancellation')

        # construct the pinned broker interface;
        # convert the configured D-Bus timeout from milliseconds to seconds
        api = connection_factory(bus, interface, call_timeout_ms / 1000)

        # obtain the current broker observation source and revision;
        # associate placement with this observed registry state;
        # no raw UUID is submitted; the broker owns managed-ID resolution
        before = api.call('RegistryStatus')

        # -----------------------------------------------------------
        # construct and submit the versioned placement request
        # -----------------------------------------------------------

        # construct the request using the registered managed identity,
        # intended desktop/slot, geometry and current observation evidence;
        # generate a unique action ID for this placement operation;
        # include the requested broker-side mechanical timeout
        #
        # reject geometry keys that duplicate fixed request fields rather than
        # silently replace protocol, managed identity or observation evidence
        # pylint: disable-next=use-dict-literal
        payload = dict(protocol=1, confirmed=True, managed_id=managed_id,
            action_id=uuid.uuid4().hex, desktop=desktop, slot=slot, **geometry,
            source=before['observation']['source'], revision=before['observation']['revision'],
            timeout_ms=timeout_ms)

        # recheck cancellation immediately before the submission workflow
        require(not cancelled(), 'Operator cancellation')

        # notify the optional observer that submission is about to occur
        notify('submission')

        # submit the placement request through the pinned broker;
        # the broker resolves the managed ID to its registered window
        # and evaluates the applicable placement prerequisites
        result = api.call('SubmitSdlPlacement', json.dumps(payload))

        # retain the returned request ID and broker-resolved window UUID;
        # subsequent replies must remain associated with these identities;
        # retaining the request ID also permits cleanup if validation fails
        rid = result['request_id']
        expected_uuid = result['window_uuid']

        def valid(value):
            """validate placement transaction and registered-window identity

            Args:
                value: decoded placement reply dictionary

            Raises:
                RuntimeError: if the required reply invariants fail validation

            require continued agreement with the original placement request,
            managed-window identity and broker-resolved window UUID;

            distinguish registered-window placement from remote-session
            verification; accept only recognized placement result states
            """
            # require the supported protocol and retained request identity;
            # require a request ID containing exactly 32 lowercase hex digits;
            # require the retained window UUID and its expected textual format;
            # require the original managed ID and positive registration state;
            # preserve the distinction between placement and remote usability;
            # accept only pending, succeeded or failed placement states
            require(value.get('protocol') == 1 and value.get('request_id') == rid
                and re.fullmatch(r'[0-9a-f]{32}', rid) and value.get('window_uuid') == expected_uuid
                and re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', expected_uuid)
                and value.get('managed_id') == managed_id
                and value.get('registration') == 'registered'
                and value.get('remote_session') == 'unverified'
                and value.get('placement') in ('pending', 'succeeded', 'failed'),
                'Placement identity/result mismatch')

        # validate the initial submission reply before dispatching any action
        valid(result)

        # when the caller supplies the UUID established during registration,
        # require the broker-resolved placement UUID to match that identity;
        # this prevents accepting placement of a different registered window
        require(expected_window_uuid is None or expected_uuid == expected_window_uuid,
                           'Registered/placement UUID mismatch')

        # notify the optional observer of the validated submission result
        notify('submitted', result)

        # -----------------------------------------------------------
        # establish the local observation deadline and dispatch placement
        # -----------------------------------------------------------

        # broker owns the mechanical deadline, including its authentication;
        # this later local bound only detects an unresponsive/stuck broker;
        # convert the placement timeout from milliseconds to seconds
        deadline = clock() + timeout_ms / 1000

        # dispatch the dedicated placement action only if mechanical work
        # remains pending; a terminal submission result needs no shortcut
        if result['placement'] == 'pending':

            # reject cancellation before invoking the placement action
            require(not cancelled(), 'Operator cancellation')

            # resolve KDE's global shortcut service to its unique bus owner;
            # obtain the KWin shortcut component through that owner
            accel = str(api.daemon.GetNameOwner(
                'org.kde.kglobalaccel', timeout=call_timeout_ms / 1000))
            proxy = bus.get_object(accel, '/component/kwin', introspect=False)

            # record the operational stage immediately before dispatch
            diagnostic('shortcut_dispatch', result)

            # invoke the dedicated action; never an active-window move shortcut;
            # the action initiates the broker-coordinated placement workflow
            # rather than supply an independently selected window identity
            interface(proxy, 'org.kde.kglobalaccel.Component').invokeShortcut(
                'joetoo_bridge_sdl_placement', timeout=call_timeout_ms / 1000)

            # record return from shortcut invocation;
            # shortcut return alone does not establish placement success
            diagnostic('shortcut_returned', result)

        # -----------------------------------------------------------
        # observe the broker's mechanical placement result
        # -----------------------------------------------------------

        while result['placement'] == 'pending':

            # check cancellation before waiting for the next observation
            require(not cancelled(), 'Operator cancellation')

            # limit the sleep to the smaller of the configured polling
            # interval and the remaining local observation time;
            # max() prevents a negative sleep duration after expiration
            sleep(min(poll_ms / 1000, max(0, deadline - clock())))

            # recheck cancellation after the wait and before polling
            require(not cancelled(), 'Operator cancellation')

            # obtain the current placement result for the retained request
            # through the original pinned broker connection
            result = api.call('PollSdlPlacement', rid)

            # require continued transaction and managed-window identity
            # agreement before accepting the returned placement state
            valid(result)

            # permit a validated terminal reply even if the local deadline
            # has elapsed; reject an unresolved pending result after expiry;
            # the individual D-Bus call retains its separate call timeout
            require(result['placement'] != 'pending' or clock() < deadline,
                               'Placement broker response deadline expired')

        # -----------------------------------------------------------
        # report the validated terminal placement outcome
        # -----------------------------------------------------------

        # establish terminal state before invoking optional observers
        # or emitting the result; reporting failure must not cause
        # cancellation of an already completed placement transaction
        terminal = True

        # notify the optional observer of the terminal result
        notify('terminal', result)

        # report the complete validated placement result as JSON
        emit(json.dumps(result, sort_keys=True))

        # distinguish successful from unsuccessful mechanical placement;
        # neither return value makes a claim about remote-session usability
        return 0 if result['placement'] == 'succeeded' else 1

    finally:
        # -----------------------------------------------------------
        # cancel incomplete placement and release the supplied connection
        # -----------------------------------------------------------

        try:
            # attempt cancellation only when a request ID was obtained
            # but a validated terminal placement result was not established;
            # use the original pinned broker rather than a replacement owner
            if rid is not None and not terminal:
                api.call('CancelSdlPlacement', rid)

        finally:
            # release the supplied D-Bus connection even if placement
            # cancellation itself raises an exception
            bus.close()



# -------------------------------------------------------------------
# production configured RDP launch infrastructure
# -------------------------------------------------------------------
# validate configured launch jobs, construct effective client arguments,
# establish runtime prerequisites and coordinate persistent worker
# supervision through the configured frontend


class ConfiguredError(RuntimeError):
    """represent a configured RDP launch failure with a fixed diagnostic code

    inherit ordinary RuntimeError exception behavior while providing
    a distinct exception type for configured launch failure classification;

    use fixed nonsecret diagnostic identifiers rather than unrestricted
    exception messages containing endpoint, account or configuration data;

    callers raising this exception are responsible for supplying an
    appropriate fixed diagnostic code; the class itself does not
    validate or redact the supplied message
    """


def configured_argv(host, port, username, marker, client_settings):
    """construct restricted SDL FreeRDP arguments for a configured launch

    Args:
        host: remote RDP hostname or numerical address
        port: remote RDP TCP port
        username: remote account name
        marker: broker-issued temporary window-title identity marker
        client_settings: validated RDP client sizing and security settings

    Returns:
        list: SDL FreeRDP argument vector incorporating the effective
            configured remote desktop and initial client dimensions

    Raises:
        ValueError: if endpoint, account, marker or client settings
            fail the applicable validation

    reuse the common restricted argument builder for endpoint identity,
    launch marker, logging and security policy;

    replace only the development sizing arguments with arguments
    derived from the effective configured sizing policy;

    construct the argument vector without launching a process or
    invoking a shell
    """
    # load sizing validation only when building configured client arguments
    # pylint: disable-next=import-outside-toplevel
    from joetoo_kwin_rdp_target import sizing_arguments

    # reuse endpoint/marker/log/security policy, replacing only development sizing;
    # the list comprehension retains every common argument except those
    # beginning with /size: or /smart-sizing:;
    # startswith() accepts a tuple of alternative prefixes;
    # append the validated configured sizing arguments to the retained list
    return [v for v in development_argv(host, port, username, marker, client_settings)
            if not v.startswith(('/size:', '/smart-sizing:'))] + sizing_arguments(client_settings)


# keep the job schema, normalized settings, bounds and destination checks
# explicit; do not hide validation state solely to meet the local limit
# pylint: disable-next=too-many-locals
def configured_job(data):
    """validate and normalize a production configured RDP launch job

    Args:
        data: dictionary containing the remote target, client settings,
            registration bounds, mechanical operation timeouts,
            intended desktop/slot and window geometry;
            may additionally contain persistence restore intent metadata

    Returns:
        dict: new job dictionary containing the original job fields,
            normalized client settings, effective registration bounds
            and validated mechanical operation timeouts

    Raises:
        ConfiguredError: if the job schema, target, client settings,
            restore identity, mechanical schema or destination is invalid
        ValueError: if registration bounds, mechanical timeout values
            or other delegated validation requirements are invalid

    establish the effective configuration before runtime preflight
    or process creation;

    keep requested backend policy distinct from actual backend detection;
    validate the applicable registration settings without resolving the
    current compositor's native windowing backend;

    reuse the existing VNC mechanical timeout validator so RDP and VNC
    share the same applicable D-Bus and placement timeout constraints;

    validate optional persistence intent against the supplied job identity;
    do not permit a restore intent to refer to a different program,
    endpoint, desktop or slot;

    return a new top-level job dictionary without modifying the
    supplied configuration or contacting the broker
    """
    # load endpoint and sizing validation only for configured jobs;
    # keep the broker's import-safe identity helpers independent
    # pylint: disable-next=import-outside-toplevel
    from joetoo_kwin_rdp_target import target, settings as client_settings

    # reuse the VNC mechanical budget validator only for configured jobs
    # pylint: disable-next=import-outside-toplevel
    from joetoo_kwin_vnc_target import settings as mechanical_settings

    # ---------------------------------------------------------------
    # validate the configured job schema
    # ---------------------------------------------------------------

    # enumerate the mandatory job fields;
    # distinguish the required fields from optional restore metadata
    keys = {'target', 'settings', 'bounds', 'mechanical', 'desktop', 'slot',
            'x', 'y', 'width', 'height'}

    # require a dictionary containing exactly the mandatory keys,
    # with the sole permitted addition of an optional intent field;
    # set subtraction removes intent from the supplied key set;
    # equality then rejects both missing and unexpected fields
    if not isinstance(data, dict) or set(data) - {"intent"} != keys:
        raise ConfiguredError('invalid_job_schema')

    # ---------------------------------------------------------------
    # validate the remote endpoint and client configuration
    # ---------------------------------------------------------------

    try:
        # validate the supplied RDP target without replacing its original
        # representation in the job dictionary
        target(data['target'])

        # validate and normalize the client configuration;
        # obtain effective sizing, backend and security settings
        sizing = client_settings(data['settings'])

    except (TypeError, ValueError):
        # replace detailed validation failures with a fixed nonsecret code;
        # suppress display of the original exception context, which may
        # contain supplied endpoint or configuration information
        raise ConfiguredError('invalid_rdp_target_or_settings') from None

    # ---------------------------------------------------------------
    # validate optional persistence restore identity
    # ---------------------------------------------------------------

    if 'intent' in data:
        # load persistence validation only when a restore intent is present
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_persistence import intent

        # validate the supplied restore intent using the shared
        # persistence metadata contract
        metadata = intent(data['intent'])

        # compare the restored program, target and intended destination
        # with the actual configured launch job;
        # tuple comparison requires agreement across all four fields
        if ((metadata['program'], metadata['target'], metadata['desktop'], metadata['slot'])
                != ('sdl-freerdp', data['target'], data['desktop'], data['slot'])):
            raise ConfiguredError('restore_intent_mismatch')

    # ---------------------------------------------------------------
    # normalize registration timing and resource limits
    # ---------------------------------------------------------------

    # retain the requested backend policy independently of the effective
    # registration settings; actual backend resolution occurs later
    requested = sizing['rdp_windowing_backend']

    # require registration overrides to be supplied as a dictionary
    raw = data['bounds']
    if not isinstance(raw, dict):
        raise ConfiguredError('invalid_registration_bounds')

    # auto needs both profiles' knobs validated, without changing backend intent;
    # use the X11 profile initially because it accepts and validates both
    # common registration settings and additional X11-specific settings;
    # this validation step does not select X11 as the actual backend
    limits = settings(raw, X11_PROFILE)

    # for explicitly requested Wayland operation, retain only common
    # registration settings and validate them under the Wayland profile;
    # auto and explicit X11 retain the additional X11 settings
    if requested == 'wayland':
        limits = settings({k: v for k, v in limits.items() if k in DEFAULTS})

    # ---------------------------------------------------------------
    # validate mechanical operation timeouts
    # ---------------------------------------------------------------

    # require exactly the two mechanical timeout fields used by the
    # configured RDP launcher; reject missing or unexpected fields
    if (not isinstance(data['mechanical'], dict) or
            set(data['mechanical']) != {'call_timeout_ms', 'placement_timeout_ms'}):
        raise ConfiguredError('invalid_mechanical_bounds')

    # translate RDP job timeout names into the names expected by the
    # existing VNC mechanical settings validator;
    # reuse its numerical normalization and permitted-range checks
    mechanical = mechanical_settings({
        'vnc_dbus_timeout_ms': data['mechanical']['call_timeout_ms'],
        'vnc_placement_timeout_ms': data['mechanical']['placement_timeout_ms'],
    })

    # ---------------------------------------------------------------
    # validate intended desktop, slot and window geometry
    # ---------------------------------------------------------------

    # independently validate each destination field as an exact integer;
    # select inclusive numerical limits according to the field's purpose
    for k in ('desktop', 'slot', 'x', 'y', 'width', 'height'):
        v = data[k]

        # desktop and slot identifiers: 1..256;
        # x and y coordinates: -32768..32768, permitting negative positions;
        # width and height: 1..32768, requiring positive dimensions
        low, high = ((1, 256) if k in ('desktop', 'slot') else
                     (-32768, 32768) if k in ('x', 'y') else (1, 32768))

        # reject bool, integer subclasses, noninteger values and values
        # outside the permitted range for the corresponding field
        if not is_exact_int(v) or not low <= v <= high:
            raise ConfiguredError('invalid_destination')

    # ---------------------------------------------------------------
    # assemble the effective configured launch job
    # ---------------------------------------------------------------

    # construct a new top-level dictionary from the original job;
    # replace its settings, bounds and mechanical fields with their
    # validated and normalized equivalents;
    # translate the mechanical timeout names back into the RDP job schema;
    # preserve the remaining original job fields, including optional intent
    return dict(data, settings=sizing, bounds=limits,
        mechanical={
            'call_timeout_ms': mechanical['vnc_dbus_timeout_ms'],
            'placement_timeout_ms': mechanical['vnc_placement_timeout_ms'],
        })

def resolve_windowing_backend(bus, interface, requested, timeout):
    """determine the native windowing backend of the running KWin compositor

    Args:
        bus: established D-Bus connection supplied by the caller
        interface: callable constructing D-Bus interface proxies
        requested: validated backend policy ('auto', 'wayland' or 'x11')
        timeout: individual D-Bus method call timeout in seconds

    Returns:
        str: verified compositor backend ('wayland' or 'x11')

    Raises:
        ConfiguredError: if compositor backend evidence is unavailable,
            ambiguous or inconsistent with the requested backend policy
        RuntimeError: if a required compositor identity check fails

    allow process identity, D-Bus communication and descriptor cleanup
    exceptions to propagate to the surrounding preflight handler;

    resolve the compositor's well-known D-Bus name to its unique owner;
    authenticate and retain that owner's process identity while obtaining
    compositor-reported support information;

    KWin/kwin-x11 6.7.6 src/workspace.cpp emits one literal Operation Mode line;
    unknown or changed formats fail closed;

    determine the native compositor backend rather than infer it from
    inherited session labels, DISPLAY or WAYLAND_DISPLAY variables;

    compositor backend verification does not establish the backend
    subsequently initialized by the SDL FreeRDP child;
    independent child backend evidence remains mandatory
    """
    # construct an interface to the D-Bus daemon itself;
    # use its name-owner and connection-credential methods to establish
    # the identity of the running KWin compositor
    daemon = interface(bus.get_object('org.freedesktop.DBus', '/org/freedesktop/DBus',
                                      introspect=False),
                       'org.freedesktop.DBus')

    # resolve KWin's well-known service name to its current unique bus owner;
    # a D-Bus unique connection name begins with a colon
    owner = str(daemon.GetNameOwner('org.kde.KWin', timeout=timeout))
    require(owner.startswith(':'), 'KWin owner unavailable')

    # obtain the credentials associated with that specific bus connection;
    # CallerIdentity validates same-user ownership, the bus-supplied pidfd,
    # numerical PID and process start-time continuity;
    # retain the resulting identity object throughout compositor inspection
    identity = CallerIdentity(daemon.GetConnectionCredentials(owner, timeout=timeout))

    try:
        # obtain support information directly from the pinned unique owner;
        # do not address the object through the well-known service name,
        # which could resolve to a replacement compositor
        info = str(interface(bus.get_object(owner, '/KWin', introspect=False),
                             'org.kde.KWin').supportInformation(timeout=timeout))

        # inspect support information only within the accepted byte limit;
        # encode the string to measure its byte length rather than the
        # number of Unicode characters;
        #
        # re.M enables matching individual lines in the complete string;
        # require the exact Operation Mode field and a recognized value;
        # findall() retains all matching values so ambiguity can be detected
        modes = (re.findall(r'^Operation Mode: (X11|Wayland)$', info, re.M)
                 if len(info.encode()) <= 65536 else [])

        # require exactly one recognized operation-mode record;
        # revalidate the retained compositor process identity;
        # independently confirm that KWin's well-known service name
        # still belongs to the original unique bus owner;
        # reject missing, ambiguous or stale compositor evidence
        if (len(modes) != 1 or not identity.alive()
                or str(daemon.GetNameOwner('org.kde.KWin', timeout=timeout)) != owner):
            raise ConfiguredError('windowing_backend_unverified_select_wayland_or_x11')

        # normalize the recognized compositor mode to the lowercase
        # backend names used throughout the RDP launcher
        backend = modes[0].lower()

        # auto accepts either verified native compositor backend;
        # an explicit backend request must match the verified compositor;
        # an X11 client running through XWayland is not equivalent to
        # operation under a native X11 compositor
        if requested not in ('auto', backend):
            raise ConfiguredError('native_x11_required_not_xwayland' if requested == 'x11'
                                  else 'windowing_backend_mismatch')

        # return the verified native compositor backend
        return backend

    finally:
        # release the compositor identity object's owned process descriptor;
        # do not terminate the compositor or close the supplied bus connection
        identity.close()

def configured_preflight(job, bus, interface):
    """validate runtime prerequisites for a configured RDP launch

    Args:
        job: configured RDP launch job containing target, settings,
            registration bounds, mechanical timeouts and destination
        bus: established D-Bus connection supplied by the caller
        interface: callable constructing D-Bus interface proxies

    Returns:
        dict: normalized configured job augmented with the verified
            compositor backend, unique broker owner and observation source

    Raises:
        ConfiguredError: if the backend, display environment, placement
            interface, broker state or intended destination is unsuitable
        RuntimeError: if required platform or broker prerequisites fail
        ValueError: if delegated configuration or identity validation fails

    allow unexpected communication, process identity and parsing errors
    to propagate to the surrounding configured launch handler;

    validate the complete configured job before inspecting runtime state;
    require a non-root Linux environment supporting descriptor-based
    process supervision and signalling;

    establish the native compositor backend and verify the corresponding
    local display environment prerequisites;

    require the broker to expose the established SDL registration and
    placement interfaces and to report an operationally suitable state;

    reject a destination already reserved by a managed-window record,
    including retained records whose windows are currently missing;

    perform preliminary runtime and destination eligibility checks only;
    do not launch a viewer, create a registration intent, submit
    placement or reserve the requested destination;

    retain the supplied bus connection for caller-managed cleanup
    """

    # ---------------------------------------------------------------
    # normalize the job and validate local platform prerequisites
    # ---------------------------------------------------------------

    # validate the complete configured launch job;
    # replace the local job reference with its normalized representation
    job = configured_job(job)

    # prohibit operation as root;
    # require platform support for acquiring Linux process descriptors
    # and signalling the specific processes referenced by them;
    # these capabilities support identity-bound process supervision
    require(os.geteuid() != 0 and hasattr(os, 'pidfd_open')
            and hasattr(signal, 'pidfd_send_signal'),
            'Non-root Linux pidfd session required')

    # verify the installed SDL FreeRDP executable's type, ownership
    # and permissions; this preflight checks availability and trust
    # requirements without launching the executable
    executable_identity()

    # convert the normalized D-Bus timeout from milliseconds to seconds
    timeout = job['mechanical']['call_timeout_ms'] / 1000

    # ---------------------------------------------------------------
    # establish the native compositor backend and display prerequisites
    # ---------------------------------------------------------------

    # resolve the running compositor's native backend using authenticated
    # KWin support information and the requested backend policy;
    # do not determine the backend from inherited environment variables
    backend = resolve_windowing_backend(
        bus, interface, job['settings']['rdp_windowing_backend'], timeout)

    if backend == 'x11':
        # require a local X11 display specification;
        # accept :display or unix:display with an optional .screen suffix;
        # require numerical display and screen identifiers;
        # reject absent values and remote hostname-based display addresses
        if not re.fullmatch(r'(?:unix)?:[0-9]+(?:\.[0-9]+)?', os.environ.get('DISPLAY', '')):
            raise ConfiguredError('local_x11_display_required')

    # for a verified native Wayland compositor, require a nonempty
    # WAYLAND_DISPLAY variable for the subsequent native client launch;
    # neither environment check independently verifies display connectivity
    elif not os.environ.get('WAYLAND_DISPLAY'):
        raise ConfiguredError('wayland_display_required')

    # ---------------------------------------------------------------
    # establish broker identity and validate required interfaces
    # ---------------------------------------------------------------

    # construct a broker interface pinned to its current unique owner;
    # Connection also validates the required SDL registration signatures
    api = Connection(bus, interface, timeout)

    # introspection is sufficient; no new public capability/schema is required;
    # independently verify the four additional placement methods needed
    # by configured RDP launch and broker-coordinated placement;
    # each required method must accept one string and return one string
    for name in ('SubmitSdlPlacement', 'PollSdlPlacement',
                 'CancelSdlPlacement', 'TakeSdlPlacement'):

        # retrieve the method's retained introspection XML element;
        # use an empty argument list when the required method is absent
        method = api.methods.get(name)
        args = method.findall('arg') if method is not None else []

        # construct the input and output signatures from the XML arguments;
        # an omitted argument direction defaults to input for methods;
        # reject missing methods or incompatible argument signatures
        if (''.join(a.get('type') for a in args if a.get('direction', 'in') == 'in') != 's' or
                ''.join(a.get('type') for a in args if a.get('direction') == 'out') != 's'):
            raise ConfiguredError('placement_interface_unavailable')

    # ---------------------------------------------------------------
    # establish broker operational readiness
    # ---------------------------------------------------------------

    # obtain the current registry status through the pinned broker
    status = api.call('RegistryStatus')

    # reject a broker that cannot presently support the configured launch;
    # require recovery to be inactive or ready;
    # require synchronized window observation and available placement;
    # require no pending or running broker requests;
    # require the supported initial-layout protocol version;
    # require no managed-window records with uncertain presence;
    # placement_available() also checks initial-layout activity,
    # placement transaction state and uncertain viewer cleanup
    #
    # require all recovery, observation, placement, request and presence
    # health conditions before accepting a destination
    # pylint: disable-next=too-many-boolean-expressions
    if (status.get('recovery', 'inactive') not in ('inactive', 'ready') or
            not status['observation']['synchronized'] or not placement_available(status) or
            status['request_counts']['pending'] or status['request_counts']['running'] or
            status.get('initial_layout_protocol') != 1 or status['presence_counts']['uncertain']):
        raise ConfiguredError('broker_busy_or_observation_unavailable')

    # ---------------------------------------------------------------
    # verify that the intended managed destination is not reserved
    # ---------------------------------------------------------------

    # inspect all returned managed-window records, not only windows
    # currently visible in the compositor inventory;
    # compare the recorded intended desktop/slot with the requested
    # destination rather than compare actual window geometry
    for window in api.call('ListManaged')['windows']:

        # reject any matching destination reservation;
        # missing-window history still represents a retained managed
        # reservation and must not be silently displaced or reused
        if window['intended'] == {'desktop': job['desktop'], 'slot': job['slot']}:
            raise ConfiguredError('managed_slot_reserved_including_missing_history')

    # ---------------------------------------------------------------
    # assemble the runtime-qualified configured job
    # ---------------------------------------------------------------

    # construct a new job dictionary containing the normalized configuration
    # and runtime identity evidence established during this preflight;
    # retain the verified backend, original broker owner and observation
    # source for subsequent continuity checks;
    # these observations do not themselves reserve the destination
    return dict(job, resolved_backend=backend, broker_owner=api.owner,
                source=status['observation']['source'])

# -------------------------------------------------------------------
# private frontend/worker records and failure classification
# -------------------------------------------------------------------
# publish and inspect private JSON control/status records;
# validate the private runtime directory used for worker coordination;
# classify operational failures without exporting unrestricted diagnostics


def _private_json(path, value):
    """atomically publish a private JSON control or status record

    Args:
        path: destination Path within an already verified private directory
        value: JSON-serializable value to publish

    Raises:
        OSError: if file creation, writing, synchronization, closure,
            publication or temporary-file cleanup fails
        TypeError: if the supplied value cannot be serialized as JSON
        ValueError: if JSON serialization fails for an invalid value

    create a temporary file beside the intended destination using
    exclusive creation and owner-only permissions;

    serialize and synchronize the complete record before atomically
    replacing the destination; prevent readers from observing a
    partially written replacement record through the destination pathname;

    retain independent ownership of the raw descriptor so failure
    to construct the Python file object cannot leak that descriptor;

    remove any remaining temporary file when leaving the operation;

    require the containing directory to have been verified previously;
    this helper does not independently validate its ownership or mode
    """
    # construct a temporary pathname in the same directory as the destination;
    # token_hex(8) supplies 8 random bytes represented by 16 hexadecimal digits;
    # retain the destination filename as the recognizable temporary-file prefix;
    # same-directory creation permits atomic replacement of the destination
    pending = path.with_name(path.name + '.tmp-' + secrets.token_hex(8))

    # exclusively create the temporary file for writing;
    # O_CREAT creates a new file;
    # O_EXCL rejects an existing pathname rather than overwrite it;
    # O_WRONLY provides write-only access;
    # O_NOFOLLOW prohibits following a symbolic link at the final component;
    # request owner-only read/write permissions, subject to the process umask
    fd = os.open(pending, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)

    try:
        # keep raw descriptor ownership here, including construction failure;
        # flush/close the wrapper and release the descriptor before publication
        try:
            # construct a writable text-mode file object around the descriptor;
            # closefd=False preserves independent raw descriptor ownership;
            # the context manager closes the wrapper but not the descriptor
            with os.fdopen(fd, 'w', closefd=False) as stream:

                # serialize the complete record directly into the temporary file;
                # sort dictionary keys for consistent, readable JSON records
                json.dump(value, stream, sort_keys=True)

                # transfer buffered Python output to the operating system
                stream.flush()

                # synchronize the file's contents and associated metadata
                # before making the completed record visible at its destination
                os.fsync(stream.fileno())

        finally:
            # release the independently owned raw descriptor even if
            # file-object construction, serialization or synchronization fails;
            # do not depend on successful wrapper construction for cleanup
            os.close(fd)

        # atomically publish the completed record at the destination;
        # replace any previous record only after writing, synchronization
        # and descriptor closure have completed successfully
        os.replace(pending, path)

    finally:
        # remove any remaining temporary file after successful or failed
        # publication; successful replacement normally removes this pathname
        if pending.exists():
            pending.unlink()


def _read_private_json(path):
    """read and decode a bounded private JSON control or status record

    Args:
        path: pathname of the private JSON record to inspect

    Returns:
        decoded Python value represented by the JSON record

    Raises:
        ConfiguredError: if file metadata or the read size violates
            the private control-file requirements
        OSError: if the file cannot be opened, inspected, read or closed
        ValueError: if the record cannot be decoded as valid JSON

    inspect the actual opened filesystem object rather than trust
    pathname metadata obtained before opening;

    require a same-user regular file with exactly 0600 permissions,
    one hard link and a size within the 65536-byte inspection budget;

    decode the bounded record without exporting its raw contents;
    release the acquired descriptor regardless of validation outcome;

    validate filesystem safety and JSON syntax only;
    the consuming operation remains responsible for validating the
    decoded record's schema, identity and operational meaning
    """
    # open the existing record for reading without following a final
    # symbolic link;
    # O_NONBLOCK prevents an unexpected FIFO from blocking the open
    # operation before its file type can be rejected
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)

    try:
        # inspect metadata associated with the actual opened descriptor
        st = os.fstat(fd)

        # require a regular file owned by the effective user;
        # require exactly 0600 permissions and one hard link;
        # reject files exceeding the supported control-record size
        if (not stat.S_ISREG(st.st_mode) or st.st_uid != os.geteuid() or
                stat.S_IMODE(st.st_mode) != 0o600 or st.st_nlink != 1 or st.st_size > 65536):
            raise ConfiguredError('unsafe_control_file')

        # request the maximum accepted record size plus one additional byte;
        # detect an oversized read even if the file grew after fstat()
        raw = os.read(fd, 65537)

        # reject returned data exceeding the control-record byte budget
        if len(raw) > 65536:
            raise ConfiguredError('control_file_budget')

        # decode the returned bytes as JSON;
        # leave record-specific schema and identity validation to the caller
        return json.loads(raw)

    finally:
        # release the owned descriptor on successful return or failure
        os.close(fd)


def _runtime_directory(path):
    """verify the private runtime directory used for worker coordination

    Args:
        path: supplied runtime directory pathname

    Returns:
        Path: validated absolute directory pathname

    Raises:
        ConfiguredError: if the pathname or directory metadata fails
            the private runtime-directory requirements
        OSError: if the supplied pathname cannot be inspected

    require an existing absolute directory owned by the effective user
    with exactly 0700 permissions;

    reject a symbolic link at the final pathname component;

    inspect the supplied directory without creating it, modifying its
    permissions or retaining an open directory descriptor
    """
    # normalize the supplied pathname into a pathlib Path object;
    # this conversion does not resolve symbolic links or make a
    # relative pathname absolute
    path = Path(path)

    # inspect the final pathname component without following a symbolic link;
    # unlike stat(), lstat() returns metadata for the link itself
    st = path.lstat()

    # require an absolute pathname identifying an actual directory;
    # require same-user ownership and exactly 0700 permissions;
    # reject symbolic links because their metadata does not identify
    # a directory under the S_ISDIR() test
    if (not path.is_absolute() or not stat.S_ISDIR(st.st_mode)
            or st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) != 0o700):
        raise ConfiguredError('private_runtime_directory_required')

    # return the validated pathname without changing the filesystem
    return path


def _failure_code(error):
    """classify a configured launch exception for restricted reporting

    Args:
        error: exception representing an operational launch failure

    Returns:
        str: configured diagnostic code, recognized operational failure
            identifier, D-Bus error name or exception class name

    preserve explicitly classified ConfiguredError messages;
    map selected exact RuntimeError messages to fixed diagnostic codes;
    extract the error identifier from recognized registration-call
    failure message formats;

    otherwise attempt the shared D-Bus error-name classifier before
    falling back to the exception's class name;

    do not deliberately return unrestricted messages from ordinary
    operational exceptions;

    rely on ConfiguredError producers and registration-call error
    producers to honor their restricted diagnostic contracts
    """
    # ConfiguredError instances already carry configured diagnostic codes;
    # preserve the supplied code rather than reclassify it;
    # this branch relies on producers supplying nonsecret messages
    if isinstance(error, ConfiguredError):
        return str(error)

    # map recognized operational failure messages to fixed diagnostic codes;
    # preserve the distinction between broker availability, cancellation,
    # child exit, deadline expiry and identity/observation continuity failures
    known = {'Broker is busy': 'broker_busy', 'Operator cancellation': 'cancelled',
             'Child exited before registration': 'child_exited',
             'Local registration deadline expired': 'timeout',
             'Broker owner changed': 'broker_owner_changed',
             'Observation source lost': 'source_lost'}

    # only exact RuntimeError values enter the fixed message allowlist;
    # subclasses have a separate classification
    # pylint: disable-next=unidiomatic-typecheck
    if type(error) is RuntimeError and str(error) in known:
        return known[str(error)]

    # only exact RuntimeError values enter the registration error-name parser;
    # recognize the message format produced by Connection.call() for
    # Begin, Bind, Poll and Cancel SDL registration failures;
    # require the entire message to match the expected structure;
    # capture only the org.-prefixed error identifier, not the complete message
    # pylint: disable-next=unidiomatic-typecheck
    if type(error) is RuntimeError:
        match = re.fullmatch(
            r'(?:Begin|Bind|Poll|Cancel)SdlRegistration failed: (org\.[A-Za-z0-9_.]+)', str(error))
        if match:
            return match[1]

    # attempt the shared D-Bus error-name allowlist for remaining exceptions;
    # if no recognized name is available, report only the exception class name
    return dbus_error_name(error) or type(error).__name__

# -------------------------------------------------------------------
# configured RDP mission retention; pending configuration disposition
# -------------------------------------------------------------------
# these settings affect temporary diagnostics only, not launch recipes,
# broker registration, remote authentication or snapshot history
MISSION_RETENTION_SECONDS = 86400
MISSION_RETENTION_LIMIT = 20


def mission_retention_policy():
    """read bounded housekeeping settings from the configured caller"""
    values = []
    for name, default, maximum in (
            ('JOETOO_RDP_MISSION_RETENTION_SECONDS', MISSION_RETENTION_SECONDS, 31536000),
            ('JOETOO_RDP_MISSION_RETENTION_LIMIT', MISSION_RETENTION_LIMIT, 1000)):
        raw = os.environ.get(name, str(default))
        # reject signs, leading zeroes and excessive digits before int conversion;
        # zero means retain no resolved unsuccessful missions
        if not re.fullmatch(r'0|[1-9][0-9]{0,8}', raw) or int(raw) > maximum:
            raise ConfiguredError('invalid_mission_retention_policy')
        values.append(int(raw))
    return tuple(values)


def _mission_warning(message):
    """report a fixed housekeeping diagnostic without changing launch outcome"""
    try:
        print('joetoo-kwin: RDP mission cleanup: ' + message, file=sys.stderr, flush=True)
    except OSError:
        pass


def _mission_process_identity(record, role):
    """extract positive PID and nonnegative start time from a private record"""
    pid, start = record[role + '_pid'], record[role + '_start']
    if not is_exact_int(pid) or pid <= 0 or not is_exact_int(start) or start < 0:
        raise ConfiguredError('invalid_mission_process_identity')
    return pid, start


def _mission_process_gone(pid, start):
    """return True for ended, False for live, None for failed inspection"""
    try:
        fd = os.pidfd_open(pid)
    except ProcessLookupError:
        # kernel ESRCH establishes that this PID does not identify a process
        return True
    except (OSError, OverflowError):
        return None
    try:
        if _exited(fd):
            return True
        if _pidfd_pid(fd) != pid:
            return None
        # a different start time positively excludes the historical process;
        # do not require access to /proc/PID/exe on hardened systems
        return (_proc_info(pid, include_executable=False)['start'] != start
                or _exited(fd))
    except (OSError, ValueError, IndexError):
        return True if _exited(fd) else None
    finally:
        os.close(fd)


def _mission_frontend_done(folder, envelope):
    """return a matching frontend completion record, or None if unavailable"""
    try:
        value = _read_private_json(folder / 'frontend_done')
        expected = {
            'nonce': envelope['nonce'],
            'frontend_pid': envelope['frontend_pid'],
            'frontend_start': envelope['frontend_start'],
        }
        if isinstance(value.get('completed'), bool) and value == dict(
                expected, completed=value['completed']):
            return value
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ConfiguredError):
        pass
    return None


def _mission_resolution(folder, envelope):
    """require matching final worker identity and positive resource release proof"""
    result = _read_private_json(folder / 'mission_resolved')
    if result.get('frontend_only') is True:
        # a frontend that never attempted spawn owns the only resources;
        # no worker exit record can exist in this case
        expected = {
            'nonce': envelope['nonce'],
            'frontend_pid': envelope['frontend_pid'],
            'frontend_start': envelope['frontend_start'],
            'frontend_only': True,
            'normal': False,
        }
        if result != expected:
            raise ConfiguredError('invalid_frontend_only_resolution')
        return result
    exited = _read_private_json(folder / 'worker_exited')
    pid, start = _mission_process_identity(result, 'worker')
    expected = {
        'nonce': envelope['nonce'],
        'worker_pid': pid,
        'worker_start': start,
    }
    if (not isinstance(result.get('normal'), bool) or exited != expected
            or result != dict(expected, normal=result['normal'])):
        raise ConfiguredError('invalid_mission_resolution')
    return result


def _remove_mission_directory(folder, nonce):
    """remove only a private, flat, known coordination directory"""
    # keep unrelated files and unexpected filesystem objects out of cleanup;
    # never follow links, descend into subdirectories or delete another mission
    _runtime_directory(folder.parent)
    _runtime_directory(folder)
    if not re.fullmatch(r'joetoo-rdp-[a-z0-9_]{8}', folder.name):
        raise ConfiguredError('invalid_mission_directory_name')
    # serialize cooperating worker/sweeper cleanup of this exact directory;
    # recheck its inode and mission nonce after taking the directory lock
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        held, current = os.fstat(fd), folder.lstat()
        if ((held.st_dev, held.st_ino) != (current.st_dev, current.st_ino)
                or _read_private_json(folder / 'job').get('nonce') != nonce):
            raise ConfiguredError('mission_directory_identity_changed')
        _remove_mission_files(folder)
    finally:
        os.close(fd)


def _remove_mission_files(folder):
    """inspect expected private entries and remove the locked mission"""
    names = {'job', 'status', 'ack', 'cancel', 'handoff', 'supervision',
             'worker_exited', 'worker.stderr', 'mission_resolved', 'frontend_done'}
    for entry in folder.iterdir():
        st = entry.lstat()
        base = re.sub(r'\.tmp-[0-9a-f]{16}$', '', entry.name)
        if (base not in names or not stat.S_ISREG(st.st_mode)
                or st.st_uid != os.geteuid() or st.st_nlink != 1
                or stat.S_IMODE(st.st_mode) & 0o077):
            raise ConfiguredError('unexpected_mission_entry')
    # Linux's descriptor-based rmtree does not follow symlinks;
    # refuse the operation on platforms without that protection
    if not shutil.rmtree.avoids_symlink_attacks:
        raise ConfiguredError('safe_mission_removal_unavailable')
    shutil.rmtree(folder)


# keep the existing worker identity, outcome and bounded wait parameters explicit;
# the six-argument call is also exercised directly by the lifecycle tests;
# grouping them into an artificial container would obscure the caller contract
# pylint: disable-next=too-many-arguments,too-many-positional-arguments
def _finish_worker_mission(folder, envelope, identity, normal, timeout, interval):
    """publish final cleanup proof and remove a successful consumed mission

    called only after the owned child has been reaped (or was never created)
    and the registration workflow has released its resources;
    the frontend's final record proves it no longer needs any mission files;
    the bounded wait accommodates a fast viewer exit during the handoff;
    if the frontend disappeared or did not finish, leave a resolved diagnostic
    for later housekeeping rather than claim a successful handoff
    """
    try:
        _private_json(folder / 'mission_resolved', dict(identity, normal=normal))
        if not normal:
            return
        deadline = time.monotonic() + timeout
        while True:
            done = _mission_frontend_done(folder, envelope)
            if done is not None:
                if done['completed']:
                    _remove_mission_directory(folder, identity['nonce'])
                return
            if (_mission_process_gone(*_mission_process_identity(envelope, 'frontend'))
                    or time.monotonic() >= deadline):
                return
            time.sleep(min(interval, max(0, deadline - time.monotonic())))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ConfiguredError):
        _mission_warning('final record or removal failed; retained available evidence')


# keep per-directory identity checks, live/unproved classifications and
# diagnostic selection in one traversal; the counters distinguish missing
# lifecycle proof from failed process inspection; apply age/count limits
# only after resolution; preserve the existing exception and continue order
# pylint: disable-next=too-many-locals,too-many-branches,too-many-statements
def _prune_resolved_missions(runtime, retention):
    """remove resolved successful missions and bound resolved diagnostics

    no broker/UUID query is needed to establish whether the owned processes
    still need these local coordination files; deletion never changes a
    broker reservation, authorizes continuation or signals a viewer;
    require a final worker cleanup record and ended worker identity;
    require frontend completion or positive evidence of its process exit;
    age and count select only among such positively resolved missions
    """
    age, limit = retention
    diagnostics = []
    incomplete = 0
    inspection_failed = 0
    now = time.time()
    try:
        folders = list(runtime.glob('joetoo-rdp-*'))
    except OSError:
        _mission_warning('runtime enumeration failed')
        return
    for folder in folders:
        if not re.fullmatch(r'joetoo-rdp-[a-z0-9_]{8}', folder.name):
            continue
        try:
            _runtime_directory(folder)
            envelope = _read_private_json(folder / 'job')
            if not re.fullmatch(r'[0-9a-f]{32}', envelope['nonce']):
                raise ConfiguredError('invalid_job_nonce')
            frontend = _mission_process_identity(envelope, 'frontend')
            done = _mission_frontend_done(folder, envelope)
            if done is None:
                frontend_gone = _mission_process_gone(*frontend)
                if frontend_gone is not True:
                    inspection_failed += frontend_gone is None
                    continue  # live frontend or failed identity inspection
            try:
                resolved = _mission_resolution(folder, envelope)
            except FileNotFoundError:
                # absence of final proof is expected during worker supervision;
                # distinguish an active worker from a missing/ended identity
                try:
                    status = _read_private_json(folder / 'status')
                    if status.get('nonce') == envelope['nonce']:
                        worker_gone = _mission_process_gone(
                            *_mission_process_identity(status, 'worker'))
                        if worker_gone is False:
                            continue
                        if worker_gone is None:
                            inspection_failed += 1
                            continue
                except (OSError, ValueError, KeyError, TypeError, AttributeError, ConfiguredError):
                    pass
                incomplete += 1
                continue
            if not resolved.get('frontend_only'):
                worker_gone = _mission_process_gone(*_mission_process_identity(resolved, 'worker'))
                if worker_gone is not True:
                    inspection_failed += worker_gone is None
                    continue  # worker live or identity inspection failed
            if resolved['normal'] and done is not None and done['completed']:
                _remove_mission_directory(folder, envelope['nonce'])
            else:
                finished = (folder / 'mission_resolved').stat().st_mtime
                diagnostics.append((finished, folder, envelope['nonce']))
        except FileNotFoundError:
            # a concurrent successful cleanup may already have removed it
            if folder.exists():
                incomplete += 1
        except (OSError, ValueError, KeyError, TypeError, AttributeError, ConfiguredError):
            incomplete += 1
    # sort newest first; use age and count only after ownership was resolved;
    # time is used for housekeeping, never for process or handoff authority
    for index, (finished, folder, nonce) in enumerate(sorted(diagnostics, reverse=True)):
        if index >= limit or now - finished >= age:
            try:
                _remove_mission_directory(folder, nonce)
            except FileNotFoundError:
                pass
            except (OSError, ValueError, ConfiguredError):
                _mission_warning('resolved diagnostic removal failed')
    if incomplete:
        _mission_warning(
            f'{incomplete} directory(s) retained without verifiable final lifecycle evidence')
    if inspection_failed:
        _mission_warning(
            f'{inspection_failed} directory(s) retained because process inspection failed')


# retain the worker mission, original connection/child ownership,
# callback state and handoff publication together; consider version 2
# decomposition without changing these lifetimes; the final release
# proof adds a branch without changing existing viewer protection
# pylint: disable-next=too-many-locals,too-many-statements,too-many-branches
def configured_worker(folder, bus_factory, interface, unix_fd):
    """execute and supervise a configured RDP launch as a persistent worker

    Args:
        folder: private runtime directory containing the launch job
            and frontend/worker coordination records
        bus_factory: callable creating dedicated D-Bus connections
        interface: callable constructing D-Bus interface proxies
        unix_fd: callable constructing transferable D-Bus UnixFd wrappers

    establish the identity of the frontend that initiated this worker;
    retain its process descriptor for lifetime checks during the
    registration and placement workflow;

    associate private coordination records with the mission nonce,
    worker PID and worker process start time;

    independently repeat runtime preflight and require continuity with
    the frontend's original broker owner, observation source and
    resolved native windowing backend;

    own the original registration connection and actual direct SDL
    FreeRDP child through launch_registration();

    perform mechanical placement through a separate broker connection
    after positive registration; retain the original registration
    connection and direct-child ownership throughout placement;

    publish registration, placement, cleanup and handoff outcomes for
    inspection by the frontend;

    distinguish frontend cancellation during registration or placement
    from explicit termination of a positively registered viewer;

    preserve registered or potentially registered viewers when placement,
    reporting, receipt publication or frontend lifetime checks fail;

    require independently confirmed cleanup before reporting an outcome
    that may permit continuation of the configured launch cohort;

    continue supervising the owned viewer after frontend completion;
    release the retained frontend process descriptor when leaving the
    protected worker workflow
    """

    # ---------------------------------------------------------------
    # validate the private mission directory and job envelope
    # ---------------------------------------------------------------

    # require the existing private runtime directory to satisfy
    # absolute-path, ownership, directory-type and permission checks
    folder = _runtime_directory(folder)

    # read the bounded private job record created by the frontend;
    # the envelope contains the effective job and frontend identity
    envelope = _read_private_json(folder / 'job')

    # extract the configured job and mission-specific coordination nonce
    job, nonce = envelope['job'], envelope['nonce']

    # require the nonce to contain exactly 32 lowercase hexadecimal digits;
    # subsequent control and status records must belong to this mission
    if not re.fullmatch(r'[0-9a-f]{32}', nonce):
        raise ConfiguredError('invalid_job_nonce')

    # ---------------------------------------------------------------
    # establish worker and frontend process identities
    # ---------------------------------------------------------------

    # obtain the worker's own process start time;
    # combine this value with its numerical PID in private status records
    # so the frontend can distinguish this worker from PID reuse;
    # executable inspection is unnecessary for this lookup
    own_start = _proc_info(os.getpid(), include_executable=False)['start']

    # acquire a process descriptor for the frontend identified in the
    # mission envelope; retain this descriptor for lifetime checks
    parent_fd = os.pidfd_open(envelope['frontend_pid'])

    try:
        # require agreement between the supplied frontend PID and the
        # descriptor's kernel-reported PID;
        # require that the descriptor has not reported process exit;
        # independently compare the frontend's current process start time
        # with the value originally recorded in the mission envelope
        if (_pidfd_pid(parent_fd) != envelope['frontend_pid'] or _exited(parent_fd) or
                _proc_info(envelope['frontend_pid'], include_executable=False)['start']
                != envelope['frontend_start']):
            raise ConfiguredError('frontend_identity_lost')

    except Exception:
        # release the acquired frontend descriptor if initial identity
        # validation fails; propagate the failure to the worker entry point
        os.close(parent_fd)
        raise

    # ---------------------------------------------------------------
    # initialize worker protection, publication and cancellation state
    # ---------------------------------------------------------------

    # initially no positive registration or protective retention state
    # has been established
    registered = False

    # initially the worker has not completed its outcome-reporting workflow;
    # this flag later prevents frontend disappearance from being interpreted
    # as cancellation of an already protected viewer;
    # the flag alone is not proof of successful status-file publication
    published = False

    # retain a mutable cancellation flag accessible from nested callbacks
    # and signal handlers without rebinding the enclosing variable
    explicit_stop = [False]

    # translate the supported process signals into explicit stop requests;
    # defer actual child termination to the owned-child supervision workflow
    # rather than perform cleanup directly inside a signal handler
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, lambda signum, frame: explicit_stop.__setitem__(0, True))

    def pending_cancel():
        """determine whether registration or placement should be cancelled

        Returns:
            bool: True if an explicit stop, matching cancellation record
                or applicable frontend disappearance has been detected

        recognize frontend-issued cancellation only when its private
        control record contains the current mission nonce;

        treat frontend exit as cancellation while outcome publication
        remains pending; do not apply that lifetime condition after
        the worker has entered its published/protected state;

        allow private control-file inspection failures to propagate
        to the surrounding operational handler
        """
        # initially no matching private cancellation record is established
        cancel = False

        # inspect the frontend's optional cancellation control record;
        # require the recorded nonce to match this worker mission
        if (folder / 'cancel').exists():
            cancel = _read_private_json(folder / 'cancel').get('nonce') == nonce

        # combine the three applicable cancellation conditions:
        #   explicit signal-based stop request
        #   matching frontend cancellation record
        #   frontend exit before the publication boundary
        return explicit_stop[0] or cancel or (not published and _exited(parent_fd))

    # ---------------------------------------------------------------
    # define restricted diagnostics and private status publication
    # ---------------------------------------------------------------

    # retain optional allowlisted registration failure diagnosis
    diagnostic = {}

    # before registration orchestration is entered there is no owned viewer;
    # once entered, only its final resource-release callback proves completion
    resources_finished = True
    normal_return = False

    def released(complete):
        """retain local resource-release proof without changing broker state"""
        nonlocal resources_finished
        resources_finished = complete is True

    def diagnosed(code):
        """retain a recognized optional RDP failure diagnostic

        Args:
            code: restricted diagnostic identifier supplied by the
                registration cleanup workflow

        accept only the established logon-rejection classification;
        diagnostic evidence does not authorize cleanup or continuation
        """
        # independently restrict accepted diagnosis to the supported code
        if code == 'rdp_nla_logon_rejected':
            diagnostic['diagnostic'] = code

    def publish(state, **fields):
        """atomically publish the worker's current mission status

        Args:
            state: reported worker outcome or pending-operation state
            **fields: additional nonconflicting phase, registration,
                placement, cleanup or failure evidence

        associate every status record with the mission nonce and
        worker PID/start-time identity;

        include optional logon-failure diagnosis only for a nonpending
        registration outcome that has not acquired registration protection;

        leave remote-session usability explicitly unverified;
        do not confuse status publication with independent proof of
        registration, placement or cleanup
        """
        # attach optional failure diagnosis only to nonpending,
        # unregistered registration outcomes;
        # do not attach it to positive registration or placement reports
        if not registered and fields.get('phase') == 'registration' and state != 'pending':
            fields.update(diagnostic)

        # publish the complete status record through atomic replacement;
        # include the fixed worker and mission identity fields
        #
        # reject fields that duplicate worker identity, nonce or status keys;
        # a dictionary unpacking literal would silently overwrite them
        # pylint: disable-next=use-dict-literal
        _private_json(folder / 'status', dict(state=state, nonce=nonce, worker_pid=os.getpid(),
            worker_start=own_start, remote_session='unverified', **fields))

    # ---------------------------------------------------------------
    # preserve original broker and observation-source identity
    # ---------------------------------------------------------------

    def connection_factory(bus, iface, timeout):
        """construct a connection to the original preflight broker/source

        Args:
            bus: dedicated D-Bus connection supplied for an operation
            iface: callable constructing D-Bus interface proxies
            timeout: individual D-Bus call timeout in seconds

        Returns:
            Connection: pinned broker interface matching the original
                configured preflight identity

        Raises:
            ConfiguredError: if the broker owner or observation source
                differs from the identity retained in the job

        permit separate registration and placement connections while
        requiring both to address the same broker and observation source
        """
        # construct a pinned connection and validate registration signatures
        api = Connection(bus, iface, timeout)

        # compare current broker ownership and observation source with
        # the runtime identity evidence originally retained by the frontend;
        # reject replacement rather than continue in a different session
        if (api.owner != job['broker_owner']
                or api.call('RegistryStatus')['observation']['source'] != job['source']):
            raise ConfiguredError('broker_owner_or_source_replaced')

        return api

    # ---------------------------------------------------------------
    # retain registration and cleanup evidence from shared orchestration
    # ---------------------------------------------------------------

    # retain the positive registration reply when it becomes available
    registration = {}

    # collect unsuccessful registration results emitted by the shared
    # registration orchestration for later outcome classification
    registration_events = []

    # retain the most recent cleanup or reconciliation evidence
    cleanup = {}

    def cleaned(value):
        """receive cleanup or registration-reconciliation evidence

        Args:
            value: receipt or retention notification supplied by
                launch_registration()

        retain cleanup evidence for subsequent outcome classification;

        protect the viewer if cancellation raced positive registration
        or if uncertain broker completion requires child retention;

        publish an unresolved registration outcome rather than claim
        successful registration/placement or confirmed cleanup
        """
        # permit this callback to update the enclosing worker state
        nonlocal cleanup, registered, published

        # retain the latest receipt supplied by registration orchestration
        cleanup = value

        # distinguish a positively registered cancellation-race outcome
        # from retention of a potentially registered viewer;
        # both require continued child protection
        if value.get('registration', {}).get('state') == 'registered' or value.get('retained'):

            # enter protective state before attempting status publication;
            # registered=True here may represent retention rather than
            # independently established positive registration;
            # publication failure must not remove that protection
            registered = published = True

            # report the applicable unresolved registration reason;
            # include available registration evidence but explicitly
            # decline to claim confirmed cleanup
            publish('unresolved', phase='registration',
                    reason=('registration_outcome_unresolved' if value.get('retained')
                            else 'cancellation_raced_registration'),
                    registration=value.get('registration', {}), cleanup_confirmed=False)

    def emitted(line):
        """consume JSON reports from the shared registration launcher

        Args:
            line: JSON-formatted operational report

        publish degraded-supervision reports separately from the primary
        frontend status record;

        retain unsuccessful registration results for later classification;
        ignore other ordinary launcher reports in this callback
        """
        # decode the internally supplied JSON report
        value = json.loads(line)

        # maintain a separate private supervision record so a later
        # supervision failure does not overwrite the earlier placement
        # or frontend outcome stored in the primary status record
        if value.get('supervision') == 'degraded':
            _private_json(folder / 'supervision', dict(value, nonce=nonce,
                worker_pid=os.getpid(), worker_start=own_start))

        # retain reported unsuccessful registration outcomes;
        # the worker later selects the most recent available result
        elif value.get('state') in ('failed', 'ambiguous', 'timeout'):
            registration_events.append(value)

    # ---------------------------------------------------------------
    # perform configured placement following positive registration
    # ---------------------------------------------------------------

    # retain the positional registration callback contract; placement uses
    # pending_cancel() instead of the supplied registration cancellation probe
    def positive(result, _unused):
        """perform configured placement and frontend handoff after registration

        Args:
            result: validated positive registration reply
            _unused: registration cancellation callable supplied by
                launch_registration(); placement uses pending_cancel()

        establish worker-side registration protection before attempting
        placement or reporting;

        submit placement through a separate connection matching the
        original preflight broker and observation source;

        verify placement against the managed identity and window UUID
        established during positive registration;

        publish the placement outcome and, following successful
        placement, perform the bounded private receipt handshake;

        do not interpret placement failure, cancellation or receipt
        failure as authority to destroy the enrolled viewer
        """
        # permit this callback to update the enclosing worker state
        nonlocal registered, published, registration

        # establish positive registration protection before placement;
        # retain the validated registration reply
        registered = True
        registration = result

        # report that registration succeeded and mechanical placement
        # is the currently pending operation
        publish('pending', phase='placement', registration=result, broker_owner=job['broker_owner'])

        # collect the final decoded placement report through an injected
        # output callback; initially no successful placement is established
        final = []
        success = False

        try:
            # create a separate D-Bus connection for mechanical placement;
            # the original registration connection remains owned by
            # launch_registration() throughout this operation
            placement_bus = bus_factory()

            # submit placement using the registered managed ID;
            # supply configured desktop, slot and geometry;
            # require the broker-resolved placement UUID to match
            # the UUID established during positive registration;
            #
            # use pending_cancel() for placement so frontend cancellation
            # remains effective while the placement workflow is pending;
            #
            # collect the final placement report rather than emit it directly;
            # release_placement() owns cleanup of its protected connection
            code = release_placement(
                placement_bus, interface, result['managed_id'], job['desktop'], job['slot'],
                {k: job[k] for k in ('x', 'y', 'width', 'height')}, confirmed=True,
                timeout_ms=job['mechanical']['placement_timeout_ms'],
                poll_ms=job['bounds']['rdp_registration_poll_ms'],
                call_timeout_ms=job['mechanical']['call_timeout_ms'],
                expected_window_uuid=result['window_uuid'],
                cancelled=pending_cancel, emit=lambda line: final.append(json.loads(line)),
                connection_factory=connection_factory)

            # distinguish validated successful placement from a reported
            # unsuccessful mechanical placement outcome
            success = code == 0

            # publish registration and the final placement evidence together;
            # completed refers to the configured registration/placement
            # operation, not the viewer's remote authentication or lifetime
            publish('completed' if success else 'failed', phase='placement',
                registration=result, placement=final[-1], broker_owner=job['broker_owner'])

        # placement or reporting failure after registration is a local outcome;
        # do not let it terminate the enrolled viewer
        # pylint: disable-next=broad-exception-caught
        except Exception as error:
            # distinguish cancellation from other unresolved placement failures;
            # classify the exception through the restricted failure-code helper;
            # retain positive registration evidence in either outcome
            publish('cancelled' if pending_cancel() else 'unresolved', phase='placement',
                    reason=_failure_code(error), registration=result,
                    broker_owner=job['broker_owner'])

        # establish the publication boundary after the status-reporting path;
        # frontend disappearance must no longer imply cancellation
        # through the pending_cancel() lifetime condition
        published = True

        # -----------------------------------------------------------
        # perform the bounded private frontend receipt handshake
        # -----------------------------------------------------------

        # a bounded private receipt handshake, never a viewer/GDM readiness gate;
        # failure does not revoke registration or kill the registered client
        if success:

            # establish a separate acknowledgment deadline using the
            # configured D-Bus call timeout as the handshake budget;
            # convert milliseconds to seconds for the monotonic clock
            deadline = time.monotonic() + job['mechanical']['call_timeout_ms'] / 1000

            # initially the frontend has not acknowledged the reported result
            acknowledged = False

            # wait for acknowledgment only within the local handshake deadline
            while time.monotonic() < deadline:

                try:
                    # read the private acknowledgment record;
                    # accept acknowledgment only when its nonce matches
                    # the current worker mission
                    acknowledged = _read_private_json(folder / 'ack').get('nonce') == nonce

                except FileNotFoundError:
                    # the frontend may not yet have created its receipt;
                    # absence alone is not an operational failure
                    pass

                # stop waiting immediately after matching acknowledgment
                if acknowledged:
                    break

                # bound the next wait by the configured polling interval
                # and the remaining acknowledgment time;
                # prevent a negative sleep duration after expiration
                time.sleep(min(job['bounds']['rdp_registration_poll_ms'] / 1000,
                               max(0, deadline - time.monotonic())))

            # publish the handshake outcome with worker and mission identity;
            # acknowledged=False records an incomplete receipt handshake,
            # not failed registration or authority to terminate the viewer
            _private_json(folder / 'handoff', {
                'nonce': nonce,
                'worker_pid': os.getpid(),
                'worker_start': own_start,
                'acknowledged': acknowledged,
            })

        # registered viewers survive placement failure/cancel or frontend exit

    # ---------------------------------------------------------------
    # protect registered viewers from callback/reporting failures
    # ---------------------------------------------------------------

    def registered_callback(result, cancellation):
        """invoke the configured positive-registration workflow safely

        Args:
            result: validated positive registration reply
            cancellation: cancellation callable supplied by registration
                orchestration

        contain ordinary placement, reporting and receipt exceptions
        within the configured worker callback;

        retain positive registration protection even when the worker
        cannot successfully publish its configured launch outcome;

        leave the frontend responsible for obtaining independently
        acceptable status and handoff evidence
        """
        nonlocal registered, published

        try:
            # perform placement, outcome publication and optional handoff
            positive(result, cancellation)

        # reporting or receipt failure cannot revoke positive registration
        # pylint: disable-next=broad-exception-caught
        except Exception as error:

            # reporting/receipt failure cannot destroy an enrolled viewer;
            # the frontend will stop unresolved if no trustworthy result arrives;
            # establish protection even if status publication itself has failed
            registered = published = True

            try:
                # attempt to report the unresolved configured handoff;
                # retain the original positive registration evidence
                publish('unresolved', phase='handoff', reason=_failure_code(error),
                        registration=result,
                        broker_owner=job['broker_owner'])

            # if even unresolved publication fails, keep registered protection;
            # frontend must obtain its own valid result before reporting success
            # pylint: disable-next=broad-exception-caught
            except Exception:
                pass

    # ---------------------------------------------------------------
    # repeat runtime preflight from the actual worker process
    # ---------------------------------------------------------------

    try:
        # do not begin another operational phase if the frontend has
        # cancelled, disappeared prematurely or requested explicit stop
        if pending_cancel():
            raise ConfiguredError('cancelled_before_begin')

        # create a temporary connection dedicated to worker-side preflight
        bus = bus_factory()

        try:
            # reconstruct the base configured job fields for fresh preflight;
            # omit the previously derived runtime identity fields;
            # optional persistence intent remains in the original job
            # and is supplied separately to registration orchestration
            checked = configured_preflight({k: job[k] for k in (
                'target', 'settings', 'bounds', 'mechanical',
                'desktop', 'slot', 'x', 'y', 'width', 'height')}, bus, interface)

            # independently require agreement between frontend and worker
            # preflight observations;
            # reject broker replacement, observation-source replacement
            # or a changed resolved native compositor backend
            if any(checked[k] != job[k] for k in ('broker_owner', 'source', 'resolved_backend')):
                raise ConfiguredError('preflight_session_replaced')

        finally:
            # release the temporary preflight connection;
            # registration obtains its own dedicated persistent connection
            bus.close()

        # -----------------------------------------------------------
        # derive the effective native SDL launch configuration
        # -----------------------------------------------------------

        # load the target parser when preparing the actual configured launch;
        # extract the normalized remote host, port and username
        endpoint = __import__('joetoo_kwin_rdp_target').target(job['target'])

        # select the explicit X11 registration profile for native X11;
        # None selects the standard native Wayland registration profile
        profile = X11_PROFILE if job['resolved_backend'] == 'x11' else None

        # retain X11-specific registration settings only when the
        # resolved backend requires that profile;
        # validate the resulting effective registration settings
        bounds = settings({k: v for k, v in job['bounds'].items()
                           if profile is not None or k in DEFAULTS}, profile)

        # recheck cancellation after preflight and configuration preparation;
        # do not establish a registration intent after an applicable stop
        if pending_cancel():
            raise ConfiguredError('cancelled_before_begin')

        # -----------------------------------------------------------
        # launch, register and persistently supervise the direct child
        # -----------------------------------------------------------

        # delegate registration and child lifetime management to the
        # shared registration orchestration;
        #
        # supply a new dedicated registration connection;
        # pass this module as the adapter providing settings, environment,
        # executable identity and process inspection helpers;
        #
        # inject configured argument construction so effective client
        # sizing and security settings replace development defaults;
        #
        # inject the worker's positive-registration, cleanup, diagnosis
        # and output callbacks to maintain private frontend status;
        #
        # after registration protection is established, only an explicit
        # signal-based stop request authorizes child termination;
        # frontend cancellation remains applicable before that boundary;
        #
        # include persistence restore intent only when present in the job;
        # the shared registration workflow validates and submits it
        registration_bus = bus_factory()
        resources_finished = False
        normal_return = launch_registration(
            registration_bus, interface, unix_fd, sys.modules[__name__],
            endpoint['host'], endpoint['port'],
            endpoint['user'], job['desktop'], job['slot'], bounds,
            call_timeout=job['mechanical']['call_timeout_ms'] / 1000,
            emit=emitted, on_registered=registered_callback, profile=profile,
            argv_builder=lambda h, p, u, m: configured_argv(h, p, u, m, job['settings']),
            connection_factory=connection_factory, on_cleanup=cleaned,
            on_diagnostic=diagnosed, registered_cancelled=lambda: explicit_stop[0],
            cancelled=lambda: explicit_stop[0] if registered else pending_cancel(),
            on_released=released,
            **({'restore_intent': job['intent']} if 'intent' in job else {})) == 0

        # -----------------------------------------------------------
        # classify an outcome not already handled through publication
        # -----------------------------------------------------------

        # shared registration orchestration may return without invoking
        # a positive-registration or protective-retention publication path;
        # classify that remaining outcome using retained broker and cleanup
        # evidence rather than the launcher's numerical return value
        if not published:

            # select the most recent available unsuccessful registration reply;
            # use an empty dictionary when no such report was received
            terminal = registration_events[-1] if registration_events else {}

            # retain the reported registration state, defaulting to failed
            state = terminal.get('state', 'failed')

            # report the terminal registration state only when cleanup
            # eligibility was independently established;
            # otherwise classify the outcome as unresolved;
            # include the broker reply and complete available cleanup receipt
            publish(state if cleanup.get('eligible') is True else 'unresolved',
                    phase='registration',
                    reason=(terminal.get('reason', 'registration_not_completed')
                            if cleanup.get('eligible') is True else 'cleanup_unverified'),
                    registration=terminal, cleanup=cleanup,
                    cleanup_confirmed=cleanup.get('eligible') is True)

    # worker failures are classified using the existing fixed failure-code
    # path; continuation requires independently confirmed cleanup
    # pylint: disable-next=broad-exception-caught
    except Exception as error:

        # -----------------------------------------------------------
        # report an exceptional registration outcome conservatively
        # -----------------------------------------------------------

        # do not replace an outcome already handled through positive
        # registration, protective retention or handoff publication;
        # those states retain their existing viewer-protection semantics
        if not published:

            # when cleanup eligibility is established, distinguish
            # cancellation, timeout and other registration failures;
            #
            # without confirmed cleanup, report unresolved regardless
            # of the underlying local exception classification;
            #
            # retain the restricted failure reason separately from the
            # cleanup-related reason so diagnostics do not determine
            # authorization to continue launching
            publish(('cancelled' if pending_cancel() else
                     'timeout' if _failure_code(error) == 'timeout' else 'failed')
                    if cleanup.get('eligible') is True else 'unresolved', phase='registration',
                    reason=(_failure_code(error) if cleanup.get('eligible') is True
                            else 'cleanup_unverified'),
                    failure_reason=_failure_code(error), cleanup=cleanup,
                    cleanup_confirmed=cleanup.get('eligible') is True)

    finally:
        # -----------------------------------------------------------
        # release the frontend reference and record worker completion
        # -----------------------------------------------------------

        # release the retained frontend process descriptor;
        # do not signal or terminate the frontend process
        os.close(parent_fd)

        # record that the worker has reached its final cleanup path;
        # associate the record with the original mission nonce and
        # worker process identity;
        # this record does not independently prove actual process exit,
        # successful viewer cleanup or release of broker reservations
        identity = {'nonce': nonce, 'worker_pid': os.getpid(),
                    'worker_start': own_start}
        _private_json(folder / 'worker_exited', identity)

        # final process/resource proof is independent of broker registration
        # certainty; preserve diagnostics if the frontend did not consume
        # a successful handoff or the worker did not return normally
        if resources_finished:
            _finish_worker_mission(
                folder, envelope, identity, normal_return,
                job['mechanical']['call_timeout_ms'] / 1000,
                job['bounds']['rdp_registration_poll_ms'] / 1000)

def clean_registration_receipt(value, job):
    """validate private worker evidence of clean unsuccessful registration

    Args:
        value: decoded private worker status record containing the
            registration outcome and associated cleanup receipt
        job: runtime-qualified configured launch job containing the
            original broker owner, observation source, resolved
            windowing backend and effective registration settings

    Returns:
        bool: True if all required cleanup and transaction identity
            conditions are satisfied; False if any condition fails

    require an unsuccessful registration outcome accompanied by
    independently confirmed broker termination, child reaping,
    resource release and continuation eligibility;

    require the cleanup receipt and terminal broker reply to belong
    to the original registration transaction and configured session;

    accept only recognized nonregistered terminal outcomes;
    reject ambiguous completion, positive managed-window identity,
    placement activity and remote-session verification claims;

    validate backend-specific registration evidence against the
    original configured job;

    validate private worker proof rather than query the broker directly;
    the next broker Begin remains the final eligibility gate;

    assume the surrounding frontend has already validated the status
    record's mission nonce and worker identity;
    this helper does not independently authenticate those attributes
    """
    # extract the worker's cleanup receipt;
    # use an empty dictionary when cleanup evidence is absent
    c = value.get('cleanup', {})

    # extract the retained broker terminal reply;
    # this is distinct from the worker's own reported outcome
    terminal = c.get('terminal', {})

    # require every cleanup and identity condition to succeed;
    # preserve short-circuit evaluation so earlier validation checks
    # guard subsequent field access and regular-expression matching
    return (
        # require a confirmed unsuccessful registration outcome;
        # placement failure or unresolved registration does not qualify;
        # require the actual Boolean singleton True for cleanup confirmation
        value.get('phase') == 'registration' and value.get('cleanup_confirmed') is True and
        value.get('state') in ('failed', 'cancelled', 'timeout') and

        # require all four independently recorded cleanup conditions;
        # reject missing fields, False and merely truthy substitutes
        all(c.get(k) is True for k in (
            'eligible', 'broker_terminal', 'child_reaped', 'resources_released')) and

        # require the cleanup receipt to belong to the original broker
        # instance and observation source established during preflight
        c.get('broker_owner') == job['broker_owner'] and c.get('source') == job['source'] and

        # require a syntactically valid registration request identifier;
        # verify string type before applying the regular expression;
        # require exactly 32 lowercase hexadecimal digits
        isinstance(c.get('request_id'), str) and
        re.fullmatch(r'[0-9a-f]{32}', c['request_id']) is not None and

        # require the terminal broker reply to belong to that same request;
        # reject a receipt containing evidence from another transaction
        terminal.get('request_id') == c['request_id'] and

        # require the supported registration protocol version;
        # use an exact integer check to reject bool and integer subclasses
        is_exact_int(terminal.get('protocol')) and terminal.get('protocol') == 1 and

        # require a recognized unsuccessful terminal broker state;
        # ambiguous completion does not establish clean continuation
        terminal.get('state') in ('failed', 'timeout') and

        # accept cancellation or deadline expiration as terminal reasons;
        # accept child identity rejection only when the worker established
        # that the child had already exited before cancellation;
        # do not equate termination performed during cleanup with that
        # independently observed pre-cancellation exit
        (terminal.get('reason') in ('cancelled', 'expired') or
         (terminal.get('reason') == 'child_identity_rejected'
          and c.get('natural_exit') is True)) and

        # require the reply to retain registration-only semantics;
        # no placement was requested and remote usability remains unverified
        terminal.get('placement') == 'not_requested' and
        terminal.get('remote_session') == 'unverified' and

        # reject any terminal reply containing managed-window identity;
        # require both keys to be absent, not merely empty or None;
        # an unsuccessful registration receipt must not contain evidence
        # suggesting positive managed-window enrollment
        not any(k in terminal for k in ('managed_id', 'window_uuid')) and

        # require agreement with the native backend resolved during preflight;
        # native X11 uses the explicit X11 profile identifier;
        # standard native Wayland registration uses None
        terminal.get('profile') == (X11_PROFILE if job['resolved_backend'] == 'x11' else None) and

        # for native X11, also require the returned registration bounds
        # to match the original effective configured bounds;
        # preserve the existing standard Wayland reply contract
        (job['resolved_backend'] != 'x11' or terminal.get('bounds') == job['bounds']))

# retain frontend worker identity, status, cancellation, receipt and
# cleanup verification as one bounded mission; review decomposition
# in version 2 without changing ownership or continuation gates;
# retention is a separate keyword-only policy, not part of the job
# or injected process, clock, sleep and verification collaborators
# pylint: disable-next=too-many-locals,too-many-branches,too-many-statements,R0913
def configured_frontend(job, *, spawn=subprocess.Popen, clock=time.monotonic,
                        sleep=time.sleep, verify_cleanup=None, retention=None):
    """coordinate a bounded configured RDP launch through a persistent worker

    Args:
        job: runtime-qualified configured launch job containing the
            effective configuration, intended destination, resolved
            backend, original broker owner and observation source
        spawn: callable creating the persistent worker process
        clock: callable providing monotonic time in seconds
        sleep: callable implementing frontend polling delays
        verify_cleanup: optional callable independently verifying
            the worker's cleanup evidence against current broker state
        retention: optional validated (age seconds, count) diagnostic policy

    Returns:
        dict: validated worker outcome or locally constructed unresolved
            outcome; include continuation eligibility when the normal
            result-validation workflow reaches that determination

    create a private runtime mission directory and an unpredictable nonce
    associating the job, worker status and control records;

    establish the actual worker's process identity and retain its pidfd
    throughout the frontend observation workflow;

    start the worker in a separate process session so the persistent
    worker and its managed viewer can survive normal frontend completion;

    do not transfer ownership of the caller's FD 9 to the worker;
    close unrelated inherited descriptors during worker creation;

    accept worker status only when its mission nonce, numerical PID
    and process start time agree with the retained worker identity;

    require consistent registration and mechanical placement evidence
    before accepting a completed configured launch;

    perform a bounded private acknowledgment handshake for successful
    placement; do not interpret this handshake as remote-session readiness;

    permit continuation following unsuccessful registration only after
    validating the private cleanup receipt, confirming worker exit and
    independently verifying current broker/session cleanup evidence;

    request cancellation through a nonce-bound private record rather
    than directly terminate the persistent worker or registered viewer;

    restore frontend signal handlers and release the retained worker
    process descriptor when leaving the protected workflow;

    publish frontend completion only after the last coordination read;
    retain active or unproved mission resources; remove resolved normal
    missions and bound resolved unsuccessful diagnostics
    """

    # ---------------------------------------------------------------
    # establish the private frontend/worker mission directory
    # ---------------------------------------------------------------

    # obtain the current user's runtime directory from the environment;
    # require an existing absolute directory owned by the effective user
    # with exactly 0700 permissions
    runtime = _runtime_directory(os.environ.get('XDG_RUNTIME_DIR', ''))
    retention = mission_retention_policy() if retention is None else retention
    _prune_resolved_missions(runtime, retention)

    # create a unique mission directory within the verified runtime directory;
    # explicitly enforce owner-only directory permissions
    folder = Path(tempfile.mkdtemp(prefix='joetoo-rdp-', dir=runtime))
    os.chmod(folder, 0o700)

    # generate an unpredictable mission-specific coordination nonce;
    # token_hex(16) represents 16 random bytes as 32 hexadecimal digits;
    # use this nonce to associate subsequent private records with this job
    nonce = secrets.token_hex(16)

    # atomically publish the private job envelope before spawning the worker;
    # include the complete runtime-qualified job and mission nonce;
    # include the frontend's numerical PID and process start time so the
    # worker can establish the identity of its initiating frontend
    frontend_identity = {'nonce': nonce, 'frontend_pid': os.getpid(),
                         'frontend_start': _proc_info(
                             os.getpid(), include_executable=False)['start']}
    _private_json(folder / 'job', dict(frontend_identity, job=job))
    completed = False

    # ---------------------------------------------------------------
    # initialize worker ownership and frontend interruption state
    # ---------------------------------------------------------------

    # initialize process, descriptor and result references before acquisition;
    # None permits cleanup to distinguish unavailable resources and outcomes
    worker = None
    worker_fd = None
    result = None
    spawn_attempted = False

    # retain a mutable interruption flag shared with the signal handlers;
    # signal handlers record interruption rather than perform cleanup directly
    interrupted = [False]

    # retain the previously installed signal handlers for later restoration
    old_handlers = {}

    # translate frontend interruption signals into private cancellation
    # requests during the normal observation workflow;
    # do not directly forward these signals to the persistent worker
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        old_handlers[sig] = signal.signal(
            sig, lambda signum, frame: interrupted.__setitem__(0, True))

    # ---------------------------------------------------------------
    # establish the frontend observation time budget
    # ---------------------------------------------------------------

    # convert the configured D-Bus call timeout to seconds;
    # also use this value for acknowledgment and worker-reaping waits
    timeout = job['mechanical']['call_timeout_ms'] / 1000

    # establish a local monotonic deadline covering registration,
    # mechanical placement and an additional allowance for communication,
    # preflight and coordination operations;
    # this frontend observation deadline is distinct from the individual
    # registration and placement deadlines enforced by the worker/broker
    deadline = (clock() + job['bounds']['rdp_registration_timeout_ms'] / 1000
                + job['mechanical']['placement_timeout_ms'] / 1000 + 5 * timeout)

    try:
        # -----------------------------------------------------------
        # create the persistent worker and its private stderr log
        # -----------------------------------------------------------

        # exclusively create the worker's private diagnostic output file;
        # reject an existing pathname and prohibit following a final symlink;
        # request owner-only read/write permissions, subject to umask;
        # retain worker diagnostics separately from private JSON records
        fd = os.open(folder / 'worker.stderr',
                     os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)

        # retain the raw stderr descriptor until the wrapper/spawn attempt
        # finishes; release it even if fdopen() fails before creating log
        try:
            # construct a binary file object without transferring ownership
            # of the underlying raw numerical descriptor;
            # the context manager releases only the Python file object
            with os.fdopen(fd, 'wb', closefd=False) as log:

                # start another invocation of this Python module in worker mode;
                # pass only the private mission directory on the command line;
                # the worker obtains its effective configuration from the
                # private job envelope rather than command-line job arguments;
                #
                # inherit standard input, discard standard output and direct
                # worker diagnostic output into the private stderr log;
                #
                # start a separate process session for the persistent worker;
                # close unrelated inherited descriptors, including any caller
                # coordination descriptor such as FD 9, rather than retain
                # them for the lifetime of the worker or viewer
                spawn_attempted = True
                worker = spawn(
                    [sys.executable, str(Path(__file__).resolve()), '--worker', str(folder)],
                    stdin=None, stdout=subprocess.DEVNULL, stderr=log,
                    start_new_session=True, close_fds=True)

        finally:
            # release the independently owned raw stderr descriptor;
            # perform this release even if wrapper construction or spawn fails;
            # successful spawn has established the worker's own stderr access
            os.close(fd)

        # -----------------------------------------------------------
        # establish and retain the actual worker process identity
        # -----------------------------------------------------------

        # acquire a process descriptor for the spawned worker;
        # retain this descriptor for lifetime checks that do not depend
        # solely on a potentially reusable numerical PID
        worker_fd = os.pidfd_open(worker.pid)

        # obtain the worker's process metadata;
        # executable identity inspection is not required for this check
        info = _proc_info(worker.pid, include_executable=False)

        # require agreement between the spawned PID and the pidfd metadata;
        # require same-user process ownership;
        # require the worker to be the actual direct child of this frontend
        if (_pidfd_pid(worker_fd) != worker.pid or info['uid'] != os.geteuid()
                or info['parent'] != os.getpid()):
            raise ConfiguredError('worker_process_identity_mismatch')

        # retain the worker's original process start time for subsequent
        # status, acknowledgment and exit-record identity comparisons
        start = info['start']

        # -----------------------------------------------------------
        # observe the worker's mission-bound status within the deadline
        # -----------------------------------------------------------

        while clock() < deadline:

            # convert a recorded frontend interruption into a private
            # cancellation request associated with this mission nonce;
            # shorten the remaining observation window to at most three
            # call-timeout intervals, without extending the original deadline
            if interrupted[0]:
                _private_json(folder / 'cancel', {'nonce': nonce})
                deadline = min(deadline, clock() + 3 * timeout)

                # consume this interruption request;
                # subsequent signals may record another interruption
                interrupted[0] = False

            try:
                # inspect the latest atomically published worker status;
                # validate private file metadata and JSON representation
                status = _read_private_json(folder / 'status')

                # require the status record to belong to this mission
                # and the actual worker process established above;
                # the combination of nonce, PID and start time prevents
                # accepting an unrelated or stale worker status record
                if (status.get('nonce') != nonce or status.get('worker_pid') != worker.pid
                        or status.get('worker_start') != start):
                    raise ConfiguredError('worker_status_identity_mismatch')

                # accept only the established worker status vocabulary;
                # reject unexpected or unsupported outcome classifications
                if status.get('state') not in (
                        'pending', 'completed', 'failed', 'cancelled', 'timeout',
                        'ambiguous', 'unresolved'):
                    raise ConfiguredError('worker_status_invalid')

                # ---------------------------------------------------
                # validate successful registration and placement evidence
                # ---------------------------------------------------

                if status['state'] == 'completed':

                    # require the persistent worker still to be live before
                    # accepting successful placement for the handoff workflow;
                    # inspect both the retained pidfd and owned subprocess
                    if _exited(worker_fd) or worker.poll() is not None:
                        raise ConfiguredError('worker_exited_before_handoff')

                    # obtain the separate registration and placement results;
                    # missing evidence defaults to an empty dictionary and
                    # cannot satisfy the subsequent success requirements
                    reg, place = status.get('registration', {}), status.get('placement', {})

                    # require success evidence from the original broker;
                    # require positive registration and successful placement;
                    # require both worker and placement status to preserve
                    # the distinction between placement and remote usability;
                    #
                    # require valid managed identity, registration request ID,
                    # placement request ID and registered window UUID;
                    # require placement to refer to the same managed window
                    # established by positive registration;
                    #
                    # retain every identity and terminal-result guard in its existing
                    # short-circuit order; success requires matching broker and window proof
                    # pylint: disable-next=too-many-boolean-expressions
                    if (status.get('broker_owner') != job['broker_owner']
                            or reg.get('state') != 'registered' or
                            place.get('placement') != 'succeeded' or
                            place.get('remote_session') != 'unverified' or
                            status.get('remote_session') != 'unverified' or
                            not re.fullmatch(r'win-[0-9]+', reg.get('managed_id', '')) or
                            not re.fullmatch(r'[0-9a-f]{32}', reg.get('request_id', '')) or
                            not re.fullmatch(r'[0-9a-f]{32}', place.get('request_id', '')) or
                            not re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',
                                             reg.get('window_uuid', '')) or
                            place.get('window_uuid') != reg['window_uuid'] or
                            place.get('managed_id') != reg.get('managed_id')):
                        raise ConfiguredError('worker_terminal_identity_mismatch')

                # accept a validated nonpending worker status as the
                # candidate frontend outcome;
                # successful placement still requires the receipt handshake;
                # unsuccessful registration requires separate cleanup proof
                # before continuation can be authorized
                if status['state'] != 'pending':
                    result = status
                    break

            except FileNotFoundError:
                # the worker may not yet have published its first status;
                # an absent record is not by itself evidence of failure
                pass

            # stop observing if the owned worker has already exited;
            # absence of an accepted terminal status remains unresolved
            if worker.poll() is not None:
                break

            # wait for the configured observation interval;
            # convert milliseconds to seconds for the injected sleep callable
            sleep(job['bounds']['rdp_registration_poll_ms'] / 1000)

        # -----------------------------------------------------------
        # classify missing terminal status conservatively
        # -----------------------------------------------------------

        # if the observation deadline expired or the worker exited without
        # an accepted terminal status, request mission-specific cancellation;
        # do not infer registration failure, successful cleanup or authority
        # to terminate a potentially registered viewer
        if result is None:
            _private_json(folder / 'cancel', {'nonce': nonce})
            result = {
                'state': 'unresolved',
                'reason': 'worker_handoff_unavailable',
                'remote_session': 'unverified',
            }

        # -----------------------------------------------------------
        # acknowledge the observed frontend outcome
        # -----------------------------------------------------------

        # publish the private acknowledgment record for this mission;
        # acknowledgment alone does not establish successful placement,
        # remote-session readiness or confirmed cleanup
        _private_json(folder / 'ack', {'nonce': nonce})

        # perform the additional handoff receipt handshake only when
        # the worker reported validated successful placement
        if result['state'] == 'completed':

            # establish a separate bounded receipt observation interval
            # using the configured call timeout
            receipt_deadline = clock() + timeout

            # initially no valid worker acknowledgment receipt is established
            received = False

            while clock() < receipt_deadline:

                try:
                    # inspect the worker's private handoff record
                    receipt = _read_private_json(folder / 'handoff')

                    # require the original mission nonce and worker identity;
                    # require the worker to have explicitly acknowledged
                    # receipt of the frontend's matching acknowledgment
                    received = (receipt.get('nonce') == nonce
                                and receipt.get('worker_pid') == worker.pid
                                and receipt.get('worker_start') == start
                                and receipt.get('acknowledged') is True)

                    # reject an existing receipt whose identity or
                    # acknowledgment state fails validation
                    if not received:
                        raise ConfiguredError('worker_receipt_identity_mismatch')

                except FileNotFoundError:
                    # the worker may still be processing the acknowledgment;
                    # continue observing within the receipt deadline
                    pass

                # finish the handshake when a matching receipt is available
                # and the retained worker descriptor has not reported exit
                if received and not _exited(worker_fd):
                    break

                # reject worker exit before successful receipt handoff
                if _exited(worker_fd):
                    raise ConfiguredError('worker_exited_before_receipt')

                # wait for the configured polling interval before retrying
                sleep(job['bounds']['rdp_registration_poll_ms'] / 1000)

            # expiration without a matching receipt leaves successful
            # frontend handoff unverified, even if placement had succeeded
            if not received:
                raise ConfiguredError('worker_receipt_unavailable')

        # -----------------------------------------------------------
        # independently verify unsuccessful-registration cleanup
        # -----------------------------------------------------------

        # initialize unsuccessful-registration continuation eligibility
        # conservatively; do not accept a value supplied by the worker
        result['continuation_eligible'] = False

        # only an explicit worker claim of confirmed cleanup initiates
        # the independent frontend cleanup-verification workflow
        if result.get('cleanup_confirmed') is True:

            # validate the complete private registration cleanup receipt;
            # require the accepted nonregistered terminal outcome,
            # original broker/source identity, child reaping,
            # resource release and backend-specific evidence
            if not clean_registration_receipt(result, job):
                raise ConfiguredError('invalid_cleanup_receipt')

            # require the actual worker subprocess to exit successfully;
            # a private cleanup claim does not independently establish
            # that its publishing process has terminated and been reaped
            if worker.wait(timeout=timeout) != 0:
                raise ConfiguredError('cleanup_worker_failed')

            # inspect the private record published from the worker's
            # final cleanup path
            exited = _read_private_json(folder / 'worker_exited')

            # require an exact record containing the expected nonce,
            # worker PID and retained process start time;
            # dictionary equality also rejects unexpected additional fields
            if exited != {'nonce': nonce, 'worker_pid': worker.pid, 'worker_start': start}:
                raise ConfiguredError('cleanup_worker_identity_mismatch')

            # require independent verification of current cleanup/session
            # evidence through the supplied verification callback;
            # absence of a verifier or any result other than Boolean True
            # is insufficient authority to continue
            if verify_cleanup is None or verify_cleanup(result['cleanup']) is not True:
                raise ConfiguredError('cleanup_session_unverified')

            # only after private receipt validation, successful worker exit,
            # exit-record identity validation and fresh cleanup verification
            # may unsuccessful registration qualify for continuation;
            # the next broker Begin remains the authoritative eligibility gate
            result['continuation_eligible'] = True

        # mark a successful frontend return only after all receipt reads;
        # the finally block publishes that fact before returning
        completed = result['state'] == 'completed'
        # return the accepted frontend outcome with locally determined
        # unsuccessful-registration continuation eligibility
        return result

    # frontend failures request nonce-bound cancellation and return unresolved;
    # never infer completed placement or cleanup from a local exception
    # pylint: disable-next=broad-exception-caught
    except Exception as error:

        # -----------------------------------------------------------
        # handle frontend observation or verification failure
        # -----------------------------------------------------------

        # request mission-specific cancellation through the private
        # control record; do not directly signal or terminate the worker;
        # the worker's applicable registration/placement/supervision
        # policy determines how that request is handled
        _private_json(folder / 'cancel', {'nonce': nonce})

        # report a conservative unresolved outcome;
        # classify the exception through the restricted failure-code helper;
        # do not include a positive placement or continuation eligibility claim
        return {
            'state': 'unresolved',
            'reason': _failure_code(error),
            'remote_session': 'unverified',
        }

    finally:
        # -----------------------------------------------------------
        # restore frontend state and release owned process resources
        # -----------------------------------------------------------

        # restore each signal handler retained during initialization;
        # do not leave the temporary mission interruption policy installed
        for sig, handler in old_handlers.items():
            signal.signal(sig, handler)

        # release the frontend's retained worker process descriptor;
        # releasing the descriptor does not terminate the worker process
        if worker_fd is not None:
            os.close(worker_fd)

        # complete subprocess wait/reap processing for an exited worker;
        # do not wait for or terminate a worker that remains live;
        # a persistent worker may continue supervising a registered viewer
        # long after this frontend returns
        if worker is not None and worker.poll() is not None:
            worker.wait(timeout=timeout)

        # no further frontend reads or writes follow this completion record;
        # failure to publish housekeeping evidence must not change the
        # already-established launch result or terminate a viewer
        try:
            if not spawn_attempted:
                # no worker or viewer could have been created; retain
                # this definite local failure only as a bounded diagnostic
                _private_json(folder / 'mission_resolved', dict(
                    frontend_identity, frontend_only=True, normal=False))
            _private_json(folder / 'frontend_done',
                          dict(frontend_identity, completed=completed))
        except (OSError, ValueError, ConfiguredError):
            _mission_warning('frontend completion record unavailable')
        _prune_resolved_missions(runtime, retention)

# -------------------------------------------------------------------
# configured RDP command-line entry point
# -------------------------------------------------------------------
# dispatch frontend, preflight-only and persistent worker execution;
# defer D-Bus dependencies until executable operation is requested;
# translate executable-boundary failures into restricted diagnostics


def main(argv=None):
    """dispatch configured RDP frontend, preflight or worker execution

    Args:
        argv: optional argument list supplied by an imported caller;
            None selects the arguments supplied on the command line

    Returns:
        int: command-line exit status;
            0 following successful preflight, completed configured
            registration/placement or normal worker function return;
            2 for a frontend outcome other than completed

    require an existing non-root local D-Bus session rather than
    automatically create or discover another session bus;

    defer importing D-Bus bindings until executable operation is requested
    so the module's identity and validation helpers remain import-safe;

    dispatch persistent worker execution using the private mission
    directory supplied by the configured frontend;

    for frontend and preflight-only execution, read the configured job
    through the supplied file descriptor, validate its configuration
    and establish current runtime prerequisites;

    provide the configured frontend with an independent cleanup
    verification callback that obtains fresh broker/session evidence;

    report the resulting frontend or preflight outcome as JSON;
    distinguish successful mechanical launch completion from remote
    authentication or remote-session usability;

    allow initialization, preflight and other unhandled exceptions
    to propagate to the surrounding executable boundary
    """

    # ---------------------------------------------------------------
    # define and parse the supported command-line arguments
    # ---------------------------------------------------------------

    # establish the command-line parser for configured RDP execution
    parser = argparse.ArgumentParser(description='Configured serial SDL RDP frontend/worker')

    # select persistent worker execution using the supplied mission directory
    parser.add_argument('--worker')

    # request configuration/runtime validation without launching a viewer
    parser.add_argument('--preflight', action='store_true')

    # identify the descriptor supplying the configured JSON job;
    # descriptor 0 selects standard input unless explicitly overridden
    parser.add_argument('--job-fd', type=int, default=0)

    # parse the supplied argument list or the actual command-line arguments
    args = parser.parse_args(argv)

    # ---------------------------------------------------------------
    # establish the existing local D-Bus session
    # ---------------------------------------------------------------

    # load D-Bus bindings only when executing the configured CLI;
    # importing identity and validation helpers must not require D-Bus
    # pylint: disable-next=import-outside-toplevel
    import dbus

    # obtain the existing session bus address from the inherited environment;
    # use an empty string when no session bus address was supplied
    address = os.environ.get('DBUS_SESSION_BUS_ADDRESS', '')

    # prohibit root execution;
    # require a Unix-domain session bus address rather than a remote transport;
    # reject semicolon-separated alternative addresses so connection creation
    # cannot silently fall back to another supplied bus address
    if os.geteuid() == 0 or not address.startswith('unix:') or ';' in address:
        raise ConfiguredError('existing_nonroot_local_session_bus_required')

    def factory():
        """open a new connection to the accepted local session address

        Returns:
            dbus.bus.BusConnection: new connection to the session bus

        retain the address established during CLI initialization;
        permit registration, placement, preflight and cleanup verification
        to use separate connections within the same session;

        each consuming operation remains responsible for releasing
        its acquired connection
        """
        return dbus.bus.BusConnection(address)

    # ---------------------------------------------------------------
    # dispatch persistent worker execution when requested
    # ---------------------------------------------------------------

    # worker mode obtains its job from the private mission directory;
    # do not read another job from the command-line job descriptor;
    # supply the connection factory and D-Bus interface/descriptor helpers
    if args.worker:
        configured_worker(Path(args.worker), factory, dbus.Interface, dbus.types.UnixFd)

        # normal worker function return produces a zero CLI exit status;
        # the worker's private records describe its actual operational outcome
        return 0

    # ---------------------------------------------------------------
    # read and validate the configured frontend job
    # ---------------------------------------------------------------

    # duplicate the caller-supplied job descriptor without taking ownership
    # of the original descriptor; retain independent ownership of the
    # duplicate even if construction of the Python file object fails
    fd = os.dup(args.job_fd)

    try:
        # construct a readable text-mode wrapper without transferring
        # ownership of the duplicated raw descriptor;
        # read the accepted character budget plus one for overflow detection
        with os.fdopen(fd, closefd=False) as stream:
            raw = stream.read(65537)
    finally:
        # release the duplicate regardless of wrapper construction,
        # reading or wrapper closure outcome
        os.close(fd)

    # reject job input exceeding the supported character budget
    if len(raw) > 65536:
        raise ConfiguredError('job_budget_exceeded')

    # decode the supplied JSON and validate the configured job schema,
    # target, settings, registration bounds and intended destination
    job = configured_job(json.loads(raw))
    # validate local housekeeping policy even during preflight;
    # no directory is changed by preflight-only execution
    retention = mission_retention_policy()

    # ---------------------------------------------------------------
    # establish current runtime prerequisites
    # ---------------------------------------------------------------

    # acquire a dedicated connection for initial runtime preflight
    bus = factory()

    try:
        # validate platform capabilities, executable identity,
        # native compositor backend, broker interface availability,
        # broker readiness and intended destination availability;
        # retain the resolved backend, broker owner and observation source
        # in the resulting runtime-qualified job
        job = configured_preflight(job, bus, dbus.Interface)

    finally:
        # release the initial preflight connection independently of its
        # validation outcome; the actual worker obtains its own connections
        bus.close()

    # ---------------------------------------------------------------
    # select preflight-only reporting or configured frontend execution
    # ---------------------------------------------------------------

    if args.preflight:
        # return the runtime-qualified job without creating a worker,
        # registration intent, placement request or viewer
        result = job

    else:
        # retain the receipt callback argument; obtain fresh session evidence
        # independently rather than infer cleanup from the supplied receipt
        def verify_cleanup(_receipt):
            """independently verify current broker and destination readiness

            Args:
                _receipt: validated private worker cleanup receipt supplied
                    by configured_frontend(); retained for compatibility
                    with the established callback contract

            Returns:
                bool: True if fresh runtime preflight succeeds and the
                    broker owner and observation source remain unchanged;
                    False if either retained session identity differs

            repeat the runtime and destination eligibility checks through
            a newly acquired D-Bus connection;

            do not infer successful cleanup solely from the worker's
            private receipt or its reported continuation eligibility;

            allow validation and communication failures to propagate
            so the frontend cannot authorize continuation using
            incomplete or unavailable evidence
            """
            # acquire a fresh connection specifically for independent
            # cleanup and session verification
            connection = factory()

            try:
                # reconstruct the original base job configuration;
                # omit previously derived runtime observations and
                # optional persistence intent from this fresh preflight;
                # independently recheck current broker readiness and
                # intended destination availability
                fresh = configured_preflight({k: job[k] for k in (
                    'target', 'settings', 'bounds', 'mechanical',
                    'desktop', 'slot', 'x', 'y', 'width', 'height')}, connection, dbus.Interface)

                # require the newly observed broker owner and observation
                # source to match the original runtime-qualified job;
                # successful preflight alone does not authorize continuation
                # in a replacement broker or observation session
                return (fresh['broker_owner'] == job['broker_owner']
                        and fresh['source'] == job['source'])

            finally:
                # release the temporary verification connection regardless
                # of the runtime or session validation outcome
                connection.close()

        # -----------------------------------------------------------
        # execute the configured frontend
        # -----------------------------------------------------------

        try:
            # start and observe the persistent worker through its private
            # mission records;
            # supply independent cleanup verification for the frontend's
            # unsuccessful-registration continuation decision
            result = configured_frontend(job, verify_cleanup=verify_cleanup,
                                         retention=retention)

        # convert frontend failures to the existing unresolved result contract
        # pylint: disable-next=broad-exception-caught
        except Exception as error:
            # classify failures escaping the frontend's own protected
            # workflow, including initialization or cleanup failures;
            # report an unresolved frontend outcome rather than infer
            # successful registration, placement or cleanup
            result = {
                'state': 'unresolved',
                'phase': 'frontend',
                'reason': _failure_code(error),
                'remote_session': 'unverified',
            }

    # ---------------------------------------------------------------
    # publish the command-line result and return its exit status
    # ---------------------------------------------------------------

    # emit the runtime-qualified preflight job or configured frontend
    # outcome as a JSON record with consistently ordered dictionary keys
    print(json.dumps(result, sort_keys=True))

    # successful preflight or completed configured placement returns 0;
    # all other normally reported frontend outcomes return 2;
    # unsuccessful-registration continuation eligibility is conveyed
    # separately through the JSON result rather than this exit status
    return 0 if args.preflight or result['state'] == 'completed' else 2


# -------------------------------------------------------------------
# executable boundary and final restricted failure reporting
# -------------------------------------------------------------------

# execute the command-line dispatcher only when this module is run
# directly; importing the module must not initiate a configured launch
if __name__ == '__main__':

    try:
        # translate the dispatcher's returned integer into the process
        # exit status observed by the invoking program
        sys.exit(main())

    # preserve the executable boundary and fixed failure-code reporting;
    # ordinary imported callers retain their normal exception behavior
    # pylint: disable-next=broad-exception-caught
    except Exception as error:

        # report otherwise unhandled executable failures using the
        # established preflight_failed classification;
        # emit the restricted diagnostic to standard error rather than
        # produce a normal frontend result on standard output;
        # retain the explicit distinction from remote-session verification
        print(json.dumps({
            'state': 'preflight_failed',
            'reason': _failure_code(error),
            'remote_session': 'unverified',
        }), file=sys.stderr)

        # communicate unsuccessful executable completion to the caller
        sys.exit(2)
