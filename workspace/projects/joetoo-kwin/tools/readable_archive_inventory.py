#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Display a human-readable inventory of archived runtime transition inputs.

A runtime is the set of scripts, executable components and configuration
files that together constitute the operational joetoo-kwin application.

joetoo-kwind-select-runtime makes a runtime transition by switching
between development-tree and ebuild-delivered runtime components.

Both sets of runtime components remain in their respective locations.
The selector (joetoo-kwind-select-runtime) changes which path the broker
and resident use by managing path assignments in the account OpenRC override:

    ~/.config/rc/conf.d/joetoo-kwind

Other account service settings, such as the correlation settle interval,
are preserved. Application defaults and layout geometry in:

    ~/.config/joetoo-kwin/defaults.conf

are independent of runtime selection and remain unchanged.

Before replacing the account OpenRC override, the selector archives its
original contents, pathname, permission mode and SHA256 checksum.

During a one-time migration of a historical user-local POC installation,
the selector additionally archives recognized legacy runtime files and
retires the verified legacy CLI and service shadows.

Each runtime-changing operation creates a uniquely named transition
directory containing the archived inputs and associated recovery evidence.
Its randomly generated name identifies the evidence collection;
it does not describe the transition itself.

Following legacy migration, an ordinary runtime transition normally
requires archiving only the previous account OpenRC override.

This utility displays the archived filename, original permission mode
and original pathname recorded in the transition's inputs.json manifest.
It inventories preserved inputs, not necessarily files that were removed.

With no argument, select the most recently modified transition directory.
Alternatively, accept a transition directory or inputs.json pathname.

In summary:
joetoo-kwind-select-runtime modifies paths specified in
    ~/.config/rc/conf.d/joetoo-kwind;
this read-only utility displays an inventory of the original files
    preserved during that change
"""

import argparse           # accept an optional manifest or transition directory
import json               # decode the transition's inputs.json manifest
import os                 # read the optional XDG state directory setting
from pathlib import Path  # locate the archive and inspect filesystem paths
import sys                # separate diagnostics from the inventory on stdout


def latest_manifest():
    """Return the newest transition's manifest path, without reading it.

    Directory modification time determines recency; the directory name breaks
    ties. Do not silently skip the newest directory if its manifest is missing.
    Raise ValueError if the state path is invalid or no transitions exist.
    """
    # assign state Path object using the selector's state-directory convention;
    # use $XDG_STATE_HOME if set and nonempty;
    # otherwise fall back to $HOME/.local/state;
    # require the resulting path to be absolute
    state = Path(os.environ.get('XDG_STATE_HOME') or Path.home() / '.local/state')
    if not state.is_absolute():
        raise ValueError('XDG_STATE_HOME must be absolute')

    # runtime transition directories created by joetoo-kwind-select-runtime
    # are all found under the state dir in joetoo-kwin/runtime-transitions/
    # assign root Path object by path joining (via the / operator)
    root = state / 'joetoo-kwin/runtime-transitions'

    # transitions is a list of Path (pathlib.PosixPath) objects,
    # created using a list comprehension;
    # transition names have random suffixes, not chronological numbering;
    # ignore files and linked directories and rank actual directories by mtime
    transitions = [path for path in root.glob('transition-*')
                   if not path.is_symlink() and path.is_dir()]
    if not transitions:
        raise ValueError(f'no transition directories in {root}')

    # select the directory with the latest (greatest) modification time;
    # the lambda defines a comparison key for each Path object;
    # st_mtime_ns provides modification time in nanoseconds;
    # use the directory name as a deterministic tie-breaker
    # (a lambda is a small, unnamed/anonymous single-expression func defined inline)
    # (use stat to identify the most recent transition directory)
    latest = max(transitions, key=lambda path: (path.stat().st_mtime_ns, path.name))

    return latest / 'inputs.json'

def inventory_rows(manifest):
    """Return formatted inventory rows from a readable JSON manifest.

    Reject malformed entries before returning any rows. This reports recorded
    metadata; it does not read, restore or verify the archived file bytes.
    """
    if not manifest.is_file():
        raise ValueError(f'not a regular manifest file: {manifest}')
    # open the file object for reading (text read mode)
    with manifest.open(encoding='utf-8') as source:
        # parse (deserialize) the manifest file (json) into a Python object;
        # a valid inputs.json manifest contains a list of dictionaries;
        # example of an individual record:
        #   {
        #     "backup": "input-21",   # filename in transition archive
        #     "mode": 420,            # note: d2o 420 => 644
        #     "original": "/home/joe/.local/libexec/joetoo_kwin_vnc_identity.py",
        #     "sha256": "f4af..."     # note: 64 hexidecimal digits
        #   },
        entries = json.load(source)
    # validate type
    if not isinstance(entries, list):
        raise ValueError('manifest must contain a list of input records')

    # validate the three fields used in the display before formatting;
    # reject bool explicitly because Python treats it as an int subclass;
    # initialize rows as an empty list
    rows = []

    # enumerate supplies both the zero-based record index and the entry;
    # the index identifies the offending record in any error message
    # (iterate through all entries)
    for index, entry in enumerate(entries):
        # ensure each entry is a valid dictionary
        if not isinstance(entry, dict):
            raise ValueError(f'input record {index} is not an object')

        # extract the three fields required for display;
        # dict.get() returns None if the requested key is absent;
        # subsequent validation rejects missing or invalid field values
        # (explicitly assign the values expected in an entry, except sha256)
        backup = entry.get('backup')
        mode = entry.get('mode')
        original = entry.get('original')

        # validate backup and original by type and nonempty
        if not (isinstance(backup, str) and backup
                and isinstance(original, str) and original):
            raise ValueError(f'input record {index} has invalid backup or original path')

        # validate mode as int, not bool, in range
        if not isinstance(mode, int) or isinstance(mode, bool) or not 0 <= mode <= 0o7777:
            raise ValueError(f'input record {index} has invalid mode')

        # for output, format the recorded original permission bits as four octal digits
        rows.append(f'{backup}  {mode:04o}  {original}')

    # return the rows list
    return rows

def main():
    """Display a selected manifest; return 0 on success, 1 on read failure."""
    # initialize a command-line argument parser;
    # use the module's top-level docstring as its help description
    parser = argparse.ArgumentParser(description=__doc__)

    # define an optional positional argument named path;
    # nargs='?' permits zero or one occurrence of the argument;
    # type=Path converts the supplied string to a pathlib.Path object;
    # help describes this argument when -h or --help is requested
    parser.add_argument('path', nargs='?', type=Path,
                        help='transition directory or inputs.json (default: latest transition)')

    # parse the command-line arguments into a Namespace object;
    # args.path contains the supplied Path object or None if omitted
    args = parser.parse_args()
    try:
        # support an explicit directory as well as the manifest (json document) itself;
        # an omitted argument uses the newest transition as manifest, not a fixed path
        # (call latest_manifest if no arg is provided)
        manifest = args.path if args.path is not None else latest_manifest()

        # check whether the user explicitly supplied a Path, and whether that path points
        # to an existing directory; if so, resolve inputs.json inside it
        if args.path is not None and manifest.is_dir():
            # assign manifest Path object by path joining (via the / operator)
            manifest = manifest / 'inputs.json'

        # identify the selected archive on stderr, including on a read failure
        print(f'Archive manifest: {manifest}', file=sys.stderr)

        # call inventory_rows() to populate the rows list with content found at manifest Path
        rows = inventory_rows(manifest)
    except (OSError, ValueError) as error:
        print(f'Archive inventory: {error}', file=sys.stderr)
        return 1

    # retain the original row format; print only after all records have been validated
    for row in rows:
        print(row)
    return 0

if __name__ == '__main__':
    sys.exit(main())
