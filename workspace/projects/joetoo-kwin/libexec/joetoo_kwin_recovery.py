#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""persist managed-window history and reconcile live authority after restart

the broker keeps private runtime checkpoints of registered windows and slots;
records loaded from disk are candidate identities, never proof of live windows

authenticated KWin inventory, pinned native inspection and matching process
facts are required before previously registered windows become present again
checkpoint failure fences new registrations rather than granting authority
"""
from copy import deepcopy
from dataclasses import asdict, fields
import json
import os
import time
from joetoo_kwin_registry import (
    ManagedWindow, LaunchRequest, RegistryError, canonical_uuid,
    historical_observation,
)
from joetoo_kwin_persistence import (
    atomic_private, read_private, runtime_path, intent, snapshot_text,
)


# the broker owns this adapter and installs its callbacks on WindowRegistry;
# checkpoint persistence and reconciliation do not launch or close windows
# the recovery adapter has separate checkpoint, session, identity and
# reconciliation state; splitting these merely to reduce the count would
# obscure the authenticated ownership and persistence boundaries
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
        # install historical reservations before accepting new registrations;
        # a missing file is normal, but malformed input fails closed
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
        data = json.loads(read_private(self.path))
        # require exact top-level fields, protocol version and session keys;
        # exact int checks reject bool and malformed counters; at most 512
        # registrations may be restored from a single checkpoint
        # keep the checks in their original short-circuit order; earlier
        # structure guards prevent invalid indexing of later JSON fields
        # pylint: disable-next=too-many-boolean-expressions
        if (set(data) != {'protocol', 'session', 'source', 'next_id', 'records'}
            # JSON bool subclasses Python int, but is not a protocol number
            # pylint: disable-next=unidiomatic-typecheck
            or type(data['protocol']) is not int
            or data['protocol'] != 1
            or not isinstance(data['source'], str)
            or not data['source']
            or not isinstance(data['session'], dict)
            or set(data['session']) != {'bus', 'owner', 'pid', 'start', 'uid'}
            # the next managed-ID counter must be an exact integer
            # pylint: disable-next=unidiomatic-typecheck
            or type(data['next_id']) is not int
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
                    # pylint: disable-next=unidiomatic-typecheck
                    or type(r.observation.get('pid')) is not int
                    or r.observation['pid'] <= 0
                    or not isinstance(r.observation.get('resource_class'), str)):
                raise ValueError('checkpoint identity')
            # slots are independent of window presence and cannot overlap;
            # exact positive integer bounds reject bool and out-of-range slots
            slot = (r.recipe.get('desktop'), r.recipe.get('slot'))
            # preserve the exact integer requirement for desktop/slot;
            # isinstance(v, int) would accept booleans in checkpoint JSON
            # pylint: disable-next=unidiomatic-typecheck
            if any(type(v) is not int or not 1 <= v <= 256 for v in slot) or slot in slots:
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
            # preserve reservation and launch kind, not transient target
            # details; restore_intent, when present, is validated on load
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
        """Verify one ordered removal without polling the window inventory.

        A removal event is evidence from the resident, not sufficient native
        proof by itself. Inspect the exact UUID on the pinned compositor.
        Defer only an affected candidate while another operation is active;
        never interfere with close cleanup or retire after a source change.
        """
        record = self.b.registry.managed_windows.get(identifier)
        if record is None:
            return
        generation = self.generation
        source = self.b.observation_source
        deadline = time.monotonic() + self.absence_wait

        def applicable():
            # A new inventory, owner/source loss or a replacement record
            # invalidates this callback. A currently observed UUID is not absent.
            # pylint: disable-next=too-many-boolean-expressions
            return (not self.error and generation == self.generation
                    and self.state in ('ready', 'reconciling')
                    and self.b.observation_synced
                    and source == self.b.observation_source
                    and self.b.registry.managed_windows.get(identifier) is record
                    and identifier not in self.b.observed_windows)

        def defer():
            # This timer exists only for a blocked removal candidate; it
            # does not poll KWin windows. Reuse the D-Bus timeout interval.
            if self.glib is not None and applicable():
                self.glib.timeout_add(int(self.timeout * 1000), attempt)

        def received(raw):
            if not applicable():
                return
            try:
                self.authenticate(sender)
                self._native()  # renew the pinned native owner check
                if not applicable():
                    return
                if self.state != 'ready' or self._retirement_blocked(record):
                    defer()  # obtain fresh proof after the conflicting work
                    return
                answer = json.loads(str(raw))
                if (answer.get('state') == 'missing'
                        and answer.get('uuid') == identifier):
                    self._retire_absent(record)
                    return
            # Missing or malformed evidence must not authorize slot release.
            # pylint: disable-next=broad-exception-caught
            except Exception:
                pass
            if applicable():
                self.b.registry.set_presence(identifier, 'uncertain')

        def attempt():
            if not applicable() or time.monotonic() >= deadline:
                return False
            # Do not keep retrying an unresolved native close transaction.
            # pylint: disable-next=protected-access
            close = self.b._managed_close
            if close.job and close.job['state'] == 'cleanup_uncertain':
                return False
            try:
                if self.state != 'ready' or self._retirement_blocked(record):
                    return True
                self.authenticate(sender)
                if applicable():
                    self._native().Inspect(
                        identifier, reply_handler=received,
                        error_handler=lambda *unused: received('{}'),
                        timeout=self.timeout,
                    )
            # A failed dispatch is no proof of absence.
            # pylint: disable-next=broad-exception-caught
            except Exception:
                received('{}')
            return False

        if attempt():
            defer()

    # native replies and their timeout are intentionally coordinated in one
    # generation-fenced reconciliation; consider smaller units in version 2
    def inventory(self, sender):  # pylint: disable=too-many-statements
        """reconcile registered windows with a fresh authenticated inventory

        Args:
            sender: unique D-Bus sender of the full KWin inventory

        on each pass, fence earlier callbacks with a generation counter;
        historical candidates regain presence only after matching a current
        broker observation and a native inspection from the pinned KWin owner;
        verified absence retires an inactive registration and releases its slot

        a bounded timer may finish a pass while unverified registrations
        remain uncertain; ready does not mean every window was recovered
        """
        # checkpoint failures prevent reconciliation from creating new
        # authority; do not replace the recorded failure state
        if self.error:
            return
        self.authenticate(sender)
        # each inventory defines a new callback generation, observation
        # source and starting revision; superseded replies are ignored
        self.generation += 1
        generation = self.generation
        source = self.b.observation_source
        self.state = 'reconciling'
        self.observation_source = source
        self.revision = self.b.observation_revision
        # a checkpoint from another compositor session may reserve slots
        # but cannot authenticate windows in the current session
        if self.saved_session and self.saved_session != self.session:
            self.state = 'different_compositor_session'
            return  # Preserve all reservations, but never resurrect authority.
        records = list(self.b.registry.managed_windows.values())
        # remaining counts records awaiting native inspection results;
        # it is not the number of successfully restored windows
        self.remaining = len(records)
        # GLib is optional for isolated tests; when supplied, expire an
        # incomplete reconciliation after the configured D-Bus budget
        if self.glib is not None:
            # the timer closes the current generation only after renewing
            # process authentication; old timers cannot alter newer passes
            def expired():
                if generation == self.generation and self.state == 'reconciling':
                    try:
                        self.authenticate(sender)
                    # any failed renewed KWin authentication invalidates
                    # claimed presence; do not let the deadline certify windows
                    # pylint: disable-next=broad-exception-caught
                    except Exception:
                        for record in self.b.registry.managed_windows.values():
                            record.presence = 'uncertain'
                        if self.state == 'reconciling':
                            self.state = 'identity_unverified'
                        return False
                    # invalidate callbacks that are still outstanding;
                    # any unverified records remain reserved and uncertain
                    self.generation += 1  # stale replies cannot restore authority
                    self.candidates = {}
                    self.state = 'ready'
                    self.changed()
                return False
            self.glib.timeout_add(int(self.timeout * 1000), expired)
        # an empty authenticated inventory needs no asynchronous inspection;
        # changed() may now persist the empty registry snapshot
        if not records:
            self.state = 'ready'
            self.changed()
        # asynchronous callbacks must belong to the same inventory pass,
        # current observation source and still-reconciling state
        def applicable():
            return (generation == self.generation and source == self.b.observation_source
                    and self.state == 'reconciling')
        for record in records:
            # compare against historical candidate state, not the just-reset
            # live presence flag; deepcopy provides a fallback copy
            prior = self.candidates.get(record.window_uuid, deepcopy(record))
            record.presence = 'uncertain'
            # default arguments capture THIS loop iteration's record and
            # candidate; without them, late callbacks could use the last item
            def received(raw, r=record, previous=prior):
                if not applicable():
                    return
                try:
                    self.authenticate(sender)
                    self._native()  # reject native owner replacement on reply
                    if not applicable():
                        return
                    if self.b.registry.managed_windows.get(r.window_uuid) is not r:
                        raise RegistryError('reconciliation record changed')
                    # decode the native Inspect reply; native response, saved
                    # identity and current broker observation must all agree
                    a = json.loads(str(raw))
                    observed = self.b.observed_windows.get(r.window_uuid)
                    # A prior positive registration, not its historical
                    # presence flag, is the candidate identity. Exact
                    # UUID/PID/class and current native evidence must agree.
                    # pylint: disable-next=too-many-boolean-expressions
                    if (observed
                            and a.get('state') == 'present' and a.get('uuid') == r.window_uuid
                            # exact PID excludes JSON boolean masquerading as 1
                            # pylint: disable-next=unidiomatic-typecheck
                            and type(a.get('pid')) is int
                            and a['pid'] == previous.observation['pid'] == observed['pid']
                            and a.get('class') == previous.observation['resource_class']
                                == observed['resource_class']
                            and a.get('backend') in ('x11', 'wayland')):
                        # Prepare the minimal completed-request reference and
                        # observation before publishing present. Do not invent
                        # an original baseline, transport result or launch history.
                        observation = deepcopy(observed)
                        request = self.b.registry.requests.get(r.request_id)
                        if request is None:
                            request = LaunchRequest(
                                r.request_id, source, frozenset(), deepcopy(r.recipe),
                                r.run_id, 'succeeded', observation['pid'], r.managed_id,
                            )
                        elif request.state != 'succeeded' or request.result != r.managed_id:
                            raise RegistryError('recovery request identity mismatch')
                        self.b.registry.requests[r.request_id] = request
                        r.observation = observation
                        r.presence = 'present'
                    # Native missing plus current authenticated absence proves
                    # there is no live window to recover. A conflicting active
                    # transaction must settle before its registration is retired.
                    elif (
                        a.get('state') == 'missing'
                        and a.get('uuid') == r.window_uuid
                        and not observed
                    ):
                        r.presence = 'missing'
                        if self._retirement_blocked(r):
                            self.confirm_removed(sender, r.window_uuid)
                        else:
                            self._retire_absent(r)
                # Decode/authentication and request construction failures must
                # not publish present or escape the GLib callback.
                # pylint: disable-next=broad-exception-caught
                except Exception:
                    pass
                if not applicable():
                    return
                # count one completed reply only if this generation remains
                # applicable; a drained pass releases candidate snapshots
                self.remaining -= 1
                if self.remaining == 0:
                    self.state = 'ready'
                    self.candidates = {}
                    self.changed()
            # inspect through the pinned unique owner rather than accepting
            # a re-resolved native service on another D-Bus connection
            try:
                native = self._native()
                # error responses become an empty/unproved answer, so they
                # follow the same uncertainty path as malformed native proof
                native.Inspect(
                    record.window_uuid,
                    reply_handler=received,
                    error_handler=lambda *unused, callback=received: callback('{}'),
                    timeout=self.timeout,
                )
            # synchronous D-Bus failures also count this inspection as
            # unproved; never let one failed send block the remaining count
            # failed synchronous D-Bus dispatch yields the same unproved
            # inspection outcome as the asynchronous error handler
            # pylint: disable-next=broad-exception-caught
            except Exception:
                received('{}')

    def event(self, source, revision):
        """gate broker lifecycle observations on source and revision continuity

        Args:
            source: current broker observation-source identifier
            revision: integer sequence number of the observed change

        Returns:
            True for a contiguous event in ready/reconciling state;
            False for stale, mismatched, gapped or unauthorized state

        a revision gap invalidates recovered presence and forces a new full
        authenticated inventory; legacy events alone are not native proof
        """
        # ignore another source or duplicate/stale revision without
        # changing the current reconciliation generation
        if source != self.observation_source or revision <= self.revision:
            return False
        # a skipped revision could hide a disappearance or identity change;
        # fence present windows and preserve candidate reservations
        if revision != self.revision + 1:
            self.generation += 1
            self.candidates = deepcopy(self.b.registry.managed_windows)
            for record in self.b.registry.managed_windows.values():
                record.presence = 'uncertain'
            self.state = 'awaiting_authenticated_inventory'
            self.changed()
            return False
        # even a correctly ordered event cannot grant authority while
        # checkpoint/session reconciliation is unresolved
        if self.state not in ('ready', 'reconciling'):
            return False
        self.revision = revision
        return True

    def guard(self):
        """require a ready recovery state and still-valid compositor identity

        Raises:
            ValueError: recovery state is not ready or checkpointing failed
            PermissionError: previously pinned compositor identity changed
            other exceptions: renewed D-Bus or ProcessFD authentication fails

        caller authentication belongs to the invoking broker method;
        this guard checks recovery readiness and pinned KWin continuity
        """
        # reauthenticate an existing pinned identity instead of trusting
        # a stale success recorded during the previous inventory
        if self.identity is not None:
            self.authenticate(self.owner)
        # unresolved reconciliation and failed checkpoint durability both
        # prohibit operations that depend on recovered registry state
        if self.state != 'ready' or self.error:
            raise ValueError('recovery unavailable or unresolved')

    def export(self, sender):
        """return an authenticated recipe-only snapshot for the operator

        Args:
            sender: operator's unique D-Bus connection name

        Returns:
            generated Bash snapshot text containing validated restore recipes

        Raises:
            ValueError: recovery, busy-state, placement, observation or
                native identity evidence cannot support a safe export
            other exceptions: D-Bus, process identity or serialization fails

        CallerIdentity requires a live nonroot same-UID process; export
        performs no close, registration retirement or filesystem publication
        """
        # this local identity helper requires the operator's bus-supplied
        # ProcessFD, same UID and stable process start time
        # defer the process-identity helper until a credential-bearing path;
        # preserve the existing import-time dependencies for other consumers
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_rdp_launch import CallerIdentity
        # authenticate the requesting process before inspecting broker state;
        # finally releases the owned process FD after construction
        caller = CallerIdentity(
            self.daemon().GetConnectionCredentials(sender, timeout=self.timeout)
        )
        try:
            self.guard()
            # require a ready registry, live caller, synchronized observation
            # and no competing broker or managed-close transaction
            if (
                not caller.alive()
                or not self.b.observation_synced
                # recovery coordinates with the broker-owned close transaction;
                # neither an active close nor other in-flight work permits export
                # pylint: disable-next=protected-access
                or self.b._managed_close.other_busy()
                # pylint: disable-next=protected-access
                or self.b._managed_close.busy()
            ):
                raise ValueError('busy or unverified snapshot')
            # recheck KWin session continuity after inspecting all targets;
            # later final caller/revision check closes the export race
            self.authenticate(self.owner)
            entries = []
            # pin the observation stream before inspecting registrations;
            # reject changes during the export rather than mixing revisions
            revision = (self.b.observation_source, self.b.observation_revision)
            # the native adapter must share the authenticated KWin owner;
            # never trust an adapter taken over by a different bus connection
            if (
                str(self.daemon().GetNameOwner(
                    "org.joetoo.KWinCloseNative", timeout=self.timeout,
                )) != self.owner
            ):
                raise ValueError("native identity unavailable")
            native = self.interface(
                self.bus.get_object(
                    self.owner, "/org/joetoo/KWinCloseNative", introspect=False,
                ),
                "org.joetoo.KWinCloseNative",
            )
            # every record must be present, placed and explicitly restorable;
            # one unverifiable registration rejects the whole snapshot
            for r in self.b.registry.managed_windows.values():
                if (
                    r.presence != 'present'
                    or r.placement != 'succeeded'
                    or r.restore_intent is None
                ):
                    raise ValueError('incomplete or unrestorable arrangement')
                observed = self.b.observed_windows.get(r.window_uuid)
                # require exact logical desktop membership; avoid saving a
                # recipe for a window now moved or shown on all desktops
                if (
                    not observed
                    or observed['desktops'] != [r.recipe['desktop']]
                    or observed['on_all_desktops']
                ):
                    raise ValueError('changed desktop or uncertain arrangement')
                # synchronously inspect the exact UUID through the pinned
                # owner; confirm PID/class against registered identity
                proof = json.loads(str(native.Inspect(r.window_uuid, timeout=self.timeout)))
                if (proof.get("state") != "present" or proof.get("uuid") != r.window_uuid
                        # native PID must be exactly an integer, never JSON bool
                        # pylint: disable-next=unidiomatic-typecheck
                        or type(proof.get("pid")) is not int
                        or proof["pid"] != r.observation["pid"]
                        or proof.get("class") != r.observation["resource_class"]):
                    raise ValueError("native identity unverified")
                # validate and deepcopy the complete recipe metadata;
                # native proof authorizes only this read-only export
                entries.append(intent(r.restore_intent))
            self.authenticate(self.owner)
            # abandon export if the caller exited or any observation changed;
            # snapshot_text() renders generated assignments, not arbitrary Bash
            if (
                not caller.alive()
                or revision != (self.b.observation_source, self.b.observation_revision)
            ):
                raise ValueError("inventory changed during export")
            return snapshot_text({'protocol': 1, 'entries': entries})
        # release the operator's retained ProcessFD on success and failures;
        # export does not own or terminate the operator's process
        finally:
            caller.close()
