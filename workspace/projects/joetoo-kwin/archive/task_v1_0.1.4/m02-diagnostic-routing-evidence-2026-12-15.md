# V1 0.1.4 M02 diagnostic delivery and retention — December 15, 2026 (EST)

## Source baseline and scope

Published signed checkpoint `5d62c7c2f67ac801b07a8d2ca199843a005bae36`
contains M01/M03 and the accepted ShellCheck remediation. The maintainer
approved M02-A/B/C/D and the deferred V2 logging entry. See [scope](SCOPE.md).
This record describes an implementation candidate, not native acceptance.

## Maintainer read-only observations

The December 14 23:57:53 EST FD inventory identified `/dev/pts/1` as the
originating Konsole terminal on a Wayland session. The 53 Konsole and one
Dolphin processes with inherited output descriptors were consistent with
the earlier 59-window launch (alongside three VNC and two RDP viewers).
Both descriptors of those 54 Qt application processes pointed to the
original terminal. Two other Konsole processes routed stderr to the SDDM
session log. Three VNC viewers routed both output streams to DEVNULL;
two SDL FreeRDP viewers routed both streams to their private logs. This
confirms delivery paths, not individual window identities or message authors.
The original burst of placeholder-screen messages followed the 59-window
launch. One message per process or window is not established.

The December 15 log inspection identified 24 additional untimestamped Qt
placeholder-screen messages in the SDDM Wayland session log, in two groups
of 12. These are not tied to a particular process or output event. Two
independent surviving SDL viewers reported nearly simultaneous display
transitions on December 14: Dell added at 11:21:24; output recreation at
11:26:09; subsequent changes at 13:18, 13:44, 15:48, 16:36, 16:57, 17:00,
17:10 and 18:40; Samsung disappearance at 16:30:57 and reappearance at
16:30:59 with corresponding scale transitions. Both survived. The current
outputs were enabled and connected. The initial burst predates the Dell
addition per earlier maintainer observations; the exact trigger is unproved.

One earlier RDP log shows a connection timeout (BIO_read system error 110,
ERRCONNECT_CONNECT_TRANSPORT_FAILED and Network disconnect) at 19:38:10 on
December 13, roughly 45 minutes after launch. This proves transport failure,
not the eventual exit path or ultimate network cause. Earlier VNC exit
cause cannot be established from discarded output. Surviving RDP/VNC start
times match the original launch and later replacement launches. The supplied
kernel extract includes an i915 DMC initialization warning followed by
successful driver/firmware initialization; no later matching hang, OOM or
segfault was shown. No causal link to M02 is established.

## Approved candidate

- M02-A: existing `j_msg`, separate `loglevel` and `verbosity`, default
  `LOGGING=$TRUE`, private `joetoo-kwin.log` under user state; preserve config
  overrides and CLI precedence. No `app_configure`, `validate_logfile`
  interactive repair, `rotate_logfile` or sudo. Failure warns and disables
  optional logging. Existing header errors after setup remain its policy.
- M02-B: append generic GUI stdout/stderr to `joetoo-kwin-applications.log`;
  open before dispatch and close the parent's temporary descriptor; retain
  literal argv, actual PID and FD 9 closure. Interactive Konsole PTY remains
  distinct. Invalid/empty log retains legacy terminal routing.
- M02-C: VNC frontend opens the same validated destination, duplicates it
  to the detached worker standard streams, closes the frontend FD, and
  retains JSON stdout. Viewer inherits worker output; SSH/tunnel, pidfd,
  broker correlation, status/cancel/ack and private runtime cleanup remain
  unchanged. Invalid/empty log retains DEVNULL. No RDP changes.
- M02-D: evidence only, no Qt category suppression, kernel or KWin change.
  Both logs append without automatic rotation. Centralized logging,
  `logger`, attribution and retention are deferred in architecture §12.

## Candidate v1 preflight — December 15, 2026

Maintainer preflight: archive and extracted checksums passed; all 13 paths
applied in the complete-source fixture, Bash/Python syntax passed, all 13
focused tests passed (0.142 s), and the contextual SC2086 negative canary
was rejected. CLI contextual lint then reported SC1090 on installation-
generated BUILD and SC1091 on the -L launch-library source. No real
application occurred. Candidate v2 adds a source=/dev/null directive for
BUILD, moves the existing -L source directive immediately above source,
and maps all six library directives to explicit existing candidate paths
in the temporary lint copy. These are static-analysis-only corrections;
no new runtime changes or warning exclusions. Full lint and regression
remain required before application and acceptance.

## Candidate v2 preflight — December 15, 2026

Maintainer preflight again verified the archive, all 13 isolated patch paths,
complete syntax and 13 focused tests (0.137 s). The six relocated source
paths passed; the contextual negative SC2086 canary was rejected. All three
contextual ShellCheck targets and ordinary CLI ShellCheck passed. VNC Pylint
then reported only E0401 at the existing function-local persistence import
(line 680), score 9.87/10. Inspection confirmed that the isolated lint copy
omitted the persistence module and other local Python context. No real
application occurred. Candidate v3 includes all 17 pinned libexec Python
modules as unchanged context, verifies the baseline inventory and audits
static local imports before lint. No runtime or test-code changes relative
to v2; no diagnostic suppression or relaxed qualification gate.

## Qualification gates (pending)

Complete-source preflight, focused tests on the actual candidate code,
changed CLI/library ShellCheck with 1.0.28 and VNC Pylint, full regression,
maintainer diff review and exact post-apply identities/modes. Earlier 1282
Python and 180 JS passed at the lint checkpoint; added focused tests must
also pass. Remaining unrelated curated-shell coverage is not certified.
Native tests: inspect the two new 0600 logs, verify actual new child output
FDs and unchanged interactive PTY/SSH, VNC JSON/diagnostics and cleanup,
existing RDP logs, fallback behavior, and no regression in placement or
managed-client lifetime. Do not disturb existing production windows merely
to reroute their already-open descriptors. M01/M03 native acceptance,
administrative closure, official release and installed qualification remain
pending. Original logs remain private; only normalized facts are retained.

## Subsequent disposition — December 15, 2026 (EST)

The pending development gates above were subsequently qualified on gmki91;
see [native corrective acceptance](native-corrective-acceptance-evidence-2026-12-15.md)
for actual M02 v3, M01/M02/M03 native results and presentation regression,
and [M05 evidence](m05-resource-advisory-evidence-2026-12-15.md) for the final
1310 Python/180 JS baseline. Earlier observations and limitations remain
historical; cross-platform and installed 0.1.4 acceptance remain pending.
