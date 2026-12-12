#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline validation and argument construction for configured RDP launches.

Validate and normalize remote endpoint specifications, desktop and client
dimensions, smart-sizing policy, requested windowing backend, security
protocol and certificate policy.

Construct restricted SDL FreeRDP sizing and security arguments from the
validated configuration; normalize registration timing and resource bounds
through the shared registration settings validator.

Provide the production configured launcher with effective launch settings
without contacting the remote endpoint, inspecting the running compositor,
creating a process or requiring a D-Bus connection.

The shared launcher's fixed development sizing arguments remain independent;
the configured launcher replaces them with the effective sizing policy
produced by sizing_arguments().

Windowing backend settings express requested policy, not verified runtime
identity; 'auto' permits either supported native backend and does not
authorize assuming Wayland or accepting XWayland as native X11.

The configured launcher must separately establish the compositor's native
backend and obtain evidence of the backend actually initialized by SDL.
"""
import ipaddress                # IPv4/IPv6 address validation and normalization
import json                     # JSON input/output for command-line validation
import re                       # restricted endpoint and numerical syntax matching
import sys                      # CLI arguments, input/output streams and exit status

from joetoo_python import is_exact_int  # shared strict numerical type validation


# -------------------------------------------------------------------
# default configured RDP client policy and validation limits
# -------------------------------------------------------------------

# fallback settings used when configuration does not supply an override;
# remote desktop dimensions and initial local client dimensions are
# independent; smart sizing permits scaling the remote desktop within
# the local client window
DEFAULTS = {
    'rdp_remote_width': 1024,            # remote desktop width in pixels
    'rdp_remote_height': 768,            # remote desktop height in pixels
    'RDP_SMART_SIZING': True,            # enable client-side desktop scaling
    'rdp_initial_client_width': 800,     # initial smart-sizing client width
    'rdp_initial_client_height': 600,    # initial smart-sizing client height
    'rdp_windowing_backend': 'auto',     # resolve the actual native backend at runtime
    'rdp_security_protocol': 'nla',      # require Network Level Authentication
    'rdp_certificate_policy': 'strict',  # require normal certificate validation
}

# inclusive application-policy limits for remote and initial client dimensions;
# reject excessively small dimensions and potentially excessive allocations;
# the upper limit remains below FreeRDP 3.32.1's UINT16_MAX size parser ceiling;
# acceptance does not establish remote server or local renderer capability
DIMENSION_BOUNDS = (64, 8192)

# maximum accepted RDP endpoint specification length in bytes;
# bound input before endpoint syntax validation and address parsing
TARGET_BYTE_LIMIT = 4096


def target(text):
    """validate and normalize a restricted RDP endpoint specification

    Args:
        text: ASCII endpoint string in the form rdp://USER@HOST[:PORT];
            HOST may be a DNS hostname, IPv4 address or bracketed IPv6
            address; PORT is optional and defaults to 3389

    Returns:
        dict: validated endpoint containing:
            user: remote account name
            host: hostname or normalized numerical IP address;
                IPv6 addresses are returned without enclosing brackets
            port: integer TCP port number

    Raises:
        ValueError: if the supplied endpoint fails syntax, length,
            address, account or port validation

    accept only the restricted RDP authority syntax used by the
    configured launcher; reject embedded passwords, whitespace,
    control characters, paths, queries and URI fragments;

    perform offline syntax and address validation only;
    do not resolve hostnames, establish network connections or verify
    remote account credentials;

    replace detailed parser errors with a fixed redacted diagnostic
    that does not disclose the supplied endpoint
    """
    try:
        # require a string within the accepted endpoint length limit;
        # require ASCII and reject whitespace, control characters and DEL;
        # accepted characters therefore occupy exactly one ASCII byte each
        if (not isinstance(text, str) or len(text) > TARGET_BYTE_LIMIT or not text.isascii()
                or any(ord(c) <= 32 or ord(c) >= 127 for c in text)):
            raise ValueError()

        # match the entire restricted endpoint specification;
        # adjacent raw string literals combine into one regular expression;
        # named capture groups identify the user, host and optional port;
        #
        # user: 1..128 characters, beginning with a letter, digit or underscore;
        # subsequent characters may also include periods and hyphens;
        #
        # host: bracketed numerical IPv6 candidate or unbracketed
        # hostname/IPv4 candidate; validate the actual address below;
        #
        # port: optional colon followed by 1..5 decimal digits;
        # require a nonzero first digit and reject leading zeros
        match = re.fullmatch(r'rdp://(?P<user>[A-Za-z0-9_][A-Za-z0-9_.-]{0,127})@'
                             r'(?P<host>\[[0-9A-Fa-f:.]+\]|[A-Za-z0-9.-]+)'
                             r'(?::(?P<port>[1-9][0-9]{0,4}))?', text)

        # reject endpoints not matching the complete restricted syntax
        if not match:
            raise ValueError()

        # retrieve the account and host from their named capture groups
        user, host = match['user'], match['host']

        # convert an explicitly supplied port to an integer;
        # use the standard RDP TCP port when the optional group is absent
        port = int(match['port']) if match['port'] is not None else 3389

        # require a valid nonzero TCP port within the 16-bit port range;
        # the preceding syntax check alone permits numbers above 65535
        if not 1 <= port <= 65535:
            raise ValueError()

        # -----------------------------------------------------------
        # validate and normalize the appropriate host address type
        # -----------------------------------------------------------

        if host.startswith('['):
            # brackets identify an IPv6 address candidate;
            # remove the enclosing brackets before address validation;
            # IPv6Address rejects malformed numerical addresses;
            # convert the validated address to its canonical string form
            host = str(ipaddress.IPv6Address(host[1:-1]))

        elif re.fullmatch(r'[0-9.]+', host):
            # treat a host consisting entirely of digits and periods
            # as an IPv4 address candidate rather than a DNS hostname;
            # reject malformed numerical addresses instead of falling
            # back to hostname validation
            host = str(ipaddress.IPv4Address(host))

        elif (len(host) > 253 or not all(re.fullmatch(
                r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?', label)
                                       for label in host.split('.'))):
            # otherwise validate the host as a restricted DNS hostname;
            # require the complete hostname to contain at most 253 characters;
            # split the hostname into individual period-separated labels;
            # require each label to contain 1..63 characters;
            # require each label to begin and end with a letter or digit;
            # permit hyphens only within a label;
            # reject empty labels and malformed hostname components
            raise ValueError()

        # return the validated endpoint components;
        # preserve the account and DNS hostname spelling as supplied;
        # numerical IP addresses are returned in normalized form;
        # represent the port as an integer regardless of its origin
        return {'user': user, 'host': host, 'port': port}

    except (ValueError, TypeError):
        # ipaddress and other parser errors may include the supplied input;
        # never forward those unrestricted diagnostics;
        # raise a fixed explanatory message and suppress display of
        # the original exception context with from None
        raise ValueError('Invalid RDP target (redacted); expected rdp://USER@HOST[:PORT]') from None

# keep the backend, security, pseudo-Boolean and dimension policies
# explicit and ordered; do not restructure validation merely for lint
# pylint: disable-next=too-many-branches
def settings(data):
    """validate and normalize the effective RDP client configuration

    Args:
        data: dictionary containing optional overrides of the supported
            RDP client settings defined in DEFAULTS

    Returns:
        dict: complete validated configuration containing effective
            windowing backend policy, security protocol, certificate
            policy, smart-sizing state and numerical dimensions

    Raises:
        ValueError: if the supplied configuration is not a dictionary,
            contains unknown settings or violates a setting's validation
            requirements

    supply default values for omitted settings and independently validate
    each effective value according to its applicable configuration policy;

    normalize supported Bash pseudo-Boolean representations into actual
    Python Boolean values and accepted decimal dimension strings into
    integer pixel counts;

    retain the requested windowing backend policy without attempting
    to determine the actual running compositor backend;

    perform offline configuration validation only; do not establish
    remote server compatibility, display availability, authentication
    success or actual SDL backend identity;

    return a new complete settings dictionary without modifying the
    supplied configuration or module-level defaults
    """
    # require a dictionary containing only recognized configuration keys;
    # set subtraction identifies supplied keys absent from DEFAULTS;
    # omitted settings are permissible because defaults are available
    if not isinstance(data, dict) or set(data) - set(DEFAULTS):
        raise ValueError('Unknown RDP configuration setting')

    # create an independent copy of the default settings dictionary;
    # populate it with validated and normalized effective values below
    result = dict(DEFAULTS)

    # iterate over every supported setting rather than only supplied overrides;
    # this ensures both defaults and overrides undergo the same validation
    for name, default in DEFAULTS.items():

        # select the supplied override when present;
        # otherwise use the corresponding module-level default
        value = data.get(name, default)

        # -----------------------------------------------------------
        # validate the requested native windowing backend policy
        # -----------------------------------------------------------

        if name == 'rdp_windowing_backend':

            # accept only the supported backend policy values;
            # auto permits later resolution of either native backend;
            # explicit wayland or x11 requires agreement with the actual
            # compositor backend established during runtime preflight
            if value not in ('auto', 'wayland', 'x11'):
                raise ValueError('Invalid rdp_windowing_backend; expected auto, wayland or x11')

        # -----------------------------------------------------------
        # validate RDP security and certificate policy
        # -----------------------------------------------------------

        elif name in ('rdp_security_protocol', 'rdp_certificate_policy'):

            # select the permitted values for the current setting;
            # nla requires Network Level Authentication;
            # negotiate permits FreeRDP security protocol negotiation;
            # strict requires normal certificate validation;
            # prompt permits interactive certificate acceptance
            allowed = (('nla', 'negotiate') if name == 'rdp_security_protocol'
                       else ('strict', 'prompt'))

            # require a string containing an explicitly permitted policy;
            # reject arbitrary FreeRDP options or unsupported policy values;
            # report a fixed diagnostic without disclosing supplied input
            if not isinstance(value, str) or value not in allowed:
                raise ValueError('Invalid RDP security policy (redacted)')

        # -----------------------------------------------------------
        # validate and normalize the smart-sizing Boolean policy
        # -----------------------------------------------------------

        elif name == 'RDP_SMART_SIZING':

            # trusted Bash uses TRUE=0, FALSE="";
            # JSON callers use actual bools;
            # do not accept truthy strings, numeric booleans or shell expressions;
            #
            # bool has exactly two singleton instances;
            # identity checks also reject Python objects that advertise
            # a false __class__ attribute
            if value is True or value is False:

                # the value is already an actual Python Boolean;
                # retain it without conversion
                pass

            # require an actual str for the two trusted Bash pseudo-Boolean values;
            # retain the existing rejection of str subclasses
            # pylint: disable-next=unidiomatic-typecheck
            elif type(value) is str and value in ('0', ''):

                # translate the joetoo Bash representation into a Python bool;
                # the string '0' becomes True and the empty string becomes False
                value = value == '0'

            else:
                # reject unsupported representations rather than apply
                # general Python truthiness or evaluate shell expressions
                raise ValueError('Invalid RDP_SMART_SIZING; use joetoo TRUE/FALSE')

        # -----------------------------------------------------------
        # validate and normalize numerical pixel dimensions
        # -----------------------------------------------------------

        else:
            # the remaining recognized settings describe remote desktop
            # and initial local client dimensions;
            #
            # accept decimal strings containing 1..4 digits with a
            # nonzero first digit;
            # reject signs, leading zeros, whitespace, fractional values
            # and other numerical representations;
            # convert an accepted decimal string into an integer
            if isinstance(value, str) and re.fullmatch(r'[1-9][0-9]{0,3}', value):
                value = int(value)

            # retrieve the inclusive application-policy dimension limits
            low, high = DIMENSION_BOUNDS

            # require an exact built-in integer within the permitted range;
            # reject bool, integer subclasses and noninteger values;
            # independently enforce the range after decimal conversion;
            # accepted dimensions do not establish server/renderer capability
            if not is_exact_int(value) or not low <= value <= high:
                raise ValueError('RDP dimensions must be decimal integers in 64..8192 pixels')

        # retain the validated effective value for the current setting;
        # Boolean and numerical settings now use their normalized Python types
        result[name] = value

    # return the complete effective configuration after every setting
    # has successfully passed its applicable validation
    return result

def sizing_arguments(data):
    """construct SDL FreeRDP arguments from the effective sizing policy

    Args:
        data: dictionary containing supported RDP client setting overrides

    Returns:
        list: SDL size and smart-sizing arguments encoding the configured
            remote desktop and initial local client dimensions, or an
            explicit smart-sizing disable argument

    Raises:
        ValueError: if the supplied configuration fails validation

    FreeRDP 3.32.1 client/common/cmdline.c parse_size_options() and
    parse_smart_sizing_options() support these forms, including explicit off;

    distinguish remote desktop dimensions from initial local client
    smart-sizing dimensions;

    perform offline argument construction only; do not allocate outer
    window-frame geometry, account for decoration offsets or launch a client;

    do not introduce dynamic-resolution or security arguments;
    security policy is handled separately by security_arguments()
    """
    # validate and normalize the complete effective client configuration;
    # apply defaults for omitted settings before constructing arguments
    s = settings(data)

    # FreeRDP 3.32.1 SDL3 sdl_context.cpp saves DesktopWidth/Height as
    # the local window size, then replaces them with SmartSizingWidth/Height.
    # With smart sizing enabled, /size therefore selects the initial local
    # client dimensions and /smart-sizing selects the remote desktop.
    # The planner still owns the final decorated outer frame.
    if s['RDP_SMART_SIZING']:
        return [f"/size:{s['rdp_initial_client_width']}x{s['rdp_initial_client_height']}",
                f"/smart-sizing:{s['rdp_remote_width']}x{s['rdp_remote_height']}"]

    # Without smart sizing, retain the requested remote size and explicitly
    # disable scaling; initial local dimensions are validated but unused.
    return [f"/size:{s['rdp_remote_width']}x{s['rdp_remote_height']}",
            '/smart-sizing:off']


def security_arguments(data):
    """construct restricted SDL FreeRDP security policy arguments

    Args:
        data: dictionary containing supported RDP client setting overrides

    Returns:
        list: zero or more explicitly selected FreeRDP security arguments

    Raises:
        ValueError: if the supplied configuration fails validation

    map validated security and certificate policy values to a restricted
    set of supported FreeRDP arguments;

    omission deliberately selects stock client behavior for negotiation
    and interactive certificate policy;

    do not accept arbitrary caller-supplied security switches, embed
    credentials or disable certificate verification;

    construct arguments without establishing a network connection or
    verifying remote authentication
    """
    # validate and normalize the complete effective client configuration
    s = settings(data)

    # initially no explicit security arguments have been selected
    result = []

    # explicitly require Network Level Authentication when selected;
    # negotiate policy omits the security protocol override and permits
    # the installed client's normal security negotiation behavior
    if s['rdp_security_protocol'] == 'nla':
        result.append('/sec:nla')

    # explicitly deny certificates that fail normal certificate validation
    # when strict policy is selected;
    # prompt policy omits this override and retains the installed client's
    # normal certificate handling behavior
    if s['rdp_certificate_policy'] == 'strict':
        result.append('/cert:deny')

    # return only the arguments required by the validated policy;
    # an empty list deliberately retains stock client behavior
    return result


def registration_bounds(data, backend):
    """validate and normalize registration timing and resource settings

    Args:
        data: dictionary containing registration settings overrides
        backend: requested windowing backend policy;
            one of 'auto', 'wayland' or 'x11'

    Returns:
        dict: complete normalized registration settings appropriate
            to the requested backend policy

    Raises:
        ValueError: if the requested backend or registration settings
            fail validation

    delegate numerical registration budget and X11-specific settings
    validation to the shared import-safe launcher implementation;

    validate common and X11-specific settings before filtering the
    result according to the requested backend policy;

    retain both profiles' applicable settings for auto so the configured
    launcher can subsequently resolve the actual native backend;

    perform offline validation only; do not resolve the running compositor,
    create a registration intent or contact the broker
    """
    # load registration budgets only when requested; preserve standalone
    # endpoint/sizing validation and avoid eager reciprocal imports
    # pylint: disable-next=import-outside-toplevel
    from joetoo_kwin_rdp_launch import (
        settings as bounds_settings, DEFAULTS as bounds_defaults, X11_PROFILE)

    # require a recognized backend intent before processing its settings
    if backend not in ('auto', 'wayland', 'x11'):
        raise ValueError('Invalid backend intent')

    # validate using the more inclusive X11 registration profile;
    # this accepts and validates common registration budgets and
    # additional X11-specific settings without selecting the actual backend
    result = bounds_settings(data, X11_PROFILE)

    # retain all validated settings for auto or explicit X11;
    # for explicit Wayland, retain only common registration settings;
    # bounds_defaults identifies the common registration setting names
    return {k: v for k, v in result.items() if backend != 'wayland' or k in bounds_defaults}


# -------------------------------------------------------------------
# offline RDP configuration validation command-line interface
# -------------------------------------------------------------------
# provide shell callers with restricted endpoint, client settings and
# registration bounds validation without launching a viewer


def main():
    """dispatch an offline RDP configuration validation operation

    Returns:
        int: 0 following successful validation and JSON output;
            2 following an invalid invocation or recognized validation,
            input-decoding or import failure

    support three command-line validation operations:
        --target: read and validate an endpoint supplied through stdin
        --bounds: validate backend intent and registration settings
        --settings: validate the complete set of client configuration values

    preserve the positional argument contract used by the calling
    joetoo shell infrastructure;

    report normalized validation results as JSON on standard output;
    report recognized failures through a fixed redacted diagnostic
    on standard error;

    do not launch a viewer, contact the broker or resolve the actual
    running compositor backend
    """
    try:
        # -----------------------------------------------------------
        # validate a remote RDP endpoint supplied through stdin
        # -----------------------------------------------------------

        # require --target to be the sole command-line argument;
        # read the endpoint from standard input rather than argv;
        # request one additional character beyond the accepted target
        # limit so target() can detect oversized input
        if sys.argv[1:] == ['--target']:
            value = target(sys.stdin.read(TARGET_BYTE_LIMIT + 1))

        # -----------------------------------------------------------
        # validate registration timing and resource settings
        # -----------------------------------------------------------

        # require --bounds followed by the requested backend and
        # exactly seven positional registration setting values
        elif sys.argv[1:2] == ['--bounds'] and len(sys.argv[2:]) == 8:

            # only the --bounds CLI operation needs registration budget defaults
            # pylint: disable-next=import-outside-toplevel
            from joetoo_kwin_rdp_launch import DEFAULTS as bounds_defaults, X11_DEFAULTS

            # construct the positional setting-name sequence using the
            # declaration order of the common defaults followed by the
            # additional X11-specific defaults
            names = list(bounds_defaults) + list(X11_DEFAULTS)

            # pair the supplied setting values with their corresponding names;
            # sys.argv[2] supplies the requested backend policy;
            # sys.argv[3:] supplies the seven registration setting values;
            # delegate normalization and backend-specific filtering
            value = registration_bounds(dict(zip(names, sys.argv[3:])), sys.argv[2])

        # -----------------------------------------------------------
        # validate the complete configured client settings
        # -----------------------------------------------------------

        # require --settings followed by one positional value for every
        # supported client setting in DEFAULTS
        elif sys.argv[1:2] == ['--settings'] and len(sys.argv[2:]) == len(DEFAULTS):

            # pair the supplied values with setting names in DEFAULTS
            # declaration order; validate and normalize their effective types
            value = settings(dict(zip(DEFAULTS, sys.argv[2:])))

        else:
            # reject unsupported operations, missing arguments and
            # unexpected additional arguments
            raise ValueError('Invalid RDP validator invocation')

        # -----------------------------------------------------------
        # report the normalized validation result
        # -----------------------------------------------------------

        # serialize the validated endpoint or configuration as JSON;
        # sort dictionary keys for consistent machine-readable output
        print(json.dumps(value, sort_keys=True))

        # communicate successful validation to the invoking shell
        return 0

    except (ValueError, TypeError, UnicodeError, ImportError):
        # fixed error also covers malformed configuration;
        # never include supplied argv/input text or unrestricted parser errors;
        # write the diagnostic to stderr so stdout remains reserved for JSON
        print('Invalid RDP target/settings (redacted)', file=sys.stderr)

        # communicate unsuccessful validation to the invoking shell
        return 2


# execute the offline validator only when invoked directly;
# importing this module makes its validation and argument-construction
# functions available without executing the command-line interface
if __name__ == '__main__':
    sys.exit(main())
