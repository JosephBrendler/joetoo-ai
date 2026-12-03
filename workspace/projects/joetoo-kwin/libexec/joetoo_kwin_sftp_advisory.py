#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""provide optional NSS and TCP advice for a confirmed Dolphin SFTP launch

joetoo-kwin-launch-functions invokes this helper after confirmation, when
SFTP_ADVISORY_ENABLED permits it; sftp_uri() validates the requested URL;
resolve() queries local name service via getent and probe_tcp() uses nc
against numerical addresses; numerical literals skip name resolution

each advisory stage receives sftp_advisory_timeout_ms; the TCP stage shares
its budget across all candidate addresses; these are subprocess budgets,
not a hard wall-clock guarantee for every local operation

report a JSON advisory, never a substitute endpoint or a launch veto;
local NSS and TCP observations do not prove KIO/SSH configuration parity,
SSH authentication, SFTP service availability or directory access;
ordinary unexpected CLI failures become a fixed inconclusive advisory
"""
import ipaddress  # validate and normalize numerical IP addresses
import json  # encode the advisory result for the Bash caller
import math  # round nc wait seconds upward
import shutil  # locate getent and nc on PATH
import subprocess  # run bounded synchronous local commands
import sys  # read stdin/argv and exit with CLI status
import time  # measure elapsed probe budget with monotonic time
from urllib.parse import urlsplit  # extract host and port from validated URL
from joetoo_kwin_sftp_target import sftp_uri  # reuse the offline URI contract

from joetoo_python import is_exact_int  # shared exact integer validation


def resolve(host, timeout_ms, runner=subprocess.run):
    """query local NSS through getent and collect distinct numerical addresses

    Args:
        host: validated host or alias token
        timeout_ms: subprocess timeout in milliseconds
        runner: injectable synchronous subprocess runner
    Returns:
        (state, addresses); state is resolved, failed, unavailable, timeout
        or uncertain; addresses are empty when no usable result is known
    """
    # locate getent using the current PATH; absence of this optional tool
    # means advice is unavailable, not that the endpoint is unreachable
    resolver = shutil.which('getent')
    if not resolver:
        return 'unavailable', []
    # ahosts requests the local Name Service Switch (NSS) address results;
    # NSS can use hosts files and other configured sources, not just DNS;
    # runner defaults to subprocess.run but can be replaced by tests;
    # pass a literal argv list, capture both output streams as text and
    # convert milliseconds to seconds for the subprocess timeout;
    # check=False preserves exit status for explicit classification;
    # no persistent subprocess handle is retained
    try:
        result = runner([resolver, 'ahosts', host],
                        capture_output=True, text=True,
                        timeout=timeout_ms / 1000, check=False)
    except subprocess.TimeoutExpired:
        return 'timeout', []
    except (OSError, UnicodeError):
        return 'uncertain', []
    # classify only getent's key-not-found status 2 as failed resolution;
    # other nonzero statuses are inconclusive; no raw stderr is returned
    if result.returncode == 2:
        return 'failed', []
    if result.returncode != 0:
        return 'uncertain', []
    # ahosts normally emits an address, socket type and name per line;
    # extract the first whitespace-separated field; normalize the numerical
    # address through ip_address(), then convert it back to a string;
    # ignore malformed/empty lines and deduplicate without reordering;
    # a zero command status alone is insufficient if no usable IP remains
    addresses = []
    for line in result.stdout.splitlines():
        try:
            address = str(ipaddress.ip_address(line.split()[0]))
            if address not in addresses:
                addresses.append(address)
        except (ValueError, IndexError):
            continue
    return ('resolved', addresses) if addresses else ('uncertain', [])


def probe_tcp(addresses, port, timeout_ms, runner=subprocess.run):
    """probe numerical addresses for TCP connectivity within one shared budget

    Args:
        addresses: numerical address strings; port: TCP port to probe
        timeout_ms: shared probe budget in milliseconds
        runner: injectable synchronous subprocess runner
    Returns:
        open, failed, unavailable, timeout or uncertain; none establishes
        SSH authentication or SFTP usability
    """
    # locate the optional netcat implementation on PATH; absence is not
    # evidence that the remote host or port has failed
    probe = shutil.which('nc')
    if not probe:
        return 'unavailable'
    # one monotonic deadline covers all numerical IPv4/IPv6 candidates;
    # monotonic time is not affected by wall-clock adjustments;
    # recalculate the remaining seconds before each invocation, rather
    # than allowing a fresh full timeout for every candidate
    deadline = time.monotonic() + timeout_ms / 1000
    states = []
    for address in addresses:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return 'timeout'
        # nc -n disables name lookup; -z requests a zero-I/O connectivity
        # check; -w takes a whole-second timeout (ceil rounds remaining up);
        # subprocess.run independently uses the more precise remaining budget,
        # so differences in nc -w behavior do not remove the outer timeout;
        # pass literal address and port arguments; capture text for review
        try:
            result = runner(
                [probe, '-n', '-z', '-w', str(math.ceil(remaining)),
                 address, str(port)],
                capture_output=True, text=True, timeout=remaining, check=False)
            if result.returncode == 0:
                return 'open'
            # treat only rc 1 with empty/whitespace stderr as a failed probe;
            # other statuses or diagnostics may indicate incompatible nc
            # options or execution problems; classify those as uncertain;
            # a failed probe is not proof that the host is down
            states.append('failed' if result.returncode == 1
                          and not result.stderr.strip() else 'uncertain')
        except subprocess.TimeoutExpired:
            states.append('timeout')
        except (OSError, UnicodeError):
            states.append('uncertain')
    # an open candidate already returned immediately; otherwise timeout
    # takes precedence over inconclusive/failed attempts; all() over an
    # empty iterable is True, so require a nonempty states list before
    # classifying all attempts as failed; a mixed batch remains uncertain
    if 'timeout' in states:
        return 'timeout'
    return ('failed' if states and all(s == 'failed' for s in states)
            else 'uncertain')


def advisory(target, timeout_ms, default_port, resolver=None, connector=None):
    """produce post-confirmation local resolution and TCP advice for a URL

    Args:
        target: SFTP URL; timeout_ms: budget per advisory stage in ms
        default_port: probe port if the URL omits one
        resolver, connector: optional substitutes for the default helpers
    Returns:
        dict with resolution, tcp, port and warning; never a replacement URL
    Raises:
        ValueError: invalid URL or numerical settings; unexpected helper
        exceptions can propagate to the CLI boundary
    """
    # require actual built-in integers, not bool, float or int subclasses;
    # is_exact_int() is the shared Joetoo predicate; short-circuit before
    # range comparisons for invalid types; chained bounds are inclusive;
    # these checks match the effective Bash configuration's numeric limits
    if not is_exact_int(timeout_ms) or not 1 <= timeout_ms <= 10000:
        raise ValueError('Invalid advisory timeout')
    if not is_exact_int(default_port) or not 1 <= default_port <= 65535:
        raise ValueError('Invalid advisory port')
    # reuse the offline policy validator before extracting connection hints;
    # urlsplit().hostname omits brackets and normalizes host case, whereas
    # sftp_uri() preserves the actual launch URI's spelling; parsed.port
    # is an int or None; since valid ports cannot be zero, or selects the
    # advisory fallback only when no explicit port exists; neither result
    # changes the URI that the Bash caller passes to Dolphin
    parsed = urlsplit(sftp_uri(target))
    host, port = parsed.hostname, parsed.port or default_port
    # numeric addresses need no NSS probe; ip_address() accepts IPv4/IPv6
    # literals and raises ValueError for a nonnumeric host/alias;
    # use the supplied test resolver or default resolve() on that branch;
    # unpack the returned (resolution state, address list) pair
    try:
        addresses = [str(ipaddress.ip_address(host))]
        resolution = 'numeric'
    except ValueError:
        resolution, addresses = (resolver or resolve)(host, timeout_ms)
    # run the TCP helper only if at least one address was obtained;
    # select the injected connector when truthy, otherwise probe_tcp();
    # this second stage receives its own full configured budget;
    # no addresses means skipped, rather than claiming a failed connection
    connectivity = ((connector or probe_tcp)(addresses, port, timeout_ms)
                    if addresses else 'skipped')
    # choose at most one warning by precedence: resolution problems first,
    # then TCP problems; f-strings substitute the advisory host and port,
    # not userinfo, the full target or raw command output; an open TCP port
    # alone supplies no SSH or SFTP authentication evidence
    warning = ''
    if resolution == 'failed':
        warning = f'local name resolution failed for [{host}]'
    elif resolution in ('timeout', 'unavailable', 'uncertain'):
        warning = (f'local name-resolution advisory {resolution} '
                   f'for [{host}]; TCP check skipped')
    elif connectivity == 'failed':
        warning = (f'remote host TCP connectivity check failed for [{host}] '
                   f'port [{port}]; '
                   'this is not proof the host is down')
    elif connectivity in ('timeout', 'unavailable', 'uncertain'):
        warning = (f'TCP connectivity advisory {connectivity} for [{host}] '
                   f'port [{port}]')
    # append timeout configuration advice only when a stage timed out;
    # qualify every warning with the KIO/SSH configuration distinction and
    # the nonvetoing launch policy; leave the warning empty on the normal
    # favorable path; the result describes observations, not a new URL
    if warning:
        if 'timeout' in (resolution, connectivity):
            warning += ('; more time may be needed: set '
                         'sftp_advisory_timeout_ms '
                         'in the selected configuration')
        warning = ('SFTP advisory: ' + warning +
                   '; KIO/SSH configuration may differ. '
                   'Launching app [Dolphin] '
                   'with the requested SFTP URL anyway.')
    return {'resolution': resolution, 'tcp': connectivity,
            'port': port, 'warning': warning}


def main():
    """read URL from stdin and numerical settings from argv; emit advisory JSON

    Returns:
        0 after normal or inconclusive JSON publication; ordinary unexpected
        failures are redacted at this optional advisory boundary
    """
    # read the URL from stdin; argv[1] and argv[2] are timeout milliseconds
    # and fallback SSH port supplied by the Bash caller; int() converts
    # argument text before advisory() checks type and range;
    # json.dumps() produces one JSON object and print() adds a newline
    try:
        print(json.dumps(advisory(sys.stdin.read(), int(sys.argv[1]),
                                  int(sys.argv[2]))))
    # this optional CLI boundary converts ordinary unexpected failures
    # into the established inconclusive JSON result; do not expose raw
    # exception text or intercept process-exit and interruption exceptions
    # pylint: disable-next=broad-exception-caught
    except Exception:
        # redact unexpected diagnostic text; even a missing argv field or
        # runner failure becomes this fixed JSON object without a port;
        # the Bash caller also treats helper execution failures as advisory
        # only; this handler does not guarantee publication if stdout fails
        print(json.dumps({'warning': ('SFTP advisory: check inconclusive; '
                                      'launching Dolphin anyway.'),
                          'resolution': 'uncertain', 'tcp': 'skipped'}))
    # a warning does not change the successful advisory publication status;
    # the caller, not this helper, owns the actual launch decision
    return 0


# importing the helper for tests does not read stdin or execute probes;
# only direct script invocation enters the CLI
if __name__ == '__main__':
    sys.exit(main())
