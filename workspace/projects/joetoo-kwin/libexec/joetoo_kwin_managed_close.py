#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# keep the broker-owned close state machine cohesive for version 1;
# authentication, native dispatch, deadlines and uncertain cleanup interact
# expanded maintainer documentation exceeds 1000 lines;
# this is intentional, to ensure readability, even for a novice;
# version 2 may evaluate narrower interfaces without splitting safety guards
# pylint: disable=too-many-lines

"""coordinate authenticated broker-owned managed-window close transactions

the broker authenticates the caller and pins org.kde.KWin's unique D-Bus
connection owner; the native close adapter must resolve to that same owner
before its inspection or close results are trusted
legacy observations establish continuity, not proof of native closure

a confirmed single-window close requests graceful native window closure;
verified success updates registry presence but retains the record and slot

a confirmed bulk sweep progressively retires registrations for windows
verified closed or already missing; failed and uncertain targets remain
reserved rather than being treated as successfully closed

this module does not force-kill application processes, rearrange windows
or release reservations without the required native and registry evidence
"""

from collections import OrderedDict
from copy import deepcopy
import json
import os
import re
import select
import sys
import time
import uuid

from joetoo_python import is_exact_int  # shared strict numerical type validation

# D-Bus identity of the native KWin close adapter;
# SERVICE is the well-known bus name, PATH is its object path
SERVICE = 'org.joetoo.KWinCloseNative'
PATH = '/org/joetoo/KWinCloseNative'

# Protocol validation bounds, not operator-adjustable timing settings.
# Preserve the small request/native-message limit. Aggregate broker reports
# include one entry per target or exclusion; allow ample space for a complete
# 512-record recoverable arrangement, including terminal result diagnostics.
CLOSE_MESSAGE_MAX_CHARS = 8192
CLOSE_REPORT_MAX_CHARS = 1024 * 1024

# built-in close-operation time budgets, in milliseconds;
# effective configuration may override these before validation
DEFAULTS = {
    'managed_close_timeout_ms': 15000,
    'managed_close_total_timeout_ms': 300000,
    'managed_close_prepare_timeout_ms': 300000,
    'managed_close_x11_grab_ms': 100,
    'managed_close_poll_ms': 100,
    'managed_close_dbus_timeout_ms': 3000,
}

# inclusive minimum and maximum values accepted by settings();
# these validation limits are not ordinary configuration defaults
BOUNDS = {
    'managed_close_timeout_ms': (100, 120000),
    'managed_close_total_timeout_ms': (100, 600000),
    'managed_close_prepare_timeout_ms': (1000, 600000),
    'managed_close_x11_grab_ms': (10, 500),
    'managed_close_poll_ms': (10, 1000),
    'managed_close_dbus_timeout_ms': (100, 10000),
}

# cleanup_uncertain keeps the close transaction active and prevents
# conflicting operations because native helper ownership is unresolved;
# current() rejects ordinary callbacks in this state
ACTIVE = frozenset((
    'authenticating',
    'preparing',
    'prepared',
    'running',
    'cleanup_uncertain',
))



def settings(values=None):
    """construct and validate the effective managed-close timing settings

    Args:
        values: optional mapping of setting names to integer millisecond
            values or canonical positive decimal strings; omitted settings
            retain their built-in defaults

    Returns:
        a new dictionary containing all six validated timing settings;
        the module's DEFAULTS dictionary remains unchanged

    Raises:
        ValueError: unknown setting, boolean, invalid numeric value,
            out-of-range timeout, or total timeout shorter than the
            per-window timeout

    all settings use milliseconds; strings must contain 1 to 7 ASCII
    decimal digits, begin with 1-9, and contain no leading zeros
    only exact Python integers are accepted after string conversion;
    accepting a timing budget does not authorize a managed close
    """
    # copy the built-in defaults rather than modifying the shared dictionary;
    # callers may override selected values without affecting later requests
    result = dict(DEFAULTS)

    # apply each supplied name/value pair; omitted settings keep their defaults
    # the current `or {}` also treats any falsey input as empty overrides
    for key, value in (values or {}).items():
        # reject unsupported names; reject bool explicitly because Python
        # treats bool as a subclass of int (True == 1 and False == 0)
        if key not in DEFAULTS or isinstance(value, bool):
            raise ValueError('invalid managed close settings')

        # permit canonical positive decimal strings from Bash configuration;
        # the regular expression excludes signs, whitespace and leading zeros
        if isinstance(value, str) and re.fullmatch(r'[1-9][0-9]{0,6}', value):
            value = int(value)

        # reject floats, bools, int subclasses and malformed strings;
        # BOUNDS[key] supplies the inclusive minimum and maximum
        if not is_exact_int(value) or not BOUNDS[key][0] <= value <= BOUNDS[key][1]:
            raise ValueError('invalid managed close setting: ' + key)

        # replace only this setting in the independent result dictionary
        result[key] = value

    # the complete transaction must allow at least one full per-window budget;
    # reject otherwise valid individual values if this relationship fails
    if result['managed_close_total_timeout_ms'] < result['managed_close_timeout_ms']:
        raise ValueError('managed close total timeout precedes per-window timeout')

    return result


def payload(text, *, max_chars=CLOSE_MESSAGE_MAX_CHARS):
    """decode a bounded JSON message while rejecting duplicate object keys

    Args:
        text: JSON document supplied as a Python string
        max_chars: character bound; the default applies to close requests,
            settings and individual native replies. Only the authenticated
            broker's aggregate frontend reports use the larger bound.

    Returns:
        decoded Python value; JSON objects become dictionaries, arrays
        become lists, and scalar values retain their corresponding types;
        callers must independently validate the expected message schema

    Raises:
        ValueError: input is not a string, exceeds the character limit,
            contains duplicate object keys, or has invalid JSON syntax
            (JSONDecodeError is a subclass of ValueError)

    duplicate-key rejection applies to every JSON object, including
    objects nested within other objects or arrays
    """

    def unique(pairs):
        """build one JSON object while rejecting duplicate member names

        Args:
            pairs: ordered sequence of (key, value) pairs for one object;
                keys are strings and values have already been decoded

        Returns:
            dictionary containing each distinct key and decoded value

        Raises:
            ValueError: the same key occurs more than once in this object

        json.loads() calls this function through object_pairs_hook;
        each JSON object is supplied as a sequence of pairs rather than
        an already constructed dictionary, preserving duplicate names
        long enough for the application to detect them
        """
        obj = {}

        # process one JSON object's members in their original order;
        # ordinary dictionary decoding would overwrite an earlier value
        # when the same member name occurs again
        for k, v in pairs:
            if k in obj:
                raise ValueError('duplicate field')
            obj[k] = v

        return obj

    # reject non-string input before measuring length;
    # Python's `or` short-circuits, avoiding len() on invalid input
    # the limit counts Python string characters, not encoded UTF-8 bytes
    if not isinstance(text, str) or len(text) > max_chars:
        raise ValueError('invalid close payload')

    # decode JSON and invoke unique() for every encountered object;
    # this rejects duplicate keys but does not validate message fields
    return json.loads(text, object_pairs_hook=unique)


# version 2: evaluate decomposing this state machine into smaller cooperating
# units; preserve authenticated ownership, transaction ordering and fail-closed
# outcomes, especially when native helper cleanup remains uncertain
class CloseRuntime:  # pylint: disable=too-many-public-methods
    """coordinate one active broker-owned managed-close transaction

    the broker supplies registry state, D-Bus access and window observations;
    this class authenticates close preparation, validates confirmed close
    requests, dispatches native close operations and retains bounded history

    only one close transaction may remain active at a time; asynchronous
    callbacks capture the originating job and recheck its identity and state
    before acting, preventing stale responses from advancing another job

    uncertain native cleanup retains the active reservation and blocks
    further close dispatch; it is not treated as verified closure
    """


    def __init__(self, broker, glib, dbus_module, clock=time.monotonic):
        """initialize dependencies and state for broker-owned close operations

        Args:
            broker: joetoo-kwind broker providing registry, window
                observations, transaction conflict guards and D-Bus access
            glib: GLib interface for asynchronous timers and callbacks
            dbus_module: Python D-Bus module for interfaces and exceptions
            clock: callable returning monotonic seconds; defaults to
                time.monotonic and may be replaced for deterministic tests

        this constructor initializes state but does not start a close job,
        open a D-Bus connection or register a signal watcher
        """
        # retain injected dependencies; tests can substitute isolated
        # broker, GLib, D-Bus and clock implementations
        self.b = broker
        self.glib = glib
        self.dbus = dbus_module
        self.clock = clock

        # job references the latest close transaction, initially absent;
        # its state determines whether it still owns an active reservation
        # history retains ordered job receipts for later status queries;
        # remember() prunes history without evicting an active reservation
        self.job = None
        self.history = OrderedDict()

        # prepare() lazily registers one D-Bus NameOwnerChanged watcher;
        # reuse it across jobs to detect replacement of authenticated owners
        self._owner_watch = None

    def busy(self):
        """report ownership of an active or cleanup-uncertain close job"""
        return self.job is not None and self.job['state'] in ACTIVE


    # access to the broker's private state is intentional; CloseRuntime
    # must coordinate with existing launch, placement and registry operations
    # version 2 may replace this coupling with an explicit internal interface
    def other_busy(self):
        """report whether another broker operation prevents close admission

        Returns:
            True if an existing registry request, layout, authentication,
            placement or correlation transaction conflicts with closing;
            False if none of these specific conflict guards is active

        busy() checks whether this CloseRuntime already owns a close job;
        other_busy() checks for conflicting operations owned elsewhere
        in the broker; the distinction lets an active close continue
        without treating its own reservation as a conflicting operation

        this is not a pure read; the first two broker calls may advance
        or expire existing operations before their states are examined

        a False result means these conflicts were not detected;
        it does not establish window ownership or authorize native closure
        """
        # the checks intentionally use internal broker state;
        # keep the protected-access suppression limited to this method
        # pylint: disable=protected-access
        b = self.b

        # expire abandoned private launch correlations and advance placement;
        # these operations may change state before close eligibility is tested
        b._expire_managed_correlation()
        b._advance_placement()

        # each or-condition represents an independent reason to defer close;
        # Python stops evaluating when the first true condition is found
        # bool() converts the result to an explicit True or False
        return bool(
            # an active registry request may still be registering or
            # modifying managed-window ownership
            b.registry._active_request_id

            # an initial layout cohort may still be active;
            # this helper also expires invalid or timed-out cohorts
            or b._initial_layout_active()

            # SDL/FreeRDP caller authentication is not yet resolved
            or b._sdl_pending_auth

            # a broker placement request is still pending, running or
            # awaiting verification of its final observed geometry
            or (b.request and b.request['state'] in ('PENDING', 'RUNNING', 'VERIFYING'))

            # SDL placement is not terminal, or its resource cleanup
            # remains uncertain even after reaching a terminal state
            or (b._sdl_placement and (
                not b._sdl_placement.get('terminal')
                or b._sdl_placement.get('cleanup_uncertain')
            ))

            # a managed launch is still awaiting correlation, or
            # its window-observer cleanup remains unresolved
            or (b._managed_correlation and (
                b._managed_correlation.get('state') == 'PENDING'
                or b._managed_correlation.get('observer_cleanup_uncertain')
            ))

            # an independent diagnostic correlation probe is still pending;
            # its deadline determines whether it remains a conflict
            # a missing deadline defaults to infinity, not immediate expiry
            or (b.correlation and b.correlation.get('state') == 'PENDING' and
                time.monotonic() < b.correlation.get('deadline', float('inf')))
        )
        # pylint: enable=protected-access

    def synchronized(self, j):
        """require matching observer source, adequate revision and idle broker

        this is a precondition for querying the native effect, not independent
        proof of a live window or a completed close
        """
        return bool(self.b.observation_synced and self.b.observation_source == j['source'] and
                    self.b.observation_revision >= j['revision'] and not self.other_busy())

    def report(self, j):
        """serialize a bounded, redacted managed-close transaction report

        Args:
            j: current or historical close job dictionary containing
                transaction state, the original registry snapshot, targets
                and excluded registrations

        Returns:
            JSON string containing protocol, request ID, transaction state,
            reason, selected target fields, exclusions and retention flags

        only explicitly selected target fields are published; internal
        credentials, D-Bus identities, native claim tokens and recipes
        are not included in the serialized target records

        registration_retained and reservations_retained use the same
        snapshot-based calculation; they do not independently establish
        that a window remains open or that a close succeeded

        this method constructs a report without advancing the transaction,
        dispatching native operations or modifying registry ownership
        """
        # collect managed IDs marked as retired by the transaction;
        # the set comprehension excludes targets without retired=True
        # and removes duplicate IDs if any occur
        retired = {t['managed_id'] for t in j['targets'] if t.get('retired') is True}

        # both scopes retain reservations only for snapshot records that
        # have not been verified and retired by this transaction
        retained = any(record.managed_id not in retired for record in j['records'])

        # publish only these selected fields from each target dictionary;
        # helper diagnostics are validated before insertion by native_result()
        # the allowlist excludes internal native tokens and credentials
        target_fields = ('managed_id', 'window_uuid', 'request_id', 'desktop', 'slot',
                         'backend', 'state', 'action', 'retired', 'reason',
                         'helper_exit_code', 'helper_exit_status', 'helper_receipt_ok')

        # build the external JSON response without exposing the full job;
        # dictionary comprehension selects allowed fields for each target
        # deepcopy() copies internally constructed exclusion entries;
        # unlike target_fields, it does not perform field-level filtering
        return json.dumps({
                'protocol': 1,
                'request_id': j['id'],
                'state': j['state'],
                'reason': j.get('reason', ''),
                'targets': [{k: v for k, v in t.items() if k in target_fields} for t in
                    j['targets']],
                'excluded': deepcopy(j['excluded']),
                # both flags currently express the same retention calculation
                'registration_retained': retained,
                'reservations_retained': retained,
                # report only the stored terminal classification or fallback
                'self_terminal': j.get('self_terminal', 'unknown'),
        }, sort_keys=True)


    def remember(self, j):
        """retain a close job in bounded, insertion-ordered history

        Args:
            j: current close job dictionary containing its request ID,
                state, results and any retained identity resources

        history stores a reference to the job, not an independent snapshot;
        later changes to that dictionary remain visible through history

        older entries are evicted when the registry's history limit is
        exceeded; an active close reservation must not be evicted
        """
        # index this job by its request ID; OrderedDict preserves insertion
        # order so the oldest retained entry can be selected for eviction
        self.history[j['id']] = j

        # use the registry's configured history limit, with a minimum of one;
        # accessing this broker-private policy is intentional
        # pylint: disable-next=protected-access
        while len(self.history) > max(1, self.b.registry._completed_limit):
            # iter() visits dictionary keys in insertion order;
            # next() therefore selects the oldest retained request ID
            first = next(iter(self.history))

            # an active or cleanup-uncertain job still owns its reservation;
            # stop pruning rather than releasing that job's identities
            if self.history[first] is self.job and self.busy():
                break

            # remove the oldest entry and close its remaining identity
            # resources; this does not terminate managed applications
            old = self.history.pop(first)
            self.release(old)

    @staticmethod
    def release(j):
        """release identity resources held by a close job

        Args:
            j: close job dictionary that may retain authenticated caller,
                KWin owner or optional terminal identity objects

        remove and close each stored identity; absent entries are skipped
        this does not terminate application processes, retire registry
        records or release managed-window placement reservations
        """
        # staticmethod receives the job directly, without a CloseRuntime self;
        # pop() removes each identity before close(), preventing a later
        # release call from attempting to close the same stored identity
        for key in ('caller', 'kwin', 'terminal_identity'):
            identity = j.pop(key, None)
            if identity is not None:
                identity.close()

    def finish(self, j, state, reason):
        """record a close-job outcome and deliver any pending reply

        Args:
            j: job dictionary to finish; must be the current job
            state: resulting transaction state
            reason: diagnostic classification explaining the outcome

        ignore jobs that are no longer current or whose state is not ACTIVE;
        queued targets are marked skipped, while uncertain native work
        is marked unresolved rather than treated as verified closure

        ordinary outcomes release identity resources; cleanup_uncertain
        retains them and keeps the close transaction active

        retain the result in history and consume any outstanding reply
        callback; the reply receives a redacted report, not the full job
        """
        # current() excludes obsolete, terminal and cleanup-uncertain jobs.
        # A failure reason is not new proof that unresolved native work ended.
        if not self.current(j):
            return

        # update the shared job dictionary; both history and asynchronous
        # callbacks may hold references to this same object
        j['state'], j['reason'] = state, reason

        # classify work that did not reach a verified terminal outcome;
        # a queued target was never dispatched, while an uncertain
        # in-flight native operation must not be reported as closed
        for target in j['targets']:
            if target['state'] == 'queued':
                target['state'] = 'skipped'
            elif state == 'cleanup_uncertain' and target['state'] in ('claiming', 'waiting',
                'checking_absence'):
                target['state'] = 'unresolved'

        # release identity resources for ordinary completed outcomes;
        # preserve them when native cleanup or ownership remains uncertain
        if state != 'cleanup_uncertain':
            self.release(j)

        # retain the outcome for later ManagedCloseStatus queries;
        # remember() also prunes older history entries where permitted
        self.remember(j)

        # pop() consumes the pending callback so subsequent attempts
        # do not deliver the same reply again; report() publishes only
        # selected transaction fields
        callback = j.pop('reply', None)
        if callback:
            callback(self.report(j))


    def current(self, j):
        """accept callbacks only for the current actionable close job

        Args:
            j: close job dictionary captured by the callback

        Returns:
            True only when j is the current job object and its state
            permits further processing

        cleanup_uncertain remains busy() to prevent conflicting operations,
        but is excluded here to prevent further native dispatch or
        advancement after cleanup ownership becomes uncertain
        """
        return j is self.job and j['state'] in ACTIVE and j['state'] != 'cleanup_uncertain'


    def adapter(self, j, method, args, done, fail=None):
        """invoke one asynchronous method on the pinned native KWin adapter

        Args:
            j: close job dictionary containing the authenticated KWin owner,
                current target index, phase and timeout settings
            method: native adapter method name selected by an internal caller
            args: positional arguments passed to the native D-Bus method
            done: callback receiving the decoded native response dictionary
            fail: optional no-argument failure callback; when absent,
                finish the job as failed with native_evidence_unavailable

        address the previously authenticated unique KWin bus owner rather
        than resolving a well-known name that could change ownership

        a response is usable only while the originating job, target index,
        phase, pinned owner and synchronized observations remain valid

        decoding verifies bounded JSON with unique object keys and requires
        a dictionary; done() must still validate the method-specific fields
        before treating the response as proof of a native effect

        late replies for obsolete jobs or phases are ignored
        """
        # capture the target index and phase at the time of dispatch;
        # asynchronous responses must not act on later transaction work
        step, phase = j["index"], j["state"]

        def applicable():
            """require the original job, target index and phase to remain valid"""
            return self.current(j) and j["index"] == step and j["state"] == phase

        def received(raw):
            """validate an asynchronous native reply before delivering it"""
            # reject stale callbacks before examining native response data
            if not applicable():
                return

            try:
                # require the pinned KWin owner to remain live;
                # observations must be synchronized with the expected source and revision,
                # and no conflicting broker operation may be active
                if not j['kwin'].alive() or not self.synchronized(j):
                    raise ValueError('source lost')

                # decode bounded JSON without duplicate object keys;
                # each native method's callback validates its own schema
                answer = payload(str(raw))
                if not isinstance(answer, dict):
                    raise ValueError('invalid adapter reply')

                # deliver the decoded response to the method-specific handler
                done(answer)

            # source checks, JSON decoding and the method-specific handler may raise;
            # route these failures through the supplied or default failure callback,
            # never treating an exception as proof of successful native completion
            # pylint: disable-next=broad-exception-caught
            except Exception:
                # The handler may already have advanced or fenced the job.
                # Never apply an earlier phase's failure path in that case.
                if applicable():
                    (fail or (lambda: self.finish(
                        j, 'failed', 'native_evidence_unavailable')))()

        try:
            # obtain the native object using the previously pinned unique
            # D-Bus owner; do not resolve a replacement well-known owner
            # reuse the broker's validated local Unix session bus
            # pylint: disable-next=protected-access
            proxy = self.b._sdl_bus_connection().get_object(j['kwin_name'], PATH, introspect=False)

            # choose the native method and pass its positional arguments;
            # D-Bus delivers success or failure through asynchronous callbacks
            getattr(self.dbus.Interface(proxy, SERVICE), method)(
                *args,
                reply_handler=received,

                # ignore an error reply if another job, target or phase
                # has replaced the operation that originally issued this RPC
                error_handler=lambda *unused: (
                    (fail or (lambda: self.finish(
                        j, 'failed', 'native_evidence_unavailable'
                    )))() if applicable() else None
                ),

                # configuration is in milliseconds; D-Bus accepts seconds
                timeout=j['bounds']['managed_close_dbus_timeout_ms'] / 1000,
            )

        # proxy creation or asynchronous dispatch may raise before a reply;
        # invoke failure handling only if the original job, index and phase
        # are still current
        # pylint: disable-next=broad-exception-caught
        except Exception:
            if applicable():
                (fail or (lambda: self.finish(j, 'failed', 'native_evidence_unavailable')))()

    # The essential mental model is this: prepare() creates one job (j), then
    # launches a chain of D-Bus requests. Each successful callback authenticates
    # another part of the chain and schedules the next request. Only after both
    # the caller and KWin/native adapter have been authenticated does inspect_next(j) begin
    # pylint: disable-next=too-many-locals,too-many-statements
    def prepare(self, text, sender, reply, error):
        """validate a close request and prepare an authenticated target preview

        Args:
            text: bounded JSON request specifying protocol, scope,
                managed_id, settings and optional terminal information
            sender: D-Bus unique name supplied by the broker; process
                credentials must still be authenticated
            reply: asynchronous D-Bus success callback for the preview
            error: asynchronous D-Bus rejection callback

        validate the request and broker admission conditions, capture a
        fixed snapshot of candidate registry records, and begin authenticating
        the caller and the pinned KWin/native adapter owner

        authenticated native inspection later determines which candidate
        records become close targets and which are excluded

        preparation does not close windows or retire registrations;
        asynchronous callbacks and deadlines govern subsequent phases

        version 2: consider extracting callback and authentication stages
        while preserving serial ownership and fail-closed transitions
        """
        # keep identity helper lazy: standalone --defaults/--settings have no
        # authentication dependency
        from joetoo_kwin_rdp_launch import CallerIdentity  # pylint: disable=import-outside-toplevel
        j = None
        try:
            data = payload(text)
            # reject extra JSON fields, unsupported versions, noncanonical
            # managed IDs, and requests overlapping other broker operations
            # accept only both documented object shapes; protocol must be
            # exactly an integer, not JSON true/false (bool is an int subclass)
            if (
                set(data) not in (
                    {'protocol', 'scope', 'managed_id', 'settings'},
                    {'protocol', 'scope', 'managed_id', 'settings', 'terminal'},
                )
                or not is_exact_int(data['protocol'])
                or data['protocol'] != 1
            ):
                raise ValueError('schema')
            if (data['scope'] not in ('one', 'all') or not isinstance(sender, str)
                    or not sender.startswith(':')):
                raise ValueError('scope')
            if (
                data['scope'] == 'one'
                and (not isinstance(data['managed_id'], str)
                     or not re.fullmatch(r'win-[0-9]{3,}', data['managed_id']))
            ) or (data['scope'] == 'all' and data['managed_id'] != ''):
                raise ValueError('managed ID')
            limits = settings(data['settings'])
            if self.busy() or self.other_busy() or not self.b.observation_synced:
                raise ValueError('busy or unsynchronized')
            records = list(self.b.registry.managed_windows.values())
            # build the ordered snapshot once; later registration cannot add
            # another target to a confirmed all-scope sweep
            if data['scope'] == 'one':
                records = [r for r in records if r.managed_id == data['managed_id']]
                if not records:
                    raise ValueError('unknown managed ID')
            records.sort(key=lambda r: (r.recipe.get('desktop', 0), r.recipe.get('slot', 0),
                r.managed_id))
            # Managed slots already bound this finite snapshot; no post-prepare
            # registration can enter it. Missing/uncertain records stay reserved.
            j = {
                    'id': uuid.uuid4().hex,
                    'scope': data['scope'],
                    'state': 'authenticating',
                    'sender': sender,
                    'targets': [],
                    'excluded': [],
                    'records': deepcopy(records),
                    'terminal_hint': data.get('terminal', {}),
                    'index': 0,
                    'source': self.b.observation_source,
                    'revision': self.b.observation_revision,
                    'bounds': limits,
                    'reply': reply,
                    'deadline': self.clock() + limits['managed_close_prepare_timeout_ms'] / 1000,
            }
            self.job = j
            # Preserve the broker's non-root local-bus validation gate.
            # pylint: disable-next=protected-access
            bus = self.b._sdl_bus_connection()
            if not getattr(self, '_owner_watch', None):
                # watch name-owner changes so a replaced KWin/adapter owner
                # invalidates the proof chain rather than authorizing another
                self._owner_watch = bus.add_signal_receiver(self.owner_changed,
                    signal_name='NameOwnerChanged',
                    dbus_interface='org.freedesktop.DBus', bus_name='org.freedesktop.DBus',
                    path='/org/freedesktop/DBus')
            daemon = self.dbus.Interface(bus.get_object(
                'org.freedesktop.DBus', '/org/freedesktop/DBus', introspect=False),
                    'org.freedesktop.DBus')
        # Admission spans JSON, registry and D-Bus setup; refuse any incomplete preparation.
        # pylint: disable-next=broad-exception-caught
        except Exception:
            if j is not None and self.job is j:
                j.pop('reply', None)
                self.finish(j, 'failed', 'authentication_or_source_unavailable')
            return error(self.dbus.DBusException('Managed close unavailable or invalid request',
                name='org.joetoo.KWinBridge.CloseRejected'))

        def fail(*_unused):
            # unify callback failures into a fixed, non-sensitive rejection
            self.finish(j, 'failed', 'authentication_or_source_unavailable')

        def guarded(callback):
            # wrap D-Bus callbacks; ignore stale jobs and convert exceptions
            # into failure without escaping into the GLib main loop
            def received(*args):
                if not self.current(j):
                    return
                try:
                    callback(*args)
                # An unexpected asynchronous callback error must fail its current job.
                # pylint: disable-next=broad-exception-caught
                except Exception:
                    fail()
            return received

        def identity(credentials, key, next_step):  # pylint: disable=inconsistent-return-statements
            # credentials become an owned CallerIdentity, used for later
            # liveness and process-start checks; discard duplicate/late data
            if not self.current(j):
                # Dispose of the transferred ProcessFD on late/duplicate replies.
                # pylint: disable-next=protected-access
                self.b._sdl_discard_credentials(credentials)
                return
            try:
                if key in j:
                    # Dispose of the transferred ProcessFD on late/duplicate replies.
                    # pylint: disable-next=protected-access
                    self.b._sdl_discard_credentials(credentials)
                    return fail()
                j[key] = CallerIdentity(credentials)
                next_step()
            # Credential conversion and continuation must not proceed after any failure.
            # pylint: disable-next=broad-exception-caught
            except Exception:
                fail()

        def owners(name):
            # pin org.kde.KWin's unique owner, then require the native adapter
            # to resolve to that same connection before reading credentials
            if not self.current(j):
                return
            j['kwin_name'] = str(name)
            def adapter_owner(value):  # pylint: disable=inconsistent-return-statements
                if not self.current(j):
                    return
                if str(value) != j['kwin_name']:
                    return fail()
                daemon.GetConnectionCredentials(j['kwin_name'], reply_handler=lambda c:
                    identity(c, 'kwin', lambda: self.inspect_next(j)), error_handler=fail,
                    timeout=limits['managed_close_dbus_timeout_ms'] / 1000)
            daemon.GetNameOwner(SERVICE, reply_handler=guarded(adapter_owner), error_handler=fail,
                                timeout=limits['managed_close_dbus_timeout_ms'] / 1000)

        try:
            # Arm before the first RPC: a lost callback or synchronous send
            # failure must never leave an unbounded authenticating Busy record.
            self.glib.timeout_add(limits['managed_close_poll_ms'], lambda: self.tick(j))
            daemon.GetConnectionCredentials(
                sender,
                reply_handler=lambda c: identity(
                    c, 'caller', lambda: daemon.GetNameOwner(
                        'org.kde.KWin',
                        reply_handler=guarded(owners),
                        error_handler=fail,
                        timeout=limits['managed_close_dbus_timeout_ms'] / 1000,
                    )
                ),
                error_handler=fail,
                timeout=limits['managed_close_dbus_timeout_ms'] / 1000,
            )
        # GLib timer arming and the initial D-Bus send must both fail preparation safely.
        # pylint: disable-next=broad-exception-caught
        except Exception:
            fail()

    def observation(self, source, revision):
        """Legacy ordering is a rejection gate, never close-completion proof."""
        # require an exactly contiguous revision for this source; an
        # observation gap may signal lost evidence, not an absent window
        # during native dispatch the result remains cleanup-uncertain
        j = self.job
        if not j or not self.current(j):
            return
        if source != j['source'] or revision != j['revision'] + 1:
            self.finish(j, 'cleanup_uncertain' if j['state'] == 'running' else 'failed',
                'observation_source_or_revision_gap')
        else:
            j['revision'] = revision

    def owner_changed(self, name, old, new):
        """invalidate a close job when an authenticated bus owner changes

        before commit a caller disappearance fails; after commit caller exit
        does not cancel the already accepted close operation
        """
        j = self.job
        if not j or not self.current(j):
            return
        if str(name) == j['sender'] and not str(new) and j['state'] != 'running':
            self.finish(j, 'failed', 'confirmation_owner_lost')
        elif str(name) in ('org.kde.KWin', SERVICE) and str(old) and str(new) != j.get('kwin_name'):
            self.finish(j, 'cleanup_uncertain' if j['state'] == 'running' else 'failed',
                'native_owner_replaced')

    def identify_terminal(self, j):  # pylint: disable=too-many-statements
        """Optional read-only Konsole proof. Missing APIs/ambiguity => unknown.

        Session.processId and Window.sessionList bind the invoking shell to the
        authenticated Konsole process. Exactly one native window for that PID
        is required; multi-window Konsole is deliberately not guessed.

        version 2: evaluate clearer callbacks without weakening UID, PID,
        process-start or native UUID checks
        """
        hint = j.get('terminal_hint', {})
        # the terminal warning is advisory, not close authorization; missing
        # or ambiguous Konsole evidence becomes unknown, not a guessed match
        def ready():
            # consume the original preview callback at most once, including
            # failure paths where optional Konsole APIs are unavailable
            callback = j.pop('reply', None)
            if callback:
                callback(self.report(j))
        try:
            if not isinstance(hint, dict) or set(hint) != {'service', 'session', 'window'}:
                ready()
                return
            if (not re.fullmatch(r'(?:org\.kde\.konsole-[0-9]+|:[0-9]+\.[0-9]+)',
                hint['service']) or
                    not re.fullmatch(r'/Sessions/[0-9]+', hint['session']) or
                    not re.fullmatch(r'/Windows/[0-9]+', hint['window'])):
                ready()
                return
            # load process proof only for the optional Konsole warning
            # pylint: disable-next=import-outside-toplevel
            from joetoo_kwin_rdp_launch import CallerIdentity, _proc_info
            ancestors = {}
            pid = j['caller'].pid
            # walk at most 32 authenticated same-UID ancestors, retaining
            # process start times to avoid PID-reuse substitutions
            for _ in range(32):
                info = _proc_info(pid, include_executable=False)
                if info['uid'] != os.geteuid() or pid in ancestors:
                    break
                ancestors[pid] = info['start']
                pid = info['parent']
                if pid <= 1:
                    break
            # Preserve the broker's non-root local-bus validation gate.
            # pylint: disable-next=protected-access
            bus = self.b._sdl_bus_connection()
            daemon = self.dbus.Interface(bus.get_object('org.freedesktop.DBus',
                '/org/freedesktop/DBus'), 'org.freedesktop.DBus')
            def owned(name):
                # Konsole service owner must be resolved and authenticated
                # separately from the already pinned KWin/native owner
                def credentials(c):  # pylint: disable=inconsistent-return-statements
                    if not self.current(j):
                        # Dispose of the transferred ProcessFD on late/duplicate replies.
                        # pylint: disable-next=protected-access
                        self.b._sdl_discard_credentials(c)
                        return
                    identity = None
                    try:
                        identity = CallerIdentity(c)
                        j['terminal_identity'] = identity
                        if ancestors.get(identity.pid) != identity.start:
                            identity.close()
                            return ready()
                        proxy = bus.get_object(str(name), hint['session'], introspect=False)
                        def session(shell_pid):  # pylint: disable=inconsistent-return-statements
                            # Session.processId must identify a live ancestor
                            # of the invoking shell, not an unrelated process
                            try:
                                shell_pid = int(shell_pid)
                                if (
                                    shell_pid not in ancestors
                                    or _proc_info(shell_pid, include_executable=False)['start'] !=
                                        ancestors[shell_pid]
                                    or not identity.alive()
                                    or not j['caller'].alive()
                                ):
                                    identity.close()
                                    return ready()
                                window = self.dbus.Interface(bus.get_object(str(name),
                                    hint['window'], introspect=False), 'org.kde.konsole.Window')
                                def sessions(ids):  # pylint: disable=inconsistent-return-statements
                                    # the window must list this session
                                    # before native PID inspection
                                    try:
                                        if int(hint['session'].rsplit('/', 1)[1]) not in [int(v)
                                            for v in ids] or not identity.alive():
                                            return ready()
                                        native_pid = identity.pid
                                        def native(a):
                                            # require one exact UUID match
                                            # among scheduled close targets;
                                            # retirement is not self-close
                                            if (
                                                a.get('state') == 'identified'
                                                and identity.alive()
                                                and j.get('caller')
                                                and j['caller'].alive()
                                                and _proc_info(
                                                    shell_pid, include_executable=False
                                                )['start'] == ancestors[shell_pid]
                                            ):
                                                matches = [t['managed_id'] for t in j['targets']
                                                           if t['window_uuid'] == a.get('uuid')
                                                           and t.get('action', 'close') == 'close']
                                                j['self_terminal'] = (
                                                    matches[0] if len(matches) == 1
                                                    else 'excluded'
                                                )
                                            identity.close()
                                            ready()
                                        self.adapter(j, 'Terminal', (native_pid,), native,
                                            lambda: (identity.close(), ready()))
                                    # Konsole session-list failures remain unproven; never guess.
                                    # pylint: disable-next=broad-exception-caught
                                    except Exception:
                                        identity.close()
                                        ready()
                                window.sessionList(
                                    reply_handler=sessions,
                                    error_handler=lambda *unused: (identity.close(), ready()),
                                    timeout=j['bounds']['managed_close_dbus_timeout_ms'] / 1000,
                                )
                            # Konsole shell identity errors must not block close preview.
                            # pylint: disable-next=broad-exception-caught
                            except Exception:
                                identity.close()
                                ready()
                        self.dbus.Interface(proxy, 'org.kde.konsole.Session').processId(
                            reply_handler=session,
                            error_handler=lambda *unused: (identity.close(), ready()),
                            timeout=j['bounds']['managed_close_dbus_timeout_ms'] / 1000,
                        )
                    # Optional terminal credential proof must release identity and report unknown.
                    # pylint: disable-next=broad-exception-caught
                    except Exception:
                        if identity:
                            identity.close()
                        ready()
                daemon.GetConnectionCredentials(
                    str(name),
                    reply_handler=credentials,
                    error_handler=lambda *unused: ready(),
                    timeout=j['bounds']['managed_close_dbus_timeout_ms'] / 1000,
                )
            daemon.GetNameOwner(
                hint['service'],
                reply_handler=owned,
                error_handler=lambda *unused: ready(),
                timeout=j['bounds']['managed_close_dbus_timeout_ms'] / 1000,
            )
        # Optional terminal-owner lookup errors must leave the warning unproven.
        # pylint: disable-next=broad-exception-caught
        except Exception:
            ready()

    def inspect_next(self, j):
        """preview each registry record via authenticated native Inspect

        form eligible close/retire targets and explicit exclusions; do not
        dispatch a close or retire a registration during preparation

        version 2: assess decomposing native identity checks into named
        predicates; do not weaken any existing acceptance criterion
        """
        if not self.current(j):
            return
        j['state'] = 'preparing'
        if j['index'] == len(j['records']):
            if j['scope'] == 'all':
                # Resolve authenticated absences first, so a later native
                # dispatch hazard cannot strand otherwise safe missing entries.
                j['targets'].sort(key=lambda t: t.get('action') != 'retire_missing')
            j['state'] = 'prepared'
            j['index'] = 0
            self.identify_terminal(j)
            return
        record = j['records'][j['index']]
        # one record per callback; index advances only after the reply is
        # classified, so a late result cannot be assigned to another record
        def received(a):
            # either scope may queue retirement of a verified absent record;
            # present windows require UUID/PID/class/backend/closeability proof
            expected = record.observation
            if (record.presence in ('present', 'missing') and
                    a.get('state') == 'missing' and a.get('uuid') == record.window_uuid):
                j['targets'].append({
                        'managed_id': record.managed_id,
                        'window_uuid': record.window_uuid,
                        'request_id': record.request_id,
                        'desktop': record.recipe.get('desktop'),
                        'slot': record.recipe.get('slot'),
                        'pid': expected.get('pid'),
                        'app_class': expected.get('resource_class'),
                        'state': 'queued',
                        'action': 'retire_missing',
                        'retired': False,
                })
            # condition deliberately checks the entire native identity and capability
            # pylint: disable-next=too-many-boolean-expressions
            elif (record.presence == 'present' and a.get('state') == 'present' and
                    a.get('uuid') == record.window_uuid and
                    is_exact_int(a.get('pid')) and
                    a['pid'] == expected.get('pid') and a.get('class') ==
                        expected.get('resource_class') and
                    a.get('backend') in ('wayland', 'x11') and a.get('closeable') is True):
                j['targets'].append({
                        'managed_id': record.managed_id,
                        'window_uuid': record.window_uuid,
                        'request_id': record.request_id,
                        'desktop': record.recipe.get('desktop'),
                        'slot': record.recipe.get('slot'),
                        'pid': a['pid'],
                        'app_class': a['class'],
                        'backend': a['backend'],
                        'state': 'queued',
                })
                j['targets'][-1].update(action='close', retired=False)
            else:
                j['excluded'].append({
                        'managed_id': record.managed_id,
                        'presence': record.presence,
                        'reason': 'missing_uncertain_or_native_identity_unavailable',
                })
                if j['scope'] == 'all':
                    reason = ('registered_identity_uncertain' if record.presence == 'uncertain' else
                              'native_presence_conflict' if record.presence == 'missing' else
                              'native_not_closeable' if a.get('state') == 'present' and
                                  a.get('closeable') is False else
                              'native_unsupported' if a.get('state') == 'unsupported' else
                              'native_identity_unavailable')
                    j['excluded'][-1].update(state='failed', retired=False, reason=reason)
            j['index'] += 1
            self.inspect_next(j)
        self.adapter(j, 'Inspect', (record.window_uuid,), received)

    # pylint: disable-next=inconsistent-return-statements
    def commit(self, request_id, sender, reply, error):
        """accept explicit confirmation only from the original live bus caller

        reject a mismatched request, stale observer or expired preview;
        once accepted, work becomes broker-owned and survives caller exit
        """
        j = self.job
        if not j or j['id'] != request_id or j['state'] != 'prepared' or j['sender'] != sender:
            return error(self.dbus.DBusException('Managed close commit rejected',
                name='org.joetoo.KWinBridge.CloseRejected'))
        if not j['caller'].alive() or not j['kwin'].alive() or not self.synchronized(j) or \
            self.clock() >= j['deadline']:
            self.finish(j, 'failed', 'confirmation_stale')
            return reply(self.report(j))
        j['state'] = 'running'
        j['deadline'] = self.clock() + j['bounds']['managed_close_total_timeout_ms'] / 1000
        # Accepted work survives this owner's exit; no further caller-liveness
        # check or parent/foreground child supervision belongs to window close.
        j.pop('caller').close()
        self.dispatch_next(j)
        reply(self.report(j))

    def dispatch_next(self, j):  # pylint: disable=inconsistent-return-statements
        """serially dispatch or revalidate each confirmed target

        time budgets bound both the complete sweep and each target; native
        uncertainty holds the job rather than moving to the next target
        """
        if not self.current(j) or j['state'] != 'running':
            return
        if j['index'] >= len(j['targets']):
            # either scope succeeds only when all selected registrations
            # have been verified and retired, with no excluded targets
            done = ('closed', 'already_missing')
            complete = (all(t['state'] in done and t.get('retired') is True
                            for t in j['targets']) and not j['excluded'])
            return self.finish(j, 'succeeded' if complete else 'partial', 'verified' if complete
                else 'incomplete')
        if self.clock() >= j['deadline']:
            return self.finish(j, 'partial', 'deadline')
        t = j['targets'][j['index']]
        record = self.matching_record(t)
        # recheck the live registry identity after preview; recorded intent
        # alone cannot authorize a native operation
        if not record or record.presence not in ('present', 'missing'):
            return self.target_failed(j, t, 'identity_lost', 'registered_identity_lost')
        j['window_deadline'] = min(j['deadline'], self.clock() +
            j['bounds']['managed_close_timeout_ms'] / 1000)
        if t.get('action') == 'retire_missing':
            j['polling'] = True
            t['state'] = 'checking_absence'
            def absent(a):  # pylint: disable=inconsistent-return-statements
                # fresh post-confirmation native absence is required before
                # freeing a slot; older missing flags are never enough
                if self.clock() >= j['window_deadline']:
                    return self.uncertain(j, t, 'native_absence_unavailable')
                if a.get('state') == 'missing' and a.get('uuid') == t['window_uuid']:
                    self.retire_verified(j, t, 'already_missing')
                else:
                    self.target_failed(j, t, 'identity_lost', 'native_absence_not_verified')
            # Fresh authenticated absence after confirmation, not a legacy
            # presence flag or an old preview, authorizes retirement.
            return self.adapter(j, 'Inspect', (t['window_uuid'],), absent,
                                lambda: self.uncertain(j, t, 'native_absence_unavailable'))
        if record.presence != 'present':
            return self.target_failed(j, t, 'identity_lost', 'registered_identity_lost')
        t['token'] = uuid.uuid4().hex
        # one unpredictable token fences the native close claim; passing the
        # absolute native deadline prevents a later replay/late dispatch
        t['state'] = 'claiming'
        j['polling'] = True
        def received(a):  # pylint: disable=inconsistent-return-statements
            # bind the receipt to the exact claim before interpreting native
            # state; mismatches leave helper ownership uncertain
            if a.get('token') != t['token'] or a.get('uuid') != t['window_uuid']:
                return self.uncertain(j, t, 'native_claim_receipt_invalid')
            t['state'] = 'waiting'
            self.native_result(j, t, a)
        self.adapter(j, 'Close', (t['token'], t['window_uuid'], t['pid'], t['app_class'],
                                 j['bounds']['managed_close_x11_grab_ms'],
                                     str(int(j['window_deadline'] * 1000))), received,
                     lambda: self.uncertain(j, t, 'dispatch_reply_unavailable'))

    # The entire prepared-target identity must match the live registry.
    # Keep the ordered guard together; see Version 2 for possible factoring.
    def matching_record(self, t):
        """re-resolve a target against live registry and launch identity

        Args:
            t: prepared target with managed_id, UUID, request ID, slot and
                native PID/class observations

        Returns:
            matching registry record, or None if any identity changed
        """
        # import the registry exception at the operations that actually need it
        from joetoo_kwin_registry import RegistryError  # pylint: disable=import-outside-toplevel
        try:
            record = self.b.registry.get_window(t['managed_id'])
        except RegistryError:
            return None
        # no single matching field authorizes use of a prepared target
        # The single seven-way predicate is a deliberate identity gate.
        # Use a block-level directive because pylint reports on the first
        # continuation line of the condition, not necessarily the ``if`` line.
        # pylint: disable=too-many-boolean-expressions
        if (
            record
            and record.window_uuid == t['window_uuid']
            and record.request_id == t['request_id']
            and record.recipe.get('desktop') == t['desktop']
            and record.recipe.get('slot') == t['slot']
            and record.observation.get('pid') == t['pid']
            and record.observation.get('resource_class') == t['app_class']
        ):
            return record
        # pylint: enable=too-many-boolean-expressions
        return None

    def target_failed(self, j, t, state, reason):  # pylint: disable=inconsistent-return-statements
        """record a safe failure; only a bulk sweep may advance to the next

        callers use this only where no unresolved native helper remains owned
        """
        t.update(state=state, reason=reason)
        if j['scope'] != 'all':
            return self.finish(j, 'failed', reason)
        # No native claim remains unowned here; unrelated targets may proceed.
        j['index'] += 1
        j['polling'] = False
        self.dispatch_next(j)

    def retire_verified(self, j, t, state):  # pylint: disable=inconsistent-return-statements
        """retire an exact registration after authenticated native proof

        the registry's own retirement guards still check identity and absence;
        failure is reported, not replaced with an unverified slot release
        """
        # import the registry exception at the operations that actually need it
        from joetoo_kwin_registry import RegistryError  # pylint: disable=import-outside-toplevel
        record = self.matching_record(t)
        if not record or record.presence not in ('present', 'missing'):
            return self.target_failed(j, t, 'identity_lost', 'registered_identity_lost')
        self.b.registry.set_presence(t['window_uuid'], 'missing')
        try:
            self.b.registry.retire_missing(t['managed_id'], window_uuid=t['window_uuid'],
                request_id=t['request_id'])
        except RegistryError:
            return self.target_failed(j, t, 'retirement_failed', 'retirement_guard_rejected')
        t.update(state=state, retired=True, reason='verified')
        j['index'] += 1
        j['polling'] = False
        self.dispatch_next(j)

    def uncertain(self, j, t, reason):
        """fence an unresolved current native target and retain job ownership

        no new close, forced kill or next-target dispatch is permitted
        """
        if not self.current(j) or j['state'] != 'running' or j['index'] >= len(j['targets']) or \
            j['targets'][j['index']] is not t:
            return
        t['state'] = 'unresolved'
        self.finish(j, 'cleanup_uncertain', reason)

    # j: job; t: target; a: answer
    # pylint: disable-next=inconsistent-return-statements,too-many-return-statements
    def native_result(self, j, t, a):
        """interpret a pinned native receipt without guessing closure

        strict token/UUID/reaped proof precedes success or known failure;
        diagnostic exit fields are display-only, never close authority

        version 2: consider isolating receipt classification without relaxing
        the helper-reaped uncertainty guard or no-retry rule
        """
        if not self.current(j) or j['state'] != 'running' or j['index'] >= len(j['targets']) or \
            j['targets'][j['index']] is not t:
            return
        if a.get('token') != t['token'] or a.get('uuid') != t['window_uuid'] or \
            not isinstance(a.get('helper_reaped'), bool):
            return self.uncertain(j, t, 'native_receipt_invalid')
        t['last_reaped'] = a['helper_reaped']
        # an outstanding helper is still owned by the native transaction;
        # poll rather than retry or convert a timeout into a safe failure
        if not a['helper_reaped']:
            j['polling'] = False
            return
        if self.clock() >= j['window_deadline']:
            t['state'] = 'not_closed_timeout'
            j['index'] += 1
            j['polling'] = False
            return self.dispatch_next(j)
        if a.get('state') == 'closed' and a.get('gone') is True:
            # The same verified retirement contract applies to -d and -x.
            return self.retire_verified(j, t, 'closed')
        if a.get('state') not in ('dispatching', 'fencing'):
            # known terminal refusal states can be classified; unknown
            # phases and unsafe bulk source loss retain the reservation
            rejected = {'expired', 'busy_or_replay', 'identity_or_capability_rejected'}
            failed = {'unsupported', 'helper_unavailable', 'helper_channel_unavailable',
                      'helper_channel_rejected', 'helper_channel_lost', 'helper_timeout',
                      'identity_lost', 'source_lost', 'dispatch_failed'}
            if a.get('state') not in rejected | failed:
                return self.uncertain(j, t, 'native_phase_unknown')
            if j['scope'] == 'all' and a['state'] in ('source_lost', 'busy_or_replay'):
                return self.uncertain(j, t, 'native_' + a['state'])
            if a['state'] == 'dispatch_failed':
                # Diagnostic metadata is not authorization or proof of close. Accept
                # only the three bounded scalar fields from the pinned native effect.
                code = a.get('helper_exit_code')
                status = a.get('helper_exit_status')
                receipt = a.get('helper_receipt_ok')
                # exact int prevents a boolean helper-exit diagnostic
                if (is_exact_int(code) and -255 <= code <= 255 and
                        status in ('normal', 'crash') and isinstance(receipt, bool)):
                    t.update(helper_exit_code=code, helper_exit_status=status,
                             helper_receipt_ok=receipt)
            self.target_failed(j, t, 'dispatch_rejected' if a['state'] in rejected else
                'dispatch_failed',
                               'native_' + a['state'])
        else:
            j['polling'] = False

    def tick(self, j):
        """GLib timeout entry point; fail closed if guard code raises

        errors during running are uncertain, not proof that native work ended
        """
        try:
            return self._tick(j)
        # Unhandled timer guard errors must retain uncertain native ownership after dispatch.
        # pylint: disable-next=broad-exception-caught
        except Exception:
            if self.current(j):
                self.finish(j, 'cleanup_uncertain' if j['state'] == 'running' else 'failed',
                    'close_guard_unavailable')
            return self.glib.SOURCE_REMOVE

    def _tick(self, j):  # pylint: disable=too-many-return-statements,too-many-branches
        """enforce preparation/dispatch deadlines and poll native status

        return GLib SOURCE_REMOVE to stop a timer, or True to continue;
        timer expiry never invents a missing-window or reaped-helper proof

        version 2: consider extracting phase-specific deadline policies while
        preserving ownership and the native reaping uncertainty guard
        """
        if not self.current(j):
            return self.glib.SOURCE_REMOVE
        if j['state'] == 'cleanup_uncertain':
            return self.glib.SOURCE_REMOVE  # Retains ownership; no silent reuse.
        if not self.synchronized(j) or ('kwin' in j and not j['kwin'].alive()):
            if j['state'] == 'running':
                return self.finish(j, 'cleanup_uncertain', 'source_or_owner_lost') or \
                    self.glib.SOURCE_REMOVE
            self.finish(j, 'failed', 'source_or_owner_lost')
            return self.glib.SOURCE_REMOVE
        if j['state'] in ('authenticating', 'preparing', 'prepared'):
            if self.clock() >= j['deadline'] or ('caller' in j and not j['caller'].alive()):
                self.finish(j, 'failed', 'confirmation_expired_or_owner_lost')
                return self.glib.SOURCE_REMOVE
            return True
        if j['state'] == 'running' and j['index'] < len(j['targets']):
            # a confirmed sweep may be running even if its frontend has gone;
            # the pinned native helper state decides whether progress is safe
            t = j['targets'][j['index']]
            if t.get('action') == 'retire_missing':
                if self.clock() >= j['window_deadline']:
                    self.uncertain(j, t, 'native_absence_unavailable')
                return self.busy()
            if self.clock() >= j['window_deadline']:
                # Pending dispatch/unknown helper ownership cannot be hidden by
                # a terminal timeout. Normal dispatched-but-open == refusal or
                # no convergence; no resend, force kill, or late success.
                if t.get('last_reaped') is True:
                    t['state'] = 'not_closed_timeout'
                    j['index'] += 1
                    if self.clock() >= j['deadline']:
                        self.finish(j, 'partial', 'deadline')
                    else:
                        self.dispatch_next(j)
                else:
                    self.uncertain(j, t, 'native_cleanup_unconfirmed')
                return self.busy()
            if not j.get('polling'):
                j['polling'] = True
                def received(a):
                    # reaped state is captured for this target only;
                    # native_result applies the same token/UUID checks
                    t['last_reaped'] = a.get('helper_reaped') is True
                    self.native_result(j, t, a)
                self.adapter(j, 'Status', (t['token'],), received,
                             lambda: self.uncertain(j, t, 'native_status_unavailable'))
        return True

    def status(self, request_id):
        """report a retained job; unknown IDs reveal no target data"""
        j = self.job if self.job and self.job['id'] == request_id else self.history.get(request_id)
        return self.report(j) if j else json.dumps({
                'protocol': 1,
                'state': 'unknown',
                'request_id': request_id,
        })


def frontend(scope, managed_id, values):  # pylint: disable=too-many-locals
    """One original bus connection spans preview and explicit confirmation.

    stdin/stdout are private pipes owned by the Bash CLI. EOF before CONFIRM
    performs no action. Accepted work is detached on Ctrl-C/console loss.
    """
    limits = settings(values)
    # private SessionBus and pinned unique broker owner keep the preview and
    # commitment on one authenticated connection; never follow replacement
    # local import deliberately keeps CLI --defaults/--settings usable without dbus
    import dbus  # pylint: disable=import-outside-toplevel
    from dbus.mainloop.glib import DBusGMainLoop  # pylint: disable=import-outside-toplevel
    from joetoo_kwin_rdp_launch import CallerIdentity  # pylint: disable=import-outside-toplevel
    DBusGMainLoop(set_as_default=True)
    bus = dbus.SessionBus(private=True)
    pinned = None
    try:
        daemon = dbus.Interface(bus.get_object('org.freedesktop.DBus', '/org/freedesktop/DBus'),
            'org.freedesktop.DBus')
        owner = str(daemon.GetNameOwner('org.joetoo.KWinBridge'))
        pinned = CallerIdentity(daemon.GetConnectionCredentials(owner))
        api = dbus.Interface(bus.get_object(owner, '/org/joetoo/KWinBridge', introspect=False),
            'org.joetoo.KWinBridge')
        preview = payload(str(api.PrepareManagedClose(json.dumps({
                'protocol': 1,
                'scope': scope,
                'managed_id': managed_id,
                'settings': limits,
                'terminal': {k: os.environ.get(v, '') for k, v in (('service',
                    'KONSOLE_DBUS_SERVICE'), ('session', 'KONSOLE_DBUS_SESSION'), ('window',
                        'KONSOLE_DBUS_WINDOW'))},
        }), timeout=limits['managed_close_prepare_timeout_ms']/1000)),
            max_chars=CLOSE_REPORT_MAX_CHARS)
        print(json.dumps(preview), flush=True)
        # Bash sees the sanitized preview first; no dispatch occurs unless
        # it replies with an exact CONFIRM line on the private input pipe
        if preview.get('state') != 'prepared':
            return 1
        if sys.stdin.readline(32) != 'CONFIRM\n':
            return 1
        if not pinned.alive() or str(daemon.GetNameOwner('org.joetoo.KWinBridge')) != owner:
            return 1
        result = payload(str(api.CommitManagedClose(preview['request_id'],
            timeout=limits['managed_close_dbus_timeout_ms']/1000)),
            max_chars=CLOSE_REPORT_MAX_CHARS)
        # after this RPC, the broker owns accepted work; losing stdin only
        # detaches the frontend, without cancelling or killing target windows
        control = select.poll()
        control.register(sys.stdin.fileno(), select.POLLHUP | select.POLLERR)
        end = time.monotonic() + (limits['managed_close_total_timeout_ms'] +
            limits['managed_close_dbus_timeout_ms'])/1000
        while result.get('state') in ACTIVE and result.get('state') != 'cleanup_uncertain':
            # wait for terminal broker receipt while checking for pipe loss,
            # owner replacement and the bounded reporting deadline
            if control.poll(0):
                return 130  # Issuer detached; accepted broker work continues.
            if time.monotonic() >= end or not pinned.alive() or \
                str(daemon.GetNameOwner('org.joetoo.KWinBridge')) != owner:
                raise RuntimeError('accepted_result_unavailable')
            time.sleep(limits['managed_close_poll_ms']/1000)
            result = payload(str(api.ManagedCloseStatus(preview['request_id'],
                timeout=limits['managed_close_dbus_timeout_ms']/1000)),
                max_chars=CLOSE_REPORT_MAX_CHARS)
        print(json.dumps(result), flush=True)
        return 0 if result.get('state') == 'succeeded' else 1
    finally:
        if pinned:
            pinned.close()
        bus.close()


if __name__ == '__main__':
    # importing this module exposes helpers to the broker without running
    # the command-line frontend; only direct execution uses these modes
    try:
        # --defaults and --settings are local read/validation operations;
        # one/all invokes the preview/confirmation path via the frontend
        if sys.argv[1:] == ['--defaults']:
            print(json.dumps(settings()), flush=True)
            raise SystemExit(0)
        if len(sys.argv) == 3 and sys.argv[1] == '--settings':
            print(json.dumps(settings(payload(sys.argv[2]))), flush=True)
            raise SystemExit(0)
        if len(sys.argv) != 4 or sys.argv[1] not in ('one', 'all'):
            raise ValueError('invalid close invocation')
        raise SystemExit(frontend(sys.argv[1], sys.argv[2], payload(sys.argv[3])))
    except KeyboardInterrupt:
        # Do not cancel broker work; suppress the CLI's internal exception chain.
        raise SystemExit(130) from None
    except BrokenPipeError:
        # Detached pipe is a controlled CLI outcome, not a traceback for users.
        raise SystemExit(130) from None
    except Exception:
        try:
            print(json.dumps({
                    'state': 'unresolved',
                    'reason': 'close_frontend_unavailable_or_detached',
            }), flush=True)
        except OSError:
            pass
        # Keep the CLI's redacted failure result and omit internal tracebacks.
        raise SystemExit(1) from None
