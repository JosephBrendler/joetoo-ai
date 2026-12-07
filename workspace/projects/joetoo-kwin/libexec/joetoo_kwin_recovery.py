#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# intentionally waive pylint's default 1000-line module limit;
# extensive docstrings and inline comments support novice-maintainer
# comprehension of the recovery model and its implementation;
# retain the cohesive checkpoint, authentication and reconciliation
# logic in one module rather than split it merely to satisfy a line limit;
# reconsider structural decomposition during the version 2 review
# pylint: disable=too-many-lines
"""persist managed-window history and reconcile live authority after restart

the broker keeps private runtime checkpoints of registered windows and slots;
records loaded from disk are candidate identities, never proof of live windows

authenticated KWin inventory, pinned native inspection and matching process
facts are required before previously registered windows become present again
checkpoint failure fences new registrations rather than granting authority
"""
from copy import deepcopy           # preserve independent copies of recovery candidates
from dataclasses import (
    asdict,                         # convert registration dataclasses to checkpoint data
    fields,                         # inspect declared fields for checkpoint validation
)
import fcntl  # serialize administrative reset clients
import json
import os
from pathlib import Path  # inspect process arguments and archive paths
import re  # validate historical compositor fingerprint
import subprocess  # bounded OpenRC user-service calls
import sys  # standalone reset entry point and diagnostics
import time

from joetoo_kwin_registry import (
    ManagedWindow,                  # reconstruct registered-window records from disk
    LaunchRequest,                  # reconstruct minimal completed launch references
    RegistryError,                  # report registry identity or authority failures
    canonical_uuid,                 # normalize and validate window UUIDs
    historical_observation,         # validate and bound retained observation data
)

from joetoo_kwin_persistence import (
    atomic_private,                 # securely and atomically write checkpoint files
    read_private,                   # read files subject to private-file safety checks
    private_directory,              # validated directory descriptors for archival
    read_private_at,                # verify exact private checkpoint/archive bytes
    snapshot_path,                  # select the durable XDG state directory
    runtime_path,                   # locate the private runtime checkpoint file
    intent,                         # validate and normalize saved launch recipes
    snapshot_text,                  # render validated recipes as restorable Bash config
)

from joetoo_python import is_exact_int  # shared strict numerical type validation


# production main() in joetoo-kwind imports and instantiates Recovery,
# retaining the instance as broker._recovery for the broker's lifetime;
# Recovery retains a reference to the broker and installs callbacks on
# its WindowRegistry to coordinate checkpoint persistence with changes
# to managed registrations
#
# checkpoint persistence and reconciliation do not launch or close windows
#
# the recovery adapter maintains separate checkpoint, session, identity
# and reconciliation state; splitting these merely to reduce the attribute
# count would obscure the authenticated ownership and persistence boundaries
class Recovery:  # pylint: disable=too-many-instance-attributes
    """manage private checkpoints and authenticated window reconciliation

    broker-owned recovery holds historical window reservations across daemon
    restarts without granting live authority from data read from disk

    the registry invokes this adapter before new registrations become visible
    and after relevant changes; only the authenticated KWin session and fresh
    native inspection may restore a recovered window's present status

    the adapter tracks session identity, callback generations, observation
    revisions, pending native replies and checkpoint persistence separately;
    unresolved recovery blocks operations that require established identity
    """

    def __init__(self, broker, bus, interface, path=None, glib=None):
        """attach broker dependencies and load any existing private checkpoint

        Args:
            broker: owning joetoo-kwind broker and its window registry
            bus: existing local D-Bus session connection
            interface: D-Bus interface factory used for authenticated calls
            path: optional private checkpoint path; defaults to runtime_path()
            glib: optional GLib interface for bounded reconciliation timers

        missing checkpoints are normal for a new session; malformed or
        inaccessible checkpoints mark recovery unavailable, without adopting
        persisted windows as live authority
        """
        # store the caller's broker and D-Bus dependencies; this adapter
        # does not establish a new session-bus connection
        self.b = broker
        self.bus = bus
        self.interface = interface
        # runtime_path() enforces a private user runtime directory;
        # an explicit path is supplied by isolated tests
        self.path = path or runtime_path()
        # reuse the managed-close D-Bus timeout policy for identity checks;
        # import locally to avoid forcing managed-close dependencies at import
        # preserve the existing lazy import and import-time dependency boundary;
        # the constructor obtains the shared managed-close timeout when needed
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_managed_close import DEFAULTS
        self.timeout = DEFAULTS["managed_close_dbus_timeout_ms"] / 1000
        # Reuse the existing bounded transaction budget when a removal must
        # wait for an active launch/placement/close to settle.
        self.absence_wait = DEFAULTS["managed_close_total_timeout_ms"] / 1000
        self.glib = glib
        # identity pins KWin's PID, start time and process FD;
        # session is the live bus/owner/process fingerprint, while
        # saved_session is the historical fingerprint loaded from disk
        self.identity = None
        self.session = None
        self.saved_session = None
        self.owner = None
        # no recovered record is trusted until an authenticated full
        # inventory has reconciled it with fresh native observations
        self.state = 'awaiting_authenticated_inventory'
        # generation rejects callbacks from earlier reconciliation passes;
        # source/revision track the contiguous broker observation stream
        self.generation = 0
        self.candidates = {}
        self.observation_source = None
        self.revision = -1
        # reset by inventory() before it registers native reply callbacks;
        # zero expresses that no initial reconciliation is outstanding
        self.remaining = 0
        # errors fence future registrations; cached text and authority
        # fingerprints suppress redundant private checkpoint writes
        self.error = None
        self.last_text = None
        self.last_authority = None
        # load historical registrations from the private checkpoint and retain
        # their associated desktop/slot reservations to prevent conflicting use;
        # recovered registrations remain uncertain until authenticated reconciliation
        #
        # a missing checkpoint is normal, but malformed input fails closed
        try:
            self.load()
        except FileNotFoundError:
            pass
        # keep detailed filesystem or schema errors out of public status;
        # a broken checkpoint must not silently permit new registrations
        # corrupted checkpoints and unexpected private-file failures both
        # forbid recovery admission; do not treat an unreadable file as empty
        # pylint: disable-next=broad-exception-caught
        except Exception:
            self.error = 'checkpoint_invalid'
            self.state = self.error
        # same-process registry hooks persist successful mutations and
        # checkpoint a proposed registration before making its ID visible;
        # these intentionally access broker-private callback slots
        broker.registry._changed = self.changed
        broker.registry._before_register = self.registering

    def daemon(self):
        """return the standard bus-daemon interface on the existing bus

        the daemon resolves unique service owners and reports credentials;
        this helper does not authenticate a particular sender
        """
        return self.interface(
            self.bus.get_object(
                'org.freedesktop.DBus', '/org/freedesktop/DBus',
                introspect=False,
            ),
            'org.freedesktop.DBus',
        )

    def authenticate(self, sender):
        """authenticate the live KWin connection against a pinned process

        Args:
            sender: unique D-Bus sender expected to own org.kde.KWin

        Returns:
            fingerprint of the authenticated bus, owner, PID, process
            start time and current UID

        Raises:
            PermissionError: owner, sender or process continuity is broken
            other exceptions: D-Bus or process-identity lookup fails

        CallerIdentity requires a live same-UID nonroot ProcessFD plus start
        time; the observation-source token is not process authentication
        """
        # import only on the authentication path; the shared identity helper
        # retains a process FD and checks UID/PID/start-time continuity
        # defer the process-identity helper until a credential-bearing path;
        # preserve the existing import-time dependencies for other consumers
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_rdp_launch import CallerIdentity
        daemon = self.daemon()
        # resolve the current unique owner rather than trusting a service
        # label that another connection could later acquire
        owner = str(daemon.GetNameOwner('org.kde.KWin', timeout=self.timeout))
        # never transfer an existing session's authority to a replacement
        # KWin owner; invalidate presence while retaining reservations
        if self.owner is not None and owner != self.owner:
            self.state = 'different_compositor_session'
            for record in self.b.registry.managed_windows.values():
                record.presence = 'uncertain'
            self.changed()
            raise PermissionError('compositor owner replaced')
        # full inventory must originate from the actual unique KWin owner;
        # a matching legacy observer source alone is insufficient
        if sender != owner:
            raise PermissionError('inventory sender is not KWin')
        # acquire and validate a durable process identity only once;
        # the saved fingerprint also includes the session-bus machine ID
        if self.identity is None:
            identity = CallerIdentity(daemon.GetConnectionCredentials(owner, timeout=self.timeout))
            try:
                session = {
                    'bus': str(daemon.GetId(timeout=self.timeout)),
                    'owner': owner,
                    'pid': identity.pid,
                    'start': identity.start,
                    'uid': os.geteuid(),
                }
                # recheck after credential acquisition to catch a process
                # exit or owner replacement during the authentication race
                if (
                    not identity.alive()
                    or str(daemon.GetNameOwner(
                        'org.kde.KWin', timeout=self.timeout,
                    )) != owner
                ):
                    raise PermissionError('compositor changed during authentication')
            # transfer the held ProcessFD only on success; failed identity
            # construction must not leak a process descriptor
            except Exception:
                identity.close()
                raise
            self.identity, self.owner, self.session = identity, owner, session
        # every later authentication checks the pinned process and bus ID;
        # mismatches fence all windows rather than guessing continuity
        if (owner != self.owner or not self.identity.alive()
                or str(daemon.GetId(timeout=self.timeout)) != self.session['bus']):
            self.state = 'different_compositor_session'
            for record in self.b.registry.managed_windows.values():
                record.presence = 'uncertain'
            self.changed()
            raise PermissionError('compositor session changed')
        return self.session

    @staticmethod
    def validate_checkpoint(data):
        """Validate all checkpoint records without publishing registry authority."""
        if not isinstance(data, dict):
            raise ValueError('checkpoint schema')
        # require exact top-level fields, protocol version and session keys;
        # exact int checks reject bool and malformed counters; at most 512
        # registrations may be restored from a single checkpoint
        # keep the checks in their original short-circuit order; earlier
        # structure guards prevent invalid indexing of later JSON fields
        # pylint: disable-next=too-many-boolean-expressions
        if (set(data) != {'protocol', 'session', 'source', 'next_id', 'records'}
            # JSON bool subclasses Python int, but is not a protocol number
            or not is_exact_int(data['protocol'])
            or data['protocol'] != 1
            or not isinstance(data['source'], str)
            or not data['source']
            or not isinstance(data['session'], dict)
            or set(data['session']) != {'bus', 'owner', 'pid', 'start', 'uid'}
            # the next managed-ID counter must be an exact integer
            or not is_exact_int(data['next_id'])
            or data['next_id'] < 1
            or not isinstance(data['records'], list)
            or len(data['records']) > 512
        ):
            raise ValueError('checkpoint schema')
        # build all indexes privately; duplicate UUIDs, managed aliases,
        # launch requests and reserved desktop/slot pairs are forbidden
        records = {}
        aliases = set()
        requests = set()
        slots = set()
        for item in data['records']:
            # persisted dataclass records must have the exact current shape;
            # never synthesize omitted ownership fields from guesses
            # fields() is the public dataclass inspection API; the maintainer
            # verified that it returns the same eleven names as the internal
            # __dataclass_fields__ mapping on the actual ManagedWindow class
            if (
                not isinstance(item, dict)
                or set(item) != {field.name for field in fields(ManagedWindow)}
            ):
                raise ValueError("incomplete checkpoint record")
            # ** unpacks the mapping into dataclass constructor keywords;
            # normalize stored observations to the historical allowlist
            r = ManagedWindow(**item)
            r.observation = historical_observation(r.observation)
            identifier = canonical_uuid(r.window_uuid)
            # require canonical UUID and win-NNN numbering below next_id;
            # reject repeated identities, invalid lifecycle classifications,
            # missing original PID or inconsistent observation UUID/class
            # preserve the validation order; earlier checks establish string
            # shape before later slicing, int conversion and field lookup
            # pylint: disable-next=too-many-boolean-expressions
            if (r.window_uuid != identifier or not isinstance(r.managed_id, str)
                    or not r.managed_id.startswith('win-') or not r.managed_id[4:].isdigit()
                    or not 1 <= int(r.managed_id[4:]) < data['next_id']
                    or r.managed_id != f'win-{int(r.managed_id[4:]):03d}'
                    or r.managed_id in aliases or identifier in records
                    or not isinstance(r.request_id, str) or not r.request_id
                    or r.request_id in requests
                    or r.presence not in ('present', 'missing', 'uncertain')
                    or r.placement not in ('succeeded', 'failed', 'not_requested', 'pending')
                    or r.observation.get('uuid') != identifier
                    # exact integer PID validation excludes JSON true/false
                    or not is_exact_int(r.observation.get('pid'))
                    or r.observation['pid'] <= 0
                    or not isinstance(r.observation.get('resource_class'), str)):
                raise ValueError('checkpoint identity')
            # slots are independent of window presence and cannot overlap;
            # exact positive integer bounds reject bool and out-of-range slots
            slot = (r.recipe.get('desktop'), r.recipe.get('slot'))
            # preserve the exact integer requirement for desktop/slot;
            # isinstance(v, int) would accept booleans in checkpoint JSON
            if any(not is_exact_int(v) or not 1 <= v <= 256 for v in slot) or slot in slots:
                raise ValueError('checkpoint reservations')
            # restore_intent is optional recipe metadata, not authority;
            # validate it and require the saved logical slot to match
            if r.restore_intent is not None:
                metadata = intent(r.restore_intent)
                if any(metadata[k] != r.recipe.get(k) for k in ('desktop', 'slot')):
                    raise ValueError('checkpoint intent mismatch')
                r.recipe.update({k: metadata[k] for k in ("program", "mode", "target", "layer")})
            # do not publish until every entry has passed validation;
            # these sets also catch duplicates in subsequent records
            records[identifier] = r
            aliases.add(r.managed_id)
            requests.add(r.request_id)
            slots.add(slot)
        return data, records

    def load(self):
        """validate a private runtime checkpoint before publishing records

        read_private() enforces private-file ownership, mode, type and size;
        JSON and every recovered registration are validated before any
        registry state is replaced

        historical observations cannot prove current presence or ownership;
        a pending placement is marked failed rather than resumed
        """
        # a checkpoint is a bounded private JSON document, not an executable
        # restoration script or an authenticated current-window inventory
        data, records = self.validate_checkpoint(json.loads(read_private(self.path)))
        # publish only after complete structural validation; preserve an
        # unmodified candidate copy for later native reconciliation
        # all live records start uncertain regardless of saved presence
        self.saved_session = data['session']
        self.candidates = deepcopy(records)
        for r in records.values():
            r.presence = 'uncertain'
            if r.placement == 'pending':
                r.placement = 'failed'  # interrupted work is not resumed
            r.connection = 'unknown'
            r.application_sessions = []
        # replace the registry indexes only after complete validation;
        # retain the monotonic next managed-ID number
        self.b.registry.managed_windows = records
        self.b.registry.uuid_by_managed_id = {r.managed_id: r.window_uuid for r in records.values()}
        # restore the registry's private monotonic allocator from a fully
        # validated checkpoint; aliases cannot be reused after restart
        # pylint: disable-next=protected-access
        self.b.registry._next_managed_number = data['next_id']

    def registering(self, record):
        """checkpoint a proposed registration before registry publication

        Args:
            record: ManagedWindow not yet added to the registry indexes

        Raises:
            RegistryError: session authentication or private checkpoint
                persistence failed; registration must not proceed

        persist(extra=record) writes the pending record and next counter;
        a failure fences subsequent registration attempts
        """
        try:
            # do not publish a new managed ID without a live authenticated
            # compositor session and reliable checkpoint state
            if self.session is None or self.error:
                raise ValueError('checkpoint unavailable')
            self.authenticate(self.owner)
            # include the pending registration before its registry insert;
            # persist() advances next_id in the serialized checkpoint
            self.persist(record)
        # translate lower-layer failures into the registry's explicit
        # registration refusal and retain the original exception as cause
        except Exception as exc:
            self.error = self.state = 'checkpoint_write_failed'
            raise RegistryError('registration checkpoint unavailable') from exc

    def changed(self):
        """persist a registry change when the live session is trustworthy

        this callback does not undo in-memory registry changes on write failure;
        it records an error that blocks later operations requiring durability
        """
        # no writes before authentication, after checkpoint failure or
        # when a checkpoint belongs to a different compositor session
        if (
            not self.session
            or self.error
            or (self.saved_session and self.saved_session != self.session)
        ):
            return
        # the active registry remains the in-memory authority;
        # persist() suppresses writes that change only transient observations
        try:
            self.persist()
        # all failed checkpoint writes fence later registration authority;
        # details stay internal and the in-memory registry is not rolled back
        # pylint: disable-next=broad-exception-caught
        except Exception:
            self.error = self.state = 'checkpoint_write_failed'

    def flush(self):
        """attempt a final private checkpoint during orderly broker shutdown

        force=True bypasses the authority-fingerprint comparison, but an
        identical complete serialized checkpoint is still not rewritten
        """
        # preserve the same session and error gates as changed();
        # shutdown does not recover authorization from a stale checkpoint
        if (
            self.session is not None
            and not self.error
            and (not self.saved_session or self.saved_session == self.session)
        ):
            try:
                self.persist(force=True)
            # an unsuccessful shutdown flush also fences future authority;
            # a failed durability attempt is not proof of saved state
            # pylint: disable-next=broad-exception-caught
            except Exception:
                self.error = self.state = 'checkpoint_write_failed'

    def persist(self, extra=None, force=False):
        """write a bounded historical checkpoint without live authority

        Args:
            extra: optional proposed registration not yet in the registry;
                its inclusion also increments the persisted next_id
            force: bypass the authority-fingerprint guard, but still skip
                writing bytes identical to the previous stored text

        atomic_private() performs private-file checks, fsync and atomic
        replacement; the checkpoint never transfers live credentials,
        ProcessFDs, application sessions or unbounded observation state
        """
        values = []
        # snapshot existing registrations and optionally include the
        # as-yet-unpublished registration supplied by registering()
        records = list(self.b.registry.managed_windows.values()) + ([extra] if extra else [])
        for record in records:
            item = asdict(record)
            # asdict() recursively copies dataclass members into plain data;
            # retain only historical, bounded identity and recipe fields
            # persisted observations must never be reused as live proof
            item['observation'] = historical_observation(item['observation'])

            # preserve the desktop/slot reservation and launch kind, not transient
            # target details; restore_intent, when present, is validated on load
            #
            # this dictionary comprehension iterates over every key/value pair
            # (k, v) in the original recipe; if the key satisfies the condition,
            # the pair is copied into the new dictionary; all other pairs are excluded
            item['recipe'] = {
                k: v for k, v in item['recipe'].items()
                if k in ('desktop', 'slot', 'program', 'mode')
            }

            # a restarted broker cannot inherit open connections or claims
            # that a former application session is still usable
            item['application_sessions'] = []
            item['connection'] = 'unknown'
            values.append(item)

        # emit the checkpoint's exact schema; int(extra is not None) is 1
        # only when including a proposed registration, preventing ID reuse
        text = json.dumps({
            'protocol': 1,
            'session': self.session,
            'source': self.b.observation_source,
            # the registry's private next-ID is part of the checkpoint;
            # one proposed record advances the durable value before insertion
            # pylint: disable-next=protected-access
            'next_id': self.b.registry._next_managed_number + int(extra is not None),
            'records': values,
        }, sort_keys=True)

        # compare the durable authority-relevant fields separately from
        # optional historical observation details; a window drag may update
        # the latter without changing registration authority
        authority = json.loads(text)
        for item in authority['records']:
            # only identity-bearing observation fields affect the fingerprint;
            # a JSON round-trip gives an independent mutable structure
            item['observation'] = {
                k: item['observation'][k]
                for k in ('uuid', 'pid', 'resource_class')
            }
        fingerprint = json.dumps(authority, sort_keys=True)

        # write only if authorization-relevant state changed (or force=True)
        # and the complete serialized bytes differ from the last successful
        # write; never update caches before atomic_private() succeeds
        if (force or fingerprint != self.last_authority) and text != self.last_text:
            atomic_private(self.path, text)
            self.last_text = text
            self.last_authority = fingerprint

    def _native(self):
        """Return the native inspection interface on the pinned KWin owner."""
        if str(self.daemon().GetNameOwner(
                'org.joetoo.KWinCloseNative', timeout=self.timeout,
        )) != self.owner:
            raise PermissionError('native owner mismatch')
        return self.interface(
            self.bus.get_object(
                self.owner, '/org/joetoo/KWinCloseNative', introspect=False,
            ),
            'org.joetoo.KWinCloseNative',
        )

    def _retirement_blocked(self, record):
        """Protect in-flight placement, launch and managed-close transactions."""
        # The existing close admission guard also accounts for initial layout
        # and correlation work. Do not remove a record those paths may need.
        # pylint: disable-next=protected-access
        close = self.b._managed_close
        return record.placement == 'pending' or close.busy() or close.other_busy()

    def _retire_absent(self, record):
        """Retire the exact registration after the caller proves native absence."""
        # Both the current registry identity and the observed absence must
        # still agree. Retirement checks the reverse index and placement.
        identifier = record.window_uuid
        if (self.b.registry.managed_windows.get(identifier) is not record
                or identifier in self.b.observed_windows):
            return
        record.presence = 'missing'
        try:
            self.b.registry.retire_missing(
                record.managed_id, window_uuid=identifier,
                request_id=record.request_id,
            )
        except RegistryError:
            record.presence = 'uncertain'
            self.changed()

    def confirm_removed(self, sender, identifier):
        """verify an observed window removal before retiring its registration

        Args:
            sender: unique D-Bus sender of the ordered KWin removal event
            identifier: canonical UUID of the removed window

        Returns:
            None; native inspection and any deferred attempts are handled
            through callbacks

        a removal event from the resident KWin script is evidence of absence
        but is not sufficient by itself to authorize retirement

        inspect the exact window UUID through the native interface belonging
        to the previously authenticated KWin process and D-Bus owner

        defer verification of this registration while conflicting launch,
        placement or managed-close transactions remain active

        retire the registration and release its desktop/slot reservation
        only when native absence is verified and current broker evidence
        remains consistent with that absence

        this function does not close windows or poll the complete inventory
        """
        # look up the managed registration by window UUID;
        # an unmanaged or already retired window requires no further action
        record = self.b.registry.managed_windows.get(identifier)
        if record is None:
            return

        # capture the current reconciliation generation and observation source
        # so deferred attempts and asynchronous replies can detect whether
        # the inventory or its source has subsequently been superseded
        generation = self.generation
        source = self.b.observation_source

        # establish the deadline beyond which no further inspection attempts
        # may begin; absence_wait is the configured retry budget in seconds;
        # monotonic() avoids interference from system clock adjustments
        deadline = time.monotonic() + self.absence_wait

        def applicable():
            """determine whether the pending removal verification remains valid

            Returns:
                bool: True if the original registration and observation context
                remain applicable; False if subsequent changes invalidate them

            this nested predicate uses a Python closure to access variables
            from the enclosing confirm_removed() method without receiving
            them as explicit arguments
            """

            # require recovery to remain free of recorded errors and in a
            # permitted state; a new reconciliation generation, unsynchronized
            # inventory or changed observation source invalidates this operation

            # require the registry to retain the exact same registration object;
            # the Python 'is' operator compares object identity, not field values

            # require the UUID to remain absent from the observed inventory;
            # observed absence alone does not establish verified native absence

            # all conditions must be true; short-circuit evaluation of 'and'
            # stops evaluating the expression at the first false condition

            # retain these related safety checks together as one predicate
            # pylint: disable-next=too-many-boolean-expressions
            return (not self.error and generation == self.generation
                    and self.state in ('ready', 'reconciling')
                    and self.b.observation_synced
                    and source == self.b.observation_source
                    and self.b.registry.managed_windows.get(identifier) is record
                    and identifier not in self.b.observed_windows)

        def defer():
            """schedule a deferred removal-verification attempt

            Returns:
                None; registers a timer with the GLib event loop if the
                original removal-verification context remains valid

            this nested function uses a closure to access self,
            applicable() and attempt() from confirm_removed()
            """
            # schedule a retry only for an applicable, blocked removal;
            # GLib may be unavailable during isolated testing
            # this timer does not poll the KWin window inventory
            if self.glib is not None and applicable():
                # reuse the D-Bus timeout as the retry interval;
                # convert seconds to integer milliseconds
                #
                # pass attempt as a function reference, not a function call;
                # GLib invokes it later through its event loop
                #
                # attempt() returns True to retain the timer for another
                # invocation or False to remove it
                self.glib.timeout_add(int(self.timeout * 1000), attempt)

        def received(raw):
            """process the native inspection response for a removed window

            Args:
                raw: native Inspect() response containing JSON-encoded
                     window inspection results; an empty JSON object may
                     be supplied by the inspection error handler

            Returns:
                None; either retires the registration, defers verification,
                marks presence uncertain or disregards an obsolete reply

            this nested callback uses a closure to retain access to the
            original sender, identifier, registration and observation context

            native absence must be verified before retiring a registration
            and releasing its associated desktop/slot reservation
            """
            # disregard a reply if the original removal-verification
            # context is no longer valid
            if not applicable():
                return

            try:
                # renew authentication of the original KWin event sender;
                # the compositor process and D-Bus owner must remain valid
                self.authenticate(sender)

                # confirm that the native inspection interface still
                # belongs to the previously authenticated KWin owner
                self._native()

                # authentication may have invalidated the recovery context;
                # recheck applicability before acting on the reply
                if not applicable():
                    return

                # defer retirement while recovery is incomplete or another
                # transaction may still depend on this registration;
                # obtain fresh native proof after the conflicting work ends,
                # rather than retaining this potentially outdated response
                if self.state != 'ready' or self._retirement_blocked(record):
                    defer()
                    return

                # convert the D-Bus response to a Python string, then decode
                # its JSON content into Python data
                answer = json.loads(str(raw))

                # require both an explicit native report of absence and
                # an exact match of the inspected window UUID;
                # dict.get() returns None when a requested key is absent,
                # so an incomplete dictionary cannot satisfy these checks
                if (answer.get('state') == 'missing'
                        and answer.get('uuid') == identifier):

                    # retire the exact registration and release its logical
                    # desktop/slot reservation, subject to final safeguards
                    # within _retire_absent()
                    self._retire_absent(record)
                    return

            # authentication, inspection-interface or response-processing
            # failures must not authorize retirement or slot release;
            # catch unexpected exceptions at this asynchronous callback
            # boundary and proceed to the uncertainty handling below
            # pylint: disable-next=broad-exception-caught
            except Exception:
                pass

            # no conclusive native proof of absence was established;
            # if the original context remains valid, retain the registration
            # and its slot reservation but mark window presence uncertain
            if applicable():
                self.b.registry.set_presence(identifier, 'uncertain')

        def attempt():
            """attempt native verification of an observed window removal

            Returns:
                bool: True if conflicting work requires another attempt;
                False if no further invocation by this timer is needed

            this nested function is initially called directly by
            confirm_removed(); it may subsequently be invoked by GLib
            as a timer callback scheduled through defer()

            a False return does not necessarily indicate failure;
            successful asynchronous dispatch also returns False because
            received() assumes responsibility for processing the reply
            """
            # stop attempting verification if the original context is
            # no longer applicable or the retry deadline has expired
            if not applicable() or time.monotonic() >= deadline:
                return False

            # obtain the broker's managed-close transaction controller;
            # intentionally access its private implementation state
            # pylint: disable-next=protected-access
            close = self.b._managed_close

            # cleanup_uncertain indicates that native close cleanup
            # remains unresolved; do not repeatedly attempt retirement
            # while the broker cannot establish safe cleanup
            if close.job and close.job['state'] == 'cleanup_uncertain':
                return False

            try:
                # defer verification while recovery is incomplete or
                # another transaction may depend on this registration;
                # True requests another invocation of this function
                if self.state != 'ready' or self._retirement_blocked(record):
                    return True

                # renew authentication of the KWin process and D-Bus
                # owner before requesting native inspection
                self.authenticate(sender)

                # authentication may invalidate the original context;
                # recheck applicability before dispatching inspection
                if applicable():

                    # request asynchronous native inspection of the exact
                    # window UUID through the authenticated native owner
                    #
                    # reply_handler receives the inspection response;
                    # pass received as a function reference for later
                    # invocation rather than calling it immediately
                    #
                    # the lambda accepts any positional error arguments
                    # (*unused), discards them and calls received() with
                    # an empty JSON object representing unproved absence
                    #
                    # timeout limits the wait for the D-Bus response
                    self._native().Inspect(
                        identifier, reply_handler=received,
                        error_handler=lambda *unused: received('{}'),
                        timeout=self.timeout,
                    )

            # handle synchronous authentication or dispatch exceptions
            # through the same conservative uncertainty-handling path
            # used for unsuccessful asynchronous inspection;
            # a failed dispatch is not proof of native absence
            # pylint: disable-next=broad-exception-caught
            except Exception:
                received('{}')

            # stop this timer after dispatch or unsuccessful verification;
            # received() may independently schedule another attempt
            return False

        # attempt verification immediately rather than introducing an
        # unnecessary initial delay; schedule a timer only if attempt()
        # reports that conflicting work requires another invocation
        if attempt():
            defer()

    # coordinate native inspection replies, candidate registrations and
    # their common timeout within one generation-fenced reconciliation;
    # separating these merely to reduce the statement count would obscure
    # their shared state and asynchronous completion conditions;
    # consider smaller implementation units in version 2
    def inventory(self, sender):  # pylint: disable=too-many-statements
        """reconcile historical registrations against current KWin inventory

        Args:
            sender: unique D-Bus sender of the full KWin inventory

        Returns:
            None; reconciliation may continue asynchronously through
            native inspection replies and the GLib expiration callback

        Raises:
            PermissionError or other authentication exceptions if the
            initial KWin sender/process authentication fails

        the broker has already received the resident's full observed
        window inventory before invoking this method

        historical registrations retain their associated desktop/slot
        reservations but do not establish current window presence

        require agreement between the historical registration, current
        broker observation and native inspection through the previously
        authenticated KWin process and D-Bus owner

        verified presence reestablishes the registration's current
        identity; verified absence permits retirement of the registration
        and release of its slot when no conflicting transaction is active

        retain registrations whose presence cannot be established;
        do not launch replacement windows or close existing windows

        a reconciliation generation identifies one inventory pass;
        callbacks belonging to superseded generations cannot update
        the current reconciliation state

        a bounded timer may complete reconciliation while some
        registrations remain uncertain; ready does not mean that
        every historical registration was successfully recovered
        """
        # a recorded checkpoint failure prevents reconciliation from
        # establishing new management authority; preserve the failure
        # state rather than replacing it with a new reconciliation state
        if self.error:
            return

        # authenticate the sender as the current unique D-Bus owner of
        # KWin and establish or verify continuity of its process identity;
        # authentication failure prevents this inventory pass from starting
        self.authenticate(sender)

        # increment the generation to invalidate callbacks associated
        # with earlier inventory passes; capture the new generation and
        # observation source in local variables for use by nested functions
        self.generation += 1
        generation = self.generation
        source = self.b.observation_source

        # record the start of reconciliation and the observation stream's
        # current source and revision; subsequent ordered events must
        # remain consistent with this observation context
        self.state = 'reconciling'
        self.observation_source = source
        self.revision = self.b.observation_revision

        # compare the historical session fingerprint loaded from disk
        # with the currently authenticated KWin session fingerprint;
        # a checkpoint from another compositor session may retain its
        # desktop/slot reservations but cannot establish live authority
        if self.saved_session and self.saved_session != self.session:
            self.state = 'different_compositor_session'
            return  # preserve registrations and their reservations

        # capture a list of the current managed registration objects;
        # list() creates a separate collection for iteration, allowing
        # verified-absent registrations to be removed from the registry
        # without modifying the dictionary being directly iterated
        records = list(self.b.registry.managed_windows.values())

        # count registrations whose native inspection results have not
        # yet been processed; remaining is a completion counter, not
        # a count of successfully recovered windows
        self.remaining = len(records)

        # GLib may be omitted during isolated testing;
        # when available, establish a timer to bound the duration
        # of an incomplete reconciliation pass
        if self.glib is not None:

            def expired():
                """finish or invalidate an incomplete reconciliation pass

                Returns:
                    bool: always False, instructing GLib to remove this
                    timer after its invocation

                this nested callback uses a closure to retain access to
                the original generation, sender and Recovery instance

                expiration does not constitute proof of window presence
                or absence; unresolved registrations retain their slots
                """
                # an earlier generation's timer must not modify a newer
                # reconciliation pass; a pass that already completed
                # requires no additional expiration processing
                if generation == self.generation and self.state == 'reconciling':
                    try:
                        # renew authentication before allowing expiration
                        # to transition the reconciliation state to ready
                        self.authenticate(sender)

                    # authentication failure at the timeout boundary
                    # prevents the broker from trusting current presence;
                    # retain registrations but withdraw their claimed
                    # presence instead of declaring reconciliation ready
                    # pylint: disable-next=broad-exception-caught
                    except Exception:
                        for record in self.b.registry.managed_windows.values():
                            record.presence = 'uncertain'

                        # preserve a more specific failure state that
                        # authenticate() may already have established
                        if self.state == 'reconciling':
                            self.state = 'identity_unverified'

                        # remove the expiration timer without declaring
                        # successful reconciliation
                        return False

                    # advance the generation to invalidate outstanding
                    # native inspection callbacks; late replies must not
                    # establish authority after this pass has expired
                    self.generation += 1

                    # discard temporary historical candidate copies;
                    # this does not remove managed registrations or
                    # release their associated desktop/slot reservations
                    self.candidates = {}

                    # finish the reconciliation pass even if some
                    # registrations remain unresolved; ready describes
                    # completion of the pass, not verified presence of
                    # every registered window
                    self.state = 'ready'

                    # notify checkpoint persistence of the resulting
                    # registry state; changed() applies its own session,
                    # error and private-checkpoint durability safeguards
                    self.changed()

                # GLib removes this timer when the callback returns False;
                # expiration is a one-time action, not a repeating timer
                return False

            # convert the D-Bus timeout from seconds to integer
            # milliseconds, as required by GLib.timeout_add();
            # pass expired as a function reference for later invocation
            self.glib.timeout_add(int(self.timeout * 1000), expired)

        # if there are no managed registrations, no native inspection
        # replies are needed; complete the pass immediately and allow
        # changed() to persist the empty registry checkpoint if necessary
        #
        # any expiration timer already scheduled above will subsequently
        # find that the state is no longer reconciling and do nothing
        if not records:
            self.state = 'ready'
            self.changed()

        def applicable():
            """determine whether a reply belongs to the current pass

            Returns:
                bool: True if the original reconciliation generation
                and observation source remain current and reconciliation
                is still in progress; otherwise False

            this nested predicate accesses the original generation
            and source through a closure
            """
            # reject replies belonging to an earlier inventory generation,
            # a superseded observation source or a completed/invalidated
            # reconciliation pass
            #
            # this predicate establishes callback applicability, not
            # native authentication or proof of window presence
            return (generation == self.generation and source == self.b.observation_source
                    and self.state == 'reconciling')

        # initiate a separate native inspection for each managed
        # registration captured at the start of this reconciliation pass
        for record in records:

            # retrieve the historical candidate associated with this UUID;
            # if no saved candidate exists, use an independent deep copy
            # of the current registration as the comparison reference
            #
            # deepcopy(record) is evaluated when get() is called, even
            # if the dictionary already contains the requested UUID
            prior = self.candidates.get(record.window_uuid, deepcopy(record))

            # withdraw the live presence assertion before inspecting
            # this window; historical presence is not sufficient evidence
            # of current presence, but retain its registration and slot
            record.presence = 'uncertain'

            def received(raw, r=record, previous=prior):
                """process one registration's native inspection response

                Args:
                    raw: JSON-encoded native Inspect() response; an
                         empty JSON object represents unsuccessful
                         inspection or otherwise unproved identity
                    r: registration object captured for this iteration
                    previous: historical candidate for identity comparison

                Returns:
                    None; may reestablish presence, retire the
                    registration, defer retirement or retain uncertainty

                each invocation processes the inspection evidence for
                one registration within the current reconciliation pass

                Note:
                the default argument expressions r=record and
                previous=prior are evaluated when Python executes the
                def statement, not when the callback is later invoked
                (so their *defined value is preserved for use during
                 the callback!!)

                each loop iteration thus creates a separate
                received() function with its own retained references
                to the registration and its historical candidate

                D-Bus may invoke these callbacks after the loop has
                completed, and replies may arrive out of order

                without these default arguments (as Python formally
                refers to them), the callbacks would look up record
                and prior at execution time (instead of using the
                values we have preserved), potentially
                accessing the last registration processed by the loop
                rather than the registration intended for that callback

                the default arguments capture object references, not
                independent copies of the objects' contents
                """
                # disregard responses belonging to a superseded or
                # already completed reconciliation pass
                if not applicable():
                    return

                try:
                    # renew authentication of the original inventory
                    # sender and verify that the native interface still
                    # belongs to the authenticated KWin D-Bus owner
                    self.authenticate(sender)
                    self._native()

                    # authentication may invalidate the reconciliation
                    # context; recheck before modifying registry state
                    if not applicable():
                        return

                    # verify that the current registry still contains
                    # the exact registration object captured by this
                    # callback; 'is not' compares object identity,
                    # not equality of the objects' field values
                    if self.b.registry.managed_windows.get(r.window_uuid) is not r:
                        raise RegistryError('reconciliation record changed')

                    # convert the native D-Bus response to a Python
                    # string and decode its JSON content;
                    # a is the native inspection result
                    a = json.loads(str(raw))

                    # retrieve the current resident observation for this
                    # UUID from the broker's observed window inventory;
                    # observed is None if no such observation exists
                    observed = self.b.observed_windows.get(r.window_uuid)

                    # establish current presence only when the historical
                    # registration, current resident observation and
                    # native inspection evidence agree
                    #
                    # a prior positive registration establishes the
                    # historical candidate identity; its saved presence
                    # flag does not determine the current outcome
                    #
                    # require a current observation, explicit native
                    # presence, exact UUID, matching process ID and
                    # resource class, and a supported native backend
                    #
                    # preserve these related identity checks together
                    # as one short-circuit Boolean expression
                    # pylint: disable-next=too-many-boolean-expressions
                    if (observed
                            and a.get('state') == 'present' and a.get('uuid') == r.window_uuid
                            # require the exact int type because Python
                            # bool is a subclass of int; JSON true/false
                            # must not be accepted as numeric process IDs
                            and is_exact_int(a.get('pid'))
                            # chained equality requires agreement among
                            # the native, historical and observed PIDs
                            and a['pid'] == previous.observation['pid'] == observed['pid']
                            # require the same three-way agreement for
                            # the application's resource class
                            and a.get('class') == previous.observation['resource_class']
                                == observed['resource_class']
                            and a.get('backend') in ('x11', 'wayland')):

                        # prepare an independent copy of the current
                        # observation before publishing verified presence
                        observation = deepcopy(observed)

                        # look for the original launch request reference;
                        # a broker restart may have discarded the original
                        # in-memory request record while preserving its
                        # ID in the historical window registration
                        request = self.b.registry.requests.get(r.request_id)

                        if request is None:
                            # reconstruct the minimal completed launch
                            # request reference required by the registry
                            #
                            # constructor arguments, in declared order:
                            # request_id, source, baseline, recipe,
                            # run_id, state, launch_pid and result
                            #
                            # use an empty immutable frozenset for the
                            # unavailable pre-launch UUID baseline;
                            # do not invent original launch history
                            #
                            # retain the historical request/run identity
                            # and recipe, use the verified current PID,
                            # and associate the succeeded request with
                            # the existing managed ID
                            request = LaunchRequest(
                                r.request_id, source, frozenset(), deepcopy(r.recipe),
                                r.run_id, 'succeeded', observation['pid'], r.managed_id,
                            )

                        # an existing request must already be succeeded
                        # and associated with this exact managed ID;
                        # do not overwrite contradictory request history
                        elif request.state != 'succeeded' or request.result != r.managed_id:
                            raise RegistryError('recovery request identity mismatch')

                        # publish the completed request reference and
                        # verified observation before asserting presence;
                        # request construction or validation failure
                        # must not leave the registration marked present
                        self.b.registry.requests[r.request_id] = request
                        r.observation = observation
                        r.presence = 'present'

                    # alternatively, establish verified absence when
                    # native inspection explicitly reports the exact
                    # UUID missing and the resident inventory contains
                    # no current observation of that UUID
                    #
                    # the absence of a resident observation alone
                    # does not authorize retirement
                    elif (
                        a.get('state') == 'missing'
                        and a.get('uuid') == r.window_uuid
                        and not observed
                    ):
                        # record the established absence before deciding
                        # whether immediate retirement is permitted
                        r.presence = 'missing'

                        # an unfinished launch, placement or managed-close
                        # transaction may still depend on this registration;
                        # defer retirement and obtain fresh native proof
                        # after the conflicting work has settled
                        if self._retirement_blocked(r):
                            self.confirm_removed(sender, r.window_uuid)
                        else:
                            # retire the exact verified-absent registration
                            # and release its associated slot, subject to
                            # the registry's final retirement safeguards
                            self._retire_absent(r)

                # authentication, JSON decoding, identity comparison
                # or request reconstruction failures must not establish
                # unsupported authority or escape this callback;
                # retain unresolved registrations and continue to the
                # reconciliation completion accounting below
                # pylint: disable-next=broad-exception-caught
                except Exception:
                    pass

                # the preceding processing may have invalidated the
                # generation or changed the recovery state;
                # do not update the completion counter of a newer
                # or invalidated reconciliation pass
                if not applicable():
                    return

                # count this inspection as processed regardless of whether
                # it established presence, established absence or left
                # the registration unresolved
                self.remaining -= 1

                # when all expected replies have been processed, finish
                # the reconciliation pass and discard temporary candidate
                # copies; unresolved registrations remain in the registry
                if self.remaining == 0:
                    self.state = 'ready'
                    self.candidates = {}

                    # allow the resulting registry state to be persisted;
                    # changed() may record a checkpoint failure instead
                    # of leaving recovery in the ready state
                    self.changed()

            # obtain the native inspection interface belonging to the
            # previously authenticated KWin D-Bus owner; do not silently
            # accept an interface supplied by a replacement connection
            try:
                native = self._native()

                # dispatch asynchronous inspection of this exact UUID;
                # reply_handler receives the result through the callback
                # created specifically for this loop iteration
                #
                # the error-handler lambda accepts and ignores positional
                # error arguments; its callback default argument captures
                # this iteration's received function at definition time
                #
                # supply an empty JSON object when inspection fails;
                # this cannot establish native presence or absence but
                # allows the same callback to perform completion accounting
                native.Inspect(
                    record.window_uuid,
                    reply_handler=received,
                    error_handler=lambda *unused, callback=received: callback('{}'),
                    timeout=self.timeout,
                )

            # synchronous native-interface lookup or dispatch failures
            # must follow the same unproved-inspection path as failed
            # asynchronous replies; otherwise a failed dispatch could
            # leave the reconciliation completion counter outstanding
            # pylint: disable-next=broad-exception-caught
            except Exception:
                received('{}')

    def event(self, source, revision):
        """determine whether a broker lifecycle observation may be processed

        Args:
            source: identifier of the resident KWin observation stream
                from which the event originated
            revision: integer sequence number assigned to the event
                within that observation stream

        Returns:
            bool: True if the event belongs to the current observation
                source, is the next sequential event and recovery is
                in a state permitting event processing;
                False if any of these conditions is not satisfied

        this method checks observation-stream continuity, not the
        authenticity of the D-Bus sender or native window identity

        a missing event may conceal a window disappearance or identity
        change; invalidate previously established presence and require
        a new full authenticated inventory before accepting more events

        preserve historical registrations and their desktop/slot
        reservations while current window presence remains uncertain
        """
        # reject events from a different observation source and events
        # whose revision is equal to or older than the last accepted
        # revision; these may be duplicate, obsolete or delayed events
        #
        # disregard them without invalidating the current reconciliation
        # generation or changing the last accepted revision
        if source != self.observation_source or revision <= self.revision:
            return False

        # at this point the event belongs to the current source and has
        # a newer revision; require it to be exactly one greater than
        # the last accepted revision
        #
        # a gap in the sequence indicates that one or more observations
        # were missed; the broker can no longer rely on the continuity
        # of its existing knowledge of window presence
        if revision != self.revision + 1:

            # increment the generation to invalidate outstanding
            # asynchronous reconciliation and removal callbacks
            self.generation += 1

            # preserve independent deep copies of the current managed
            # registrations for subsequent native identity comparison;
            # copy them before changing their live presence attributes
            self.candidates = deepcopy(self.b.registry.managed_windows)

            # withdraw all current presence assertions without removing
            # registrations or releasing their desktop/slot reservations
            for record in self.b.registry.managed_windows.values():
                record.presence = 'uncertain'

            # prevent further lifecycle event admission until a new
            # full authenticated inventory establishes a valid context;
            # this assignment does not itself request that inventory
            self.state = 'awaiting_authenticated_inventory'

            # notify checkpoint persistence of the changed presence
            # information, subject to its session and durability guards
            self.changed()

            # reject the event that exposed the revision gap;
            # do not advance the last accepted revision
            return False

        # source and revision continuity are necessary but not sufficient;
        # recovery must also be in a state that permits event processing
        #
        # ready permits normal lifecycle observations;
        # reconciling permits ordered observations while native
        # inspection of historical registrations is still in progress
        if self.state not in ('ready', 'reconciling'):
            return False

        # advance the last accepted revision only after all admission
        # checks succeed; return True to permit the calling broker
        # method to continue processing this observation
        self.revision = revision
        return True

    def guard(self):
        """require recovery readiness before permitting dependent operations

        Returns:
            None if the recovery readiness and identity checks succeed;
            normal return permits the calling method to continue

        Raises:
            ValueError: recovery is not ready or checkpointing has failed
            PermissionError: previously authenticated KWin identity
                or D-Bus owner continuity cannot be established
            other exceptions: D-Bus or process-identity verification fails

        this method acts as an admission guard; it prevents operations
        that depend on trustworthy recovered registry state from proceeding
        when the necessary conditions cannot be established

        authentication of the requesting caller is the responsibility
        of the invoking broker method; this guard verifies recovery
        readiness and continuity of the authenticated KWin identity
        """
        # if a KWin process identity has already been established,
        # renew authentication using its previously recorded D-Bus owner;
        # do not rely solely on successful authentication during an
        # earlier inventory reconciliation
        #
        # authenticate() checks process liveness and identity continuity,
        # and may raise an exception or invalidate recovery state
        if self.identity is not None:
            self.authenticate(self.owner)

        # require completed reconciliation and no recorded checkpoint
        # error; either condition failing prevents operations that
        # depend on trustworthy recovered registry state
        #
        # perform this check after authentication because authentication
        # may itself invalidate the previously established recovery state
        if self.state != 'ready' or self.error:
            raise ValueError('recovery unavailable or unresolved')

        # reaching the end without raising an exception indicates that
        # the guard checks succeeded; Python implicitly returns None

    def export(self, sender):
        """generate an authenticated recipe-only snapshot for the operator

        Args:
            sender: unique D-Bus connection name of the process
                requesting snapshot export

        Returns:
            str: generated Bash configuration text containing validated
                launch recipes and their effective configuration settings

        Raises:
            ValueError: recovery, transaction state, placement,
                observation, native identity or recipe validation
                cannot support a safe and complete snapshot
            PermissionError: caller or compositor identity rejected
            NotImplementedError: required caller ProcessFD unavailable
            other exceptions: D-Bus, process identity or serialization
                operations fail

        called by ExportManagedSnapshot() in joetoo-kwind as part of
        the operator's -S snapshot-save operation

        authenticate the requesting process and verify every managed
        registration against current observations and native evidence;
        reject the entire export if any registration cannot be verified
        or its launch recipe cannot be faithfully reconstructed

        export launch recipes and effective policy, not current window
        geometry, live window identities or application connections

        this method returns snapshot text to the requesting process;
        it does not publish the snapshot file, launch or close windows,
        retire registrations or release desktop/slot reservations
        """
        # import the shared process-identity helper locally because it
        # is needed only on credential-bearing execution paths;
        # preserve existing import-time dependencies for other consumers
        #
        # CallerIdentity requires a live same-UID nonroot process,
        # a bus-supplied ProcessFD and stable process start time
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_rdp_launch import CallerIdentity

        # obtain credentials for the requesting D-Bus connection
        # from the session-bus daemon, rather than trusting process
        # identity information supplied by the requesting application
        #
        # CallerIdentity takes ownership of the supplied ProcessFD;
        # this descriptor identifies the particular process even if
        # its numeric PID might subsequently be reused
        #
        # the constructor releases its descriptor if construction fails;
        # after successful construction, the finally block below assumes
        # responsibility for releasing it
        caller = CallerIdentity(
            self.daemon().GetConnectionCredentials(sender, timeout=self.timeout)
        )

        try:
            # require completed recovery, no recorded checkpoint error
            # and continuity of the previously authenticated KWin identity;
            # guard() raises an exception rather than returning False
            self.guard()

            # require the requesting process to remain alive and retain
            # its authenticated identity
            #
            # require synchronized broker observations and no conflicting
            # launch, placement, layout, correlation or managed-close work;
            # exporting during such work could produce an incomplete or
            # internally inconsistent collection of launch recipes
            #
            # intentionally consult the broker-owned managed-close
            # controller's admission checks rather than maintaining
            # a separate and potentially inconsistent set of busy checks
            if (
                not caller.alive()
                or not self.b.observation_synced
                # pylint: disable-next=protected-access
                or self.b._managed_close.other_busy()
                # pylint: disable-next=protected-access
                or self.b._managed_close.busy()
            ):
                raise ValueError('busy or unverified snapshot')

            # renew KWin process and D-Bus owner authentication before
            # beginning native inspection of the managed registrations
            self.authenticate(self.owner)

            # accumulate independently validated launch recipes;
            # no snapshot text is returned until all entries pass validation
            entries = []

            # capture the observation source and revision as a tuple;
            # both values must remain unchanged throughout inspection
            #
            # a changed source may indicate a different resident stream;
            # a changed revision indicates that the broker has processed
            # a subsequent observation within that stream
            revision = (self.b.observation_source, self.b.observation_revision)

            # resolve the unique D-Bus owner of the native inspection
            # service and require it to match the authenticated KWin owner;
            # the well-known service name alone does not establish identity
            if (
                str(self.daemon().GetNameOwner(
                    "org.joetoo.KWinCloseNative", timeout=self.timeout,
                )) != self.owner
            ):
                raise ValueError("native identity unavailable")

            # obtain the native inspection interface using KWin's
            # authenticated unique D-Bus owner rather than the
            # potentially reassignable well-known service name
            #
            # introspect=False avoids requesting interface metadata;
            # the expected object path and interface are already known
            native = self.interface(
                self.bus.get_object(
                    self.owner, "/org/joetoo/KWinCloseNative", introspect=False,
                ),
                "org.joetoo.KWinCloseNative",
            )

            # examine every managed registration, not every window in
            # the resident's observed inventory;
            #
            # r is the current ManagedWindow registration object;
            # one unverifiable or unrestorable registration causes
            # rejection of the entire snapshot rather than silently
            # omitting that registration from the exported arrangement
            for r in self.b.registry.managed_windows.values():

                # require verified presence, successful placement and
                # complete saved launch-intent metadata;
                #
                # presence establishes current knowledge of the window;
                # placement records the outcome of its placement operation;
                # restore_intent describes how to create a new instance
                if (
                    r.presence != 'present'
                    or r.placement != 'succeeded'
                    or r.restore_intent is None
                ):
                    raise ValueError('incomplete or unrestorable arrangement')

                # retrieve the current resident observation by exact UUID;
                # get() returns None when the UUID is not observed
                observed = self.b.observed_windows.get(r.window_uuid)

                # require the window to occupy exactly its intended
                # logical desktop, rather than a different desktop,
                # multiple desktops or all desktops
                #
                # [r.recipe['desktop']] constructs a one-element list;
                # list equality therefore requires exactly that desktop
                #
                # do not export the original recipe as a faithful
                # arrangement if current desktop membership disagrees
                # with its recorded intended desktop
                if (
                    not observed
                    or observed['desktops'] != [r.recipe['desktop']]
                    or observed['on_all_desktops']
                ):
                    raise ValueError('changed desktop or uncertain arrangement')

                # synchronously inspect the exact window UUID through
                # the authenticated native D-Bus interface;
                #
                # unlike the asynchronous inspection in inventory(),
                # this call waits for its response before proceeding
                # to the next registration, subject to the D-Bus timeout
                #
                # convert the returned D-Bus string to a Python string
                # and decode its JSON content into inspection data
                proof = json.loads(str(native.Inspect(r.window_uuid, timeout=self.timeout)))

                # reject the native inspection result if any required
                # identity condition fails;
                #
                # require explicit native presence and the exact UUID;
                # compare the native PID and resource class against
                # the identity retained in the managed registration
                #
                # the 'or' expression short-circuits at the first failed
                # condition; an earlier type check also protects the
                # subsequent direct access to proof["pid"]
                if (proof.get("state") != "present" or proof.get("uuid") != r.window_uuid
                        # require the exact int type because Python bool
                        # is a subclass of int; JSON true/false must
                        # not be accepted as numeric process IDs
                        or not is_exact_int(proof.get("pid"))
                        or proof["pid"] != r.observation["pid"]
                        or proof.get("class") != r.observation["resource_class"]):
                    raise ValueError("native identity unverified")

                # intent() in joetoo_kwin_persistence validates the
                # complete original launch recipe and effective settings,
                # then returns an independent deep copy of that metadata
                #
                # append() adds the validated recipe dictionary to the
                # entries list without modifying the original registration
                #
                # native identity evidence authorizes this recipe export;
                # it does not authorize closing or modifying the window
                entries.append(intent(r.restore_intent))

            # renew KWin authentication after inspecting all registrations;
            # do not rely solely on the authentication established before
            # the potentially lengthy sequence of native inspections
            self.authenticate(self.owner)

            # confirm that the requesting process remains alive and that
            # the broker's observation source and revision have not changed
            # since inspection began
            #
            # tuple inequality detects a change in either component;
            # reject the export rather than knowingly combining evidence
            # from different observation contexts
            if (
                not caller.alive()
                or revision != (self.b.observation_source, self.b.observation_revision)
            ):
                raise ValueError("inventory changed during export")

            # supply the collected recipes using the protocol-1 input
            # structure accepted by the persistence module;
            #
            # snapshot_text() validates and normalizes the collection
            # into the current protocol-2 snapshot representation,
            # with common effective settings stored at session level
            #
            # serialization also rejects empty or oversized collections,
            # duplicate desktop/slot associations and incompatible settings
            #
            # return generated, quoted Bash assignments and recipe arrays;
            # this method neither executes Bash nor publishes a file
            return snapshot_text({'protocol': 1, 'entries': entries})

        # Python executes finally whether the try block returns normally
        # or raises an exception;
        #
        # release the ProcessFD owned by CallerIdentity before leaving
        # export(); closing this descriptor releases our reference to
        # the requesting process but does not terminate that process
        finally:
            caller.close()

# Administrative reset is a client of the existing broker, not another
# registry writer. Keep its dependencies lazy on ordinary broker startup.
class ResetSession:
    """Pin the live KWin and broker connections for an operator reset."""

    def __init__(self, bus, interface, identity_factory):
        self.bus = bus
        self.interface = interface
        self.identity_factory = identity_factory
        self.daemon = interface(bus.get_object('org.freedesktop.DBus',
                                '/org/freedesktop/DBus', introspect=False),
                                'org.freedesktop.DBus')
        self.kwin_owner, self.kwin_identity = self.pin('org.kde.KWin')
        try:
            self.session = {
                'bus': str(self.daemon.GetId(timeout=3)),
                'owner': self.kwin_owner, 'pid': self.kwin_identity.pid,
                'start': self.kwin_identity.start, 'uid': os.geteuid(),
            }
            self.ensure_kwin()
        except Exception:
            self.kwin_identity.close()
            raise

    def close(self):
        """Release the pinned compositor ProcessFD without signalling it."""
        self.kwin_identity.close()

    def owner(self, name):
        """Resolve a unique service owner on this connection."""
        return str(self.daemon.GetNameOwner(name, timeout=3))

    def ensure_owner(self, name, owner, identity):
        """Refuse owner replacement or loss of process continuity."""
        if self.owner(name) != owner or not identity.alive():
            raise ValueError('service owner changed during reset: ' + name)

    def pin(self, name):
        """Use the established same-user ProcessFD authentication contract."""
        owner = self.owner(name)
        identity = self.identity_factory(
            self.daemon.GetConnectionCredentials(owner, timeout=3))
        try:
            self.ensure_owner(name, owner, identity)
        except Exception:
            identity.close()
            raise
        return owner, identity

    def ensure_kwin(self):
        """Require the original live compositor and session bus."""
        self.ensure_owner('org.kde.KWin', self.kwin_owner, self.kwin_identity)
        if str(self.daemon.GetId(timeout=3)) != self.session['bus']:
            raise ValueError('session bus changed during reset')

    def broker_present(self):
        """Ask the bus daemon whether the broker name still has an owner."""
        return bool(self.daemon.NameHasOwner('org.joetoo.KWinBridge', timeout=3))

    def status(self, owner, identity):
        """Read a bounded, validated registry status from the pinned broker."""
        # The read-only helper already validates all public status fields.
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_readonly import unique_keys, validate_status
        self.ensure_kwin()
        name = 'org.joetoo.KWinBridge'
        self.ensure_owner(name, owner, identity)
        proxy = self.bus.get_object(owner, '/org/joetoo/KWinBridge', introspect=False)
        reply = str(self.interface(proxy, name).RegistryStatus(timeout=3))
        if len(reply.encode('utf-8')) > 65536:
            raise ValueError('broker status exceeds size limit')
        data = json.loads(reply, object_pairs_hook=unique_keys)
        validate_status(data)
        self.ensure_owner(name, owner, identity)
        self.ensure_kwin()
        return data


def reset_checkpoint_data(text, session):
    """Validate the historical file and require its original compositor gone."""
    # pylint: disable-next=import-outside-toplevel
    from joetoo_kwin_readonly import unique_keys
    # Reuse the same full record validation used before broker publication.
    # The process metadata helper deliberately does not inspect /proc/PID/exe.
    # pylint: disable-next=import-outside-toplevel,protected-access
    from joetoo_kwin_rdp_launch import _proc_info
    data, records = Recovery.validate_checkpoint(json.loads(text, object_pairs_hook=unique_keys))
    old = data['session']
    # pylint: disable-next=too-many-boolean-expressions
    if (not isinstance(old['bus'], str) or not re.fullmatch(r'[0-9a-fA-F]{32}', old['bus'])
            or not isinstance(old['owner'], str) or not re.fullmatch(r':\d+\.\d+', old['owner'])
            or any(not is_exact_int(old[key]) for key in ('pid', 'start', 'uid'))
            or old['pid'] <= 0 or old['start'] <= 0 or old['uid'] != os.geteuid()):
        raise ValueError('invalid historical compositor fingerprint')
    # A bus/name change alone does not prove that the old KWin process is gone.
    if all(old[key] == session[key] for key in ('pid', 'start', 'uid')):
        raise ValueError('checkpoint belongs to the current compositor process')
    try:
        previous = _proc_info(old['pid'], include_executable=False)
    except FileNotFoundError:
        previous = None
    if previous and all(old[key] == previous[key] for key in ('start', 'uid')):
        raise ValueError('historical compositor process is still alive')
    return len(records)


def reset_status_ok(status, count, recovery):
    """Require synchronization, expected count/state and no active work."""
    # pylint: disable-next=too-many-boolean-expressions
    return (status['recovery'] == recovery and status['managed_count'] == count
            and status['observation']['synchronized'] is True
            and status['presence_counts']['present'] == 0
            and status['placement_transaction']['state'] in ('IDLE', 'OK', 'ERROR')
            and not status['managed_close_active'] and not status['initial_layout_active']
            and not status['viewer_cleanup_uncertain']
            and not status['request_counts']['pending'] and not status['request_counts']['running'])


def reset_service(action):
    """Use only ordinary-user OpenRC service operations, with a finite timeout."""
    return subprocess.run(['rc-service', '-U', 'joetoo-kwind', action],
                          timeout=30, check=False).returncode


def reset_processes():
    """Find remaining same-user broker/supervisor arguments, never kill them."""
    for entry in Path('/proc').iterdir():
        if not entry.name.isdecimal():
            continue
        try:
            if entry.stat().st_uid != os.geteuid():
                continue
            args = (entry / 'cmdline').read_bytes().split(b'\0')
        except (FileNotFoundError, ProcessLookupError):
            continue
        # Exact basename, not a substring of the reset helper's filename.
        if any(os.path.basename(arg) == b'joetoo-kwind' for arg in args):
            return True
    return False


def reset_stopped(session, identity):
    """Prove service stop and broker exit before touching the checkpoint."""
    session.ensure_kwin()
    if (reset_service('status') != 3 or identity.alive()
            or session.broker_present() or reset_processes()):
        raise ValueError('broker or supervisor still active; checkpoint preserved')


def archive_checkpoint(parent, name, text, archive_dir, before_remove):
    """Publish a private exact-byte archive before unlinking the active file."""
    # Cross-filesystem copy is intentional; no rename across filesystems.
    # A unique exclusive destination cannot overwrite a previous archive.
    archive_name = ('managed-windows-abandoned-' + time.strftime('%Y%m%d-%H%M%S')
                    + '-' + os.urandom(16).hex() + '.json')
    destination = private_directory(archive_dir)
    try:
        fd = os.open(archive_name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=destination)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(text.encode('utf-8'))
                stream.flush()
                os.fsync(stream.fileno())
            if read_private_at(destination, archive_name) != text:
                raise ValueError('archive verification failed; checkpoint preserved')
            os.fsync(destination)
        except Exception:
            # A failed copy is never eligible to replace the original.
            # Remove only our own incomplete/unverified exclusive entry.
            os.unlink(archive_name, dir_fd=destination)
            raise
        archive = archive_dir / archive_name
        print(f'Archived checkpoint: {archive}', flush=True)
        # A later failure intentionally leaves the verified archive intact.
        before_remove()
        if read_private_at(parent, name) != text:
            raise ValueError('checkpoint changed after confirmation; active file preserved')
        os.unlink(name, dir_fd=parent)
        os.fsync(parent)
        return archive
    finally:
        os.close(destination)


def reset_wait_ready(session, old_owner):
    """Bound readiness polling; require a new authenticated empty broker."""
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        session.ensure_kwin()
        if session.broker_present():
            owner, identity = session.pin('org.joetoo.KWinBridge')
            try:
                if owner == old_owner:
                    raise ValueError('old broker owner unexpectedly returned')
                if reset_status_ok(session.status(owner, identity), 0, 'ready'):
                    return
            finally:
                identity.close()
        time.sleep(0.1)
    raise ValueError('broker did not reach empty synchronized recovery-ready state')


def reset_checkpoint(session, checkpoint, archive_dir, confirm):
    """Perform one confirmed obsolete-checkpoint archival and service restart."""
    # A directory lock serializes -z clients. Other service administration
    # must not be performed concurrently; the old recovery fence prevents
    # ordinary managed mutations until the checkpoint is reset.
    if not checkpoint.is_file() or checkpoint.is_symlink():
        raise ValueError('expected private active checkpoint not found')
    parent = private_directory(checkpoint.parent)
    try:
        fcntl.flock(parent, fcntl.LOCK_EX | fcntl.LOCK_NB)
        text = read_private_at(parent, checkpoint.name)
        count = reset_checkpoint_data(text, session.session)
        owner, identity = session.pin('org.joetoo.KWinBridge')
        try:
            if reset_service('status') != 0 or not reset_status_ok(
                    session.status(owner, identity), count, 'different_compositor_session'):
                raise ValueError('broker does not confirm an idle obsolete checkpoint')
            if not confirm(count):
                print('Reset declined; checkpoint and service unchanged.')
                return False
            # Revalidate all authorization inputs after the operator's prompt.
            if (read_private_at(parent, checkpoint.name) != text
                    or reset_checkpoint_data(text, session.session) != count
                    or not reset_status_ok(session.status(owner, identity), count,
                                           'different_compositor_session')):
                raise ValueError('reset evidence changed; checkpoint preserved')
            if reset_service('stop') != 0:
                raise ValueError('service stop failed; checkpoint preserved')
            reset_stopped(session, identity)
            archive_checkpoint(parent, checkpoint.name, text, archive_dir,
                               lambda: reset_stopped(session, identity))
            if reset_service('start') != 0:
                raise ValueError('service restart failed; verified archive retained')
            reset_wait_ready(session, owner)
            print('Broker ready: empty registry, synchronized observation; reset complete.')
            return True
        finally:
            identity.close()
    finally:
        os.close(parent)


def confirm_reset(count):
    """Obtain a deliberate terminal confirmation, independent of verbosity."""
    print(f'Archive obsolete runtime checkpoint ({count} retained registrations).')
    print('No windows will be closed; durable snapshots and configurations remain unchanged.')
    if not sys.stdin.isatty():
        raise ValueError('reset requires interactive terminal confirmation')
    return input('Type RESET to proceed: ') == 'RESET'


def reset_main():
    """Standalone administrative client invoked only by the -z operation."""
    # pylint: disable-next=import-outside-toplevel
    import dbus
    # pylint: disable-next=import-outside-toplevel
    from joetoo_kwin_rdp_launch import CallerIdentity
    session = None
    try:
        if os.geteuid() == 0:
            raise ValueError('reset must run as the graphical user, not root')
        if not os.environ.get('DBUS_SESSION_BUS_ADDRESS'):
            raise ValueError('graphical session bus required')
        checkpoint = runtime_path()
        archive_dir = snapshot_path().parent / 'checkpoint-archive'
        if archive_dir.resolve().is_relative_to(checkpoint.parent.parent.resolve()):
            raise ValueError('checkpoint archive must be outside the runtime directory')
        session = ResetSession(dbus.SessionBus(), dbus.Interface, CallerIdentity)
        reset_checkpoint(session, checkpoint, archive_dir, confirm_reset)
        return 0
    except (OSError, ValueError, KeyError, TypeError, IndexError, EOFError,
            NotImplementedError, subprocess.SubprocessError,
            dbus.DBusException) as exc:
        print(f'joetoo-kwin -z: {exc}; inspect service status and checkpoint archive.',
              file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print('joetoo-kwin -z: interrupted; inspect service status and checkpoint archive.',
              file=sys.stderr)
        return 130
    finally:
        if session is not None:
            session.close()


if __name__ == '__main__':
    if sys.argv[1:] != ['--reset-checkpoint']:
        sys.exit('usage: joetoo_kwin_recovery.py --reset-checkpoint')
    sys.exit(reset_main())
