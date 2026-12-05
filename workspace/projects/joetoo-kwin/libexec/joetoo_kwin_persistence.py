#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
#
# intentionally waive pylint's default 1000-line module limit;
# extensive docstrings and inline comments support novice-maintainer
# comprehension of the persistence model and its implementation;
# physical source length reflects documentation as well as executable code;
# retain cohesive validation, publication and resource-management functions
# rather than split the module merely to satisfy a line-count threshold;
# reconsider structural decomposition during the version 2 review
# pylint: disable=too-many-lines
"""private file persistence and recipe-only snapshots for joetoo-kwin

provide secure directory and file access for two distinct purposes:

    - runtime checkpoints retain managed-window registration history
      for same-session broker recovery and reconciliation
    - durable snapshots retain validated launch recipes and effective
      configuration settings for launching new window instances

joetoo_kwin_recovery.py uses the private-file functions to persist and
retrieve runtime checkpoints; the recovery module, not this module,
determines whether historical window identities can be authenticated

the Bash CLI (joetoo-kwin) uses this module to construct validated restore
intent metadata, save a last-good session snapshot (-S), and retrieve
the selected snapshot for restoration (-r)

snapshot content is generated from validated data rather than copied
from arbitrary Bash configuration; the generated configuration must
also pass the existing offline planner before publication

directory-relative file operations, ownership and permission checks,
exclusive file creation, writer locking, fsync and atomic replacement
protect private data and the integrity of the last-good selection

immutable snapshot history permits retention of earlier successful
saves; distinguish failures before publication from durability or
pruning warnings after publication

neither runtime checkpoints nor saved recipes establish authority
over a live window; this module does not authenticate KWin, reconcile
the registry, launch applications, place windows or close windows
"""
# standard Python libraries
import json                 # encode/decode structured snapshot and intent data
import datetime             # UTC timestamps for snapshot history filenames
import fcntl                # exclusive, nonblocking snapshot writer locking
import time                 # nanosecond wall-clock timestamps for history
import os                   # file descriptors, filesystem operations, environment
from pathlib import Path    # construct, decompose and inspect filesystem paths
import re                   # regular-expression validation of names and values
import shlex                # safely quote values in generated Bash configuration
import stat                 # interpret filesystem object types and permissions
import sys                  # command-line arguments, standard streams, exit status
import tempfile             # create temporary configuration for offline validation
import subprocess           # execute the offline Bash planner with a time limit
from copy import deepcopy   # copy nested recipe data without sharing references
from joetoo_python import is_exact_int  # shared strict numerical type validation

# fixed allowlist of configuration settings permitted in saved snapshots;
# generate executable Bash configuration from validated data rather than
# copying the user's original Bash source;
# arbitrary variables, commands, credentials and logs are not included
#
# retain the original setting names and their order to support validation
# and byte-for-byte reproduction of previously generated legacy snapshots;
# do not reorder, rename or remove entries without considering compatibility
# with existing saved snapshots
#
# Python automatically concatenates adjacent string literals enclosed
# within parentheses; spaces and \n characters separate the setting names;
# .split() converts the resulting string into an ordered list of names,
# treating consecutive whitespace as a single separator
LEGACY_SETTING_NAMES = (
    'snapshot_validation_timeout_ms screen_width screen_height desktop_limit dt_win_limit '
    'min_window_exposure_px\n'
    'terminal_width_percent terminal_gap_percent terminal_height_percent '
    'terminal_left_percent terminal_top_percent terminal_row_gap_percent\n'
    'graphical_left_percent graphical_top_percent graphical_width_percent '
    'graphical_height_percent\n'
    'initial_focus_timeout_ms initial_focus_poll_interval_ms sftp_capability_timeout_ms\n'
    'SFTP_ADVISORY_ENABLED sftp_advisory_timeout_ms sftp_advisory_ssh_port\n'
    'rdp_registration_timeout_ms rdp_registration_poll_ms rdp_registration_event_limit '
    'rdp_registration_window_limit rdp_backend_log_byte_limit\n'
    'rdp_x11_renderer rdp_x11_identity_settle_ms rdp_remote_width rdp_remote_height '
    'RDP_SMART_SIZING\n'
    'rdp_initial_client_width rdp_initial_client_height rdp_windowing_backend '
    'rdp_security_protocol rdp_certificate_policy\n'
    'vnc_ssh_start_timeout_ms vnc_viewer_ready_timeout_ms vnc_supervisor_poll_interval_ms '
    'vnc_cleanup_timeout_ms\n'
    'vnc_local_port_attempts vnc_identity_event_limit vnc_identity_settle_ms '
    'vnc_dbus_timeout_ms vnc_identity_start_timeout_ms vnc_placement_timeout_ms'
).split()

# current and legacy snapshot formats presently use the same setting names;
# this assignment creates another reference to the same list, not a copy;
# treat both as read-only constants;
# if a future snapshot format requires different settings, define a separate
# current-format list without modifying the legacy compatibility list
SETTING_NAMES = LEGACY_SETTING_NAMES

# compile the regular expression used to recognize snapshot history filenames;
# re.compile() prepares a reusable pattern object for subsequent validation
#
# expected filename structure:
#     snapshot-YYYYMMDDTHHMMSS.nnnnnnnnnZ-<32 hexadecimal characters>.conf
#
# pattern components:
#     snapshot-    literal filename prefix
#     [0-9]{8}     four-digit year, two-digit month and two-digit day
#     T            literal separator between date and time
#     [0-9]{6}     two-digit hour, minute and second
#     \.           literal decimal point
#     [0-9]{9}     nine-digit nanosecond fraction
#     Z            UTC time designation
#     -            literal separator
#     [0-9a-f]{32}  32 lowercase hexadecimal characters (16 random bytes)
#     \.conf       literal filename extension
#
# parentheses within the expression capture the complete UTC timestamp;
# the leading r before the string makes it a Python raw string,
# preserving backslashes for interpretation by the regular-expression engine
#
# timestamps permit chronological sorting of filenames;
# the publication code ensures increasing timestamps even if the wall clock
# moves backwards; random bytes and exclusive creation protect against
# filename collisions
#
# callers use fullmatch() to require the entire filename to match;
# the pattern establishes filename syntax, not calendar validity,
# file ownership, permissions or snapshot content validity;
# those checks are performed separately where required
HISTORY_PATTERN = re.compile(r'snapshot-([0-9]{8}T[0-9]{6}\.[0-9]{9}Z)-[0-9a-f]{32}\.conf')

# maximum permitted private-file and snapshot payload size;
# 4 * 1024 * 1024 = 4,194,304 bytes (4 MiB)
#
# bound the amount of data accepted for reading and writing to limit
# resource consumption and reject unexpectedly large persistence files;
# the limit applies to encoded bytes, not the number of text characters;
# this is a file-format safety ceiling, not a configurable operation timeout
BYTE_LIMIT = 4 * 1024 * 1024


def private_directory(path):
    """open or create a private directory without following symbolic links

    Args:
        path: absolute filesystem pathname, supplied as a string
            or a Path object

    Returns:
        int: open file descriptor for the validated directory;
            the caller assumes responsibility for closing this
            descriptor when it is no longer needed

    Raises:
        ValueError: if the path is not absolute or the final
            directory fails ownership or permission validation
        OSError: if a required filesystem operation fails,
            including attempts to traverse symbolic links

    walk the pathname one component at a time, beginning at the
    filesystem root; use directory-relative operations rather than
    repeatedly resolving the complete pathname

    create missing directories with requested permissions of 0700;
    require the final directory to belong to the effective user
    and have exactly those permissions

    never change the ownership or permissions of existing directories;
    close the currently held descriptor if validation fails
    """
    # normalize the supplied pathname into a Path object;
    # Path provides methods for examining and decomposing pathnames
    path = Path(path)

    # require an absolute pathname so traversal always begins at
    # the filesystem root, independent of the working directory
    if not path.is_absolute():
        raise ValueError('private path must be absolute')

    # obtain a file descriptor for the filesystem root;
    # O_RDONLY opens it for reading;
    # O_DIRECTORY requires the opened object to be a directory
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)

    try:
        # path.parts contains the individual pathname components;
        # [1:] skips the first component ('/'), already opened above;
        # traverse each remaining component relative to the currently
        # open parent directory descriptor
        for part in path.parts[1:]:
            try:
                # O_NOFOLLOW rejects a symbolic link at this component;
                # dir_fd identifies the already opened parent directory;
                # retain the parent descriptor until its child is opened
                nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except FileNotFoundError:
                # the component does not exist; create it relative to
                # the open parent directory;
                # octal 0700 requests owner-only read, write and traversal
                # permissions, subject to the process umask
                os.mkdir(part, 0o700, dir_fd=fd)

                # open the newly created directory using the same
                # directory-type and no-symbolic-link requirements
                nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)

            # the child directory is now open;
            # release the previous parent descriptor and make the
            # child descriptor the parent for the next iteration
            os.close(fd)
            fd = nxt

        # inspect the final directory through its open descriptor;
        # fstat() examines the opened object rather than resolving
        # its pathname again
        info = os.fstat(fd)

        # st_uid identifies the directory's owner;
        # geteuid() returns the effective user ID of this process;
        # S_IMODE() extracts permission and special mode bits;
        # require exact mode 0700, not merely the absence of
        # group and other permissions;
        # reject mismatches rather than attempting to repair them
        if info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) != 0o700:
            raise ValueError('private directory ownership/mode rejected')

        # successful validation transfers responsibility for closing
        # the open directory descriptor to the calling function
        return fd

    except Exception:
        # catch exceptions arising during traversal or validation
        # solely to release the currently held directory descriptor;
        # the bare raise propagates the original exception to the caller
        os.close(fd)
        raise

def read_private_at(parent, name):
    """read and validate a private regular file relative to an open directory

    Args:
        parent: open directory file descriptor previously obtained
            from private_directory()
        name: relative filename within that directory; the caller
            must supply a trusted or previously validated basename

    Returns:
        str: complete file contents decoded as UTF-8 text

    Raises:
        ValueError: if the file fails ownership, type, permission,
            link-count or size validation, or appears to have
            changed during reading
        OSError: if opening, inspecting or reading the file fails
        UnicodeDecodeError: if the contents are not valid UTF-8

    open the file without following a symbolic link; inspect its
    metadata through the resulting descriptor rather than resolving
    its pathname again

    require a regular file owned by the effective user, with exactly
    mode 0600, one hard link and a size no greater than BYTE_LIMIT

    perform a bounded read and check for evidence of modification
    during that read before returning decoded text

    close the file descriptor acquired here on both success and
    failure; ownership of the parent directory descriptor remains
    with the caller
    """
    # open the named file relative to the previously validated directory;
    # O_RDONLY requests read-only access;
    # O_NOFOLLOW rejects a symbolic link at the named file;
    # O_NONBLOCK prevents blocking on an unexpected FIFO before
    # we have an opportunity to validate its filesystem object type
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)

    try:
        # obtain metadata for the actual opened filesystem object;
        # fstat() avoids resolving the filename again after opening it
        info = os.fstat(fd)

        # enforce the private-file contract:
        # S_ISREG() requires an ordinary regular file;
        # st_uid must equal the effective user ID;
        # S_IMODE() must report exactly octal 0600 (owner read/write);
        # st_nlink must be 1, rejecting files with additional hard links;
        # st_size must not exceed the maximum permitted payload size
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                or stat.S_IMODE(info.st_mode) != 0o600
                or info.st_nlink != 1 or info.st_size > BYTE_LIMIT):
            raise ValueError('private file ownership/type/mode/size rejected')

        # read at most BYTE_LIMIT + 1 bytes from the opened file;
        # the additional byte allows detection of unexpected growth
        # beyond the permitted size rather than silently truncating it;
        # os.read() returns a bytes object, not decoded text
        raw = os.read(fd, BYTE_LIMIT + 1)

        # compare the actual byte count against the originally reported size;
        # inspect the modification timestamp again through the same descriptor;
        # reject a short read, unexpected growth or a changed timestamp;
        # st_mtime_ns expresses the modification time in nanoseconds
        if len(raw) != info.st_size or os.fstat(fd).st_mtime_ns != info.st_mtime_ns:
            raise ValueError('private file changed during read')

        # convert the validated bytes into a Python string using UTF-8;
        # invalid UTF-8 raises an exception rather than silently replacing
        # or discarding malformed bytes
        return raw.decode('utf-8')

    finally:
        # release the file descriptor regardless of how the try block exits;
        # do not close parent, which belongs to the calling function
        os.close(fd)

def read_private(path):
    """read a bounded UTF-8 private file using its parent directory descriptor

    Args:
        path: absolute pathname of the private file, supplied as
            a string or a Path object; missing parent directories
            may be created by private_directory()

    Returns:
        str: validated file contents decoded as UTF-8 text

    Raises:
        ValueError: unsafe directory or file, or detected change during read
        OSError: directory or file access failure
        UnicodeDecodeError: invalid UTF-8 content

    provide a pathname-based interface to the private-file reading
    functions; the caller need not acquire, manage or release any
    file descriptors

    delegate directory validation to private_directory() and file
    validation and reading to read_private_at(); retain responsibility
    for closing the parent directory descriptor
    """
    # Path(path).parent extracts the pathname of the containing directory;
    # private_directory() validates that directory and returns an open
    # directory descriptor whose ownership is transferred to this function
    parent = private_directory(Path(path).parent)

    try:
        # Path(path).name extracts the final filename component;
        # pass this basename and the validated parent descriptor to
        # read_private_at(), which opens, validates, reads and closes
        # the individual file before returning its decoded contents
        return read_private_at(parent, Path(path).name)

    finally:
        # release the parent directory descriptor on successful return
        # or if read_private_at() raises an exception;
        # the caller receives text, never an open descriptor
        os.close(parent)

def atomic_private(path, text):
    """write UTF-8 text to a private file using atomic replacement

    Args:
        path: absolute pathname of the destination file, supplied as
            a string or a Path object; missing parent directories
            may be created by private_directory()
        text: string containing the complete replacement file contents

    Returns:
        None: successful completion does not return a value

    Raises:
        ValueError: encoded payload exceeds BYTE_LIMIT, or the
            destination directory or existing file fails validation
        OSError: a required filesystem operation fails
        UnicodeEncodeError: text cannot be encoded as UTF-8

    write the complete replacement contents to a separately created
    temporary file within the validated destination directory;

    flush Python's buffered output and synchronize the temporary file
    before atomically replacing the destination directory entry;

    synchronize the containing directory after replacement to request
    persistence of the directory-entry change;

    never intentionally overwrite an existing destination that fails
    the private-file validation checks;

    atomic replacement protects against exposing a partially written
    destination file; it does not guarantee that every reported failure
    leaves the previous destination unchanged, because an error may
    occur after replacement has already succeeded
    """
    # encode the supplied text before acquiring filesystem resources;
    # UTF-8 characters may occupy more than one byte, so enforce the
    # payload limit against the encoded bytes rather than the string length
    raw = text.encode('utf-8')
    if len(raw) > BYTE_LIMIT:
        raise ValueError('private file too large')

    # construct a temporary filename using 16 random bytes;
    # hex() represents those bytes as 32 lowercase hexadecimal characters;
    # randomness reduces the likelihood of a filename collision;
    # exclusive creation below provides the actual collision check
    name = '.pending-' + os.urandom(16).hex()

    # validate and open the containing directory;
    # this function assumes responsibility for releasing its descriptor
    parent = private_directory(Path(path).parent)
    owned = False  # no temporary entry belongs to us yet


    try:
        # inspect the existing destination, if any, without following
        # a symbolic link; unlike fstat(), stat() here examines a named
        # directory entry relative to the open parent descriptor
        try:
            existing = os.stat(Path(path).name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            # a missing destination is legitimate when creating
            # the private file for the first time
            existing = None

        # reject an unsafe existing destination rather than silently
        # replacing it or attempting to repair its permissions;
        # require a regular file owned by the effective user,
        # exactly mode 0600, and no additional hard links
        if existing and (not stat.S_ISREG(existing.st_mode) or existing.st_uid != os.geteuid()
                         or stat.S_IMODE(existing.st_mode) != 0o600 or existing.st_nlink != 1):
            raise ValueError('existing private file unsafe')

        # create a new temporary file within the same directory;
        # O_WRONLY requests write-only access;
        # O_CREAT permits creation of the missing file;
        # O_EXCL combined with O_CREAT rejects an existing filename;
        # O_NOFOLLOW prevents following a symbolic link;
        # request owner-only read/write permissions (0600), subject to umask
        fd = os.open(
            name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600, dir_fd=parent,
        )

        # fdopen() wraps the existing descriptor in a Python file object;
        # 'wb' selects binary write mode because raw is already encoded;
        # closefd=False leaves descriptor ownership with this function;
        # close it explicitly even if wrapping fails
        owned = True
        try:
            with os.fdopen(fd, 'wb', closefd=False) as out:
                # submit the complete encoded payload to the file object
                out.write(raw)

                # flush Python's buffered output to the operating system
                out.flush()

                # request synchronization of the file's contents and metadata
                # to persistent storage before exposing the replacement file;
                # fileno() retrieves the underlying operating-system descriptor
                os.fsync(out.fileno())
        finally:
            # release the descriptor even if file-object construction fails
            os.close(fd)

        # atomically replace the destination directory entry;
        # both source and destination names are resolved relative to
        # the same validated directory descriptor;
        # readers opening the destination see either the previous file
        # or the complete replacement, not an intermediate partial write
        os.replace(name, Path(path).name, src_dir_fd=parent, dst_dir_fd=parent)
        owned = False  # the rename consumed our temporary name

        # synchronize the containing directory to request persistence
        # of the directory-entry replacement itself;
        # synchronizing the file alone does not synchronize its rename
        os.fsync(parent)

    finally:
        # remove only a temporary entry created by this invocation;
        # a collision or completed rename does not grant ownership
        try:
            if owned:
                os.unlink(name, dir_fd=parent)
        except OSError:
            # best-effort rollback must not mask the original failure
            pass
        finally:
            # release the directory even when temporary cleanup fails
            os.close(parent)

def runtime_path():
    """locate the private same-session managed-window checkpoint

    Returns:
        Path: absolute pathname of the runtime checkpoint:
            XDG_RUNTIME_DIR/joetoo-kwin/managed-windows.json

    Raises:
        ValueError: missing or nonabsolute runtime directory, or
            unsuitable directory type, ownership or permissions
        OSError: runtime directory cannot be inspected

    the checkpoint belongs to the user's runtime environment rather
    than persistent storage; it supports broker recovery within the
    same graphical session, not restoration of previous applications
    following a reboot

    validate the runtime root itself before constructing the pathname;
    this function does not create directories, open the checkpoint,
    or establish the validity of its contents;

    private_directory() performs component-by-component traversal
    and private-directory validation during subsequent file access
    """
    # retrieve the XDG runtime directory from the process environment;
    # use an empty string if the environment variable is not defined
    root = os.environ.get('XDG_RUNTIME_DIR', '')

    # require an absolute pathname;
    # an empty string or relative pathname fails this test;
    # do not fall back to another directory because checkpoint
    # storage must belong to the user's runtime environment
    if not root.startswith('/'):
        raise ValueError('XDG_RUNTIME_DIR required')

    # lstat() retrieves filesystem metadata without following a symbolic
    # link at the final pathname component;
    # this permits rejection of a symbolic link masquerading as the
    # runtime directory
    info = os.lstat(root)

    # require a directory owned by the effective user;
    # the bitwise AND with octal 0077 detects any read, write or
    # execute permission granted to group members or other users;
    # unlike private_directory(), this check does not require exact
    # mode 0700, nor does it examine special permission bits
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
        raise ValueError('private runtime directory required')

    # pathlib overloads the / operator to join pathname components;
    # construct the checkpoint pathname without creating or opening it;
    # the joetoo-kwin subdirectory isolates our application-specific
    # runtime files from those of other applications
    return Path(root) / 'joetoo-kwin' / 'managed-windows.json'

def snapshot_path():
    """locate the durable last-good recipe snapshot

    Returns:
        Path: absolute pathname of the selected last-good snapshot:
            XDG_STATE_HOME/joetoo-kwin/last-session.conf
            or ~/.local/state/joetoo-kwin/last-session.conf

    Raises:
        RuntimeError: the user's home directory cannot be determined
            when the fallback location is required

    unlike the same-session runtime checkpoint, saved recipe snapshots
    are intended to survive logout, broker restart and system reboot;

    follow the XDG state-directory convention; use the user's default
    state directory when XDG_STATE_HOME is unset, empty or relative;

    this function selects a pathname only; it does not create directories,
    validate ownership or permissions, inspect snapshot contents, or
    determine whether the last-good selection exists;

    subsequent private-file and snapshot functions perform those checks
    """
    # retrieve the XDG state directory from the process environment;
    # use an empty string if the environment variable is not defined
    root = os.environ.get('XDG_STATE_HOME', '')

    # the XDG state directory must be an absolute pathname;
    # if unset, empty or relative, use the conventional fallback
    # beneath the user's home directory;
    # Path.home() obtains the home pathname as a Path object;
    # str() converts the constructed pathname back into a string
    if not root.startswith('/'):
        root = str(Path.home() / '.local/state')

    # construct the application-specific last-good snapshot pathname;
    # last-session.conf normally selects an immutable history file
    # through a relative symbolic link; legacy installations may
    # instead contain a regular snapshot file at this pathname;
    # this function does not distinguish between those representations
    return Path(root) / 'joetoo-kwin' / 'last-session.conf'

# keep complete recipe validation in one ordered pass; the schema,
# reservation, target and effective-policy checks share this boundary;
# consider separate validation helpers during the version 2 review
# pylint: disable-next=too-many-branches
def intent(data):
    """validate a complete original launch recipe for subsequent restoration

    Args:
        data: dictionary containing the original logical desktop and slot,
            application program, launch mode, target, stacking layer,
            complete effective configuration settings, and an optional
            explicit frame override

    Returns:
        dict: independent deep copy of the validated restore recipe;
            preserve the original recipe values rather than substitute
            normalized targets or current configuration defaults

    Raises:
        ValueError: incomplete, unsupported or invalid restore metadata
        ImportError: a required application-specific validator is unavailable

    validate the recipe in an ordered sequence:

        - required and permitted dictionary keys
        - logical desktop and slot reservation numbers
        - requested window stacking layer
        - common target syntax and size restrictions
        - application-specific program, mode and target compatibility
        - optional original frame override
        - complete effective configuration settings
        - permitted setting values and snapshot validation timeout

    restrict exported metadata to recipes that can be represented in
    our generated snapshot format; do not accept arbitrary commands,
    unsupported application/mode combinations or unknown settings;

    preserve the original effective configuration so that restoration
    does not silently substitute settings that have changed since the
    original launch;

    this is offline metadata validation, not proof of application
    availability, remote connectivity, successful authentication,
    current window ownership or reservation availability;

    the caller must separately establish any authority required to
    perform an operation involving existing managed windows
    """
    # define the required top-level dictionary keys;
    # frame_override is the only permitted optional key
    keys = {'desktop', 'slot', 'program', 'mode', 'target', 'layer', 'settings'}

    # isinstance() first establishes that data is a dictionary;
    # set(data) produces a set containing its dictionary keys;
    # subtract the optional frame_override key before comparing sets;
    # set equality rejects both missing required keys and unknown keys;
    # short-circuit evaluation prevents examination of malformed input
    if not isinstance(data, dict) or set(data) - {"frame_override"} != keys:
        raise ValueError('incomplete restore intent')

    # desktop and slot identify the intended logical reservation,
    # rather than a physical window identifier or pixel coordinates;
    # require exact built-in integers in the inclusive range 1..256;
    # is_exact_int() rejects bool and all other subclasses of int;
    # any() rejects the recipe if either reservation number is invalid
    if any(not is_exact_int(data[k]) or not 1 <= data[k] <= 256 for k in ('desktop', 'slot')):
        raise ValueError('invalid intended reservation')

    # accept only the three supported joetoo-kwin stacking policies;
    # this records the requested layer, not the observed window state
    if data['layer'] not in ('under', 'panel', 'over'):
        raise ValueError('invalid restore layer')

    # apply common restrictions to every target before performing
    # application-specific validation;
    # encode() uses UTF-8 by default, so the limit is measured in bytes,
    # not the number of characters in the Python string
    target = data['target']

    # require a string no larger than 4096 encoded bytes;
    # reject the pipe character because it separates fields in the
    # generated desktop_session_list records;
    # ord() returns a character's Unicode code point;
    # reject ASCII control characters 0..31 and DEL (127), including
    # NUL, newline, carriage return, tab and escape characters;
    # short-circuit evaluation ensures the string type check succeeds
    # before attempting string operations on target
    if (not isinstance(target, str) or len(target.encode()) > 4096
            or '|' in target or any(ord(c) < 32 or ord(c) == 127 for c in target)):
        raise ValueError('invalid restore target (redacted)')

    # combine program and mode into a two-element tuple;
    # validate the combination rather than accepting each field
    # independently, because permitted target syntax depends on both
    pair = (data['program'], data['mode'])

    if pair == ('sdl-freerdp', 'rdp'):
        # load the offline RDP parser only for a recipe requiring it;
        # unrelated persistence operations do not need this dependency
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_rdp_target import target as parse

        # import the target() function under the local name parse;
        # avoid conflict with our target string variable;
        # validate the original RDP target without initiating a connection;
        # the parser's return value is not used to replace the original target
        parse(target)

    elif pair == ('vncviewer', 'ssh'):
        # load the offline VNC parser only for a recipe requiring it;
        # unrelated persistence operations do not need this dependency
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_vnc_target import target as parse

        # validate the original SSH-based VNC endpoint specification;
        # do not establish an SSH connection or launch a VNC viewer;
        # retain the original target rather than the parser's result
        parse(target)

    elif pair == ('dolphin', 'sftp'):
        # load the offline SFTP parser only for a recipe requiring it;
        # unrelated persistence operations do not need this dependency
        # pylint: disable-next=import-outside-toplevel
        from joetoo_kwin_sftp_target import sftp_uri

        # validate the SFTP URI using the existing application-specific
        # parser; do not contact the remote endpoint or launch Dolphin;
        # retain the original target rather than the parser's result
        sftp_uri(target)

    elif pair == ('konsole', 'ssh'):
        # restrict SSH targets to a supported username/host character set;
        # re.fullmatch() requires the entire target to match the pattern;
        #
        # pattern components:
        #     (?:...)          noncapturing group
        #     [A-Za-z0-9_.-]+  one or more permitted username characters
        #     @                literal username/host separator
        #     ?                preceding username group is optional
        #     [A-Za-z0-9_.:\[\]-]+
        #                      one or more permitted host characters,
        #                      including colons and square brackets
        #
        # separately reject targets beginning with a hyphen to avoid
        # interpreting the target as a command-line option;
        # this is a restricted character-set check, not DNS resolution
        # or comprehensive hostname/IP-address validation
        if (not re.fullmatch(r'(?:[A-Za-z0-9_.-]+@)?[A-Za-z0-9_.:\[\]-]+', target)
                or target.startswith('-')):
            raise ValueError('unrestorable SSH target (redacted)')

    elif pair == ('konsole', 'local'):
        # accept an executable basename, not a complete command line;
        # the first character must be a letter, digit or underscore;
        # subsequent characters may additionally include dots,
        # plus signs and hyphens;
        # the * quantifier permits zero or more subsequent characters;
        # spaces, pathname separators and shell command syntax are excluded;
        # executable availability is checked elsewhere where appropriate
        if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.+-]*', target):
            raise ValueError('unrestorable executable basename (redacted)')

    elif pair == ('dolphin', 'local'):
        # reject URI-style targets for the local-directory launch mode;
        # remote SFTP targets must use the separately validated SFTP mode;
        # this check does not establish that the directory exists
        if '://' in target:
            raise ValueError('unrestorable local directory (redacted)')

    else:
        # reject all program/mode combinations not explicitly supported
        # by the restorable recipe format
        raise ValueError('unsupported restore recipe')

    # frame_override is optional metadata recording the original explicit
    # frame policy, not the most recently observed window geometry;
    # preserve it only when supplied as part of the original recipe
    if 'frame_override' in data:
        frame = data['frame_override']

        # require a string containing four decimal fields separated
        # by literal pipe characters;
        # [0-9]{1,5} permits one through five ASCII decimal digits;
        # \| matches a literal pipe rather than regex alternation;
        # fullmatch() rejects extra fields or trailing characters;
        # this validates the serialized format, not whether the frame
        # fits the current screen or satisfies the current layout policy
        if (not isinstance(frame, str)
                or not re.fullmatch(
                    r'[0-9]{1,5}\|[0-9]{1,5}\|[0-9]{1,5}\|[0-9]{1,5}', frame
                )):
            raise ValueError('invalid original frame policy')

    # retrieve the effective settings retained from the original launch;
    # these are the configuration values to be preserved in the snapshot
    values = data['settings']

    # require a dictionary with exactly the complete setting-name allowlist;
    # converting both key collections into sets makes this comparison
    # independent of dictionary insertion order;
    # reject incomplete settings and unrecognized configuration variables
    if not isinstance(values, dict) or set(values) != set(SETTING_NAMES):
        raise ValueError('incomplete effective restore settings')

    # most permitted settings are represented as decimal strings;
    # these exceptions have explicitly enumerated permitted string values;
    # the tuples describe the supported configuration vocabulary,
    # not the current defaults or the capabilities of the running system;
    # retain the existing Bash flag encodings ('0' and empty string)
    # rather than converting them into Python bool values
    enums = {
        'rdp_windowing_backend': ('auto', 'wayland', 'x11'),
        'rdp_x11_renderer': ('auto', 'software'),
        'rdp_security_protocol': ('nla', 'negotiate'),
        'rdp_certificate_policy': ('strict', 'prompt'),
        'RDP_SMART_SIZING': ('0', ''),
        'SFTP_ADVISORY_ENABLED': ('0', ''),
    }

    # items() supplies each dictionary key and its associated value;
    # unpack each key/value pair into the local variables name and value
    for name, value in values.items():

        # require every setting value to be a string;
        # the conditional expression selects one of two validation rules:
        #     enumerated setting: membership in its permitted value tuple
        #     other setting: one through eight ASCII decimal digits
        # reject a value if either its type or applicable value rule fails;
        # these are serialization restrictions, not comprehensive
        # application-specific numerical range checks
        if (not isinstance(value, str)
                or (value not in enums[name] if name in enums
                    else not re.fullmatch(r'[0-9]{1,8}', value))):
            raise ValueError('invalid restore settings (redacted)')

    # separately enforce the numerical range of the snapshot validation
    # timeout because this setting controls the offline planner subprocess
    # used by the persistence module itself;
    # previous validation ensures that the value contains decimal digits;
    # int() converts that string into an integer for numerical comparison;
    # permit 100 through 120000 milliseconds, inclusive
    if not 100 <= int(values["snapshot_validation_timeout_ms"]) <= 120000:
        raise ValueError("invalid snapshot validation timeout")

    # return an independent copy of the complete validated recipe;
    # deepcopy() also copies nested mutable objects such as settings;
    # subsequent modifications to the caller's original dictionary
    # must not inadvertently change the retained restore metadata
    return deepcopy(data)

def reconcile_snapshot_settings(entries):
    """Reconcile only the validation ceiling; require all other settings equal.

    Args:
        entries: nonempty list of independently intent()-validated recipes.

    Returns:
        Fresh shared settings dictionary with the maximum recorded desktop
        ceiling. The original entries and their nested settings stay unchanged.

    Raises:
        ValueError: a recorded ceiling is invalid for its own recipe, or
            any other effective launch setting differs between recipes.

    The ceiling is input policy, not a request to provision desktops. Validate
    each original ceiling BEFORE promotion so a higher peer limit cannot make
    invalid historical input appear valid.
    """
    limits = []
    for entry in entries:
        value = entry['settings']['desktop_limit']
        # Match the planner's canonical positive decimal syntax and 1..256
        # bound; the desktop was already independently validated by intent().
        if not re.fullmatch(r'[1-9][0-9]{0,2}', value):
            raise ValueError('invalid recorded desktop limit')
        ceiling = int(value)
        if not entry['desktop'] <= ceiling <= 256:
            raise ValueError('invalid recorded desktop limit')
        limits.append(ceiling)
    settings = dict(entries[0]['settings'])
    # Compare the material policy without changing the source dictionaries.
    # Only desktop_limit has an approved reconciliation rule in Version 1.
    for entry in entries:
        if any(entry['settings'][name] != value for name, value in settings.items()
               if name != 'desktop_limit'):
            raise ValueError('mixed effective settings cannot be faithfully exported')
    settings['desktop_limit'] = str(max(limits))
    return settings


def snapshot_data(data):
    """validate and normalize a complete session snapshot to protocol 2

    Args:
        data: dictionary containing a snapshot in either supported format:

            protocol 1: legacy format containing effective configuration
                settings within each individual recipe

            protocol 2: current format containing one shared collection
                of effective settings at the session level

    Returns:
        dict: normalized protocol-2 snapshot containing one shared
            settings dictionary and an ordered list of validated recipes;
            individual recipes no longer contain settings dictionaries

    Raises:
        ValueError: unsupported snapshot schema, invalid recipe,
            empty or oversized snapshot, duplicate logical reservation,
            or inconsistent effective configuration settings

    validate each recipe through intent() regardless of the input format;
    require between 1 and 512 recipes with unique desktop/slot reservations;

    sort recipes by logical desktop and slot to produce a consistent
    ordering independent of their original collection order;

    require identical effective settings except desktop_limit, the operator's
    logical desktop validation ceiling; validate each original ceiling and
    use the largest recorded value for the combined snapshot;

    normalization changes the saved session's shared ceiling and policy
    representation, never the retained original launch metadata;

    this function does not publish a snapshot, execute the offline
    planner, establish window authority or launch applications
    """
    # require a dictionary containing an exact built-in integer
    # protocol identifier; get() returns None if the key is absent;
    # is_exact_int() rejects bool and other subclasses of int;
    # short-circuit evaluation avoids calling get() on a nondictionary
    if not isinstance(data, dict) or not is_exact_int(data.get('protocol')):
        raise ValueError('invalid snapshot schema')

    # protocol 1 is the legacy snapshot representation;
    # require exactly the two permitted top-level keys;
    # each individual recipe contains its own effective settings;
    # validate and independently copy each recipe through intent()
    if data['protocol'] == 1 and set(data) == {'protocol', 'entries'}:
        entries = [intent(item) for item in data['entries']]

    # protocol 2 is the current snapshot representation;
    # require exactly the three permitted top-level keys;
    # effective settings appear once, at the session level
    elif data['protocol'] == 2 and set(data) == {'protocol', 'settings', 'entries'}:

        # reject nondictionary recipes and recipes that contain their
        # own settings key; protocol 2 must have only one source of
        # effective configuration policy, at the session level
        if any(not isinstance(e, dict) or 'settings' in e for e in data['entries']):
            raise ValueError('policy must occur only at session level')

        # temporarily reconstruct a complete individual recipe by adding
        # the session-level settings to each recipe dictionary;
        # dict(e, settings=...) constructs a new dictionary without
        # modifying the original recipe;
        # intent() then validates and deep-copies the complete recipe
        entries = [intent(dict(e, settings=data['settings'])) for e in data['entries']]

    else:
        # reject unknown protocol versions and incorrect top-level
        # dictionary structures, including missing or unexpected keys
        raise ValueError('invalid snapshot schema')

    # require at least one validated recipe and at most 512 recipes;
    # the lower bound also ensures entries[0] is available below;
    # this count check occurs after individual recipe validation
    if not 1 <= len(entries) <= 512:
        raise ValueError('empty or oversized snapshot')

    # sort the newly constructed recipe list in place;
    # the lambda expression supplies a two-element sorting key;
    # Python compares tuples first by desktop, then by slot;
    # consistent recipe ordering supports reproducible snapshot output
    entries.sort(key=lambda e: (e['desktop'], e['slot']))

    # construct a set of all logical (desktop, slot) reservation pairs;
    # sets retain only unique elements, so a smaller set than the
    # original recipe list indicates a duplicate reservation;
    # different desktops may legitimately contain the same slot number
    if len({(e['desktop'], e['slot']) for e in entries}) != len(entries):
        raise ValueError('duplicate snapshot reservation')

    # Reconcile only the independently validated logical desktop ceiling;
    # reject any material launch-policy difference rather than choosing one.
    settings = reconcile_snapshot_settings(entries)

    # construct the canonical protocol-2 representation;
    # retain one copy of the common effective settings at session level;
    # the nested comprehensions create an ordered list of new recipe
    # dictionaries, excluding the now-redundant settings key from each;
    # preserve all other validated recipe fields, including any
    # optional original frame_override
    return {
        'protocol': 2,
        'settings': settings,
        'entries': [{k: v for k, v in e.items() if k != 'settings'} for e in entries],
    }

def render_snapshot(data, legacy=False):
    """generate a validated joetoo-kwin recipe snapshot as Bash configuration

    Args:
        data: dictionary containing the complete session snapshot,
            including launch recipes and effective configuration settings
        legacy: when True, reproduce the original protocol-1 representation
            for validation of previously generated legacy snapshots;
            otherwise, normalize the input to protocol 2

    Returns:
        str: complete generated snapshot text, including its format
            identification header, embedded JSON metadata, configuration
            assignments and original launch recipe arrays

    Raises:
        ValueError: invalid snapshot schema, recipe or effective policy;
            additional exceptions from the underlying validation and
            serialization functions may propagate to the caller

    generate two complementary representations of the saved session:

        - structured JSON metadata contained within a Bash comment;
          used by Python to validate and reconstruct the saved recipes

        - executable Bash configuration containing permitted setting
          assignments and the desktop_session_list and
          desktop_session_frames arrays; consumed by the joetoo-kwin CLI

    generate the entire configuration from validated structured data;
    never copy arbitrary commands or configuration text from the user's
    original Bash configuration;

    preserve deterministic recipe ordering, setting ordering, JSON
    formatting, shell quoting and newline placement so that validation
    can reproduce the expected snapshot text exactly;

    retain explicit original frame overrides where supplied, but do not
    capture or restore subsequently observed window geometry;

    this function generates text only; it does not create files, publish
    snapshots, execute Bash, launch applications or establish authority
    over existing managed windows
    """
    if legacy:
        # reproduce the previous generator byte-for-byte before accepting
        # old snapshots; do not relax validation into arbitrary Bash input;
        #
        # validate the entire input, but retain the original protocol-1
        # representation for legacy rendering rather than the normalized
        # protocol-2 result
        snapshot_data(data)

        # sorted() creates a new ordered list without modifying the
        # caller's original list; sort first by logical desktop and
        # then by logical slot, as in the original snapshot generator
        entries = sorted(data['entries'], key=lambda e: (e['desktop'], e['slot']))

        # reconstruct the original protocol-1 dictionary structure;
        # retain the effective settings within each individual recipe
        clean = {'protocol': 1, 'entries': entries}

        # Reproduce the historical generator using the first policy only
        # after enforcing its original identical-policy requirement below.
        settings = entries[0]['settings']
        # The legacy on-disk format historically required identical policy.
        # Do not accept a mixed-ceiling file as a previously valid v1 snapshot.
        if any(entry['settings'] != settings for entry in entries):
            raise ValueError('mixed effective settings cannot be faithfully exported')

        # retain the historical generator's setting-list selection rule
        # for backward compatibility; the current and legacy allowlists
        # presently contain the same setting names
        names = SETTING_NAMES if 'snapshot_history_depth' in settings else LEGACY_SETTING_NAMES

    else:
        # validate and normalize either supported input representation
        # into the canonical protocol-2 structure;
        # effective settings now appear once at the session level
        clean = snapshot_data(data)

        # unpack the three values needed by the common rendering code:
        # ordered recipes, shared setting values and ordered setting names
        entries, settings, names = clean['entries'], clean['settings'], SETTING_NAMES

    # begin the generated file with a human-readable format identifier;
    # str() converts the numerical protocol identifier into text;
    # the header explicitly distinguishes recalculated layout geometry
    # from restoration of previously observed window geometry;
    # terminate the header with a newline
    text = ('# joetoo-kwin recipe snapshot v' + str(clean['protocol'])
            + '; geometry is recalculated, not restored.\n')

    # serialize the complete structured snapshot into a JSON comment;
    # json.dumps() converts the Python dictionary into JSON text;
    # sort_keys=True establishes consistent dictionary key ordering;
    # separators=(',', ':') removes optional whitespace surrounding
    # JSON field separators, producing a compact representation;
    # the leading '# data: ' makes this metadata a Bash comment rather
    # than an executable statement, while allowing Python to recover it
    text += '# data: ' + json.dumps(clean, sort_keys=True, separators=(',', ':')) + '\n'

    # generate one Bash variable assignment for each permitted setting;
    # iterate through the ordered setting-name allowlist rather than
    # relying on the insertion order of the supplied settings dictionary;
    # shlex.quote() represents each value as a shell-safe word;
    # join() concatenates the generated assignments into one string,
    # with an explicit newline terminating each assignment
    text += ''.join(name + '=' + shlex.quote(settings[name]) + '\n' for name in names)

    # begin the Bash array containing the original launch recipes;
    # the opening parenthesis is part of Bash array assignment syntax
    text += 'desktop_session_list=(\n'

    # render each validated recipe in logical desktop/slot order;
    # the ordering preserves the original logical reservation sequence
    for e in entries:

        # construct a pipe-delimited launch recipe containing:
        #     desktop | program | mode | target | layer
        #
        # str() converts each field to text, including the integer desktop;
        # '|'.join() places a pipe separator between successive fields;
        # shlex.quote() protects the entire resulting recipe as one
        # shell word, rather than permitting Bash to interpret its pipes
        # as pipeline operators;
        #
        # the logical slot remains in the embedded JSON metadata;
        # it is not emitted as a separate field in this Bash recipe;
        # layout and slot allocation are handled by the launch planner
        text += ('    ' + shlex.quote('|'.join(
            str(e[k]) for k in ('desktop', 'program', 'mode', 'target', 'layer')
        )) + '\n')

    # terminate the desktop_session_list Bash array
    text += ')\n'

    # determine whether any original recipe includes an explicit frame
    # override; any() returns True as soon as one such recipe is found
    if any('frame_override' in e for e in entries):

        # generate a parallel Bash array of original frame overrides;
        # iterate through recipes in exactly the same order as the
        # desktop_session_list array so their positions correspond;
        #
        # get() returns an empty string when a recipe has no override;
        # preserve these empty placeholders rather than omitting entries,
        # which would misalign later frame overrides with their recipes;
        #
        # quote every value, including empty strings, as a shell-safe word;
        # join the array elements and append the closing parenthesis
        text += ('desktop_session_frames=(\n' + ''.join(
            '    ' + shlex.quote(e.get('frame_override', '')) + '\n' for e in entries
        ) + ')\n')

    else:
        # no recipe specifies an explicit original frame override;
        # generate an empty Bash array rather than one placeholder
        # for every recipe
        text += 'desktop_session_frames=()\n'

    # return the complete generated configuration text;
    # validation, file writing and publication belong to other functions
    return text

def snapshot_text(data):
    """generate validated recipe configuration in the current snapshot format

    Args:
        data: protocol-1 per-entry or protocol-2 session-level recipe data

    Returns:
        str: generated Bash configuration containing normalized
            protocol-2 metadata

    provide a current-format generation interface for callers that
    do not need the legacy snapshot rendering capability;

    delegate recipe validation, normalization and text generation
    to render_snapshot(), allowing its exceptions to propagate;

    this function does not write a file, execute Bash, publish a
    snapshot or perform offline planner validation
    """
    # omit the optional legacy argument so render_snapshot() uses
    # its default value of False;
    # both supported input formats therefore produce protocol-2 output
    return render_snapshot(data)

def validate_snapshot(text):
    """validate snapshot metadata and require exact generated configuration

    Args:
        text: string containing the complete snapshot configuration,
            including the embedded JSON metadata on its second line

    Returns:
        dict: validated and normalized protocol-2 snapshot containing
            original launch recipes and shared effective settings

    Raises:
        ValueError: missing metadata, invalid JSON, invalid snapshot
            data or text differing from its expected generated form

    malformed input may also raise type or attribute errors;
    exceptions from the underlying validation functions propagate
    to the caller;

    recover the structured recipe data from the embedded JSON comment;
    validate that data and regenerate the complete expected configuration
    using the appropriate historical or current snapshot representation;

    require exact equality between the regenerated text and the supplied
    text, including headers, assignments, quoting, array ordering,
    indentation and newline characters;

    successful validation establishes conformity to our generated
    snapshot format, not authenticity of origin or authority over
    existing managed windows;

    never source or execute the supplied text as Bash here;
    offline planner validation is performed separately
    """
    # split the supplied text into a list of lines;
    # splitlines() removes line-ending characters from the returned
    # elements without modifying the original text;
    # retain the original text for exact comparison below
    lines = text.splitlines()

    # require at least two lines and the expected JSON metadata prefix
    # at the beginning of the second line;
    # Python list indexing starts at zero, so lines[1] is the second line;
    # short-circuit evaluation prevents indexing a list that is too short
    if len(lines) < 2 or not lines[1].startswith('# data: '):
        raise ValueError('not a generated snapshot')

    # remove the eight-character '# data: ' prefix by slicing
    # from character index 8 through the end of the metadata line;
    # json.loads() parses the remaining JSON into Python data objects;
    # parsing JSON does not execute the embedded text as Bash
    data = json.loads(lines[1][8:])

    # regenerate the entire expected configuration from the parsed data;
    # select legacy rendering for protocol 1 so historical snapshots
    # can be compared against their original generated representation;
    # render_snapshot() also performs structured snapshot validation;
    #
    # compare the complete regenerated text against the original input,
    # not merely the extracted JSON metadata;
    # reject additional commands, modified assignments, altered arrays
    # and any other deviation from the expected generated configuration
    if render_snapshot(data, legacy=data.get('protocol') == 1) != text:
        raise ValueError('snapshot content mismatch; arbitrary Bash rejected')

    # validate and normalize the structured data into protocol 2;
    # return the normalized dictionary regardless of the input protocol;
    # callers therefore need not handle separate legacy and current
    # snapshot data structures
    return snapshot_data(data)

def latest_at(parent, basename):
    """retrieve the selected last-good snapshot relative to an open directory

    Args:
        parent: open directory descriptor previously obtained
            from private_directory()
        basename: trusted final filename component identifying
            the last-good selection, normally last-session.conf

    Returns:
        tuple: two elements describing the selected snapshot:
            - history filename, or None for a legacy regular file
            - complete private-file contents decoded as UTF-8 text

    Raises:
        ValueError: unsafe symbolic link or invalid private file
        OSError: missing selection, missing history target or
            other filesystem access failure
        UnicodeDecodeError: invalid UTF-8 file contents

    support two representations of the last-good selection:

        - current format: a relative symbolic link identifying
          a history file within the same private directory
        - legacy format: a regular file containing the snapshot itself

    permit only a narrowly constrained symbolic link whose target
    matches our snapshot history filename pattern; reject absolute
    targets, directory traversal and unrelated filenames;

    do not follow the symbolic link through ordinary file opening;
    instead, extract its target name and independently open and
    validate that file relative to the same directory descriptor;

    validate private-file properties through read_private_at();
    structured snapshot content validation belongs to the caller;

    ownership of the parent directory descriptor remains with
    the caller; this function does not close it
    """
    # inspect the last-good directory entry without following a symbolic
    # link; this allows us to distinguish the link itself from the file
    # to which it refers
    info = os.stat(basename, dir_fd=parent, follow_symlinks=False)

    # determine whether the current last-good selection is represented
    # by a symbolic link rather than a legacy regular file
    if stat.S_ISLNK(info.st_mode):

        # require the symbolic link itself to belong to the effective user
        # and have exactly one hard link;
        # validate the link's target separately below
        if info.st_uid != os.geteuid() or info.st_nlink != 1:
            raise ValueError('unsafe latest link owner')

        # retrieve the pathname stored within the symbolic link;
        # readlink() returns the target name without opening or
        # resolving the referenced file
        target = os.readlink(basename, dir_fd=parent)

        # require the complete target name to match HISTORY_PATTERN;
        # the pattern permits only our timestamped history basenames,
        # excluding absolute paths, directory separators, parent-directory
        # traversal and unrelated filenames
        if not HISTORY_PATTERN.fullmatch(target):
            raise ValueError('unsafe latest link target')

        # independently open and validate the named history file
        # relative to the same private directory descriptor;
        # read_private_at() rejects further symbolic links and enforces
        # regular-file type, ownership, permissions, link count and size;
        # return both the selected history filename and its decoded text
        return target, read_private_at(parent, target)

    # legacy last-good selection: no intermediate history symlink;
    # read_private_at() requires the named object to be a private
    # regular file and rejects any other filesystem object type;
    # return None to distinguish this representation from a history file
    return None, read_private_at(parent, basename)

def snapshot_read(path):
    """retrieve and regenerate the selected last-good recipe snapshot

    Args:
        path: absolute pathname of the last-good snapshot, supplied
            as a string or a Path object; normally obtained from
            snapshot_path()

    Returns:
        str: validated and regenerated Bash configuration containing
            normalized protocol-2 snapshot metadata

    Raises:
        ValueError: unsafe selection, invalid private file,
            invalid snapshot metadata or content mismatch
        OSError: missing snapshot or other filesystem access failure
        UnicodeDecodeError: invalid UTF-8 file contents

    additional parsing and type errors may propagate from the
    underlying snapshot validation functions;

    support both a legacy regular last-good file and the current
    relative history symlink representation;

    validate the containing directory, retrieve the selected private
    file, validate its complete generated contents, and regenerate
    the configuration using the current snapshot format;

    normalization occurs in memory only; neither the selected
    snapshot file nor its history is rewritten by this function;

    release the parent directory descriptor when processing finishes;
    this function does not publish snapshots, prune history, execute
    Bash, launch applications or establish live-window authority
    """
    # extract the containing directory from the supplied pathname;
    # validate and open it through private_directory();
    # this function assumes responsibility for closing its descriptor
    parent = private_directory(Path(path).parent)

    try:
        # extract the final filename component and retrieve the selected
        # snapshot through latest_at();
        # latest_at() returns a two-element tuple containing the selected
        # history filename (or None) and the decoded file contents;
        # use _ for the filename because restoration needs only the text
        _, text = latest_at(parent, Path(path).name)

        # validate_snapshot() verifies the complete original text and
        # returns normalized protocol-2 structured recipe data;
        # snapshot_text() generates current-format Bash configuration
        # from that validated data;
        # return the regenerated configuration rather than the original
        # file contents, allowing legacy snapshots to be restored using
        # the current representation without modifying persistent storage
        return snapshot_text(validate_snapshot(text))

    finally:
        # release the parent directory descriptor on successful return
        # or when retrieval, validation or rendering raises an exception
        os.close(parent)

def history_names(parent):
    """enumerate recognized snapshot history in an open private directory

    Args:
        parent: open directory descriptor previously obtained from
            private_directory(); descriptor ownership remains with
            the caller

    Returns:
        list[str]: lexically sorted list of validated history basenames,
            normally ordered from oldest to newest

    Raises:
        ValueError: a recognized history entry is not a regular file
            owned by the effective user with exactly mode 0600
            and exactly one hard link
        OSError: directory listing or history entry inspection fails

    identify history members using HISTORY_PATTERN rather than treating
    every file in the private directory as managed snapshot history;

    ignore unrelated filenames, but reject an unsafe filesystem object
    whose name matches the history pattern; do not silently exclude
    such an object from the history inventory;

    the timestamp format used in history filenames permits lexical
    sorting to establish chronological filename order without examining
    filesystem creation or modification timestamps;

    validate filesystem metadata only; do not read snapshot contents,
    validate recipe data, resolve the last-good selection or remove files;

    the caller remains responsible for closing the directory descriptor
    and for coordinating any subsequent publication or pruning operations
    """
    # accumulate recognized history filenames in a new list
    result = []

    # list directory entries using the already opened directory descriptor;
    # listdir() returns names without their containing directory pathname;
    # the returned names have no guaranteed ordering
    for name in os.listdir(parent):

        # consider only names matching the complete snapshot history pattern;
        # unrelated files, the last-good selection, temporary files and
        # the writer lock are excluded from the history inventory
        if HISTORY_PATTERN.fullmatch(name):

            # inspect the recognized history entry relative to the open
            # directory descriptor without following symbolic links;
            # this allows a symbolic link using a history filename
            # to be detected and rejected rather than followed
            info = os.stat(name, dir_fd=parent, follow_symlinks=False)

            # require each recognized history member to be:
            #     a regular file, not a directory or symbolic link;
            #     owned by the effective user;
            #     exactly mode 0600 (owner-only read/write);
            #     associated with exactly one hard link;
            #
            # reject an unsafe recognized member rather than silently
            # omit it, which could produce an incomplete history inventory
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                    or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1):
                raise ValueError('unsafe history member')

            # retain the validated basename, not its complete pathname
            # or its filesystem metadata
            result.append(name)

    # sorted() creates a new list in ascending lexical order;
    # the fixed-width UTC timestamps in our history filenames cause
    # properly generated names to sort from oldest to newest;
    # the caller can use this ordering for timestamp generation
    # and history retention decisions
    return sorted(result)

# keep lock ownership, private history creation, atomic publication and
# cleanup together; failures before publication differ from warnings after it;
# consider smaller implementation units during the version 2 review
# pylint: disable-next=too-many-locals,too-many-branches,too-many-statements
def publish_snapshot(path, text, depth):
    """publish a private recipe snapshot and maintain its retained history

    Args:
        path: absolute pathname of the last-good snapshot selection,
            normally obtained from snapshot_path()
        text: complete generated snapshot configuration, already validated
            by the caller, including offline planner validation
        depth: requested number of recent history files to retain,
            previously validated by save_snapshot()

    Returns:
        dict: publication result containing:
            snapshot: basename of the newly published history file
            history_depth: requested history retention depth
            migrated_legacy: whether an existing legacy regular snapshot
                was copied into the history collection
            pruned: number of older history files successfully removed
            publication_warning: post-publication directory synchronization
                failed; history pruning was deliberately skipped
            pruning_warning: history maintenance or its final directory
                synchronization failed after publication

    Raises:
        ValueError: unsafe persistence object, invalid existing snapshot,
            dangling last-good selection or oversized snapshot payload
        OSError: required filesystem operation or lock acquisition failed;
            some filesystem failures after publication are instead
            reported through the returned warning fields

    coordinate cooperating snapshot writers using one exclusive,
    nonblocking advisory lock held throughout the transaction;

    preserve valid legacy snapshot contents in the history collection
    before replacing a legacy regular last-good file with a symlink;

    create new history files using strictly increasing UTC timestamps
    and random filename suffixes; use exclusive creation to prevent
    overwriting an existing history file;

    write and synchronize complete history files before atomically
    replacing the last-good selection with a relative symbolic link
    to the newly created history file;

    distinguish errors occurring before publication from durability
    and pruning problems occurring after publication;

    attempt to remove newly created transaction files if publication
    fails; never intentionally prune previous history before publication;

    after successful publication and directory synchronization, retain
    the requested number of newest history files and additionally protect
    the currently selected history file from pruning;

    this function manages persistent recipe storage only; it does not
    execute Bash, launch applications, reconcile the managed-window
    registry or establish authority over existing windows
    """
    # construct the temporary last-good symlink name;
    # use 16 random bytes represented as 32 hexadecimal characters
    pending = '.latest-' + os.urandom(16).hex()

    # validate and open the containing private directory;
    # subsequent filesystem operations use this directory descriptor
    # rather than repeatedly resolving complete pathnames
    parent = private_directory(Path(path).parent)

    # initialize transaction state before acquiring additional resources;
    # None indicates that no lock descriptor has yet been acquired
    lock = None

    # track history files successfully created by this invocation;
    # these names are eligible for cleanup if publication fails
    created = []


    # record whether the atomic last-good replacement has succeeded;
    # this state determines which cleanup operations are appropriate
    published = False
    pending_owned = False  # symlink creation has not succeeded

    try:
        # open or create the persistent snapshot writer lock file;
        # O_CREAT permits creation when the lock file does not exist;
        # O_RDWR requests read/write access;
        # O_NOFOLLOW rejects a symbolic link at the lock filename;
        # O_NONBLOCK avoids blocking on an unexpected FIFO;
        # request mode 0600 for a newly created lock file, subject to umask
        lock = os.open(
            '.snapshot.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK,
            0o600, dir_fd=parent,
        )

        # inspect the actual opened lock object through its descriptor
        info = os.fstat(lock)

        # require the lock to be a regular file owned by the effective
        # user, with exactly one hard link and exact mode 0600;
        # reject an unsafe existing lock rather than repairing it
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o600):
            raise ValueError('unsafe snapshot lock')

        # acquire an exclusive advisory lock for the entire transaction;
        # LOCK_EX excludes other cooperating snapshot writers;
        # LOCK_NB requests immediate failure if the lock is already held,
        # rather than waiting indefinitely for another writer;
        # closing the lock descriptor normally releases the lock
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)

        # obtain the validated, lexically sorted history inventory;
        # properly generated timestamps sort from oldest to newest
        names = history_names(parent)

        # inspect the existing last-good selection before creating
        # replacement history files;
        # active identifies an existing history target, or None for
        # a legacy regular last-good file;
        # old_text contains the selected snapshot's original text
        try:
            active, old_text = latest_at(parent, Path(path).name)

            # validate the entire existing snapshot before accepting it
            # as legitimate last-good content;
            # the normalized return value is not needed here because
            # legacy migration must preserve the original file bytes
            validate_snapshot(old_text)

        except FileNotFoundError as exc:
            # distinguish a genuinely absent last-good selection from
            # an existing selection referring to a missing history file;
            # the original exception alone does not distinguish them
            try:
                os.stat(Path(path).name, dir_fd=parent, follow_symlinks=False)

            except FileNotFoundError:
                # no existing last-good selection; this is a legitimate
                # first publication, requiring no legacy migration
                active, old_text = None, None

            else:
                # the selection exists but retrieval failed because its
                # referenced file was absent; reject the dangling selection
                #
                # preserve the missing target as the cause for developer
                # diagnostics; the executable entry point still reports
                # only a redacted error
                raise ValueError('dangling latest selection') from exc

        # extract the timestamp from the newest recognized history name;
        # names[-1] selects the last element of the sorted history list;
        # split('-')[1] selects the timestamp between the filename prefix
        # and random suffix;
        # use an empty string when no previous history exists
        #
        # generate strictly increasing timestamps even when successive
        # saves receive identical nanosecond timestamps or the wall clock
        # moves backwards; randomness and O_EXCL protect against collisions
        last_stamp = names[-1].split('-')[1] if names else ''

        def create(body):
            """create and synchronize one private snapshot history file

            Args:
                body: complete snapshot text to write to the history file

            Returns:
                str: basename of the newly created history file

            use the surrounding publication transaction's directory
            descriptor, created-file inventory and last timestamp;

            exclusively create a new file rather than overwrite an
            existing history member;

            record the filename for possible transaction cleanup;
            update the last timestamp after successful file writing,
            flushing and synchronization
            """
            # nonlocal allows this nested function to update last_stamp
            # in the enclosing publish_snapshot() function;
            # without nonlocal, assignment would create a separate
            # local variable within create()
            nonlocal last_stamp

            # obtain the current wall-clock time as an integer number
            # of nanoseconds since the Unix epoch
            ns = time.time_ns()

            # when previous history exists, ensure the next filename's
            # timestamp is strictly greater than the previous timestamp
            if last_stamp:

                # extract and parse the whole-second portion of the
                # previous timestamp;
                # [:15] retains YYYYMMDDTHHMMSS, excluding the decimal
                # point, nanosecond fraction and UTC designation;
                # explicitly associate the parsed datetime with UTC
                sec = datetime.datetime.strptime(
                    last_stamp[:15], '%Y%m%dT%H%M%S'
                ).replace(tzinfo=datetime.timezone.utc)

                # reconstruct the previous timestamp in nanoseconds:
                #     whole epoch seconds * 1,000,000,000
                #     + the nine-digit nanosecond fraction
                #
                # [16:25] extracts the fraction following the decimal point;
                # add one nanosecond to establish the minimum next timestamp;
                # max() selects whichever is greater:
                #     the actual current wall-clock timestamp
                #     the previous timestamp plus one nanosecond
                ns = max(ns, int(sec.timestamp()) * 1_000_000_000 + int(last_stamp[16:25]) + 1)

            # convert the integer nanosecond timestamp into our fixed-width
            # UTC filename representation;
            #
            # // performs integer division to obtain whole epoch seconds;
            # fromtimestamp() converts those seconds into a UTC datetime;
            # strftime() produces YYYYMMDDTHHMMSS;
            #
            # % obtains the remaining fractional nanoseconds;
            # :09d formats the fraction as exactly nine decimal digits
            # with leading zeros where necessary;
            # append Z to designate UTC
            stamp = (datetime.datetime.fromtimestamp(
                ns // 1_000_000_000, datetime.timezone.utc
            ).strftime('%Y%m%dT%H%M%S') + f'.{ns % 1_000_000_000:09d}Z')

            # construct a history filename matching HISTORY_PATTERN;
            # append a random 128-bit suffix to reduce collision risk
            name = 'snapshot-' + stamp + '-' + os.urandom(16).hex() + '.conf'

            # encode the complete snapshot as UTF-8 bytes and enforce
            # the private-file payload size limit before creating the file
            raw = body.encode('utf-8')
            if len(raw) > BYTE_LIMIT:
                raise ValueError('snapshot too large')

            # exclusively create a new private regular history file;
            # O_EXCL combined with O_CREAT rejects an existing filename
            # instead of overwriting its contents;
            # O_WRONLY requests write-only access;
            # O_NOFOLLOW prevents following a symbolic link
            fd = os.open(
                name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
                0o600, dir_fd=parent,
            )

            # record ownership of the newly created history entry;
            # do this before writing so a partially written file can
            # also be removed if the transaction subsequently fails

            # wrap the descriptor in a binary Python file object;
            # write the encoded contents, flush Python's output buffer
            # and synchronize the file before making it the selected
            # last-good snapshot;
            # closefd=False retains descriptor ownership in create();
            # release it even if wrapping fails
            try:
                created.append(name)
                with os.fdopen(fd, 'wb', closefd=False) as out:
                    out.write(raw)
                    out.flush()
                    os.fsync(out.fileno())
            finally:
                # release the descriptor even if file-object construction fails
                os.close(fd)

            # remember the successfully created file's timestamp;
            # another create() call within this same transaction must
            # also receive a strictly greater timestamp
            last_stamp = stamp

            # return the relative history basename, not an absolute path
            return name

        # legacy migration is required only when existing snapshot text
        # was retrieved from a regular last-good file rather than a
        # history symlink
        migrated = old_text is not None and active is None

        if migrated:
            # preserve the original validated legacy snapshot bytes
            # in a separate history file before replacing its original
            # last-good directory entry
            create(old_text)

        # create and synchronize the new snapshot history file;
        # when migrating legacy content, create() ensures this new file
        # receives a later timestamp than the migrated history file
        newest = create(text)

        # create a temporary relative symbolic link to the new history file;
        # both the temporary link and its target reside in the same
        # validated private directory;
        # the existing last-good selection is not yet replaced
        os.symlink(newest, pending, dir_fd=parent)
        pending_owned = True

        # synchronize the containing directory before publication;
        # request persistence of the newly created history entries
        # and temporary symlink before exposing the new selection
        os.fsync(parent)

        # publication commit point:
        # atomically replace the last-good directory entry with the
        # prepared temporary symlink;
        # this also replaces a legacy regular last-good file when migrating;
        # source and destination are relative to the same directory
        os.replace(pending, Path(path).name, src_dir_fd=parent, dst_dir_fd=parent)

        # the last-good selection has now changed successfully;
        # do not remove the newly published history file during cleanup,
        # even if a subsequent synchronization or pruning operation fails
        published = True

        # initialize the publication result;
        # subsequent operations update the warning fields and pruning count
        result = {
            'snapshot': newest,
            'history_depth': depth,
            'migrated_legacy': migrated,
            'pruned': 0,
            'publication_warning': False,
            'pruning_warning': False,
        }

        # synchronize the directory after the atomic selection replacement;
        # this is distinct from the earlier synchronization performed
        # before publication
        try:
            os.fsync(parent)

        except OSError:
            # publication has already occurred, but its durability
            # cannot be confirmed;
            # report a publication warning rather than treating the
            # successful replacement as though it never happened;
            # do not prune any history while the durability of the new
            # last-good selection is uncertain
            result['publication_warning'] = True
            return result

        # publication and its directory synchronization succeeded;
        # history pruning may now proceed as a separate maintenance phase
        try:
            # obtain a fresh validated history inventory containing
            # the newly published snapshot and any migrated legacy file
            names = history_names(parent)

            # retrieve the currently selected history filename;
            # discard its text using the conventional unused variable _;
            # protect the actual selected file from history pruning
            current, _ = latest_at(parent, Path(path).name)

            # names[-depth:] selects the requested number of newest
            # history filenames from the sorted list;
            # convert those names into a set for membership testing;
            # union that set with the current selection so the selected
            # file remains protected even if outside the retention slice
            keep = set(names[-depth:]) | {current}

            # remove only recognized history members outside the keep set;
            # increment the pruning count only after successful removal
            for name in names:
                if name not in keep:
                    os.unlink(name, dir_fd=parent)
                    result['pruned'] += 1

            # request persistence of the history directory-entry removals
            os.fsync(parent)

        except (OSError, ValueError):
            # history inventory, selection inspection, file removal or
            # directory synchronization failed after publication;
            # retain the successful publication result while reporting
            # the maintenance problem;
            # any removals already completed are not rolled back
            result['pruning_warning'] = True

        # return the publication result, including any pruning warning
        # and the number of history files successfully removed
        return result

    finally:
        # perform transaction cleanup regardless of successful return
        # or an exception within the protected transaction block
        try:
            # remove the temporary symlink only if this invocation
            # created it and the atomic replacement did not consume it
            if pending_owned and not published:
                try:
                    os.unlink(pending, dir_fd=parent)
                except OSError:
                    # suppress temporary-entry cleanup errors so they do not
                    # mask the original transaction outcome
                    pass

            # if publication never occurred, the files created by this
            # transaction are not part of a successfully published save;
            # attempt to remove only the history names recorded in created;
            # do not prune previously existing history during rollback
            if not published:
                for name in created:
                    try:
                        os.unlink(name, dir_fd=parent)
                    except OSError:
                        # an inaccessible orphan is not permission
                        # to prune prior history;
                        # continue attempting cleanup of other created files
                        pass

        finally:
            # release the writer lock by closing its descriptor if acquired;
            # do not unlink the persistent lock filename
            try:
                if lock is not None:
                    os.close(lock)
            finally:

                # release the containing directory descriptor after the
                # transaction cleanup and lock release
                os.close(parent)

def save_snapshot(text, cli, path=None, depth=10):
    """validate a proposed recipe snapshot and publish it as last-good

    Args:
        text: complete proposed snapshot configuration, including
            its embedded structured JSON metadata
        cli: pathname of the joetoo-kwin Bash CLI used to perform
            offline planner validation
        path: optional absolute pathname of the last-good selection;
            use snapshot_path() when no explicit pathname is supplied
        depth: requested history retention depth, defaulting to 10;
            require an exact built-in integer between 1 and 1000

    Returns:
        dict: publication result returned by publish_snapshot(),
            including the selected history filename, migration status,
            pruning count and any publication or pruning warnings

    Raises:
        ValueError: invalid retention depth, invalid snapshot content,
            unsuccessful offline plan validation or publication rejection
        OSError: temporary-file, subprocess or persistence operation fails
        subprocess.TimeoutExpired: offline planner exceeds its timeout

    validate the complete supplied snapshot and normalize its structured
    recipe data before regenerating current-format configuration;

    write the regenerated configuration to a temporary private file
    and submit that file to the existing joetoo-kwin offline planner;

    require successful planner completion before attempting publication;
    do not replace the existing last-good selection merely because the
    proposed snapshot satisfies the Python serialization rules;

    suppress planner output to avoid exposing potentially sensitive
    target or configuration details through persistence diagnostics;

    delegate writer coordination, history creation, atomic publication
    and history retention to publish_snapshot();

    remove the temporary validation file before publication; a cleanup
    failure must not turn an already published save into an error;
    preserve an earlier validation failure if cleanup also fails;
    this function does not launch applications or establish authority
    over existing managed windows
    """
    # use the supplied destination pathname when truthy;
    # otherwise obtain the conventional persistent last-good pathname;
    # Python's or operator returns one of its operands, not necessarily
    # a Boolean value
    path = path or snapshot_path()

    # validate the requested history retention depth before acquiring
    # filesystem resources or performing snapshot validation;
    # require an exact built-in integer, rejecting bool, strings,
    # floating-point values and other subclasses of int;
    # permit between 1 and 1000 retained history files
    if not is_exact_int(depth) or not 1 <= depth <= 1000:
        raise ValueError('snapshot_history_depth must be 1..1000')

    # validate the embedded structured metadata and require exact
    # agreement between the supplied text and our snapshot generator;
    # normalize either supported snapshot protocol to protocol 2
    data = validate_snapshot(text)

    # regenerate current-format configuration from the validated data;
    # use this generated text for both offline planner validation
    # and subsequent publication rather than reuse the supplied text
    generated = snapshot_text(data)

    # create missing parent directories where necessary and validate
    # the containing private directory's ownership and permissions;
    # private_directory() returns an open directory descriptor
    directory = private_directory(Path(path).parent)

    # release the directory descriptor because mkstemp() below
    # receives a directory pathname rather than a directory descriptor;
    # this preliminary validation does not retain a descriptor-relative
    # connection to the directory during temporary-file creation
    os.close(directory)

    # securely create a uniquely named temporary configuration file;
    # mkstemp() uses exclusive creation and owner-only access;
    # place the file in the previously validated private directory;
    # return both an open file descriptor and the temporary pathname;
    # the caller is responsible for closing the descriptor and removing
    # the temporary file
    planner_ok = False
    fd, temporary = tempfile.mkstemp(prefix='.validate-', suffix='.conf', dir=Path(path).parent)

    try:
        # wrap the existing file descriptor in a Python text-mode
        # file object and write the regenerated snapshot configuration;
        # the context manager flushes buffered output before the planner
        # opens the file; closefd=False retains descriptor ownership here
        try:
            with os.fdopen(fd, 'w', closefd=False) as out:
                out.write(generated)
        finally:
            # release the descriptor even if file-object construction fails
            os.close(fd)

        # execute the existing joetoo-kwin Bash CLI in offline check mode;
        #
        # command arguments:
        #     bash       execute the Bash interpreter
        #     cli        pathname of the joetoo-kwin script
        #     -c         perform offline configuration/plan checking
        #     -f         select an explicit configuration file
        #     temporary  pathname of the generated validation file
        #
        # pass arguments as a list rather than construct a shell command
        # string; subprocess.run() does not require shell=True;
        #
        # discard both standard output and standard error to avoid
        # exposing planner diagnostics containing sensitive details;
        #
        # the validated timeout setting is a decimal string expressed
        # in milliseconds; int() converts it to a numerical value,
        # and division by 1000 converts milliseconds to seconds;
        # subprocess.run() raises TimeoutExpired if the timeout expires;
        #
        # check=False retains our explicit return-code interpretation
        # below instead of automatically raising CalledProcessError
        result = subprocess.run(
            ['bash', str(cli), '-c', '-f', temporary],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=int(data['settings']['snapshot_validation_timeout_ms']) / 1000,
            check=False,
        )

        # a zero subprocess return code indicates successful completion;
        # any nonzero return code rejects the proposed snapshot;
        # report a fixed diagnostic without including planner output
        if result.returncode:
            raise ValueError('snapshot failed offline plan validation')

        planner_ok = True

    finally:
        # remove the validation file before changing last-good; an already
        # absent file needs no cleanup, and a secondary cleanup failure
        # must not mask the original planner or preparation failure
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        except OSError:
            if planner_ok:
                raise

    # both validation stages and temporary-file cleanup have succeeded;
    # delegate publication and return its result without later cleanup
    # that could obscure an already committed save
    return publish_snapshot(path, generated, depth)

def main():
    """dispatch the persistence helper's command-line operations

    this function provides the interface through which the Bash
    joetoo-kwin scripts invoke the Python persistence infrastructure;

    supported command-line operations:

        --setting-names
            print the ordered, space-separated settings allowlist

        --intent DESKTOP SLOT PROGRAM MODE TARGET LAYER FRAME
            combine the original launch recipe supplied through
            command-line arguments with NUL-delimited effective
            setting name/value pairs supplied through standard input;
            print validated JSON recipe metadata, or JSON null when
            the recipe is outside the permitted snapshot export subset;
            FRAME must be supplied but may be an empty string

        --save CLI [DEPTH]
            read proposed snapshot text from standard input;
            validate its contents, regenerate current-format text,
            perform offline planner validation and publish the snapshot;
            print the publication result as JSON;
            default history retention depth is 10

        --restore
            retrieve the selected last-good snapshot, validate its
            contents and print regenerated current-format configuration

    Returns:
        None: results are communicated through standard output

    unsupported invocations and other unhandled failures propagate
    to the executable entry point below;

    the entry point reports a fixed redacted diagnostic on standard
    error and exits with status 2 rather than expose potentially
    sensitive exception details
    """
    # sys.argv contains the executable/script name at index 0,
    # followed by the arguments supplied by the calling process;
    # [1:] selects all arguments except the script name;
    # require exactly the --setting-names argument
    if sys.argv[1:] == ['--setting-names']:

        # join the ordered setting names using a single space separator;
        # print() appends a newline;
        # the Bash caller can use this inventory to collect the
        # effective values required for complete restore metadata
        print(' '.join(SETTING_NAMES))

    # require the script name, the --intent operation and exactly
    # seven additional arguments representing the original recipe
    elif len(sys.argv) == 9 and sys.argv[1] == '--intent':

        # read effective setting names and values from standard input;
        # stdin.buffer provides binary rather than text-mode access;
        # read at most BYTE_LIMIT + 1 bytes and decode them as UTF-8
        # using the default encoding of bytes.decode();
        #
        # split the decoded string at NUL characters (\0);
        # the Bash caller supplies alternating setting names and values,
        # each terminated by a NUL character;
        # this preserves empty setting values without relying on spaces
        # or newline characters as field separators
        parts = sys.stdin.buffer.read(BYTE_LIMIT + 1).decode().split('\0')

        # a correctly terminated input stream produces an empty final
        # element after splitting at its last NUL character;
        #
        # require exactly two elements per permitted setting
        # (one name and one value), plus that final empty element;
        # reject incomplete or incorrectly framed input
        if parts[-1] != '' or len(parts) != 2 * len(SETTING_NAMES) + 1:
            raise ValueError('invalid settings input')

        # construct the original recipe metadata dictionary;
        #
        # zip() pairs the six recipe field names with their corresponding
        # command-line argument values;
        # int() converts the desktop and slot arguments from strings
        # into integers for subsequent reservation validation;
        # *sys.argv[4:8] unpacks the remaining four recipe arguments
        # into the surrounding list;
        #
        # construct the nested settings dictionary using extended slices:
        # parts[0:-1:2] selects alternating setting names;
        # parts[1:-1:2] selects their corresponding values;
        # exclude the final empty element produced by the trailing NUL;
        # zip() pairs each selected name with its corresponding value
        metadata = dict(
            zip(('desktop', 'slot', 'program', 'mode', 'target', 'layer'),
                [int(sys.argv[2]), int(sys.argv[3]), *sys.argv[4:8]]),
            settings=dict(zip(parts[0:-1:2], parts[1:-1:2])),
        )

        # the final command-line argument contains the original explicit
        # frame override, or an empty string when no override was supplied;
        # include the optional metadata key only for a nonempty value
        if sys.argv[8]:
            metadata['frame_override'] = sys.argv[8]

        try:
            # validate the complete original recipe and effective settings;
            # intent() returns an independent copy of accepted metadata
            validated = intent(metadata)

        except ValueError:
            # a valid launch recipe or configuration may nevertheless
            # fall outside the restricted snapshot export subset;
            #
            # preserve compatibility with those existing launch recipes;
            # lack of exportable metadata does not itself prohibit launch,
            # but a subsequent -S operation must refuse to export an
            # incomplete or unsupported restore recipe
            validated = None

        # serialize the validation result as JSON;
        # accepted metadata becomes a JSON object;
        # Python None becomes JSON null, explicitly indicating that
        # no exportable restore metadata was produced;
        # this is a normal result, not an unsuccessful process exit
        print(json.dumps(validated))

    # accept --save with the CLI pathname and an optional history depth
    elif len(sys.argv) in (3, 4) and sys.argv[1] == '--save':

        # convert an explicitly supplied retention depth into an integer;
        # otherwise use the default depth of 10;
        # save_snapshot() subsequently enforces the permitted range
        depth = int(sys.argv[3]) if len(sys.argv) == 4 else 10

        # read the proposed snapshot configuration from standard input;
        # unlike stdin.buffer above, stdin.read() returns decoded text,
        # so this read limit is expressed in characters rather than bytes;
        #
        # pass the supplied CLI pathname to save_snapshot() for offline
        # planner validation before publication;
        # serialize the returned publication result as JSON for the
        # calling Bash script, including any publication/pruning warnings
        print(json.dumps(save_snapshot(sys.stdin.read(BYTE_LIMIT + 1), sys.argv[2], depth=depth)))

    # require exactly the --restore argument
    elif sys.argv[1:] == ['--restore']:

        # locate, retrieve and validate the selected last-good snapshot;
        # snapshot_read() regenerates current-format configuration;
        # stdout.write() preserves the generated text exactly without
        # adding the extra newline that print() would normally append
        sys.stdout.write(snapshot_read(snapshot_path()))

    else:
        # reject unsupported operations and incorrect argument counts
        raise ValueError('unsupported persistence operation')

# Python sets __name__ to '__main__' when this file is executed directly;
# when imported by another Python module, __name__ identifies the module
# instead, so importing our persistence functions does not invoke the
# command-line dispatcher
if __name__ == '__main__':
    try:
        # dispatch the operation requested by the calling process;
        # normal completion permits the interpreter to exit successfully
        main()

    # preserve the final CLI error-redaction boundary;
    # catch ordinary application exceptions here so unexpected filesystem,
    # parser or subprocess failures do not expose raw exception details;
    #
    # this broad exception handler is deliberately restricted to the
    # executable boundary; imported functions retain their normal
    # exception propagation behavior for their Python callers;
    #
    # Exception does not include all BaseException subclasses,
    # such as KeyboardInterrupt and SystemExit
    # pylint: disable-next=broad-exception-caught
    except Exception:
        # report a fixed diagnostic without displaying the exception,
        # traceback, recipe target or potentially sensitive file contents;
        # send diagnostics to stderr rather than contaminate the JSON
        # or generated configuration expected on stdout
        print(
            'joetoo-kwin: invalid or unavailable private snapshot/intent (details redacted)',
            file=sys.stderr,
        )

        # terminate the executable with nonzero status so the calling
        # Bash script can distinguish failure from successful completion
        sys.exit(2)
