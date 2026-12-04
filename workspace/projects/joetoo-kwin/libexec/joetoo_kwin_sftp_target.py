#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""validate and normalize Dolphin SFTP targets without contacting the endpoint

joetoo-kwin-plan-functions validates SFTP entries before launch confirmation;
its shell caller sends the raw target through stdin rather than a process
argument; persistence also imports sftp_uri() to validate restore recipes;
the advisory helper reuses the same grammar before probing an endpoint

accept sftp://[USER@]HOST[:PORT][/ABSOLUTE/PATH]; the optional USER is an
account token, not a password; IPv6 literals require brackets; a path must
use ASCII URL syntax with percent-encoded UTF-8 where needed

preserve account, host/alias spelling and explicit port; normalize the path
with one decoding pass and one encoding pass; no DNS, SSH configuration,
local path expansion or remote filesystem access occurs here

reject malformed input with fixed rule messages rather than parser details;
a valid result is a syntax/policy decision, not proof of remote existence,
authentication or directory-listing capability
"""
import ipaddress  # validate numerical IPv4 and IPv6 literals offline
import json  # serialize the normalized URL as a JSON string
import re  # enforce the accepted token and escape grammar
import sys  # read stdin; write diagnostics and exit status
# split URL fields; decode path bytes and re-encode validated Unicode
from urllib.parse import quote, unquote_to_bytes, urlsplit


# retain the ordered URI validation and normalization checks together;
# preserve credential-redacted failures and the accepted endpoint contract;
# reconsider decomposition during the version 2 review
# pylint: disable-next=too-many-branches,too-many-statements
def sftp_uri(target):
    """validate and normalize an SFTP URL without network or filesystem access

    Args:
        target: raw SFTP URL string with optional account, port and path
    Returns:
        normalized URL string; preserve host aliases and encode path once
    Raises:
        ValueError: prohibited or malformed input; fixed redacted diagnostics
    """
    # reject nonstrings before calling string methods; or short-circuits;
    # require the literal lower-case scheme, not a bare SSH destination;
    # rejected userinfo can contain a password, so use fixed diagnostics
    if not isinstance(target, str) or not target.startswith('sftp://'):
        raise ValueError('SFTP target requires sftp:// authority')
    # reject raw spaces, ASCII controls, DEL and all non-ASCII characters;
    # ord() returns the code point of each character; any() consumes a
    # generator until the first true predicate, or returns False if none;
    # reject raw backslash and the Bash plan delimiter |, plus query/fragment
    # markers; do this before urlsplit(), which may discard some controls;
    # percent-encoded path data is checked separately after parsing
    if (any(ord(c) <= 32 or ord(c) >= 127 for c in target)
            or any(c in target for c in '\\|?#')):
        raise ValueError('SFTP URL requires ASCII percent-encoded path data '
                         'without controls, query or fragment')
    # split the URL into scheme, netloc (authority), path, query and fragment;
    # use the original netloc spelling rather than parsed.hostname, which
    # lowercases host names; urlsplit() is a parser, not the policy validator;
    # replace its ValueError and suppress chained parser text with from None
    try:
        parsed = urlsplit(target)
    except ValueError:
        raise ValueError('Malformed SFTP authority') from None
    # separate the optional account from the host/port authority;
    # an empty user initially means no account specified; reject an empty
    # explicit account through the token check below
    authority = parsed.netloc
    user = ''
    if '@' in authority:
        if authority.count('@') != 1:
            raise ValueError('Invalid SFTP account')
        # exactly one @ makes two fields; sequence unpacking assigns them;
        # fullmatch() checks the entire account token; the first character
        # must be ASCII alphanumeric or underscore; subsequent characters
        # may also be dot or hyphen; colon and percent escapes are excluded,
        # so password-bearing or encoded userinfo cannot pass this grammar
        user, authority = authority.split('@')
        if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*', user):
            raise ValueError('SFTP account must be a plain account token; '
                             'credentials are prohibited')
    # distinguish bracketed IPv6 from unbracketed host/IPv4 syntax;
    # both branches assign port again; None means omitted, while an
    # explicit empty port is rejected by the later shared decimal check
    port = ''
    if authority.startswith('['):
        # escaped brackets match literal delimiters; the first capture is
        # one or more non-] characters; the optional noncapturing group
        # (?:...) matches a colon followed by a second capture of zero or
        # more non-colon characters; match[1] and match[2] access captures;
        # reject a missing match before indexing it; percent excludes scoped
        # IPv6 literals; the address library then checks actual IPv6 syntax
        match = re.fullmatch(r'\[([^\]]+)\](?::([^:]*))?', authority)
        if not match or '%' in match[1]:
            raise ValueError('Invalid or scoped SFTP IPv6 literal')
        try:
            ipaddress.IPv6Address(match[1])
        except ValueError:
            raise ValueError('Invalid SFTP IPv6 literal') from None
        # use IPv6Address only to validate, not to rewrite the address;
        # retain the original literal spelling inside brackets; the optional
        # second capture is None when omitted and empty for a trailing colon
        host = '[' + match[1] + ']'
        port = match[2]
    else:
        # the unbracketed form permits at most one colon as a port separator;
        # partition() always returns (before, separator, after), even when
        # the separator is absent; preserve the distinction from host:
        if authority.count(':') > 1:
            raise ValueError('SFTP IPv6 literals require brackets')
        host, separator, value = authority.partition(':')
        port = value if separator else None
        # require the same ASCII token alphabet as the account, but also
        # reject consecutive dots; this is a project host/SSH-alias grammar,
        # not a DNS resolution or complete DNS-label validity check
        if (not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*', host)
                or '..' in host):
            raise ValueError('Invalid SFTP host/alias token')
        # a host consisting solely of digits/dots is treated as an IPv4
        # literal, not a fallback alias; reject malformed numerical addresses;
        # other accepted tokens remain unchanged for Dolphin/KIO to interpret
        if re.fullmatch(r'[0-9.]+', host):
            try:
                ipaddress.IPv4Address(host)
            except ValueError:
                raise ValueError('Invalid SFTP IPv4 literal') from None
    # check explicit ports only; require 1..5 decimal digits beginning
    # with 1..9, then compare the numerical value with 65535;
    # short-circuit the or so int() runs only on matched decimal text;
    # retain the original port text and leave omitted ports unspecified
    if port is not None and (not re.fullmatch(r'[1-9][0-9]{0,4}', port)
                             or int(port) > 65535):
        raise ValueError('SFTP port must be decimal 1..65535 '
                         'without leading zeros')
    # an omitted path is permitted; a nonempty path starts at the remote
    # root; do not add a slash or expand a local or remote home directory
    path = parsed.path
    if path and not path.startswith('/'):
        raise ValueError('SFTP path must be absolute or absent')
    # the negative lookahead (?!...) detects a percent not immediately
    # followed by two hexadecimal digits; the second search rejects
    # encoded slash (%2f) and backslash (%5c), regardless of hex case
    # (re.I); raw slash remains the path separator; reject encoded
    # separators before decoding so they cannot create new path segments
    if (re.search(r'%(?![0-9A-Fa-f]{2})', path)
            or re.search(r'%(?:2f|5c)', path, re.I)):
        raise ValueError('Invalid SFTP path escape or encoded separator')
    # decode percent triplets into bytes exactly once, then require valid
    # UTF-8 rather than silently substituting replacement characters;
    # retain fixed error text instead of revealing the rejected bytes
    try:
        decoded = unquote_to_bytes(path).decode('utf-8', errors='strict')
    except UnicodeError:
        raise ValueError('SFTP path must contain valid UTF-8') from None
    # after decoding, reject ASCII C0 controls and DEL, including encoded
    # NUL; split on slash and reject segments exactly equal to . or ..;
    # encoded dots therefore cannot bypass the segment check; repeated
    # slashes and trailing slashes are not removed; no recursive unquoting
    # (e.g. %252F represents literal %2F text after one decoding pass)
    if (any(ord(c) < 32 or ord(c) == 127 for c in decoded)
            or any(c in ('.', '..') for c in decoded.split('/'))):
        raise ValueError('SFTP path contains controls '
                         'or prohibited dot segments')
    # assemble the validated authority without supplying missing defaults;
    # quote() encodes the decoded Unicode path as UTF-8 percent escapes;
    # retain slash and unreserved characters (-._~ plus ASCII alphanumeric);
    # percent itself is encoded, so a literal percent sequence stays data;
    # this is URL normalization, not filesystem canonicalization
    return ('sftp://' + (user + '@' if user else '') + host +
            (':' + port if port is not None else '') +
            quote(decoded, safe='/-._~'))


def main():
    """read an unvalidated URL from stdin and emit JSON or a redacted error

    Returns:
        0 on success; 2 on rejected input, with a diagnostic on stderr
    """
    # read the complete raw URL from stdin, validate it and emit one JSON
    # string on stdout; print() adds the record newline; the Bash planner
    # captures JSON for later parsing rather than interpreting it as shell
    # syntax; this helper does not impose a separate input-size limit
    try:
        print(json.dumps(sftp_uri(sys.stdin.read())))
        return 0
    # handle type/Unicode failures with a fixed usage message on stderr;
    # UnicodeError is a ValueError subclass, so keep this handler first
    except (TypeError, UnicodeError):
        print('Invalid SFTP target; use '
              'sftp://[USER@]HOST[:PORT][/ABSOLUTE/PATH], '
              'without credentials', file=sys.stderr)
        return 2
    except ValueError as exc:
        # sftp_uri() uses fixed rule messages for malformed ordinary URL
        # strings; report the rejected rule, not the original target;
        # the caller treats status 2 as failed validation
        print('Invalid SFTP target: ' + str(exc), file=sys.stderr)
        return 2


# only execute the stdin/stdout CLI when invoked as a script;
# imports expose the validator without reading input or exiting
if __name__ == '__main__':
    sys.exit(main())
