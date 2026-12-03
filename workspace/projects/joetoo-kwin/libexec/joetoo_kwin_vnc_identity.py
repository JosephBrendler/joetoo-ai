#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""observe TigerVNC desktop-role and destruction events on local X11/XWayland

joetoo-kwind uses DesktopObserver during managed VNC registration;
the wrapper starts a separate Python process running observe_worker();
that process uses NativeObserver to own an independent libxcb connection

TigerVNC's DesktopWindow::show sends a ClientMessage containing its client
XID (X11 window identifier) to the root window; the implementation uses
that message as desktop-role evidence, rather than inferring the desktop
role from a window title; DestroyNotify supplies window-lifetime evidence

select notification masks on the root and identified client windows;
never select the window manager's exclusive SubstructureRedirect mask;
no application geometry, focus, authentication or keyboard grab is requested;
selection does change this X client's event subscription, not window layout

separate synchronous native XCB operations from the broker's event loop;
use a bounded startup handshake, nonblocking parent pipe reads and bounded
process teardown; the child owns the X connection and emits only readiness
and role/destruction records; joetoo-kwind still correlates those records
with its KWin UUID, process identity and lifecycle observations

this module does not authenticate a remote VNC session, establish an SSH
tunnel, register a managed window or authorize placement; a role event alone
is not proof of window identity, remote authentication or usability
"""
import ctypes as C                  # call native C APIs and model ABI layouts
from ctypes.util import find_library  # locate the libxcb shared library
import os                         # environment, PIDs and pipe descriptors
import json                       # encode/decode newline-framed IPC records
import select                     # wait for descriptor readability
import signal                     # Linux parent-death signal selection
import subprocess                 # spawn, wait for and stop the observer child
import sys                        # Python executable, argv and exit status
import time                       # monotonic startup deadline accounting
import re                         # restrict DISPLAY to local address syntax
import struct                     # decode fixed-width native-endian event data

from joetoo_python import is_exact_int  # require an actual built-in int

# X11 atoms are numeric server-local identifiers for named protocol objects;
# this byte string is the name used by the TigerVNC desktop-role message;
# resolve it on each native connection rather than hard-code its numeric ID
ROLE_ATOM = b'_XWAYLAND_MAY_GRAB_KEYBOARD'

# a left shift, 1 << n, sets bit n of an otherwise zero integer;
# XCB_EVENT_MASK_SUBSTRUCTURE_NOTIFY: bit 19 selects notifications about
# children of the watched window; use on the root to receive the role message;
# unlike bit 20 (SubstructureRedirect), it does not intercept WM requests
SUBSTRUCTURE_NOTIFY = 1 << 19

# XCB_EVENT_MASK_STRUCTURE_NOTIFY: bit 17 selects notifications about the
# watched window itself, including destruction; use on the reported client XID
STRUCTURE_NOTIFY = 1 << 17

# XCB_CW_EVENT_MASK: bit 11 identifies the event-mask attribute in a
# ChangeWindowAttributes request; this selects which attribute is supplied,
# not which events are received; the separate mask value selects the events
CW_EVENT_MASK = 1 << 11


# native XCB ABI layout, not an object-oriented public interface
# pylint: disable-next=too-few-public-methods
class Cookie(C.Structure):
    """represent an XCB request cookie passed or returned by value

    the unsigned C sequence field identifies a request for a later reply
    or checked-error operation; match the xcb cookie ABI, not a Python
    object with application methods; the structure owns no native allocation
    """

    # ctypes.Structure uses the listed field names, native C types, ordering
    # and alignment to construct the memory layout expected by libxcb;
    # do not substitute a Python int or alter the ABI field type
    _fields_ = [('sequence', C.c_uint)]


# native XCB ABI layout, not an object-oriented public interface
# pylint: disable-next=too-few-public-methods
class ScreenIterator(C.Structure):
    """represent xcb_screen_iterator_t returned by libxcb

    data points to the current xcb_screen_t in the connection's setup data;
    rem counts remaining screen records; index is the byte-offset field
    maintained by XCB's iterator functions; the pointer is borrowed, not
    a separately owned allocation to be freed by this Python wrapper
    """

    # preserve pointer width and native signed C int fields in ABI order;
    # xcb_screen_next() updates this structure through a pointer to it
    _fields_ = [('data', C.c_void_p), ('rem', C.c_int), ('index', C.c_int)]


def decode_event(data, atom):
    """interpret the fixed 32-byte prefix of an XCB event

    Args:
        data: bytes containing the event header and payload prefix
        atom: numeric atom ID resolved on this native X connection

    Returns:
        tuple: ('desktop', xid) for a matching enabled synthetic role
            ClientMessage; ('destroyed', xid) for DestroyNotify
        None: an event not recognized as relevant role/lifetime evidence

    Raises:
        ValueError: the supplied byte sequence is not exactly 32 bytes
        RuntimeError: the response type denotes an X11 protocol error

    this function decodes data only; no X connection, window lookup or
    trust decision occurs here; the broker performs identity correlation
    """

    # decode only the fixed wire-event prefix; the native polling wrapper
    # copies these bytes before releasing the allocated XCB event buffer
    if len(data) != 32:
        raise ValueError('Invalid X11 event size')
    # byte 0 contains the response type; its high bit identifies a
    # SendEvent-generated (synthetic) event; mask off that bit to obtain
    # the lower seven-bit protocol event number (0x7f = binary 01111111);
    # response type zero identifies an error, not a usable event
    kind = data[0] & 0x7f
    if kind == 0:
        raise RuntimeError('X11 observer protocol error')
    # X11 ClientMessage has response type 33; 0x80 selects bit 7; accept
    # only the synthetic form with format byte 32 (32-bit data words);
    # the message is a role hint, not authentication or proof of ownership
    if kind == 33 and data[0] & 0x80 and data[1] == 32:
        # bytes 4..7 are the window field, 8..11 the message-type atom,
        # and 12..15 the first 32-bit payload word; '=III' means native
        # byte order with three standard-size unsigned 32-bit integers
        # and no implicit alignment padding; start at byte offset 4;
        # unpack the three values directly into the corresponding names
        xid, message_type, enabled = struct.unpack_from('=III', data, 4)
        # require this connection's role atom, payload value 1 and a
        # nonzero window identifier; ignore other ClientMessage content
        if message_type == atom and enabled == 1 and xid:
            return 'desktop', xid
    # DestroyNotify has response type 17; its event field at offset 4
    # identifies the receiving/parent window, whereas the window field
    # at offset 8 identifies the destroyed window; return the latter;
    # unpack_from() returns a tuple even for one value, hence index [0]
    if kind == 17:
        return 'destroyed', struct.unpack_from('=I', data, 8)[0]
    # unrelated events need not be forwarded to the broker
    return None


class NativeObserver:
    """own a native libxcb connection and decode transaction-local events

    instantiated by observe_worker() in the separate observer process;
    constructor connects, resolves the role atom and installs the initial
    root notification mask before the worker reports readiness;
    select() installs additional watches; drain() copies and frees native
    event allocations; close() disconnects this connection only

    native calls can block while waiting for X server replies; the parent
    uses DesktopObserver to impose startup and teardown bounds rather than
    assuming all calls in this class are nonblocking
    """

    def __init__(self):
        """initialize native API bindings and subscribe to root notifications

        requires a local DISPLAY and loadable libxcb; native setup failures
        propagate to the observer worker; ordinary initialization exceptions
        after connection acquisition trigger close() before being re-raised
        """

        # obtain DISPLAY from this process's inherited environment;
        # the expression accepts :N or unix:N, optionally followed by .S;
        # the digits identify display N and optional screen S;
        # reject host-qualified display addresses;
        # syntax validation does not prove that a usable X server exists
        display = os.environ.get('DISPLAY', '')
        if not re.fullmatch(r'(?:unix)?:[0-9]+(?:\.[0-9]+)?', display):
            raise RuntimeError('A local X11/XWayland DISPLAY is required')
        # resolve the XCB library name, then load its native shared object;
        # CDLL(None) gives access to process-global C symbols, including free;
        # XCB returns allocations that must be released using native free(),
        # not Python object deletion; declare its pointer argument explicitly
        # so ctypes does not interpret a native address as a default C int
        name = ctypes_library()
        self.lib = C.CDLL(name)
        self.libc = C.CDLL(None)
        self.libc.free.argtypes = [C.c_void_p]
        # declare each used XCB function's argument types and return type;
        # Python cannot infer the C ABI from a symbol name; pointer-valued
        # returns need c_void_p to avoid truncation to ctypes' default int;
        # use None for a void result, Cookie and ScreenIterator for structs
        # returned by value; POINTER(T) describes a pointer to a C value;
        # the definitions follow the native xcb.h/xproto.h interfaces
        signatures = {
            # open a connection and fill an output screen-number int
            'xcb_connect': ([C.c_char_p, C.POINTER(C.c_int)], C.c_void_p),
            # query connection error state; zero means no recorded error
            'xcb_connection_has_error': ([C.c_void_p], C.c_int),
            # obtain borrowed setup data and iterate its screen records
            'xcb_get_setup': ([C.c_void_p], C.c_void_p),
            'xcb_setup_roots_iterator': ([C.c_void_p], ScreenIterator),
            'xcb_screen_next': ([C.POINTER(ScreenIterator)], None),
            # send an atom request, then obtain its allocated reply
            'xcb_intern_atom': (
                [C.c_void_p, C.c_uint8, C.c_uint16, C.c_char_p], Cookie),
            'xcb_intern_atom_reply': (
                [C.c_void_p, Cookie, C.POINTER(C.c_void_p)], C.c_void_p),
            # send a checked attribute request and retrieve any error
            'xcb_change_window_attributes_checked': (
                [C.c_void_p, C.c_uint32, C.c_uint32, C.c_void_p], Cookie),
            'xcb_request_check': ([C.c_void_p, Cookie], C.c_void_p),
            # poll an allocated event; NULL means no event returned
            'xcb_poll_for_event': ([C.c_void_p], C.c_void_p),
            # send buffered requests, expose the borrowed connection fd,
            # and disconnect/release the XCB connection respectively
            'xcb_flush': ([C.c_void_p], C.c_int),
            'xcb_get_file_descriptor': ([C.c_void_p], C.c_int),
            'xcb_disconnect': ([C.c_void_p], None),
        }
        # items() yields (name, (argument types, return type)) pairs;
        # nested unpacking assigns all three parts in each iteration;
        # getattr() resolves the corresponding native function dynamically;
        # install argtypes/restype before issuing any of these native calls
        for function, (args, result) in signatures.items():
            method = getattr(self.lib, function)
            method.argtypes = args
            method.restype = result
        # allocate C int storage for XCB's output screen index;
        # encode DISPLAY as bytes for the C char pointer parameter;
        # byref(screen) passes its address so XCB can fill that storage;
        # retain the returned connection pointer as this object's resource
        screen = C.c_int()
        self.connection = self.lib.xcb_connect(
            display.encode(), C.byref(screen))
        try:
            # xcb_connect() can return an error-state connection instead of
            # a Python exception; check it before using the setup data;
            # get_setup() returns borrowed connection-owned memory;
            # roots_iterator() returns a screen iterator structure by value
            self.check()
            iterator = self.lib.xcb_setup_roots_iterator(
                self.lib.xcb_get_setup(self.connection))
            # screen.value extracts the C int filled by xcb_connect();
            # advance from the first screen to the selected zero-based index;
            # byref(iterator) allows xcb_screen_next() to update the struct;
            # '_' denotes the unused loop counter; reject an empty iterator
            for _ in range(screen.value):
                self.lib.xcb_screen_next(C.byref(iterator))
            if not iterator.rem:
                raise RuntimeError('Missing X11 screen')
            # xcb_screen_t begins with the 32-bit root window ID;
            # read that first field directly from the borrowed screen address;
            # .value extracts the number from the ctypes object;
            # the setup memory belongs to XCB, so do not free iterator.data
            root = C.c_uint32.from_address(iterator.data).value
            # send InternAtom with only_if_exists=0, allowing XCB to create
            # the named atom if absent; supply the byte count and name;
            # pass the returned cookie to the synchronous reply function;
            # None is a NULL error-output pointer; reject a NULL reply;
            # this request resolves a name, not a request to grab the keyboard
            reply = self.lib.xcb_intern_atom_reply(
                self.connection,
                self.lib.xcb_intern_atom(
                    self.connection, 0, len(ROLE_ATOM), ROLE_ATOM), None)
            if not reply:
                raise RuntimeError('Cannot query TigerVNC role atom')
            try:
                # xcb_intern_atom_reply_t has the atom field at byte offset 8;
                # read its uint32 value while the reply allocation is valid
                self.atom = C.c_uint32.from_address(reply + 8).value
            finally:
                # release the native reply even if extracting its atom fails
                self.libc.free(reply)
            # subscribe to root child notifications before the worker emits
            # readiness; use only the nonexclusive notification mask
            self.select(root, SUBSTRUCTURE_NOTIFY)
        except Exception:
            # setup did not complete; release the acquired X connection
            # before propagating the original ordinary exception;
            # a bare raise preserves its type and traceback
            self.close()
            raise

    def check(self):
        """raise RuntimeError if XCB reports a connection error

        return None otherwise; this checks recorded native connection state,
        not remote VNC authentication or future X server availability
        """

        # XCB returns a C int status; any nonzero value indicates error
        if self.lib.xcb_connection_has_error(self.connection):
            raise RuntimeError('X11 identity observer disconnected')

    def select(self, xid, mask):
        """set this X client's event subscription on a supplied window

        Args:
            xid: numeric X11 window identifier
            mask: event bits to subscribe to (root or client notifications)

        Returns:
            None on a checked request without a reported error

        Raises:
            RuntimeError: XCB reports a checked-request error

        called by the constructor for the root and by observe_worker()
        for a reported desktop XID; the method does not itself whitelist
        mask values; callers supply only the intended notification masks
        """

        # allocate a 32-bit mask value matching the C value-list element;
        # CW_EVENT_MASK indicates exactly one attribute is supplied;
        # pass the address of its value to ChangeWindowAttributes;
        # the checked form returns a cookie; xcb_request_check() waits
        # for the server to confirm success or return an error allocation
        bits = C.c_uint32(mask)
        error = self.lib.xcb_request_check(
            self.connection,
            self.lib.xcb_change_window_attributes_checked(
                self.connection, xid, CW_EVENT_MASK, C.byref(bits)))
        # NULL means no checked-request error; otherwise free the native
        # error record before reporting failure without exposing its contents
        if error:
            self.libc.free(error)
            raise RuntimeError('X11 identity watch unavailable')
        # flush buffered requests on this connection;
        # the current implementation does not inspect the flush return value
        self.lib.xcb_flush(self.connection)

    def drain(self, limit):
        """collect recognized role/destruction events from the XCB queue

        Args:
            limit: maximum number of native event polls in this invocation

        Returns:
            list of decoded (kind, xid) tuples when a poll returns NULL
            before the budget is exhausted; irrelevant events are omitted

        Raises:
            RuntimeError: a connection/protocol error or exhausted budget
            ValueError: invalid event length reported by decode_event()

        frees each non-NULL native event allocation, including on decode
        failure; a full budget is rejected rather than returning a partial
        batch that could conceal competing identity or destruction events
        """

        # reject a recorded connection error before starting the batch
        self.check()
        # poll for the next native event without waiting for a new one;
        # a NULL pointer ends the batch; count all polled events against
        # the budget, including events that decode_event() later ignores
        events = []
        for _ in range(limit):
            event = self.lib.xcb_poll_for_event(self.connection)
            if not event:
                return events
            try:
                # copy the first 32 bytes from the native event allocation
                # into Python-owned bytes; decode before freeing the pointer
                decoded = decode_event(C.string_at(event, 32), self.atom)
            finally:
                # XCB allocates the event; release it on every decode path
                self.libc.free(event)
            # only recognized tuples are truthy; None denotes an ignored event
            if decoded:
                events.append(decoded)
        # reaching limit without observing an empty queue is insufficient
        # evidence that all relevant events were seen; reject the batch even
        # if the last event happened to empty the queue; do not perform an
        # unbounded drain or return potentially incomplete identity evidence
        raise RuntimeError('X11 identity event budget exhausted')

    def close(self):
        """disconnect this instance's native connection, if present

        returns None; repeated calls are harmless after successful close;
        disconnect releases this X client's server resources and connection
        descriptor; it does not terminate the watched application
        """

        # getattr(..., None) tolerates a partially initialized instance;
        # clear the pointer after disconnect so later calls do not reuse it
        if getattr(self, 'connection', None):
            self.lib.xcb_disconnect(self.connection)
            self.connection = None


def ctypes_library():
    """locate libxcb for ctypes loading without opening an X connection

    Returns:
        str: library name/path reported by ctypes.util.find_library()

    Raises:
        RuntimeError: no library name was found

    used by the VNC launcher preflight and NativeObserver initialization;
    finding a name is not proof that loading or connecting will succeed
    """

    # find_library() uses platform library discovery; pass the library's
    # base name rather than assume a particular installed absolute path
    name = find_library('xcb')
    if not name:
        raise RuntimeError('libxcb is unavailable')
    return name


class DesktopObserver:
    """broker-side owner of a separate, transaction-local XCB observer

    starts this module with --observe and receives newline-delimited JSON
    from the child's stdout pipe; the child runs NativeObserver and may
    block on native replies without performing those calls in the broker;
    the parent bounds initial readiness, uses nonblocking pipe reads and
    retains an explicit process handle for bounded cleanup

    process: Popen handle or None after successful teardown
    buffer: incomplete/unprocessed bytes received from stdout
    queue: decoded role/destruction tuples awaiting the next drain()
    ready: whether the child readiness record has been observed
    limit: configured maximum queued event count
    cleanup: configured wait duration in seconds for each teardown attempt

    this wrapper receives readiness and role/destruction records, not X
    credentials or KWin UUIDs; the broker must still correlate these events
    with its own trusted observation and process/lifecycle evidence
    """
    def __init__(self, bounds):
        """start the child and wait for its initial readiness record

        Args:
            bounds: validated VNC operational settings; startup, polling
                and cleanup durations are in milliseconds; event limit
                is a count, not a duration

        Raises:
            RuntimeError: invalid local DISPLAY, startup deadline expiry
                or invalid/failed observer state; OS, subprocess and JSON
                exceptions can also propagate

        after Popen succeeds, ordinary setup/readiness exceptions attempt
        close() and propagate; cleanup failure is not proof of teardown
        """

        # joetoo-kwind is an OpenRC user service, not a child of the
        # interactive launcher; validate the broker's own DISPLAY before
        # spawning; the child inherits this environment, not the launcher's;
        # this syntax check does not itself verify X server access
        if not re.fullmatch(r'(?:unix)?:[0-9]+(?:\.[0-9]+)?',
                            os.environ.get('DISPLAY', '')):
            raise RuntimeError('Broker requires a local DISPLAY for the '
                               'X11/XWayland identity observer')
        # initialize all parent-side state before acquiring a process;
        # bytes buffer preserves a partial JSON record across pipe reads;
        # list queue holds parsed events separately from the byte framing;
        # readiness is false until the child reports successful setup
        self.process = None
        self.buffer = b''
        self.queue = []
        self.ready = False
        # obtain the count limit and convert the cleanup wait duration
        # from milliseconds to seconds for subprocess.wait()
        self.limit = bounds['vnc_identity_event_limit']
        self.cleanup = bounds['vnc_cleanup_timeout_ms'] / 1000
        # start the current module using the same Python interpreter;
        # argv carries --observe, the broker PID, event count limit and
        # polling interval in milliseconds; no shell interpretation occurs;
        # stdin and stderr go to DEVNULL; stdout is a private binary pipe;
        # close_fds avoids inheriting unrelated broker descriptors;
        # start_new_session creates a separate child session, not a viewer
        # process group; parent-death signalling is installed by the child;
        # keep the process alive across polls; close() owns teardown;
        # a Popen context manager would wait for exit on scope termination
        # pylint: disable-next=consider-using-with
        self.process = subprocess.Popen(
            [sys.executable, __file__, '--observe', str(os.getpid()),
             str(self.limit), str(bounds['vnc_supervisor_poll_interval_ms'])],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, close_fds=True, start_new_session=True)
        # Popen has returned the owned child; include pipe configuration
        # and deadline creation in the startup exception region as well as
        # readiness polling; otherwise an early setup failure can bypass
        # the teardown attempt before the object is returned to its caller
        try:
            # obtain the pipe's integer fd from the Python stdout wrapper;
            # set the read end nonblocking so later broker polling cannot
            # stall waiting for the child to produce more bytes
            os.set_blocking(self.process.stdout.fileno(), False)
            # use a monotonic clock, not wall time, and convert the validated
            # startup bound to seconds; retain one deadline for all reads
            deadline = (time.monotonic()
                        + bounds['vnc_identity_start_timeout_ms'] / 1000)
            while not self.ready:
                # recompute remaining time each iteration; do not grant a
                # new full timeout when data arrives without a ready record
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise RuntimeError(
                        'X11 identity observer startup timed out')
                # wait on the readable pipe only; empty write/exception
                # lists request no other descriptor interests; the fourth
                # argument is the remaining wait in seconds;
                # the returned lists are not inspected here; _read() uses
                # nonblocking I/O and the loop checks the deadline again
                select.select([self.process.stdout], [], [], remaining)
                self._read()
        except Exception:
            # initialization failed after acquiring the child; attempt its
            # ordinary bounded teardown before re-raising;
            # this constructor does not inspect close()'s Boolean result;
            # do not interpret an initialization exception as verified reaping
            self.close()
            raise

    def _read(self):
        """read one nonblocking pipe block and decode complete records

        mutates buffer, ready and queue; returns None when no bytes are
        currently available or after processing available complete records;
        requires an acquired process and stdout pipe

        raises RuntimeError on child exit, pipe EOF, buffer/queue overflow
        or invalid event schema; OS and JSON decoding errors may propagate;
        does not assign managed identity or perform native XCB operations
        """

        # poll() returns None for a running child and an exit status otherwise;
        # treat exit as failure even if the pipe might still contain bytes
        if self.process.poll() is not None:
            raise RuntimeError('X11 identity observer exited')
        try:
            # read up to 65536 bytes directly from the nonblocking fd;
            # bypass the file object's buffered read methods; a pipe read
            # need not align with the JSON record boundaries
            block = os.read(self.process.stdout.fileno(), 65536)
        except BlockingIOError:
            # EAGAIN/no data yet is a normal polling condition, not EOF
            return
        # an empty successful read is EOF rather than temporary absence;
        # the observer can no longer supply the required event history
        if not block:
            raise RuntimeError('X11 identity observer pipe closed')
        # append received bytes to the saved fragment; bound total pending
        # bytes before parsing, even if this block includes complete records
        self.buffer += block
        if len(self.buffer) > 65536:
            raise RuntimeError('X11 identity observer output overflow')
        # the child prints one JSON value per newline; split only at the
        # first delimiter each time; the second piece remains in buffer
        # for the next record or later read; json.loads accepts bytes
        while b'\n' in self.buffer:
            line, self.buffer = self.buffer.split(b'\n', 1)
            message = json.loads(line)
            # recognize the startup record using Python dictionary equality;
            # mark readiness without placing a control record in the queue;
            # continue decoding any event records in the same byte block
            if message == {'ready': True}:
                self.ready = True
                continue
            # event JSON must decode to a two-element list [kind, xid];
            # ordered 'or' guards reject the wrong structure before indexing;
            # only desktop/destroyed kinds are recognized; is_exact_int()
            # excludes bool and int subclasses; require a positive unsigned
            # 32-bit XID (0xffffffff is 4294967295); zero is not a window ID
            if (not isinstance(message, list) or len(message) != 2
                    or message[0] not in ('desktop', 'destroyed')
                    or not is_exact_int(message[1])
                    or not 0 < message[1] <= 0xffffffff):
                raise RuntimeError('Invalid X11 identity event')
            # convert the JSON list to the common (kind, xid) tuple contract;
            # reject an over-limit queue instead of dropping older events
            # that could be needed to detect competing or destroyed windows
            self.queue.append(tuple(message))
            if len(self.queue) > self.limit:
                raise RuntimeError('X11 identity event budget exhausted')

    # retain both argument names for the common observation interface;
    # the native child, not this wrapper, selects the actual event mask
    # pylint: disable-next=unused-argument
    def select(self, xid, mask):
        """accept the common observer interface without issuing an X request

        Args:
            xid: client window identifier (unused by this wrapper)
            mask: requested notification mask (unused by this wrapper)

        Returns:
            None; no native subscription or process state change here
        """

        # observe_worker() already installs StructureNotify on each desktop
        # XID before emitting its role record; joetoo-kwind can retain the
        # common select(xid, mask) call without a second request or IPC round
        # trip; preserve the interface argument names and deliberate no-op
        return None

    def drain(self, limit):
        """return the current batch of decoded observer events

        Args:
            limit: maximum count the caller accepts in this batch

        Returns:
            list of (kind, xid) tuples in received order

        Raises:
            RuntimeError: event limit exceeded or observer failure;
                read/JSON errors from _read() may also propagate

        consumes the current queue; an excessive batch is rejected, not
        truncated or returned as partial evidence
        """

        # collect one additional nonblocking read before handing off events
        self._read()
        # bind result to the existing list, then replace self.queue with a
        # new empty list; do not clear the old list in place, because that
        # would also empty result; ownership of the batch transfers to the
        # caller only on a successful return; enforce its separate limit
        result = self.queue
        self.queue = []
        if len(result) > limit:
            raise RuntimeError('X11 identity event budget exhausted')
        return result

    def close(self):
        """stop and reap the owned observer process and release its pipe

        Returns:
            True: no child handle remains after the normal teardown path
            False: process signal/wait failed; retain the handle for retry

        waits up to the configured cleanup duration after terminate(),
        then again after kill() if needed; does not signal the viewer,
        SSH master, broker or an unrelated process group;
        stdout.close() is outside the guarded signal/wait block and may
        raise rather than produce a Boolean result
        """

        # None represents an already released child; otherwise operate only
        # on the Popen handle acquired by this observer instance
        if self.process is not None:
            try:
                # poll distinguishes a live child from one already exited;
                # signal only a live child, using its Popen process handle
                if self.process.poll() is None:
                    # on Linux terminate sends SIGTERM; wait for the child
                    # to exit and collect its status within the cleanup bound;
                    # if the first wait times out, kill sends SIGKILL and
                    # a second bounded wait attempts to confirm actual exit
                    self.process.terminate()
                    try:
                        self.process.wait(timeout=self.cleanup)
                    except subprocess.TimeoutExpired:
                        self.process.kill()
                        self.process.wait(timeout=self.cleanup)
                else:
                    # already exited; collect its status without signalling
                    self.process.wait()
            except (OSError, subprocess.SubprocessError):
                # signal/wait failure is not proof of teardown; return False
                # with the handle intact for a later bounded retry;
                # the broker must not grant registration on uncertain cleanup
                return False
            # release the parent pipe wrapper only after process teardown;
            # clear the owned handle only after close returns successfully;
            # a subsequent close() sees None and returns True without work
            self.process.stdout.close()
            self.process = None
        return True


def observe_worker(parent, limit, poll_ms):
    """run the child-side native observer and emit newline-framed JSON

    Args:
        parent: expected broker parent process ID
        limit: maximum native event polls in one drain() call
        poll_ms: descriptor polling interval in milliseconds

    runs until an exception, signal or process exit; readiness is emitted
    only after NativeObserver construction; then emits [kind, xid] arrays;
    owns an independent X connection, not the observed viewer or SSH master;
    normal Python unwinding disconnects the connection in finally
    """

    # the observer belongs to the broker, unlike the detached VNC viewer
    # supervisor; load process-global C symbols to invoke Linux prctl();
    # operation 1 is PR_SET_PDEATHSIG, which requests SIGTERM when the
    # creating parent thread terminates; remaining argument slots are zero;
    # check the actual parent PID after installing the signal because the
    # expected parent could have exited before installation; fail if prctl
    # returns nonzero or the parent changed; this is lifetime coupling,
    # not caller authentication; default signal termination may bypass
    # Python finally, but process exit closes its native descriptors
    libc = C.CDLL(None)
    if libc.prctl(1, signal.SIGTERM, 0, 0, 0) != 0 or os.getppid() != parent:
        raise RuntimeError('Cannot bind X11 observer lifetime')
    # construct the connection and initial root subscription before sending
    # readiness; the constructor cleans up ordinary setup exceptions
    observer = NativeObserver()
    try:
        # json.dumps creates a JSON object string; print adds the newline;
        # flush=True delivers the handshake promptly through the stdout pipe
        # rather than waiting for Python's output buffer to fill
        print(json.dumps({'ready': True}), flush=True)
        # obtain the XCB connection's borrowed socket descriptor for polling;
        # the connection owns it; do not separately close this descriptor
        descriptor = observer.lib.xcb_get_file_descriptor(observer.connection)
        # drain bounded native batches; unpack each tuple into kind and xid;
        # only desktop/destruction evidence is forwarded, not raw X messages
        while True:
            for kind, xid in observer.drain(limit):
                # subscribe to client structure notifications before emitting
                # a desktop-role record, so the broker can track destruction;
                # destruction records themselves require no new subscription;
                # checked selection failure propagates instead of publishing
                # a role event whose watch could not be installed
                if kind == 'desktop':
                    observer.select(xid, STRUCTURE_NOTIFY)
                # encode an array in the same order expected by _read();
                # terminate with a newline and flush each event promptly
                print(json.dumps([kind, xid]), flush=True)
            # wait for socket readability or the configured poll interval;
            # select takes seconds, hence divide poll_ms by 1000;
            # ignore the returned lists and recheck the native event queue
            # on the next iteration, including events already buffered by XCB
            select.select([descriptor], [], [], poll_ms / 1000)
    finally:
        # release this XCB connection on ordinary loop unwinding;
        # do not signal or manipulate observed application windows
        observer.close()


# importing this module exposes its classes/helpers without starting a child;
# direct execution is the private child entry point used by DesktopObserver;
# sys.argv[0] is the script path; [1:2] selects at most one option without
# indexing an absent element; the expected option is exactly --observe
if __name__ == '__main__':
    try:
        if sys.argv[1:2] != ['--observe']:
            raise ValueError('Observer is broker-only')
        # parse the next three positional strings as integer parent PID,
        # event limit and polling milliseconds; values originate in the
        # broker-side wrapper, which receives validated VNC settings;
        # this entry point itself does not check argument count or ranges
        observe_worker(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    except (OSError, RuntimeError, ValueError, BrokenPipeError):
        # report recognized failures as exit status 1 without printing
        # exception details into the JSON protocol stream; BrokenPipeError
        # is an OSError subclass; other exceptions are not caught here;
        # the broker treats child exit/pipe EOF as loss of observer evidence
        sys.exit(1)
