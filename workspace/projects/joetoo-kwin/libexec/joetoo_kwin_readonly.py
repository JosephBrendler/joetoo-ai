#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""validate and display read-only joetoo-kwind broker query replies

the Bash CLI handles `-s`, `-i MANAGED_ID`, `-l` and internal `-L` slot
selection; it makes the D-Bus call and passes the broker's JSON
reply to this helper on file descriptor 3; this helper makes no D-Bus calls

arguments: argv[1] selects 'status', 'info', 'inventory' or 'slot';
    argv[2] is the managed ID, compact/detail mode, desktop or empty string
input: descriptor 3 supplies the RegistryStatus, GetManaged or ListManaged reply;
    duplicate object keys and inconsistent field types are rejected
output: validated, selected fields go to stdout; failures go to stderr
    with an allowlisted original launch recipe for info or detailed inventory;
    arbitrary private data, captions, settings and diagnostic text stay private
exit: 0 for valid status, managed record, inventory or free slot;
    1 when the broker explicitly reports an UNKNOWN managed ID;
    2 for invalid arguments, missing input, or malformed broker data

the broker's reported observations are retained snapshots, not independent
proof of a live KWin window, authorization, or remote connection health
the broker and informational inventory formatter also reuse the pure recipe
projection/validation functions below; no recipe is executed by them
this helper does not source configuration, modify the registry, launch
applications, change placement, or close windows
"""
import json
import os
import re
import sys
import uuid

from joetoo_python import is_exact_int  # shared strict numerical type validation
from joetoo_kwin_rdp_target import target as rdp_target  # offline RDP URI validation
from joetoo_kwin_sftp_target import sftp_uri  # offline SFTP URI validation
from joetoo_kwin_vnc_target import target as vnc_target  # offline VNC URI validation


def unique_keys(pairs):
    """construct a dictionary while rejecting duplicate JSON object keys

    called by json.load() through its object_pairs_hook argument;
    Python supplies the key/value pairs for each JSON object, including
    nested objects, in their original order

    ordinary JSON decoding silently accepts duplicate keys, retaining
    the last value; rejecting them prevents ambiguous broker responses

    Args:
        pairs: ordered sequence of (key, value) pairs from the decoder

    Returns:
        dictionary containing the supplied unique keys and values

    Raises:
        ValueError: if any key appears more than once
    """
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate key')
        result[key] = value
    return result


def obj(value):
    """require a JSON object represented by a Python dictionary

    verify the value's type without modifying or copying its contents;
    required fields and their individual types are checked by callers

    Args:
        value: decoded JSON value to inspect

    Returns:
        the original dictionary, unchanged

    Raises:
        ValueError: if the value is not a dictionary
    """
    if not isinstance(value, dict):
        raise ValueError('expected object')
    return value


def integer(value, minimum=0, maximum=1000000000):
    """require a bounded built-in Python integer without conversion

    decoded JSON integers must satisfy the caller's inclusive bounds;
    reject booleans even though Python defines bool as a subclass of int

    Args:
        value: decoded JSON value to validate
        minimum: lowest permitted integer, inclusive
        maximum: highest permitted integer, inclusive

    Returns:
        the original integer, unchanged

    Raises:
        ValueError: if the value is not an integer or is out of range
    """
    # use the shared exact-integer predicate; isinstance(True, int) would be True
    # do not convert strings, floats, or booleans into integers
    if not is_exact_int(value) or not minimum <= value <= maximum:
        raise ValueError('invalid integer')
    return value


def boolean(value):
    """require an actual JSON boolean without conversion

    accept only the built-in Python bool type produced from JSON true
    or false; do not treat integers or other truthy values as booleans

    Args:
        value: decoded JSON value to validate

    Returns:
        the original True or False value

    Raises:
        ValueError: if the value is not a boolean
    """
    # exact type checking rejects integers and non-boolean truthy values
    # pylint: disable-next=unidiomatic-typecheck
    if type(value) is not bool:
        raise ValueError('invalid boolean')
    return value


def token(value, pattern=r'[a-z_]{1,48}'):
    """require a string matching the caller's complete token pattern

    the default pattern permits 1 to 48 lowercase letters or underscores;
    callers may supply a different regular expression for other fields

    Args:
        value: decoded JSON value to validate
        pattern: regular expression defining the entire permitted token

    Returns:
        the original validated string, unchanged

    Raises:
        ValueError: if the value is not a string or fails the pattern
    """
    # fullmatch requires the entire string to satisfy the pattern;
    # matching only a permitted substring would be insufficient
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError('invalid token')
    return value


# keep cross-field validation, concern classification and approved output
# together; do not split this security-sensitive protocol for lint counts alone
# pylint: disable-next=too-many-locals,too-many-branches,too-many-statements
def validate_status(data):
    """validate and format the broker's RegistryStatus reply

    Args:
        data: decoded JSON object returned by the broker's RegistryStatus
            D-Bus method

    Returns:
        list of human-readable status lines; includes an Attention line
        when the reported snapshot contains conditions of concern

    Raises:
        ValueError: invalid field types, ranges, categories or relationships
        KeyError: a required JSON field is missing

    the broker reports retained registry and transaction state, not
    independent proof of current window presence or remote connectivity

    main() catches validation failures and reports a generic error;
    no partially validated status information is displayed
    """
    data = obj(data)

    # validate the managed-window totals against their component counts
    # set(presence) returns the dictionary's keys; exact equality rejects
    # missing or unexpected categories, independent of key order
    managed = integer(data['managed_count'])
    presence = obj(data['presence_counts'])
    if set(presence) != {'present', 'missing', 'uncertain'}:
        raise ValueError('presence fields')
    for key in presence:
        integer(presence[key])
    if sum(presence.values()) != managed:
        raise ValueError('presence total')

    # each launch request belongs to exactly one reported request category
    # validate every count before checking the aggregate against the total
    requests = integer(data['request_count'])
    states = obj(data['request_counts'])
    if set(states) != {
        'pending', 'running', 'succeeded', 'failed', 'timeout', 'ambiguous'
    }:
        raise ValueError('request fields')
    for key in states:
        integer(states[key])
    if sum(states.values()) != requests:
        raise ValueError('request total')

    # validate the latest placement transaction's reported state
    # the broker retains the last completed result (OK/ERROR);
    # PENDING/RUNNING/VERIFYING describe transactions still in progress
    transaction = obj(data['placement_transaction'])
    state = token(transaction['state'], r'[A-Z_]{1,32}')
    if state not in (
        'IDLE', 'PENDING', 'RUNNING', 'VERIFYING', 'OK', 'ERROR'
    ):
        raise ValueError('unknown placement transaction state')

    # IDLE has no associated request; all other states, including
    # completed OK/ERROR results, require a bounded request identifier
    request_id = transaction['id']
    if state == 'IDLE':
        if request_id is not None:
            raise ValueError('idle transaction id')
    elif not isinstance(request_id, str) or not 1 <= len(request_id) <= 128:
        raise ValueError('non-idle transaction id')

    # observation metadata describes the broker's reported KWin inventory
    # an unsynchronized observer may have no source or revision -1;
    # synchronization requires an identified source and valid revision
    observation = obj(data['observation'])
    synchronized = boolean(observation['synchronized'])
    source = observation['source']
    if source is not None and (
        not isinstance(source, str) or not 1 <= len(source) <= 256
    ):
        raise ValueError('observation source')
    revision = integer(observation['revision'], -1)
    if synchronized and (source is None or revision < 0):
        raise ValueError('synchronized source/revision missing')
    observed_count = integer(observation['observed_count'])

    # validate recovery state and operation flags as protocol values;
    # an arbitrary truthy value is not an acceptable JSON boolean
    recovery = token(data['recovery'])
    close_active = boolean(data['managed_close_active'])
    layout_active = boolean(data['initial_layout_active'])
    cleanup_uncertain = boolean(data['viewer_cleanup_uncertain'])

    # protocol versions are advertised capabilities, not evidence
    # that the corresponding operations are currently available or healthy
    for key in (
        'managed_close_protocol',
        'recovery_snapshot_protocol',
        'viewer_protocol',
        'initial_layout_protocol',
        'single_raise_protocol'
    ):
        integer(data[key], 0, 1024)

    # collect advisory concerns without changing state or rejecting
    # otherwise valid snapshots; multiple conditions may coexist
    concerns = []
    if not synchronized:
        concerns.append('observer unsynchronized')
    if presence['uncertain']:
        concerns.append('uncertain managed windows')
    if state in ('PENDING', 'RUNNING', 'VERIFYING'):
        concerns.append('placement transaction active')
    elif state == 'ERROR':
        concerns.append('last placement transaction failed')
    if close_active:
        concerns.append('managed close active')
    if layout_active:
        concerns.append('initial layout active')
    if cleanup_uncertain:
        concerns.append('viewer cleanup uncertain')
    if recovery not in ('inactive', 'ready'):
        concerns.append('recovery not ready')

    # render only selected validated values;
    # adjacent f-strings form one string without adding separators
    # a lack of reported concerns is not proof of remote connection health
    lines = [
        'Broker registry status (snapshot; not remote connection health)',
        'State: ' + (
            'Busy/uncertain' if concerns else 'No reported Busy/uncertain flags'
        ),
        (
            f'Managed windows: {managed} '
            f'(present={presence["present"]}, '
            f'missing={presence["missing"]}, '
            f'uncertain={presence["uncertain"]})'
        ),
        (
            f'Launch requests: {requests} '
            f'(pending={states["pending"]}, '
            f'running={states["running"]}, '
            f'succeeded={states["succeeded"]}, '
            f'failed={states["failed"]}, '
            f'timeout={states["timeout"]}, '
            f'ambiguous={states["ambiguous"]})'
        ),
        (
            f'Observation: '
            f'{"synchronized" if synchronized else "unsynchronized"}; '
            f'observed={observed_count}; revision={observation["revision"]}'
        ),
        f'Placement transaction: {state}',
        f'Recovery: {recovery}',
        (
            f'Capabilities: managed_close={data["managed_close_protocol"]}, '
            f'snapshot={data["recovery_snapshot_protocol"]}, '
            f'viewer={data["viewer_protocol"]}, '
            f'initial_layout={data["initial_layout_protocol"]}, '
            f'single_raise={data["single_raise_protocol"]}'
        ),
    ]

    # include all concerns in a single final line, preserving their order
    if concerns:
        lines.append('Attention: ' + ', '.join(concerns))
    return lines


# Only the original recipe fields are public; effective settings, process
# arguments, runtime identity and connection state never join this projection.
RECIPE_FIELDS = frozenset({'desktop', 'slot', 'program', 'mode', 'target', 'layer'})


def validate_recipe_target(program, mode, target):
    """Validate an original target for terminal display, not for execution.

    Args:
        program, mode: original application/mode strings from restore intent.
        target: recorded original target, not observed caption or command line.

    Returns:
        None after a successful validation.

    Raises:
        ValueError: unsupported pair, unsafe display characters, oversized or
            invalid target; the caller deliberately does not echo the error.

    Reuse the offline endpoint parsers for remote targets. No normalization,
    network request, authentication or live application check is performed.
    """
    # The pipe separates recipe fields. Limit UTF-8 bytes and exclude terminal
    # control/format characters (including Unicode bidi controls and line breaks).
    # Empty local Dolphin targets are valid and mean the user's home directory.
    if not isinstance(target, str) or len(target.encode()) > 4096 or '|' in target:
        raise ValueError('invalid recipe target')
    if target and not target.isprintable():
        raise ValueError('unsafe recipe target')

    # Only supported program/mode combinations may be presented as a recipe.
    # Remote parsers reject credential-bearing URI forms; their normalized
    # results are not substituted for the originally recorded target.
    pair = (program, mode)
    if pair == ('sdl-freerdp', 'rdp'):
        rdp_target(target)
    elif pair == ('vncviewer', 'ssh'):
        vnc_target(target)
    elif pair == ('dolphin', 'sftp'):
        sftp_uri(target)
    elif pair == ('konsole', 'ssh'):
        if (not re.fullmatch(r'(?:[A-Za-z0-9_.-]+@)?[A-Za-z0-9_.:\[\]-]+', target)
                or target.startswith('-')):
            raise ValueError('invalid SSH recipe target')
    elif pair == ('konsole', 'local'):
        if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.+-]*', target):
            raise ValueError('invalid local executable recipe')
    elif pair == ('dolphin', 'local'):
        if '://' in target:
            raise ValueError('invalid local directory recipe')
    else:
        raise ValueError('unsupported recipe pair')


def validated_recipe(data, intended):
    """Return a display-safe recipe or None for missing/unusable metadata.

    Args:
        data: allowlisted launch_recipe dictionary, or None when absent.
        intended: the containing record's desktop and slot mapping.

    Returns:
        A validated dictionary (read-only use by callers), or None. A malformed
        optional recipe must not hide a valid managed reservation or leak data.

    No settings, credentials, captions or arbitrary private fields are accepted.
    This is a presentation check, not snapshot eligibility or ownership proof.
    """
    try:
        # obj() requires a mapping; require exactly the public keys, with the
        # original explicit frame as the sole optional field. Unknown fields
        # cannot be forwarded or rendered by the display interface.
        recipe = obj(data)
        if set(recipe) - {'frame_override'} != RECIPE_FIELDS:
            raise ValueError('invalid recipe shape')
        # Bind displayed intent to the record's reservation. integer() excludes
        # JSON booleans and rejects out-of-range values before comparison.
        for key in ('desktop', 'slot'):
            if integer(recipe[key], 1, 256) != integer(intended[key], 1, 256):
                raise ValueError('recipe reservation mismatch')
        if recipe['layer'] not in ('under', 'panel', 'over'):
            raise ValueError('invalid recipe layer')
        validate_recipe_target(recipe['program'], recipe['mode'], recipe['target'])
        if 'frame_override' in recipe:
            frame = recipe['frame_override']
            # This is original explicit policy, never sampled current geometry.
            if not isinstance(frame, str) or not re.fullmatch(
                    r'[0-9]{1,5}\|[0-9]{1,5}\|[0-9]{1,5}\|[0-9]{1,5}', frame):
                raise ValueError('invalid recipe frame')
    except (ValueError, TypeError, KeyError, AttributeError):
        # Optional metadata may be absent or invalid (including older records).
        # Do not emit its contents or the parser diagnostic; retain base fields.
        return None
    return recipe


def public_recipe(restore_intent, intended):
    """Project retained restore intent into the public read-only recipe shape.

    Args:
        restore_intent: broker-retained original recipe/settings, possibly None.
        intended: the containing record's desktop/slot reservation mapping.

    Returns:
        Validated independent field projection, or None when unavailable.

    The broker validates restore intent at capture/recovery; this additional
    display boundary excludes private settings and prevents unsafe rendering.
    Neither the original registry object nor its authority is changed.
    """
    if not isinstance(restore_intent, dict):
        return None
    # Construct a fresh mapping rather than exposing the retained dictionary;
    # the permitted fields are scalar values, so no mutable private state leaks.
    projected = {key: restore_intent[key]
                 for key in RECIPE_FIELDS | {'frame_override'} if key in restore_intent}
    return validated_recipe(projected, intended)


def recipe_line(data, intended):
    """Format one indented inventory recipe from the validated public fields.

    Args: data is optional launch_recipe JSON; intended is its reservation.
    Returns: one printable line, including an explicit unavailable indication.
    This is configuration notation for inspection, not a shell command.
    """
    recipe = validated_recipe(data, intended)
    if recipe is None:
        return '    Recipe: unavailable'
    # Use original values, including empty target and explicit layer; order is
    # the configured five-field recipe syntax (slot is already in the table).
    return '    Recipe: ' + '|'.join(str(recipe[key]) for key in (
        'desktop', 'program', 'mode', 'target', 'layer'))


def recipe_info_lines(data, intended):
    """Return unconditional -i original recipe lines, or unavailable.

    Args: data is optional launch_recipe JSON; intended is its reservation.
    Returns: printable validated fields; no current geometry or health claim.
    """
    recipe = validated_recipe(data, intended)
    if recipe is None:
        return ['ORIGINAL LAUNCH RECIPE: unavailable']
    # Keep the original explicit frame separate from last-known geometry.
    lines = ['ORIGINAL LAUNCH RECIPE: recorded (not live connection state)']
    for key in ('program', 'mode', 'target', 'layer'):
        lines.append(f'{key.upper()}: {recipe[key]}')
    if 'frame_override' in recipe:
        lines.append('ORIGINAL_FRAME_OVERRIDE: ' + recipe['frame_override'])
    return lines


# this control flow separates UNKNOWN/FOUND and gates optional metadata;
# preserve its explicit fail-closed checks rather than splitting for lint
# pylint: disable-next=too-many-branches
def validate_info(data, requested):
    """validate and format one GetManaged broker record for joetoo-kwin -i

    Args:
        data: decoded JSON reply from the broker's GetManaged D-Bus method
        requested: managed ID supplied by the CLI for this lookup

    Returns:
        None when the broker explicitly reports UNKNOWN;
        list of human-readable lines when a matching FOUND record is valid

    Raises:
        ValueError: invalid record state, identity, type, range or format
        KeyError: a required field is missing
        TypeError: a nested value cannot satisfy a required operation

    the record describes broker-maintained information, including
    intended placement and last-known observations; it does not prove
    that the window still exists or that its remote connection is healthy

    main() converts validation failures to a generic error rather than
    displaying partially validated or potentially sensitive broker data
    """
    data = obj(data)
    state = data['state']

    # UNKNOWN must contain only the state field; the broker has not
    # positively identified a managed window for this requested ID
    # None tells main() to report UNKNOWN rather than display a record
    if state == 'UNKNOWN':
        if set(data) != {'state'}:
            raise ValueError('unknown record shape')
        return None

    # require the positive FOUND result before examining window details;
    # unexpected states cannot establish a managed-window identity
    if state != 'FOUND':
        raise ValueError('invalid record state')

    record = obj(data['window'])

    # bind the returned record to the requested managed ID;
    # a different record is not a valid answer to this lookup
    if record['managed_id'] != requested:
        raise ValueError('managed ID mismatch')

    # uuid.UUID parses the supplied UUID; converting it back to str
    # produces its canonical lowercase, hyphenated representation
    # comparing the result with the original rejects noncanonical forms;
    # an invalid UUID raises ValueError during parsing
    uid = record['window_uuid']
    if not isinstance(uid, str) or str(uuid.UUID(uid)) != uid:
        raise ValueError('noncanonical UUID')

    # intended placement is a recorded desktop/slot reservation,
    # not independent evidence that the window currently occupies it
    intended = obj(record['intended'])
    desktop = integer(intended['desktop'], 1, 256)
    slot = integer(intended['slot'], 1, 256)

    # require recognized registry states without substituting guesses;
    # presence and placement describe different aspects of the record
    presence = token(record['presence'])
    placement = token(record['placement'])
    if presence not in ('present', 'missing', 'uncertain') or placement not in (
            'not_requested', 'pending', 'succeeded', 'failed'):
        raise ValueError('invalid record state')

    # the observation may be empty; even a populated observation
    # represents retained information, not a fresh KWin verification
    observation = obj(record['observation'])

    # display selected, validated identity and observation fields only; the
    # separately validated public recipe is appended after these fields
    lines = [
        (
            'Managed window information '
            '(broker record; not remote connection health)'
        ),
        f'MANAGED_ID: {requested}',
        f'WINDOW_UUID: {uid}',
        f'DESKTOP: {desktop}',
        f'SLOT: {slot}',
        f'PRESENCE: {presence}',
        f'PLACEMENT: {placement}',
    ]

    if observation:
        lines.append(
            'OBSERVATION: last-known (not independently verified live)'
        )

        # PID is optional; if supplied, its type and range must be valid
        # integer() rejects booleans and values outside its bounds
        if 'pid' in observation:
            lines.append(f'PID: {integer(observation["pid"], 0)}')

        # resource_class may originate from observed window metadata;
        # display only a bounded string of permitted characters
        # invalid or unexpected class values are silently omitted
        if 'resource_class' in observation:
            cls = observation['resource_class']
            if isinstance(cls, str) and re.fullmatch(
                    r'[A-Za-z0-9_.-]{1,80}', cls):
                lines.append('RESOURCE_CLASS: ' + cls)

        # geometry is optional and may be incomplete;
        # the set superset test requires x/y/width/height but permits
        # additional metadata fields, which are not displayed
        if 'geometry' in observation:
            g = obj(observation['geometry'])
            if set(g) >= {'x', 'y', 'width', 'height'}:
                # preserve x/y/width/height order for the displayed frame;
                # reject booleans, nonnumeric values and magnitudes
                # exceeding the display bound
                values = [
                    g[k] for k in ('x', 'y', 'width', 'height')
                ]
                if all(
                        type(v) in (int, float) and abs(v) <= 1000000
                        for v in values):
                    # join() converts the validated values into one
                    # space-separated field without adding newlines
                    lines.append(
                        'LAST_KNOWN_FRAME: ' +
                        ' '.join(str(v) for v in values)
                    )

    # Append original recipe information only after the base record validates.
    lines.extend(recipe_info_lines(record.get('launch_recipe'), intended))
    return lines


def inventory_row(record):
    """Validate one ListManaged record and return its six public table fields.

    Args:
        record: decoded managed-window summary, including intended reservation.

    Returns:
        Tuple of managed ID, desktop, slot, presence, placement and UUID.

    Raises:
        ValueError: invalid identity, reservation or lifecycle classification.
        KeyError: missing required field.

    Optional launch metadata is deliberately not part of reservation validity.
    """
    record = obj(record)
    identifier = token(record['managed_id'], r'win-[0-9]+')
    if int(identifier[4:]) < 1:
        raise ValueError('invalid managed ID')
    # Reuse strict integer validation (booleans are not logical positions).
    intended = obj(record['intended'])
    desktop = integer(intended['desktop'], 1, 256)
    slot = integer(intended['slot'], 1, 256)
    uid = record['window_uuid']
    if not isinstance(uid, str) or str(uuid.UUID(uid)) != uid:
        raise ValueError('noncanonical UUID')
    presence = token(record['presence'])
    placement = token(record['placement'])
    if presence not in ('present', 'missing', 'uncertain'):
        raise ValueError('invalid presence')
    if placement not in ('not_requested', 'pending', 'succeeded', 'failed'):
        raise ValueError('invalid placement')
    return identifier, desktop, slot, presence, placement, uid


def validate_inventory(data):
    """Validate all reservations and sort them before any output is produced.

    Args:
        data: decoded ListManaged JSON reply.

    Returns:
        List of (validated table row, original summary) pairs, sorted by
        logical desktop, slot and numeric managed ID.

    Raises:
        ValueError: malformed inventory or duplicate identity/reservation.
        KeyError: missing required record field.

    Retain optional recipe data only for the separate display validator;
    neither returned records nor the original reply are modified here.
    """
    data = obj(data)
    windows = data.get('windows')
    count = data.get('count')
    if not is_exact_int(count) or not isinstance(windows, list):
        raise ValueError('invalid inventory')
    if count != len(windows):
        raise ValueError('inconsistent inventory count')
    rows = []
    ids, uuids, slots = set(), set(), set()
    for record in windows:
        row = inventory_row(record)
        identifier, desktop, slot, _, _, uid = row
        # Each identity and logical reservation is unique across the batch.
        # Missing records still reserve their slots; do not filter by presence.
        reservation = (desktop, slot)
        if identifier in ids or uid in uuids or reservation in slots:
            raise ValueError('duplicate managed record')
        ids.add(identifier)
        uuids.add(uid)
        slots.add(reservation)
        rows.append((row, record))
    rows.sort(key=lambda pair: (pair[0][1], pair[0][2], int(pair[0][0][4:])))
    return rows


def select_inventory_slot(rows, requested):
    """Return the first free logical slot for one validated desktop.

    Args:
        rows: complete validated inventory from validate_inventory().
        requested: decimal desktop operand (normally validated by Bash).

    Returns:
        One-element list containing the slot number as a decimal string.

    Raises:
        ValueError: invalid desktop, uncertain inventory or no free slot.

    This result is advisory; it does not reserve or authorize a launch.
    """
    # Refuse uncertainty anywhere in the managed inventory, not just this
    # desktop; missing records remain reservations rather than free slots.
    if any(row[3] == 'uncertain' for row, _ in rows):
        raise ValueError('-L: managed inventory is uncertain; no slot selected')
    desktop = integer(int(token(requested, r'[1-9][0-9]{0,2}')), 1, 256)
    occupied = {row[2] for row, _ in rows if row[1] == desktop}
    for slot in range(1, 257):
        if slot not in occupied:
            return [str(slot)]
    raise ValueError(f'-L: desktop {desktop} has no unused logical slot in 1..256 '
                     '(including missing reservations)')


def format_inventory(rows, detail):
    """Return an aligned inventory table and optional validated recipe lines.

    Args:
        rows: complete sorted inventory from validate_inventory().
        detail: true for original recipe lines, false for compact output.

    Returns:
        List of printable lines, with full IDs and UUIDs and no truncation.

    Optional recipe validation never changes reservation or slot selection.
    """
    if not rows:
        return ['No managed windows (no retained managed reservations).']
    headers = ('MANAGED_ID', 'DESKTOP', 'SLOT', 'PRESENCE', 'PLACEMENT', 'WINDOW_UUID')
    widths = [max(len(header), *(len(str(row[i])) for row, _ in rows))
              for i, header in enumerate(headers)]
    # Calculate visible widths on uncolored fields; the header has no recipe.
    lines = ['  '.join(value.ljust(width) for value, width in zip(headers, widths)).rstrip()]
    for row, record in rows:
        lines.append('  '.join(str(value).ljust(width)
                               for value, width in zip(row, widths)).rstrip())
        if detail:
            lines.append(recipe_line(record.get('launch_recipe'), record['intended']))
    return lines


def inventory_reply(data, mode, operand):
    """Dispatch validated inventory/slot requests without emitting partial rows.

    Args:
        data: decoded broker inventory JSON.
        mode: 'inventory' or 'slot'.
        operand: 'compact'/'detail' or a decimal desktop, respectively.

    Returns:
        Printable lines after complete validation.

    Raises:
        ValueError: invalid request or invalid/uncertain inventory.
    """
    rows = validate_inventory(data)
    if mode == 'slot':
        return select_inventory_slot(rows, operand)
    if operand not in ('compact', 'detail'):
        raise ValueError('invalid inventory presentation mode')
    return format_inventory(rows, operand == 'detail')


def main():
    """validate a read-only broker reply and display permitted information

    called by the Bash joetoo-kwin CLI after obtaining a D-Bus reply;
    accepts exactly two command-line arguments following the script name

    Args:
        sys.argv[1]: status, info, inventory or slot query mode
        sys.argv[2]: managed ID for info; compact/detail for inventory;
            decimal desktop for slot; empty string for status

    Input:
        file descriptor 3: JSON reply supplied by the Bash caller;
            the descriptor is closed after the response is read

    Output:
        stdout: validated status, managed-record/inventory lines or free slot
        stderr: generic diagnostic on invalid input or unknown record

    Returns:
        0: valid response successfully formatted and printed
        1: valid UNKNOWN response for a requested managed ID
        2: invalid arguments or malformed/inconsistent broker response

    no broker content is displayed before successful validation;
    this helper performs no D-Bus calls or registry/window operations
    """
    # require the exact command-line interface expected by the Bash caller
    # sys.argv includes the program name at index 0; every mode requires
    # a second argument, even though status does not use its value.
    if len(sys.argv) != 3 or sys.argv[1] not in ('status', 'info', 'inventory', 'slot'):
        print('Invalid read-only query arguments', file=sys.stderr)
        return 2

    try:
        # Bash passes the broker's JSON reply on file descriptor 3,
        # keeping it separate from ordinary stdin and CLI arguments
        # fdopen() wraps that existing descriptor as a Python stream;
        # the with statement closes it when the block finishes
        #
        # object_pairs_hook calls unique_keys() for every JSON object;
        # reject duplicate keys rather than silently accepting the
        # decoder's normal last-value-wins behavior
        with os.fdopen(3) as stream:
            data = json.load(stream, object_pairs_hook=unique_keys)

        # unpack the two arguments into query mode and requested ID;
        # the validators return formatted lines, not raw broker objects
        mode, identifier = sys.argv[1:3]
        if mode == 'status':
            lines = validate_status(data)
        elif mode == 'info':
            lines = validate_info(data, identifier)
        else:
            lines = inventory_reply(data, mode, identifier)

    # malformed JSON, invalid protocol values, missing fields, or
    # input/decoder failures must not expose raw broker content
    # catch expected validation and input exceptions; print only
    # a fixed diagnostic without including exception details
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError,
            RecursionError, OSError) as exc:
        if sys.argv[1] in ('inventory', 'slot'):
            reason = str(exc) if isinstance(exc, ValueError) else ''
            if (reason == '-L: managed inventory is uncertain; no slot selected'
                    or re.fullmatch(r'-L: desktop [1-9][0-9]{0,2} has no unused logical slot '
                                    r'in 1\.\.256 \(including missing reservations\)', reason)):
                print(reason, file=sys.stderr)
            else:
                print('joetoo-kwin: malformed or inconsistent managed inventory; '
                      'no rows displayed', file=sys.stderr)
        else:
            print('Malformed or inconsistent read-only broker response; '
                  'no details displayed', file=sys.stderr)
        return 2

    # validate_info() returns None only for a valid UNKNOWN response;
    # distinguish this from malformed data, which returned status 2
    # above; no managed-window information is printed for UNKNOWN
    if lines is None:
        print(
            'Managed window UNKNOWN: '
            'no positively registered record for requested ID',
            file=sys.stderr
        )
        return 1

    # validation and formatting have completed before output begins;
    # print one selected, human-readable line at a time
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
