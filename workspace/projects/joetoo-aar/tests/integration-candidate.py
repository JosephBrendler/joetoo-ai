#!/usr/bin/env python3
# pylint: disable=invalid-name
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run isolated smoke checks on a trusted integrated header. No standalone overlay."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / "integration"
HEADER = "script_header_joetoo"
FILES = ["joetoo_cli_example", HEADER, HEADER + "_compat", HEADER + "_registries",
         HEADER + "_uiassets", HEADER + "_unicode"]
SHELLS = {
    "sh": ["sh"], "bash": ["bash", "--posix"], "busybox": ["busybox", "ash"],
    "dash": ["dash"], "ksh": ["ksh"], "mksh": ["mksh"], "yash": ["yash"],
    "zsh": ["zsh", "--emulate", "sh", "-f"],
}

# Source only the integrated definitions in a fresh shell. Keep the real AAR
# functions and replace display and logging sinks before injecting failures.
PROBE = r"""
fail() { printf 'FAIL %s\n' "$*" >&2; exit 1; }
sudo() { fail 'unexpected sudo'; }
LOGGING='' DEBUG='' QUIET=0 INTERACTIVE='' COLUMNS=80
. "$JOETOO_HEADER_DIR/script_header_joetoo" || fail load
for name in j_aar handle_result right_status decode_right_status run_sequence; do
    command -v "$name" >/dev/null || fail "$name missing"
done
esc=$(printf '\033')
[ "$(RGB_FG 255 165 0)" = "${esc}[38;2;255;165;0m" ] || fail foreground
[ "$(RGB_BG 0 0 100)" = "${esc}[48;2;0;0;100m" ] || fail background
[ "$(B_RGB_FG 1 2 3)" = "${esc}[38;2;1;2;3;1m" ] || fail bold
separator() { :; }
j_msg() { :; }
termwidth() { printf '80\n'; }
CUF() { :; }
emit() { return "$sink_rc"; }
LOGGING='' DEBUG='' QUIET=0 INTERACTIVE='' UNICODE_DISABLE=0
verbosity=7 loglevel=7 logFile=$HOME/log sink_rc=0
: > "$logFile" || fail log

# Exercise refusal through the confirmation helper alone. Never call wipe_device.
yn_prompt() { answer=n; }
INTERACTIVE=0
reply=0
maybe_format_warning mock >/dev/null || reply=$?
[ "$reply" = 1 ] || fail refusal
INTERACTIVE=''

# Verify the explicit checkpoint and ensure the caller's global stays intact.
cmd_seq_file=$HOME/commands status_file=$HOME/decoy num_cmds=3
step() { calls=$(( calls + 1 )); return "$1"; }
check_sequence() {
    calls=0 actual=0 sink_rc=$3
    printf 'step %s%sone\nstep %s%stwo\nstep 0%sthree\n' "$1" "$US" "$2" "$US" "$US" > commands || fail commands
    printf 'unchanged\n' > decoy || fail decoy
    printf 'original\n' > requested || fail checkpoint
    run_sequence "$HOME/requested" 1 3 || actual=$?
    [ "$actual/$calls" = "$4/3" ] || fail "steps $1 $2 sink $3 expected $4 got $actual calls $calls"
    [ "$(cat decoy)" = unchanged ] || fail global
    IFS= read -r saved < requested || fail newline
    [ "$saved" = 1 ] || fail wrap
    if [ "$sink_rc" = 42 ]; then
        [ "$(( hr_ret & 128 ))" -ne 0 ] || fail 'missing injected report fault'
    fi
}
check_sequence 0 0 0 0
check_sequence 37 0 0 2
check_sequence 37 42 0 6
check_sequence 0 0 42 0
check_sequence 37 0 42 2
printf '%s\n' 'PASS integrated smoke'
"""


def inspect_candidate():
    """Verify current project hashes before copying any source for execution."""
    lines = (PROJECT / "evidence/SHA256SUMS").read_text().splitlines()
    result = {}
    for name in FILES:
        source = SOURCE / name
        if source.is_symlink() or not source.is_file():
            raise SystemExit(f"Expected regular file {source}")
        data = source.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        record = f"{digest}  integration/{name}"
        if lines.count(record) != 1:
            raise SystemExit(f"Check reviewed project inventory for {name}")
        print(record, flush=True)
        result[name] = data
    return result


def check_focused(name, folder, env):
    """Use a new shell and private working directory for each fault."""
    source = (PROJECT / "tests/focused.sh").read_bytes()
    record = f"{hashlib.sha256(source).hexdigest()}  tests/focused.sh"
    if (PROJECT / "evidence/SHA256SUMS").read_text().splitlines().count(record) != 1:
        raise SystemExit("Check reviewed inventory for tests/focused.sh")
    for case in ("bare", "guarded", "progress", "confirmation", "discovery", "selection",
                 "rotation", "validators", "config", "wrappers"):
        home = folder.parent / case
        home.mkdir()
        (home / "fixture-only").touch()
        shutil.copytree(folder, home / "integration")
        (home / "probe").write_bytes(source)
        settings = dict(env, HOME=str(home), JOETOO_HEADER_DIR=str(home / "integration"))
        result = subprocess.run(SHELLS[name] + ["./probe", case], cwd=home, env=settings,
                                timeout=30, stdin=subprocess.DEVNULL, capture_output=True,
                                check=False)
        code, marker = (37, b"armed") if case == "bare" else (0, f"PASS {case}".encode())
        # Configuration may emit a single carriage return before its marker.
        output = result.stdout.removeprefix(b"\r") if case == "config" else result.stdout
        if result.returncode != code or result.stderr or output != marker + b"\n":
            raise SystemExit(f"{name} {case} exit={result.returncode} "
                             f"stdout={result.stdout!r} stderr={result.stderr!r}")
        print(f"PASS {name} {case} exit={code}", flush=True)


def check_shell(name, files, focused):
    """Keep each shell's home, command sequence and progress files private."""
    argv = SHELLS[name]
    if not shutil.which(argv[0]):
        raise SystemExit(f"Missing requested interpreter {argv[0]}")
    with tempfile.TemporaryDirectory(prefix="aar-smoke-") as tmp:
        folder = Path(tmp) / "integration"
        folder.mkdir()
        for filename, data in files.items():
            (folder / filename).write_bytes(data)
        env = {
            "HOME": tmp,
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C.UTF-8",
            "TERM": "xterm-256color",
            "JOETOO_HEADER_DIR": str(folder),
            "JOETOO_FORCE_RELOAD": "0",
        }
        for label, args in [("syntax " + key, ["-n", str(folder / key)]) for key in files] + [
                ("smoke", ["-c", PROBE])]:
            result = subprocess.run(argv + args, cwd=tmp, env=env, timeout=30,
                                    stdin=subprocess.DEVNULL, capture_output=True, check=False)
            # ksh -n emits optimization advice even on successful parses.
            # Preserve those diagnostics without rejecting valid POSIX code.
            if name == "ksh" and label.startswith("syntax ") and not result.returncode:
                if result.stderr:
                    print(f"ksh {label} warnings", flush=True)
                    print(result.stderr.decode(errors="replace"), end="", flush=True)
                continue
            if result.returncode or result.stderr or (
                    label == "smoke" and not result.stdout.endswith(b"PASS integrated smoke\n")):
                raise SystemExit(f"{name} {label} exit={result.returncode} "
                                 f"stdout={result.stdout!r} stderr={result.stderr!r}")
        print(f"PASS {name} syntax and integrated smoke", flush=True)
        if focused:
            check_focused(name, folder, env)


def main():
    """Default to all eight invocations. Missing interpreters are explicit failures."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shells", nargs="*", help="default: " + " ".join(SHELLS))
    parser.add_argument("--focused", action="store_true", help="add isolated 9C.4 cases")
    options = parser.parse_args()
    selected = options.shells or list(SHELLS)
    if any(name not in SHELLS for name in selected):
        parser.error("choose from " + " ".join(SHELLS))
    files = inspect_candidate()
    for name in selected:
        check_shell(name, files, options.focused)


if __name__ == "__main__":
    main()
