#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline endpoint and operational-policy validation for VNC over SSH.

Accept the restricted SSH URL syntax used by configured VNC launches;
normalize numerical IP addresses, preserve SSH host aliases and convert
VNC display numbers into remote TCP port numbers.

Supply effective timing, retry and identity-observation settings to
joetoo_kwin_vnc_launch.py and the broker; validate the supplied settings
against application-policy limits and required timing relationships.

Provide command-line validation for joetoo-kwin-plan-functions and
importable validation functions for the launcher, broker and persistence
helper; perform no name resolution, SSH authentication, tunnel creation,
viewer launch, X11 observation or D-Bus communication.

Acceptance establishes syntax and policy compliance only; it does not
establish remote service availability, authentication or desktop readiness.
"""
import ipaddress                # validate and normalize IPv4/IPv6 addresses
import json                     # JSON input/output for offline CLI validation
import re                       # match restricted endpoint and integer syntax
import sys                      # CLI arguments, streams and exit status

from joetoo_python import is_exact_int  # shared strict integer validation


# -------------------------------------------------------------------
# operational policy: fallback values and inclusive validation limits
# -------------------------------------------------------------------

# use these fallback values only for settings absent from the input mapping;
# the Bash planner normally passes effective configuration values explicitly;
# all timing values are in milliseconds; the launcher and broker convert
# them into seconds where required by Python timing and subprocess APIs;
# preserve this dictionary's insertion order: the positional --settings
# interface pairs the Bash planner's arguments with these keys in this order
DEFAULTS = {
    'vnc_ssh_start_timeout_ms': 10000,       # SSH startup and forward budget
    'vnc_viewer_ready_timeout_ms': 300000,   # desktop readiness (5 minutes)
    'vnc_supervisor_poll_interval_ms': 100,  # supervision poll interval
    'vnc_cleanup_timeout_ms': 2000,          # process teardown wait budget
    'vnc_local_port_attempts': 3,            # local forwarding attempts
    'vnc_identity_event_limit': 256,         # event/history budget
    'vnc_identity_settle_ms': 500,           # stable viewer identity interval
    'vnc_dbus_timeout_ms': 3000,             # individual D-Bus call budget
    'vnc_placement_timeout_ms': 15000,       # placement after registration
    'vnc_identity_start_timeout_ms': 1000,   # observer startup budget
}

# each tuple specifies the inclusive lower and upper limits of one setting;
# the limits are Joetoo operational policy, not protocol or TigerVNC limits;
# keep one matching bounds entry for every default key; settings() uses
# that key to retrieve the corresponding pair without a fallback;
# time values remain in milliseconds; port attempts and event limits are counts
BOUNDS = {
    'vnc_ssh_start_timeout_ms': (100, 120000),          # 0.1 to 120 seconds
    'vnc_viewer_ready_timeout_ms': (1000, 3600000),  # one second to one hour
    'vnc_supervisor_poll_interval_ms': (10, 1000),      # 0.01 to one second
    'vnc_cleanup_timeout_ms': (100, 30000),            # 0.1 to 30 seconds
    'vnc_local_port_attempts': (1, 20),                # one to twenty attempts
    'vnc_identity_event_limit': (16, 4096),             # event/history budget
    'vnc_identity_settle_ms': (10, 2000),               # 0.01 to two seconds
    'vnc_dbus_timeout_ms': (100, 30000),                # 0.1 to 30 seconds
    'vnc_placement_timeout_ms': (100, 15000),           # 0.1 to 15 seconds
    'vnc_identity_start_timeout_ms': (100, 10000),      # 0.1 to ten seconds
}


def settings(data):
    """normalize known VNC operational settings and validate their limits

    Args:
        data: mapping containing optional overrides for keys in DEFAULTS;
            values may be ordinary integers or canonical positive decimal
            strings of one to seven digits; unrelated keys are ignored

    Returns:
        dict: a new mapping containing every known setting in DEFAULTS
            order, with validated integer values; absent keys use defaults

    Raises:
        ValueError: if a recognized value is not an accepted integer,
            lies outside its inclusive bounds or violates a required
            timing relationship

    The caller supplies a mapping supporting get(); this function does
    not validate the entire launch-job schema or modify its input.
    """
    # construct a separate dictionary so normalization does not mutate
    # the caller's launch job, request or configuration mapping
    result = {}

    # iterate over the known policy names, not arbitrary input keys;
    # items() yields (name, default) pairs in dictionary insertion order;
    # unpack each pair into the two loop variables;
    # get(name, default) uses the fallback only when the key is absent,
    # not when an explicitly supplied value is None, zero or otherwise invalid
    for name, default in DEFAULTS.items():
        value = data.get(name, default)

        # Bash CLI arguments arrive as strings; JSON and Python callers may
        # already supply integers; normalize only positive decimal strings;
        # fullmatch requires the entire string to match, with a nonzero first
        # digit and at most six following digits; reject signs, whitespace,
        # leading zeros and fractional values rather than coercing them
        if isinstance(value, str) and re.fullmatch(r'[1-9][0-9]{0,6}', value):
            value = int(value)

        # unpack the two-element bounds tuple into its lower and upper limits;
        # is_exact_int() requires the actual built-in int type, not bool,
        # floats or int subclasses; the or expression short-circuits, so an
        # invalid type is rejected before the numerical range comparison;
        # Python's chained comparison includes both endpoints
        lo, hi = BOUNDS[name]
        if not is_exact_int(value) or not lo <= value <= hi:
            raise ValueError('Invalid VNC operational bounds')

        # retain the normalized value under its original policy name;
        # a partial result is never returned if a later setting fails
        result[name] = value

    # the broker requires a stable viewer identity before registration;
    # the settling interval must be strictly shorter than the overall viewer
    # readiness budget; equality leaves no time beyond the settling interval
    if (result['vnc_identity_settle_ms']
            >= result['vnc_viewer_ready_timeout_ms']):
        raise ValueError('Invalid VNC settling interval')

    # the broker starts the XCB observer during the launch-submission call;
    # require the observer's startup budget to be strictly below the D-Bus
    # call budget; this relationship does not guarantee the entire RPC will
    # finish before its deadline because the call performs other work as well
    if (result['vnc_identity_start_timeout_ms']
            >= result['vnc_dbus_timeout_ms']):
        raise ValueError(
            'Identity startup bound must be below the D-Bus bound')

    return result


def target(text):
    """validate and normalize a restricted VNC-over-SSH endpoint string

    Args:
        text: ASCII string in either of these forms:
            ssh://[USER@]HOST[:PORT]/display/N
            ssh://[USER@]HOST[:PORT]/port/P
            HOST may be an SSH alias, numerical IPv4 address or bracketed
            IPv6 address; square brackets around USER@ and :PORT indicate
            optional components, not literal characters in the input

    Returns:
        dict: endpoint containing:
            host: unchanged alias or normalized numerical IP address;
                an IPv6 address is returned without enclosing brackets
            user: SSH account string, or None when omitted
            ssh_port: explicit integer SSH port, or None when omitted
            vnc_port: integer remote TCP port, including the display-to-port
                conversion when the display form is used

    Raises:
        ValueError: if syntax, numerical address or port validation fails;
            address-conversion exceptions may carry ipaddress diagnostics

    No credentials, arbitrary SSH options or shell command are parsed;
    this function does not consult SSH configuration or resolve aliases.
    The launcher separately constructs and executes the SSH argument list.
    """
    # reject nonstrings before invoking string methods; require ASCII and
    # exclude whitespace, backslash, percent, query/fragment delimiters and
    # the plan-field separator (vertical bar);
    # the full grammar below restricts the remaining characters and components
    if (not isinstance(text, str) or not text.isascii()
            or re.search(r'[\s\\%?#|]', text)):
        raise ValueError('Invalid VNC SSH target (redacted)')

    # match the entire input, not a valid-looking prefix;
    # adjacent raw string literals concatenate into one regular expression;
    # (?P<name>...) captures a component under a name; (?:...) groups
    # alternatives or optional syntax without creating another capture;
    # a trailing ? makes its preceding group optional;
    #
    # user: optional account followed by @; first character is a letter,
    # digit or underscore; later characters may include period and hyphen;
    # the grammar does not allow a password after the account name;
    #
    # host: bracketed IPv6 candidate (hex digits and colons only) or
    # unbracketed alias/IPv4 candidate; the alias form permits underscores,
    # begins with a letter, digit or underscore and may contain periods
    # and hyphens; actual numerical address validation follows below;
    #
    # port: optional SSH port preceded by a colon; one to five decimal
    # digits, with a nonzero first digit; range validation follows below;
    #
    # kind: exactly display or port; number: zero or one to five decimal
    # digits beginning with a nonzero digit; the fullmatch excludes other
    # path components, trailing characters and noncanonical leading zeros
    match = re.fullmatch(
        r'ssh://(?:(?P<user>[A-Za-z0-9_][A-Za-z0-9_.-]*)@)?'
        r'(?P<host>\[[0-9A-Fa-f:]+\]|[A-Za-z0-9_][A-Za-z0-9_.-]*)'
        r'(?::(?P<port>[1-9][0-9]{0,4}))?/'
        r'(?P<kind>display|port)/(?P<number>0|[1-9][0-9]{0,4})', text)

    # fullmatch returns None when the complete input fails the grammar;
    # do not attempt to retrieve named groups from an unsuccessful match
    if not match:
        raise ValueError('Invalid VNC SSH target (redacted)')

    # groupdict() returns a dictionary of the named capture groups;
    # an omitted optional component has the value None, not an empty string
    parts = match.groupdict()
    host = parts['host']

    # -----------------------------------------------------------
    # distinguish numerical IP addresses from SSH host aliases
    # -----------------------------------------------------------

    if host.startswith('['):
        # bracketed form identifies an IPv6 candidate; slicing [1:-1]
        # drops the two delimiters before numerical validation;
        # IPv6Address rejects malformed addresses; str() returns the
        # normalized address without the original URI brackets
        host = str(ipaddress.IPv6Address(host[1:-1]))
    elif re.fullmatch(r'[0-9.]+', host):
        # treat an entirely numerical/dotted host as an IPv4 candidate;
        # do not reinterpret a malformed numerical address as an SSH alias;
        # IPv4Address validates the octets; str() returns the normalized form
        host = str(ipaddress.IPv4Address(host))
    elif '..' in host or host.endswith('..'):
        # reject consecutive dots in the remaining alias form, including
        # at its end; otherwise preserve the spelling and case for SSH;
        # this is restricted alias syntax, not a complete DNS-label validator
        raise ValueError('Invalid VNC SSH host')

    # convert the optional SSH port from its captured decimal text;
    # None means the launcher omits ssh -p, leaving SSH's port selection
    # to its normal configuration/defaults rather than forcing port 22
    port = int(parts['port']) if parts['port'] else None

    # a VNC display number N conventionally maps to remote TCP port 5900+N;
    # the explicit port form instead uses the captured port number directly;
    # this is the remote forwarding destination on the SSH server, not
    # the local port selected by the supervisor for the viewer
    remote = int(parts['number']) + (5900 if parts['kind'] == 'display' else 0)

    # the lexical grammar alone permits five-digit numbers above 65535;
    # validate the optional SSH port and the computed nonzero VNC TCP port;
    # the grammar already excludes an explicit SSH port of zero;
    # evaluate the VNC range even when the SSH port is omitted
    if (port is not None and port > 65535) or not 1 <= remote <= 65535:
        raise ValueError('Invalid VNC port')

    # return structured fields rather than a reconstructed URI;
    # the launcher's ssh_argv() uses the user/host/SSH-port fields and
    # start_tunnel() uses the remote VNC port in the loopback forwarding target
    return {
        'host': host,
        'user': parts['user'],
        'ssh_port': port,
        'vnc_port': remote,
    }


# -------------------------------------------------------------------
# offline command-line interface used by the Bash planner
# -------------------------------------------------------------------

# run this dispatch only when invoked as a script; importing the module
# exposes its functions and constants without reading stdin or exiting
if __name__ == '__main__':
    try:
        # argv[0] is the script name; [1:2] selects the first argument
        # as a list, yielding an empty list if no argument was supplied;
        # compare that slice to the recognized mode flag without indexing
        # a potentially missing argument
        if sys.argv[1:2] == ['--target']:
            # the planner sends one raw endpoint through stdin using printf;
            # read the complete string without stripping whitespace, so a
            # trailing newline remains subject to the endpoint grammar;
            # emit the normalized endpoint as one JSON line on stdout
            print(json.dumps(target(sys.stdin.read())))
        elif sys.argv[1:2] == ['--settings']:
            # the planner passes the effective settings as positional CLI
            # arguments; require exactly one argument for each default key;
            # zip pairs keys in DEFAULTS insertion order with argv[2:];
            # dict constructs the input mapping for settings(), which converts
            # the argument strings and validates all values and relationships
            if len(sys.argv[2:]) != len(DEFAULTS):
                raise ValueError('Invalid VNC settings')
            print(json.dumps(settings(dict(zip(DEFAULTS, sys.argv[2:])))))
        else:
            # without either recognized flag, decode a JSON launch/settings
            # object from stdin; this is also the current fallback for an
            # unrecognized flag, not a separate unknown-option rejection;
            # require the target key; validate endpoint and bounds and emit
            # the combined object only when both evaluations succeed
            cli_data = json.load(sys.stdin)
            print(json.dumps({
                'endpoint': target(cli_data['target']),
                'bounds': settings(cli_data),
            }))
    except (ValueError, KeyError, TypeError):
        # the recognized validation/JSON/type failures share a fixed CLI
        # diagnostic on stderr and exit status 2; do not expose the supplied
        # endpoint or detailed parser exception through this handler;
        # successful branches finish normally with exit status 0 and JSON
        # on stdout; no network or viewer outcome is implied by that status
        print('Invalid VNC target/settings (entry redacted)', file=sys.stderr)
        sys.exit(2)
