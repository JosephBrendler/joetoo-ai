#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise reviewed caller fragments with synthetic actions in disposable Bash shells.

Run with the root of the trusted joetoo-upstream source tree as the only argument.
The application callers use Bash. The library's portable shell suite runs separately.
"""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

PROJECT = Path(__file__).resolve().parents[1]

# Whole-file pins protect line ranges reviewed against upstream eb473e73.
# Keep these independent of locally regenerated header checksums.
# Review the fragments again before changing any pin or line range.
SOURCES = {
    "jb-mksys": (
        "dev-build/joetoobuild-tools/jb-mksys",
        "21b57d4e8fa2411693c30b0eac5a25323f44add540f66a6c5569e3ef1af10ec2",
    ),
    "init": (
        "dev-util/mkinitramfs/init",
        "7d9632768050f6d8f975b4b66b83514c45d8e28da074101a553853bc94ca5942",
    ),
    "tmux": (
        "dev-util/joetoolkit/joetoolkit/tmux-workflow",
        "f41b807772a028c27e18e5eeeeb363ad6ce1a0e40e2dcaede8235ed0723c000a",
    ),
    "kwin": (
        "dev-util/joetoo-kwin/joetoo-kwin",
        "66e465b6afefafc10e979c115aa8c072f2689a14a6bee46aafbfe13324f6ec4a",
    ),
    "tar": (
        "dev-util/joetoolkit/devtools/tarup",
        "adcc7018bbcbffdf84e9ddba274c5e99cd8e0d8fde9fac40fd5cf38e7d049af8",
    ),
    "ku": (
        "sys-kernel/kernelupdate/kernelupdate",
        "8ce1ec89ed612373d0b9ddbcc9484421b569e365a1cead41f426cf79b9c2b3df",
    ),
    "header": (
        "dev-util/script_header_joetoo/script_header_joetoo",
        "ca28cd6be750e64b2abbf7f869c435b653b24547993822401bd8db5650d83743",
    ),
    "cb": (
        "dev-sbc/crossbuild-tools/mkenv-files/common/usr/sbin/script_header_joetoo",
        "8a6b07c8dc7ba65e0824cba67e7114ec9cf74b04158662085282ba535a872f78",
    ),
    "cbimg": (
        "dev-sbc/crossbuild-tools/mkimg-files/common/usr/sbin/script_header_joetoo",
        "8a6b07c8dc7ba65e0824cba67e7114ec9cf74b04158662085282ba535a872f78",
    ),
    "jb": (
        "dev-build/joetoobuild-tools/content_for_mkenv_generic_amd64/usr/sbin/script_header_joetoo",
        "f423e0b7f5c10dd7867cf283afb503747d087dee12c5fe2238a44ed14998b6b4",
    ),
}


def read_sources(root):
    """Verify every file before selecting any shell text for execution."""
    result = {}
    for name, (relative, expected) in SOURCES.items():
        path = root / relative
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise SystemExit(f"STOP upstream source changed: {path}")
        result[name] = data.decode().splitlines(keepends=True)
    return result


# Only the project definitions and stubs are sourced. Drop external command
# lookup before running any consumer fragment. Each test gets fresh globals.
SETUP = r"""
. "$1/aar.sh" || exit 90
. "$1/tests/stubs.sh" || exit 91
reset_stubs
PN=test session=test debug=7 info=6
isint() { [[ $1 =~ ^[0-9]+$ ]]; }
die() { echo "die $*"; exit 77; }
"""


def check(label, body, expected=0, output=""):
    """Compare both the branch taken and the exit status, including early exits."""
    bash = shutil.which("bash")
    if not bash:
        raise SystemExit("Bash required for consumer tests")
    with tempfile.TemporaryDirectory() as work:
        proc = subprocess.run(
            [str(Path(bash).absolute()), "--noprofile", "--norc", "-c",
             SETUP + "\n" + body, "fixture", str(PROJECT)],
            cwd=work, env={"PATH": "/dev/null", "LC_ALL": "C"},
            capture_output=True, timeout=5, check=False,
        )
    actual = (proc.returncode, proc.stdout.decode(), proc.stderr.decode())
    if actual != (expected, output, ""):
        raise SystemExit(f"FAIL {label} expected {(expected, output)!r}, got {actual!r}")
    print(f"PASS {label} exit={expected}")


def tmux_tests(lines, header):
    """A decoder returning its mask can end an errexit shell before die runs."""
    # The short three-argument diagnostics need no delivery fault.
    # Replace the stub that expects four arguments under nounset.
    # Begin after the attach command. Invoke the body as a bare function,
    # since wrapping it in an if would suppress errexit inside the function.
    body = "attach() {\n" + "".join(lines[180:201]) + "}\nattach\n"
    call = 'decode_right_status "$_hr_result"'
    if body.count(call) != 2:
        raise SystemExit("Unexpected tmux decoder sites")
    guarded = body.replace(call, '{ ' + call + ' || :; }')
    strict = "j_msg() { return 0; }\nset -euo pipefail\n"
    check("attach success", strict + "_a_result=0\n" + body)
    check("attach failure", strict + "_a_result=37\n" + body, 77,
          "die failed to attach to [test]; tmux exited with status [37]\n")
    for action, mask, message in (
        (0, 128, "failure(s) as stated, after attaching to [test]; status [128]"),
        (37, 129, "failed to attach to [test]; tmux exited with status [37]"),
    ):
        setup = strict + f"_a_result={action} TEST_TEXT_RC=42\n"
        check(f"known early exit {mask}", setup + body, mask)
        check(f"guarded decoder {mask}", setup + guarded, 77, f"die {message}\n")
    # The published decoder independently returns a nonzero input unchanged.
    check("published decoder", "".join(header[4148:4189]) +
          "set -e\ndecode_right_status 128\necho unreachable", 128)


# Replace every state-changing operation. stdout records transitions and
# stderr must stay empty. A second stop, archive or start changes the trace.
RESET = r"""
checkpoint=x digest=x archive_dir=x cli_timeout_kill_grace=1
reset_service_timeout=1 reset_ready_query_timeout=1
bus=x path=x iface=x max_attempts=1 sleep_wait=0
archive_rc=0 reporting_failed='' READY='' stopped=''
reset_broker_stopped() { [[ $stopped ]]; }
timeout() {
    case $4 in
        rc-service)
            echo "$7"
            stage=$7
            [[ $stage != "$fail" ]] || return 37
            stopped=1 ;;
        qdbus6) echo simulated ;;
        *) exit 92 ;;
    esac
}
archive_obsolete_checkpoint() {
    echo archive
    stage=archive
    [[ $fail != archive ]] || return 37
    return 0
}
jq() { [[ $fail != ready ]]; }
emit() {
    echo "report $stage"
    [[ $fault != "$stage" ]] || return 42
    return 0
}
"""


def kwin_tests(lines):
    """Compare action precedence and the reset path after the confirmation gate."""
    helper = "".join(lines[631:652])
    for action, fault, result in ((0, 0, 0), (0, 42, 1), (37, 0, 37), (37, 42, 37)):
        check(f"KWin helper action={action} emit={fault}",
              helper + f"TEST_TEXT_RC={fault}\nreport_action {action} 5", result)

    # In a guarded call the helper preserves the original nonzero status.
    # Establish the separate risk if a future caller enables bare errexit.
    check("KWin hypothetical bare errexit", helper +
          "set -e\nTEST_TEXT_RC=42\nreport_action 37 5", 129)
    check("KWin conditional errexit", helper +
          "set -e\nTEST_TEXT_RC=42\nreport_action 37 5 || exit $?\n", 37)

    # The readiness query runs in a subshell. Label its subsequent report
    # in the parent without altering the readiness condition or return gates.
    body = "".join(lines[2260:2326]) + "    stage=ready\n" + "".join(lines[2326:2342])
    reset = "reset() (\n" + body + ")\nreset"
    stop = "stop\nreport stop\n"
    restart = stop + "archive\nreport archive\nstart\nreport start\n"
    full = restart + "report ready\n"
    check("reset clean", RESET + reset, 0, full)
    for stage in ("stop", "archive", "start", "ready"):
        check(f"reset reporting fault at {stage}", RESET + f"fault={stage}\n" + reset, 2, full)
    # Simulate an unexpected writer returning while archival fails.
    writer = "reset_broker_stopped() { [[ $stopped && $stage != archive ]]; }\n"
    check("archive failure with writer", RESET + writer + "fail=archive\n" + reset,
          2, stop + "archive\nreport archive\n")
    for stage, trace in (("stop", stop), ("archive", restart),
                         ("start", restart), ("ready", full)):
        check(f"reset action failure at {stage}", RESET + f"fail={stage}\n" + reset, 2, trace)


def legacy_tests(src):
    """Isolate the effect of a text fault with the same successful indicator."""
    old = "".join(src["header"][4104:4135])
    # An earlier successful action supplied status zero. A text fault
    # alone trips the candidate's legacy OR gates. No file is created.
    setup = "result=0 TEST_TEXT_RC=42 cmd_seq_file=x _ics_FLAGGED=''\n"
    tar = "load() {\n" + "".join(src["tar"][328:331]) + "load\n"
    flag = "true\n" + src["ku"][286] + 'echo "flag=$_ics_FLAGGED"\n'
    boot = "true\n" + src["init"][29]
    for name, implementation, changed in (("published", old, False), ("candidate", "", True)):
        base = implementation + setup
        check(name + " tarup", base + tar, int(changed))
        check(name + " kernelupdate", base + flag, output="flag=0\n" if changed else "flag=\n")
        check(name + " init", base + boot, 77 if changed else 0,
              "die failed to source /BUILD\n" if changed else "")
    check("saved final action", setup + "".join(src["ku"][1385:1387]))
    # Reject only the cursor write. A failed carriage return would also
    # set bit 5 and would conceal a broken CUF implementation.
    write = r"""
CSI=x QUIET=''
printf() {
    case $1 in
        %b) return 42 ;;
        %s) builtin printf "%s" "$2" ;;
        *) return 0 ;;
    esac
}
"""
    # Header 1.0.17 retains the CUF repair from 1.0.16. Earlier behavior remains
    # recorded in the Step 7D evidence, not as a current expectation.
    function = "".join(src["header"][1336:1348])
    check("published CUF", function + write + "CUF 12", 42)
    for action in (0, 37):
        check(f"published CUF in candidate action={action}",
              function + write + f"handle_result {action}", 32 + int(bool(action)))


def embedded_tests(src):
    """Compare the wrappers alone with an identical failing right margin."""
    # A saved zero can hide a failed copy before AAR even sees a status.
    # Observe the argument supplied to the reporter without touching a root.
    copy = "".join(src["jb-mksys"][608:626])
    setup = """
separator() { :; }
rsync_verbosity_flags() { :; }
rsync() { echo copy; return 37; }
handle_result() { echo "reported $1"; return "$1"; }
"""
    run = "install_files_from_source mock\n"
    check("known stale copy status", setup + copy + run, 0, "copy\nreported 0\n")
    fixed = copy.replace('"$DESTROOT/"\n', '"$DESTROOT/" || result=$?\n')
    check("immediate capture", setup + fixed + run, 1, "copy\nreported 37\n")

    # Crossbuild prints its own text and ignores right_status on success.
    # The build-tools copy reads the global rs_ret after calling right_status.
    # Use an explicit return as well as the global, as the real child does.
    fault = """
right_status() { rs_ret=32; return 32; }
handle_result 0 verified failed 5
"""
    for key in ("cb", "cbimg"):
        check(key + " ignores position fault", "".join(src[key][1616:1631]) + fault,
              output=" (verified)")
    check("build tools propagates position fault", "".join(src["jb"][4580:4611]) + fault, 32)
    check("candidate propagates position fault", fault, 32)


def main():
    """Keep these source-dependent Bash checks independent of the POSIX runner."""
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -B tests/consumers.py UPSTREAM_ROOT")
    sources = read_sources(Path(sys.argv[1]))
    print(f"PASS {len(sources)} upstream SHA-256 checks")
    tmux_tests(sources["tmux"], sources["header"])
    kwin_tests(sources["kwin"])
    legacy_tests(sources)
    embedded_tests(sources)
    print("PASS Step 7D focused consumer checks")


if __name__ == "__main__":
    main()
