#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# intentionally waive pylint's default 1000-line limit;
# this module is extensively documented with comments designed to
# make it readable/maintainable, even by a novice
# keep the cohesive registry model and its validation checks in one module
# pylint: disable=too-many-lines
"""in-memory data model for managed KWin windows and launch requests

the broker (libexec/joetoo-kwind) communicates with KWin and evaluates
window observations, launch correlation evidence and operation authorization;
the registry (WindowRegistry in this module) stores the resulting records
and enforces structural checks and allowed state transitions

the data model is the collection of Python objects representing that state:
- LaunchRequest describes a launch attempt and its correlation progress
- ManagedWindow describes a registered window and its last-known state
- WindowRegistry maintains those objects and their relationships, including
  mappings between KWin window UUIDs and joetoo managed IDs (win-NNN)

the broker supplies trusted observations and correlation results to the registry;
the registry checks their consistency but does not independently
observe KWin, authenticate D-Bus callers or authorize window closure

window registration, observed presence, placement and application connection
are separate kinds of state; none alone establishes current authority to
perform a destructive operation

libexec/joetoo_kwin_recovery.py attaches callbacks to persist registry changes
and reconcile private checkpoints; saved records are retained for historical
information until the broker verifies them against the current KWin session
"""

from collections import OrderedDict       # insertion order; evict oldest completed requests
from copy import deepcopy                 # copy mutable records without sharing references
from dataclasses import dataclass, field  # define record classes and per-instance defaults
import uuid                               # validate and normalize KWin UUIDs
import math                               # reject nonfinite geometry values
# note some of what is NOT imported --
# no os - filesystem, environment, os APIs access not required
# no sys- registry is imported by broker has no CLI of its own
# no json- registry operates on objects in memory
# (broker/recovery modules handle their own JSON/IPC and checkpoint
# serialization boundaries)


# WindowRegistry uses separate sets of permitted values for each kind of state;
# each frozenset() constructs an immutable, unordered set of unique values
# from the tuple supplied as its argument
# the registry uses set membership tests (e.g. "present" in PRESENCE_STATES)
# to reject values inappropriate for a particular state field;
# additional checks enforce which transitions between states are permitted
# request outcome, window presence, placement and connection are distinct
# kinds of state, even when some of their permitted labels are identical
TERMINAL_REQUEST_STATES = frozenset(
    ("succeeded", "failed", "timeout", "ambiguous"))
PRESENCE_STATES = frozenset(("present", "missing", "uncertain"))
PLACEMENT_STATES = frozenset(
    ("not_requested", "pending", "succeeded", "failed"))
CONNECTION_STATES = frozenset(
    ("not_attempted", "connecting", "connected", "unavailable", "exited", "unknown"))


class RegistryError(ValueError):
    """Reject invalid registry data/transitions without exposing a new authority.

    A subclass of ValueError so callers can handle registry-specific refusals
    separately while preserving ordinary validation-exception compatibility
    """


def canonical_uuid(value):
    """validate a UUID and return its normalized canonical string representation

    Args:
        value: UUID object or text representing a UUID; not a win-NNN alias

    Returns:
        lowercase, hyphenated UUID string in standard 8-4-4-4-12 format

    Raises:
        RegistryError: input cannot be parsed as a valid UUID
    """
    # str(value) converts the input to text, including actual UUID objects;
    # uuid.UUID() validates it; the outer str() returns canonical UUID text
    try:
        return str(uuid.UUID(str(value)))
    except (ValueError, TypeError, AttributeError) as exc:
        # translate parsing errors into the registry's own exception type;
        # from exc preserves the original exception as the cause
        raise RegistryError("invalid KWin UUID") from exc


# historical observations have several independent validation requirements;
# keep the related checks together for readability and maintainability
# pylint: disable-next=too-many-branches
def historical_observation(value):
    """validate and normalize a *historical* window observation

    Args:
        value: checkpoint/last-known mapping with UUID, positive integer PID,
            and resource_class; optional text, desktop membership and geometry
    Returns:
        fresh dictionary of allowlisted fields, with bounded optional values;
        missing optional fields stay missing rather than acquiring defaults
    Raises:
        RegistryError: malformed required identity or invalid optional data

    data read from disk may describe a former window, not one verified to exist now;
    recovery and the broker must establish current authority separately before any
    destructive action
    """
    # require value to be a Python dict (or a subclass of dict);
    # avoid trusting arbitrary checkpoint keys as live observation fields
    if not isinstance(value, dict):
        raise RegistryError('invalid historical observation')

    # normalize the UUID; require an actual int rather than bool (bool is
    # an int subclass in Python), and do not accept a zero/negative PID
    result = {"uuid": canonical_uuid(value.get('uuid'))}
    # pylint prefers isinstance(), but that would accept bool as an int;
    # retain the exact-type check to reject boolean PID values
    # pylint: disable-next=unidiomatic-typecheck
    if type(value.get('pid')) is not int or value['pid'] <= 0:
        raise RegistryError('invalid historical PID')
    app = value.get('resource_class')
    if not isinstance(app, str) or len(app) > 256:
        raise RegistryError('invalid historical class')
    result.update(pid=value['pid'], resource_class=app)

    # include legacy descriptive fields only when supplied; truncate to a
    # bounded length instead of fabricating absent historical evidence
    for name in ('resource_name', 'desktop_file', 'caption'):
        if name in value:
            if not isinstance(value[name], str):
                raise RegistryError('invalid historical text')
            result[name] = value[name][:256]

    # desktop numbers are one-based here; reject booleans, duplicates and
    # oversized membership lists rather than silently changing their meaning
    if 'desktops' in value:
        desktops = value['desktops']
        # pylint prefers isinstance(), but that would accept bool as an int;
        # retain exact integer checks to reject boolean desktop numbers
        # pylint: disable=unidiomatic-typecheck
        if (not isinstance(desktops, list) or len(desktops) > 256
                or any(type(v) is not int or not 1 <= v <= 256 for v in desktops)
                or len(set(desktops)) != len(desktops)):
            raise RegistryError('invalid historical desktops')
        # pylint: enable=unidiomatic-typecheck
        result['desktops'] = list(desktops)
    if 'on_all_desktops' in value:
        if not isinstance(value['on_all_desktops'], bool):
            raise RegistryError('invalid historical desktop membership')
        result['on_all_desktops'] = value['on_all_desktops']


    # historical geometry is optional; when present, require a dictionary
    # containing four finite, bounded numeric coordinates
    if 'geometry' in value:
        frame = value['geometry']

        if not isinstance(frame, dict):
            raise RegistryError('invalid historical frame')

        coordinates = ('x', 'y', 'width', 'height')

        # validate each coordinate individually;
        # require an int or float, excluding bool and missing values;
        # reject NaN, infinity and values outside the signed 32-bit range
        for key in coordinates:
            if key not in frame:
                raise RegistryError('invalid historical frame')

            # check above ensures key is in frame, otherwise below could error
            number = frame[key]
            if (
                type(number) not in (int, float)
                or not math.isfinite(number)
                or abs(number) > 2147483647
            ):
                raise RegistryError('invalid historical frame')

        # negative x/y coordinates are permitted;
        # width and height must be zero or positive
        if frame['width'] < 0 or frame['height'] < 0:
            raise RegistryError('invalid historical frame')

        # retain only the four validated coordinates;
        # ignore other fields present in the original geometry dictionary
        result['geometry'] = {key: frame[key] for key in coordinates}

    return result


# @dataclass automatically generates common class methods, including
# __init__(), __repr__() and __eq__(), from the declared fields;
# type annotations describe expected values but do not enforce their types
# the eight attributes describe one launch request; splitting this record
# would obscure the lifecycle and its data contract
@dataclass
class LaunchRequest:  # pylint: disable=too-many-instance-attributes
    """record one broker-armed launch request, not an owned KWin window

    each field declaration specifies an attribute name and expected type;
    fields with = values also specify defaults for new instances

    the broker supplies the request ID, observation source and launch recipe;
    baseline holds the immutable set of KWin UUIDs observed before launch;
    WindowRegistry.begin_launch() copies the recipe when creating this record

    the registry controls request state transitions:
    pending -> running -> succeeded/failed/timeout/ambiguous;
    pending -> failed/timeout/ambiguous is also permitted

    run_id optionally associates related launch requests;
    launch_pid records process evidence;
    neither establishes ownership of a KWin window
    """
    request_id: str
    source: str
    baseline: frozenset
    recipe: dict
    run_id: str | None = None
    state: str = "pending"
    launch_pid: int | None = None
    result: str = ""



# these eleven attributes describe one managed-window registration;
# preserve the record shape used for checkpoints and broker interaction
@dataclass
class ManagedWindow:  # pylint: disable=too-many-instance-attributes
    """store one registered KWin window and its associated information

    managed_id is the broker-assigned win-NNN alias;
    window_uuid identifies the KWin window;
    request_id identifies the launch request whose correlation established
    the registration; run_id optionally groups related launch requests

    recipe describes the launch configuration;
    observation holds last-known window facts, not proof of current presence

    presence, placement and connection track separate aspects of window state;
    successful registration or placement does not establish a working
    application connection or authorize closing the window

    restore_intent preserves information for reconstructing a launch recipe;
    it does not establish current window identity or ownership
    """
    managed_id: str
    window_uuid: str
    request_id: str
    run_id: str | None
    recipe: dict
    observation: dict
    presence: str = "present"
    placement: str = "not_requested"
    connection: str = "not_attempted"
    # default_factory creates a separate list for each ManagedWindow instance;
    # registration does not imply an established application session
    application_sessions: list = field(default_factory=list)
    # optional recovery/launch recipe information; not window ownership proof
    restore_intent: dict | None = None


# the nine registry attributes maintain distinct indexes, history, state
# and callbacks; grouping them solely for a count would obscure ownership
class WindowRegistry:  # pylint: disable=too-many-instance-attributes
    """Maintain broker-private requests, registered windows and two indexes.

    The broker must authenticate origin and correlation before invoking these
    methods; the registry performs defensive structural and lifecycle checks,
    but is neither a D-Bus endpoint nor a source of close authorization
    _before_register and _changed are callbacks installed by Recovery;
    _before_register may reject registration when checkpointing fails;
    _changed normally records later persistence failures in Recovery state
    """


    def __init__(self, completed_limit=128):
        """initialize empty registry state and persistence callbacks

        completed_limit specifies how many completed launch requests to retain;
        zero removes each request record immediately after completion;
        managed-window registrations are retained independently

        raises RegistryError unless completed_limit is a nonnegative integer;
        this initializer performs no filesystem or D-Bus operations
        """
        # bool is a subclass of int; exclude it explicitly
        if (
            isinstance(completed_limit, bool)
            or not isinstance(completed_limit, int)
            or completed_limit < 0
        ):
            raise RegistryError("completed_limit must be a nonnegative integer")

        # maintain two indexes for registered windows;
        # retirement removes both entries without recycling managed IDs
        self.managed_windows = {}       # KWin UUID -> ManagedWindow
        self.uuid_by_managed_id = {}    # win-NNN -> KWin UUID
        self.requests = {}              # request ID -> LaunchRequest

        # remember completed request IDs in completion order;
        # _finish() evicts the oldest IDs and their records from self.requests
        self._completed = OrderedDict()
        self._completed_limit = completed_limit

        # allow only one active launch correlation at a time;
        # managed IDs increase rather than being recycled after retirement
        self._active_request_id = None
        self._next_managed_number = 1

        # maintainer's Python educational note:
        #   callbacks are a general Python programming technique;
        #   a callback is a callable object stored or passed for later execution;
        #     functions, bound methods and lambda functions can all be callbacks
        #
        #   lambda defines an anonymous function (a function without a name);
        #   lambda: None creates a function taking no arguments and returning None;
        #   lambda record: None takes one argument, ignores it and returns None;
        #     these particular lambda functions are no-op callbacks
        #
        #   a class defines a type of object; an instance is an object created
        #     from that class
        #   Recovery is a class; a particular Recovery object is an instance;
        #   recovery could be a variable referring to an existing such instance
        #
        #   given an existing recovery instance:
        #     callback = recovery.changed  # save a reference; do not execute
        #     callback()                   # execute the saved bound method
        #
        #   recovery.changed is a bound method; Python automatically supplies
        #     recovery as the self argument when that method is called
        #   Recovery.changed refers to the method defined on the class;
        #     it is not bound to a particular Recovery instance
        #
        #   self._changed retrieves the currently stored callable;
        #   self._changed() invokes that callable
        #
        #   inside Recovery.__init__(), self refers to the Recovery instance;
        #   inside WindowRegistry methods, self refers to the registry instance;
        #     these are different objects, even though both use the name self
        #
        #   this design lets WindowRegistry report changes without importing
        #     Recovery or knowing how persistence is implemented;
        #     Recovery imports the registry model and installs the callbacks

        # initialize two WindowRegistry callback attributes as no-op functions;
        # these assignments do not modify records or execute Recovery methods;
        #
        # Recovery.__init__() later replaces these functions with bound methods:
        #   broker.registry._before_register = self.registering
        #   broker.registry._changed = self.changed
        #
        # this arrangement allows other WindowRegistry methods to "call back"
        # to Recovery by invoking the bound methods installed in these attributes:
        #   self._before_register(record) -> Recovery.registering(record)
        #   self._changed()               -> Recovery.changed()
        # e.g. WindowRegistry.retire_missing ends by calling self._changed()
        #   thus calling back to Recovery, invoking Recovery.changed(),
        #   which in turn may persist an updated checkpoint of the registry's
        #   remaining managed-window records
        #
        # once installed, _before_register asks Recovery to checkpoint a proposed
        # registration before publication; a checkpoint failure prevents publication
        # _changed notifies Recovery after certain registry state changes;
        # Recovery may save selected record data to a private checkpoint;
        # it does not thereby modify the registry's in-memory records
        #
        self._before_register = lambda record: None
        self._changed = lambda: None


    # the broker supplies six distinct launch inputs; keyword-only arguments
    # make the interface explicit without an artificial wrapper object
    # pylint: disable-next=too-many-arguments
    def begin_launch(self, request_id, *, source, synchronized, baseline,
                     recipe, run_id=None):
        """record one pending launch request after checking preflight inputs

        the registry permits only one active launch correlation at a time;
        this method records the request but does not launch an application
        or register a managed window

        Args:
            request_id: nonempty request token; unique among retained requests
            source: nonempty KWin observation-source token supplied by the broker
            synchronized: literal True indicating broker-reported synchronization
            baseline: iterable of prelaunch KWin UUIDs, normalized and frozen here
            recipe: dict containing launch details, copied before storage
            run_id: optional nonempty group label; not an identity credential

        Returns:
            None

        Raises:
            RegistryError: invalid input, duplicate ID or active launch request

        Side effects:
            stores a pending LaunchRequest and sets the active request ID
        """
        # NOTE: the * in the function signature acts as a keyword-only
        # argument separator; every parameter listed after the * must be passed
        # by name (name=value) when calling the function, rather than positionally;
        # here, this helps prevent mixing up source, baseline and recipe values

        # require the broker's synchronization flag to be exactly True;
        # the registry does not independently verify the KWin inventory
        if (
            synchronized is not True
            or not isinstance(source, str)
            or not source
        ):
            raise RegistryError("prelaunch KWin inventory must be synchronized")

        # require a nonempty string ID not already retained in self.requests
        if (
            not isinstance(request_id, str)
            or not request_id
            or request_id in self.requests
        ):
            raise RegistryError("invalid or duplicate request ID")

        # only one launch correlation may occupy the active request slot
        if self._active_request_id is not None:
            raise RegistryError("a launch correlation is already active")

        # a supplied run ID must be a nonempty string
        if run_id is not None and (not isinstance(run_id, str) or not run_id):
            raise RegistryError("invalid run ID")

        # require a dictionary, not an arbitrary mapping or sequence
        if not isinstance(recipe, dict):
            raise RegistryError("launch recipe must be a mapping")

        try:
            # generator expression produces normalized UUIDs one at a time
            # frozenset(...) consumes them, to construct an immutable collection
            # of unique UUIDs
            snapshot = frozenset(canonical_uuid(value) for value in baseline)
        except (TypeError, RegistryError) as exc:
            # report an invalid inventory through the registry's exception type;
            # retain the underlying failure as the exception cause
            raise RegistryError("invalid prelaunch window inventory") from exc

        # deepcopy prevents later caller changes from altering the stored recipe;
        # the request starts pending and becomes the sole active correlation
        self.requests[request_id] = LaunchRequest(
            request_id, source, snapshot, deepcopy(recipe), run_id)
        self._active_request_id = request_id


    def mark_running(self, request_id, launch_pid):
        """mark the active pending launch request as running

        launch_pid identifies the launched process, but does not establish
        ownership of a KWin window or prove successful registration

        raises RegistryError if the request is not active and pending,
        or if launch_pid is not a positive integer

        updates the request's launch_pid and state; registers no window
        """
        # _active_request verifies that this is the sole active request
        # and that its current state is pending
        request = self._active_request(request_id, "pending")

        # require a positive integer PID; bool is a subclass of int
        if (
            isinstance(launch_pid, bool)
            or not isinstance(launch_pid, int)
            or launch_pid <= 0
        ):
            raise RegistryError("invalid launched PID")

        # record process evidence and advance the request's lifecycle;
        # the broker must establish window correlation separately
        request.launch_pid = launch_pid
        request.state = "running"

    def finish_failed(self, request_id, state, detail=""):
        """finish an unsuccessful launch request without registering a window

        state must be failed, timeout or ambiguous;
        detail is converted to text and stored in LaunchRequest.result

        raises RegistryError if the request is not active, its state is
        neither pending nor running, or the terminal outcome is invalid

        _finish() clears the active request ID and retains completed
        requests only up to the configured completed_limit
        """
        # only the active pending/running request may be finished
        request = self._active_request(request_id, ("pending", "running"))

        # reject success here; successful registration uses register_match()
        if state not in ("failed", "timeout", "ambiguous"):
            raise RegistryError("invalid failed-request terminal state")

        # save the outcome and diagnostic; release the active request slot;
        # evict oldest completed requests when the retention limit is exceeded
        self._finish(request, state, str(detail))


    def register_match(self, request_id, correlation, *, current_windows,
                       source, synchronized):
        """register one newly observed window associated with a launch request

        the broker supplies correlation evidence and its current KWin inventory;
        the registry checks their consistency before recording a managed window;
        it does not independently observe KWin or authenticate the evidence

        Args:
            request_id: ID of the active running launch request
            correlation: dict containing the broker's PID-match result
            current_windows: dict mapping KWin UUIDs to observed window data
            source: observation-source token supplied by the broker
            synchronized: literal True indicating synchronized inventory

        Returns:
            independent copy of the newly registered ManagedWindow

        Raises:
            RegistryError: invalid request, correlation or window observation
            KeyError: required restore_intent key is missing
            other exceptions: persistence callbacks or copying may fail

        Side effects:
            creates a managed-window registration and assigns a win-NNN alias;
            completes the launch request and notifies persistence callbacks
        """
        # NOTE again: the * in the function signature acts as a keyword-only
        # argument separator; every parameter listed after the * must be passed
        # by name (name=value) when calling the function, rather than positionally;

        # require the active request to be running;
        # accept only the same observation source used when it was armed
        request = self._active_request(request_id, "running")
        if (
            synchronized is not True
            or request.source != source
        ):
            raise RegistryError("stale or unsynchronized KWin source")

        # require dictionaries for the correlation result and window inventory;
        # their contents are checked below
        if (
            not isinstance(correlation, dict)
            or not isinstance(current_windows, dict)
        ):
            raise RegistryError("invalid correlation or live window inventory")

        # require the broker's MATCHED result for this exact request;
        # accept only PID evidence with a reported complete candidate history;
        # these checks do not independently establish correlation uniqueness
        # all six broker-evidence conditions belong to one registration guard;
        # keep each visible rather than hiding checks in helper expressions
        # pylint: disable=too-many-boolean-expressions
        if (
            correlation.get("state") != "MATCHED"
            or correlation.get("request_id") != request_id
            or correlation.get("evidence") != "pid"
            or correlation.get("candidate_history_complete") is not True
            or isinstance(correlation.get("pid"), bool)
            or correlation.get("pid") != request.launch_pid
        ):
            raise RegistryError("correlation is not a unique complete PID match")
        # pylint: enable=too-many-boolean-expressions

        # normalize the matched UUID and reject prelaunch windows;
        # an existing window cannot become managed through a new launch request
        identifier = canonical_uuid(correlation.get("window_uuid"))
        if identifier in request.baseline:
            raise RegistryError("preexisting window cannot be registered")

        # confirm the matched UUID appears in the supplied current inventory;
        # the observed window must also report the launched process's PID
        observed = current_windows.get(identifier)
        if (
            not isinstance(observed, dict)
            or canonical_uuid(observed.get("uuid")) != identifier
            or isinstance(observed.get("pid"), bool)
            or observed.get("pid") != request.launch_pid
        ):
            raise RegistryError("matched window is not present with matching PID")

        # reject duplicate registrations before creating a new record
        if identifier in self.managed_windows:
            raise RegistryError("UUID is already registered")

        # prepare the next alias without incrementing its counter;
        # copy recipe and observation so the registry owns independent data
        # note: f"..." is a formatted string literal (f-string);
        # expressions inside {} are evaluated and inserted into the string;
        # :03d formats an integer as decimal with at least three digits,
        # adding leading zeros as needed (1 -> win-001, 25 -> win-025)
        managed_id = f"win-{self._next_managed_number:03d}"
        record = ManagedWindow(
            managed_id, identifier, request_id, request.run_id,
            deepcopy(request.recipe), deepcopy(observed)
        )

        # preserve the optional restore intent separately;
        # copy six specified fields into the new record's recipe;
        # missing fields may raise KeyError before registry publication
        record.restore_intent = deepcopy(request.recipe.get("restore_intent"))
        if record.restore_intent is not None:
            record.recipe.update({
                key: record.restore_intent[key]
                for key in (
                    "desktop", "slot", "program",
                    "mode", "target", "layer"
                )
            })
        # maintainer's Python educational note: above form is called
        # "dictionary comprehension", which differs from "list comprehension"
        # "set comprehension" and "generator expression" as follows:
        # Comprehensions vs. Generator Expressions (at 8-space indent):
        # Type               Syntax        Example                 Builds
        # ------------------ ------------  ----------------------  --------
        # List comprehension [x for ...]   [x * 2 for x in nums]   list
        # Set comprehension  {x for ...}   {x.lower() for x in s}  set
        # Dict comprehension {k: v ...}    {k: d[k] for k in keys} dict
        # Generator          (x for ...)   (x * 2 for x in nums)   iterator

        # Recovery can install a callback to persist the registration
        # before its managed ID becomes visible through the registry indexes;
        # a callback exception prevents insertion and alias consumption
        self._before_register(record)

        # publish the registration in both indexes;
        # advance the alias counter so retired IDs are never reused
        self.managed_windows[identifier] = record
        self.uuid_by_managed_id[managed_id] = identifier
        self._next_managed_number += 1

        # mark the launch successful and release its active request slot;
        # notify persistence after publication;
        # callback failure here may leave the in-memory registration changed
        self._finish(request, "succeeded", managed_id)
        self._changed()

        # return a copy rather than exposing the mutable registry-owned record
        return deepcopy(record)


    def get_window(self, identifier):
        """find a registered window by managed ID or KWin UUID

        identifier may be a win-NNN managed alias or a valid UUID;
        UUID text is normalized before lookup

        returns a deep copy of the ManagedWindow, or None if not found;
        callers cannot modify registry-owned data through the returned copy

        raises RegistryError if identifier is not a managed alias or valid UUID
        """
        # look up managed aliases in the alias-to-UUID index;
        # otherwise validate and normalize identifier as a KWin UUID
        if identifier in self.uuid_by_managed_id:
            identifier = self.uuid_by_managed_id[identifier]
        else:
            identifier = canonical_uuid(identifier)

        # dictionary.get() returns None when the UUID has no registration
        record = self.managed_windows.get(identifier)

        # use a Python conditional expression (often called a ternary operator)
        # to return an independent copy of record when it exists,
        # or None when it does not; syntax: A if condition else B;
        # note: deepcopy() protects the registry's mutable data from changes
        # made through the returned object; it does not establish any broader
        # security guarantee
        return deepcopy(record) if record is not None else None


    def set_presence(self, window_uuid, state, observation=None):
        """update the last-known presence of an already registered window

        Args:
            window_uuid: UUID identifying an existing managed window
            state: one of present, missing or uncertain
            observation: updated window facts when state is present

        Returns:
            True when an existing registration is successfully updated;
            False when a valid UUID has no registered window

        Raises:
            RegistryError: invalid UUID, state or present-state observation;
                missing/uncertain registrations cannot become present here
            other exceptions: copying or persistence callback may fail

        Side effects:
            updates the stored presence or observation;
            invokes _changed() after modification, which may persist the
            new information; callback failure does not undo the change
        """
        # reject states outside the permitted presence values
        if state not in PRESENCE_STATES:
            raise RegistryError("invalid window presence state")

        # normalize the UUID before searching the registry;
        # malformed UUIDs raise RegistryError rather than returning False
        identifier = canonical_uuid(window_uuid)
        record = self.managed_windows.get(identifier)

        # observations alone cannot establish a new managed registration
        if record is None:
            return False

        if state == "present":
            # a missing/uncertain window cannot become present again merely
            # because a later observation reports the same UUID;
            # require an existing present record and an observation dictionary
            if (
                record.presence != "present"
                or not isinstance(observation, dict)
            ):
                raise RegistryError("present state cannot be restored implicitly")

            # check the observation UUID against the registered UUID;
            # the broker remains responsible for authenticating observations
            # and checking window identity evidence such as the process PID
            if canonical_uuid(observation.get("uuid")) != identifier:
                raise RegistryError("observation UUID mismatch")

            # retain an independent copy of the new window facts
            record.observation = deepcopy(observation)

        else:
            # missing/uncertain updates change only the presence state;
            # preserve last-known observations for later reconciliation;
            # absence does not authorize retirement or window closure
            record.presence = state

        # notify Recovery (if installed) that registry state was updated;
        # the callback may save a checkpoint but can also raise an exception;
        # an exception does not reverse the preceding in-memory modification
        self._changed()
        return True


    def retire_missing(self, managed_id, *, window_uuid, request_id):
        """remove a registered window after broker-confirmed absence

        the broker must establish native close/absence proof before calling;
        the registry checks the stored identities, presence and placement;
        this method does not independently verify that the window is gone

        Args:
            managed_id: broker-assigned win-NNN alias
            window_uuid: UUID of the registered KWin window
            request_id: original launch request that registered the window

        Returns:
            True when the registration has been removed

        Raises:
            RegistryError: invalid UUID, mismatched registration, presence
                other than missing, or placement still pending

        Side effects:
            removes the registration from both lookup indexes;
            retains the completed launch history and never reuses aliases;
            notifies the persistence callback after removal
        """
        # NOTE again: the * in the function signature acts as a keyword-only
        # argument separator; every parameter listed after the * must be passed
        # by name (name=value) when calling the function, rather than positionally;

        # normalize the supplied UUID and locate its registered window;
        # malformed UUIDs raise RegistryError; unregistered UUIDs fail below
        identifier = canonical_uuid(window_uuid)
        record = self.managed_windows.get(identifier)

        # require all three identifiers to refer to the same registration;
        # verify that the reverse alias index agrees with the primary index;
        # require missing presence and no unfinished placement operation
        # all seven conditions identify one safe retirement decision;
        # preserve the explicit checks on both indexes and lifecycle state
        # pylint: disable=too-many-boolean-expressions
        if (
            record is None
            or record.managed_id != managed_id
            or record.window_uuid != identifier
            or record.request_id != request_id
            or self.uuid_by_managed_id.get(managed_id) != identifier
            or record.presence != "missing"
            or record.placement == "pending"
        ):
            raise RegistryError(
                "retirement requires the same inactive missing registration"
            )
        # pylint: enable=too-many-boolean-expressions

        # remove the UUID-to-record and alias-to-UUID dictionary entries;
        # these are sequential in-memory deletions, not a disk transaction;
        # the original launch request and managed-ID counter remain unchanged
        del self.managed_windows[identifier]
        del self.uuid_by_managed_id[managed_id]

        # notify Recovery through the installed callback, if any;
        # persistence may be skipped or fail without reversing the deletions
        self._changed()

        return True


    def set_placement(self, window_uuid, state):
        """enforce placement-state transitions for a registered KWin window

        not_requested -> pending -> succeeded/failed;
        completed attempts may return to pending for another attempt

        a window must be present to start or succeed in placement;
        an already-pending attempt may finish failed even if the window
        has become missing or uncertain

        Raises:
            RegistryError: invalid state, unknown UUID or invalid transition

        Side effects:
            updates the registered window's in-memory placement state;
            invokes the installed persistence callback
        """
        # require a recognized placement state and an existing registration
        if state not in PLACEMENT_STATES:
            raise RegistryError("invalid placement state")
        record = self._existing_window(window_uuid)

        # dictionary keys are the current states; each tuple contains the
        # states to which a transition is allowed
        # this table constrains state changes, not actual KWin placement;
        # placement outcomes are independent of application connection state
        allowed = {
            "not_requested": ("pending",),
            "pending": ("succeeded", "failed"),
            "succeeded": ("pending",),
            "failed": ("pending",),
        }

        # allowed[record.placement] retrieves the permitted next states;
        # state not in ... rejects transitions absent from that tuple
        # only a pending -> failed transition is allowed when the window
        # is missing or uncertain; starting or succeeding requires present
        if (
            state not in allowed[record.placement]
            or (state != "failed" and record.presence != "present")
        ):
            raise RegistryError("invalid placement transition")

        # update the stored ManagedWindow object, not a temporary copy;
        # notify Recovery through the installed persistence callback
        record.placement = state
        self._changed()


    def set_connection(self, window_uuid, state, *,
                       application_reported=False):
        """record an application-reported connection state for one window

        application_reported must be truthy; this is a caller-supplied
        assertion, not independent verification by WindowRegistry

        no network probing or implicit SSH/RDP login inference occurs here;
        this method does not create or update application_sessions records;
        connection changes do not invoke the _changed persistence callback

        Raises:
            RegistryError: invalid state, unknown window UUID, or absent
                application-reported assertion

        Side effects:
            updates the connection attribute of the registered ManagedWindow
        """
        # NOTE again: the * in the function signature acts as a keyword-only
        # argument separator; every parameter listed after the * must be passed
        # by name (name=value) when calling the function, rather than positionally;

        # CONNECTION_STATES contains the recognized connection-state values;
        # this method validates membership but does not enforce a transition
        # sequence between those states
        if state not in CONNECTION_STATES:
            raise RegistryError("invalid connection state")

        # the caller must explicitly assert that the state came from
        # application reporting; the registry does not verify that claim
        if not application_reported:
            raise RegistryError(
                "connection status requires application reporting"
            )

        # _existing_window() returns the actual stored ManagedWindow object;
        # assigning .connection changes that object's in-memory state;
        # unlike set_presence() and set_placement(), no _changed() follows
        self._existing_window(window_uuid).connection = state


    def _existing_window(self, window_uuid):
        """return the actual mutable record for a registered KWin window

        unlike get_window(), this private helper returns the stored object,
        not a deep copy; registry methods can therefore modify its attributes

        Raises:
            RegistryError: invalid UUID or UUID not found in the registry
        """
        # canonical_uuid() validates and normalizes the supplied UUID;
        # dictionary.get(key) returns the matching ManagedWindow object
        # or None when the key is not found
        record = self.managed_windows.get(canonical_uuid(window_uuid))

        # reject a UUID that does not identify a registered window;
        # invalid UUID syntax was already rejected by canonical_uuid()
        if record is None:
            raise RegistryError("unknown managed-window UUID")

        # return the original object stored in self.managed_windows;
        # changes to its attributes will change the registry's stored data
        return record


    def _active_request(self, request_id, allowed_states):
        """require a matching active launch request in an allowed state

        allowed_states may be one state string or a tuple of states;
        a single string is treated as one state, not individual characters

        Raises:
            RegistryError: unknown request, request not currently active,
                or request in a disallowed state
        """
        # find the LaunchRequest by its request ID;
        # dictionary.get() returns None if the request is not retained
        request = self.requests.get(request_id)

        # reject the request if:
        #   it does not exist in the registry
        #   its ID differs from the registry's currently active request ID
        #   its current state is not among the permitted states
        #
        # the conditional expression converts a single allowed state into
        # a one-element tuple; an existing tuple is used unchanged
        # e.g. "running" becomes ("running",) while
        # ("pending", "running") remains unchanged
        # syntax: A if condition else B
        #
        # Python evaluates or from left to right and stops on the first
        # true condition; request.state is therefore not accessed if
        # request is None
        if (
            request is None
            or self._active_request_id != request_id
            or request.state not in (
                allowed_states
                if isinstance(allowed_states, tuple)
                else (allowed_states,)
            )
        ):
            raise RegistryError(
                "unknown, inactive or incompatible request"
            )

        # return the stored LaunchRequest object for use by the caller
        return request


    def _finish(self, request, state, detail):
        """finalize a launch request and bound completed-request history

        called after successful registration or an explicit failed outcome;
        clears the active launch slot but does not remove any registered
        managed windows

        completed request IDs are retained only up to _completed_limit;
        the oldest completed requests are removed when this limit is exceeded

        Raises:
            RegistryError: state is not a recognized terminal request state

        Side effects:
            updates the stored LaunchRequest state and result;
            clears the active request ID;
            adds the completed request ID to the ordered history;
            may remove older completed requests from self.requests
        """
        # require a terminal outcome such as succeeded, failed, timeout
        # or ambiguous; the caller has already verified request eligibility
        if state not in TERMINAL_REQUEST_STATES:
            raise RegistryError("invalid terminal request state")

        # request refers to the stored LaunchRequest object;
        # update its outcome and release the single active launch slot
        request.state = state
        request.result = detail
        self._active_request_id = None

        # _completed is an OrderedDict created by WindowRegistry.__init__();
        # keys are completed request IDs, values are unused placeholders;
        # adding a new key records its position in completion order
        self._completed[request.request_id] = None

        # retain at most _completed_limit completed request IDs;
        # len() returns the number of entries in the OrderedDict
        while len(self._completed) > self._completed_limit:

            # popitem(last=False) removes and returns the oldest entry
            # as a (key, value) tuple; unpack its key into old_id;
            # _ is a conventional name for a value we intend to ignore
            old_id, _ = self._completed.popitem(last=False)

            # also remove the corresponding LaunchRequest from requests;
            # registered ManagedWindow records and the next alias number
            # remain unchanged; no managed IDs are recycled
            del self.requests[old_id]
