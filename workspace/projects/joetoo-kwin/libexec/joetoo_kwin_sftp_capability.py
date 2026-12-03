#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""inspect local evidence of a KDE Frameworks 6 KIO SFTP worker

joetoo-kwin-launch-functions invokes this helper during SFTP launch
preflight, before confirmation; discover_worker() looks in QT_PLUGIN_PATH,
Gentoo kio-extras installed-file records and Qt 6 plugin locations;
worker_present() requires a candidate file with ELF magic and two embedded
metadata strings, without loading or executing that candidate

return the first matching worker path and evidence description; a match
is local file evidence, not proof of loadability, protocol registration,
remote connectivity, authentication or usable directory listings

inconclusive discovery causes the Bash preflight to stop before launch
confirmation, but does not disprove a working KDE installation; unlike
the optional post-confirmation advisory, this is a local launch gate

the configured timeout is the shared Qt discovery-tool budget; local
filesystem searches and mapping/scanning are not individually timed out
"""
import glob  # find Gentoo installed-package CONTENTS files
import json  # serialize worker evidence for the Bash caller
import mmap  # inspect candidate bytes without loading a plugin
import os  # read plugin environment and test execute permission
from pathlib import Path  # compose and inspect filesystem paths
import shutil  # locate discovery tools and Dolphin on PATH
import subprocess  # run synchronous bounded Qt tool queries
import sys  # read CLI arguments and report exit status
import time  # measure the shared monotonic subprocess budget

from joetoo_python import is_exact_int  # shared exact integer validation


def worker_present(path):
    """inspect a candidate file for ELF and embedded KIO SFTP metadata

    Args:
        path: pathlib.Path for a candidate worker
    Returns:
        True when all three byte checks match; False for missing, unreadable
        or nonmatching candidates; does not load or execute the worker
    """
    # reject missing or nonregular candidates before opening; is_file()
    # can follow symlinks; this is a discovery check, not a symlink or
    # file-identity security boundary; opening can still fail after the test
    try:
        if not path.is_file():
            return False
        # multiple context managers enter left to right and exit in reverse;
        # the stream is already protected when mmap construction begins;
        # even if mapping acquisition fails, the stream closes on unwind;
        # after successful acquisition, both resources close on body failure
        with (path.open('rb') as stream,
              mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data):
            # open in binary read mode; length 0 maps the entire file;
            # ACCESS_READ prevents writes through this mapping; an empty
            # or unmappable file may fail acquisition and be rejected;
            # slicing reads the first four bytes (ELF magic); find() returns
            # a byte offset or -1; require both case-sensitive marker strings;
            # and short-circuits after the first failed check; these are
            # heuristics, not full ELF/metadata parsing or ABI verification;
            # do not dlopen or execute the candidate; the with statement
            # releases both owned resources even when returning here
            return (data[:4] == b'\x7fELF'
                    and data.find(b'org.kde.kio.worker.sftp') >= 0
                    and data.find(b'KDE-KIO-Protocols') >= 0)
    # an open/map/inspection error is a nonmatching candidate, not a
    # conclusive installation failure; continue discovery at the caller
    except (OSError, ValueError):
        return False


# retain the ordered plugin-path, package-record and Qt tool searches;
# preserve candidate fallback and the shared subprocess deadline;
# reconsider decomposition during the version 2 review
# pylint: disable-next=too-many-branches
def discover_worker(timeout_ms, roots=None, records=None, tools=None,
                    runner=subprocess.run):
    """find local KIO SFTP worker-file evidence without a remote connection

    Args:
        timeout_ms: 1..10000 ms; shared Qt tool deadline, not a filesystem
            operation bound
        roots, records, tools: optional explicit discovery inputs; None uses
            the corresponding default search; an empty list skips that search
        runner: injectable synchronous subprocess runner
    Returns:
        dict containing the candidate worker path and local evidence text
    Raises:
        ValueError: invalid timeout or inconclusive discovery; absence of
        evidence does not prove the installation incapable of SFTP
    """
    # validate the exact built-in integer timeout (exclude bool and int
    # subclasses) before range comparison; milliseconds are converted to
    # seconds for Python time/subprocess APIs; establish a single deadline
    # before discovery so earlier filesystem work consumes elapsed budget;
    # that deadline is checked only when querying Qt tools
    if not is_exact_int(timeout_ms) or not 1 <= timeout_ms <= 10000:
        raise ValueError('SFTP capability discovery timeout '
                         'must be 1..10000 ms')
    deadline = time.monotonic() + timeout_ms / 1000
    # first search explicitly supplied roots or QT_PLUGIN_PATH;
    # None selects automatic discovery, while [] skips this search;
    # split the environment on the platform path-list separator (colon on
    # Linux); the comprehension discards empty and relative entries and
    # converts each remaining string to a Path; explicit roots are used
    # as supplied, so their caller owns the path-selection policy
    if roots is None:
        roots = [Path(p) for p in
                 os.environ.get('QT_PLUGIN_PATH', '').split(os.pathsep)
                 if p and Path(p).is_absolute()]
    # append the KF6 KIO worker suffix under each plugin root using
    # Path's / operator; return the first matching file and provenance;
    # no Qt tool is needed if this or the next search succeeds
    for root in roots:
        path = root / 'kf6/kio/sftp.so'
        if worker_present(path):
            return {'worker': str(path),
                    'evidence': ('Qt plugin path metadata; '
                                 'remote state unverified')}
    # second search: Gentoo installed-file records for all matching
    # kde-apps/kio-extras package versions; use the recorded installation
    # location, not an assumed /usr/lib64 plugin path; explicit records
    # override this search; [] skips it
    if records is None:
        records = [Path(p) for p in
                   glob.glob('/var/db/pkg/kde-apps/kio-extras-*/CONTENTS')]
    for record in records:
        try:
            # read the record as text and examine its lines; only obj entries
            # represent recorded regular objects in this parser; an obj record
            # contains a path followed by checksum and timestamp fields;
            # line[4:] strips 'obj '; rsplit(' ', 2) removes the final two
            # space-separated fields from the right, preserving spaces inside
            # paths; require an absolute path with the expected suffix, then
            # inspect the current file instead of trusting the recorded entry
            for line in record.read_text().splitlines():
                if line.startswith('obj '):
                    path = Path(line[4:].rsplit(' ', 2)[0])
                    if (path.is_absolute()
                            and path.as_posix().endswith('/kf6/kio/sftp.so')
                            and worker_present(path)):
                        return {'worker': str(path),
                                'evidence': ('installed package/worker '
                                             'metadata; '
                                             'remote state unverified')}
        # unreadable or undecodable package metadata is inconclusive;
        # continue with later records rather than declaring no worker exists
        except (OSError, UnicodeError):
            continue
    # third search: query Qt installation tools only after both file
    # searches fail; explicit tools replace default discovery;
    # shutil.which() returns an executable path or None; the assignment
    # expression (p := ...) binds that path while the comprehension filters
    # out missing commands; try qtpaths6 before the generic qtpaths
    if tools is None:
        tools = [p for name in ('qtpaths6', 'qtpaths')
                 if (p := shutil.which(name))]
        dolphin = shutil.which('dolphin')
        # resolve the Dolphin executable to its real path; parent.parent
        # selects its presumed installation prefix (e.g. /usr/bin/dolphin
        # becomes /usr); look for Qt 6 tools in lib* subdirectories beneath
        # that prefix; keep regular executable candidates; do not assume
        # all Qt installations use lib64 or place qtpaths on PATH
        if dolphin:
            prefix = Path(dolphin).resolve().parent.parent
            tools += [str(p) for p in prefix.glob('lib*/qt6/bin/qtpaths*')
                      if p.is_file() and os.access(p, os.X_OK)]
    # dict.fromkeys() builds insertion-ordered unique keys from the tool
    # list; iteration over that dict keeps first-seen order and eliminates
    # repeated tool paths (not necessarily distinct aliases to one file)
    for tool in dict.fromkeys(tools):
        # pass the current tool explicitly rather than capture the loop cell;
        # both queries still use the same enclosing deadline and runner
        def query(tool_path, key):
            """return stripped Qt tool output using the remaining shared budget

            Args:
                tool_path: current discovery executable; key: Qt query name
            Raises:
                TimeoutExpired: exhausted deadline or subprocess timeout;
                other runner failures propagate to the surrounding search
            Returns:
                stripped stdout text; the caller interprets the property
            """
            # compute remaining seconds from the shared deadline before each
            # query; raise TimeoutExpired locally if no budget remains, so
            # no further child is started; the stored timeout in that exception
            # is the configured total budget, not a new allowance
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(tool_path, timeout_ms / 1000)
            # query one Qt property with literal argv; capture stdout and
            # stderr as text; check=True raises on nonzero child status;
            # runner defaults to subprocess.run and may be injected by tests;
            # strip surrounding whitespace from stdout before interpreting it
            return runner([tool_path, '--query', key],
                          capture_output=True, text=True, timeout=remaining,
                          check=True).stdout.strip()
        # a generic qtpaths may belong to Qt 5; accept only output starting
        # with 6. before asking that same tool for QT_INSTALL_PLUGINS;
        # require an absolute plugin root and matching current worker bytes;
        # return its provenance on success; failed tools do not prove absence
        try:
            if not query(tool, 'QT_VERSION').startswith('6.'):
                continue
            root = Path(query(tool, 'QT_INSTALL_PLUGINS'))
            path = root / 'kf6/kio/sftp.so'
            if root.is_absolute() and worker_present(path):
                return {'worker': str(path),
                        'evidence': ('Qt6 installation/worker metadata; '
                                     'remote state unverified')}
        # skip tools that cannot execute, time out or return nonzero status;
        # retain the original shared deadline for later candidates;
        # other exceptions (e.g. output decoding failure) are not caught here
        except (OSError, subprocess.SubprocessError):
            continue
    # all enabled searches finished without matching evidence;
    # report inconclusive discovery, not a definitive capability failure;
    # the CLI translates this ValueError to status 2 for the Bash gate
    raise ValueError('Cannot confirm KIO SFTP capability offline; '
                     'check KDE worker/search paths. '
                     'A working installation is not disproved.')


def main():
    """read the capability timeout from argv and emit worker evidence as JSON

    Returns:
        0 on discovery; 2 for invalid or missing timeout or inconclusive
        discovery reported through ValueError; diagnostics go to stderr
    """
    # argv[1] is the configured capability timeout in milliseconds;
    # int() converts the argument text and discover_worker() checks range;
    # write one JSON object containing worker and evidence on success
    try:
        print(json.dumps(discover_worker(int(sys.argv[1]))))
        return 0
    # missing argv[1] raises IndexError; invalid integer text and the
    # expected discovery failures raise ValueError; publish the diagnostic
    # on stderr with status 2, which stops the configured launch preflight;
    # this handler does not catch every possible local I/O exception
    except (ValueError, IndexError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


# imports expose the discovery functions without scanning the system;
# run the CLI and propagate its status only on direct invocation
if __name__ == '__main__':
    sys.exit(main())
