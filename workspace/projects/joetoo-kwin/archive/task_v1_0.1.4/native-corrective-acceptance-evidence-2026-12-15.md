# V1 0.1.4 — M01–M03 corrective development and native acceptance

December 15, 2026 (EST). Maintainer-operated gmki91 development qualification;
not installed 0.1.4 acceptance. Earlier [implementation evidence](implementation-acceptance-evidence-2026-12-14.md),
[ShellCheck evidence](shellcheck-remediation-evidence-2026-12-14.md) and
[M02 investigation](m02-diagnostic-routing-evidence-2026-12-15.md) remain
historical. This record normalizes maintainer terminal results and operator
observations; raw logs, endpoint authentication and private recipes remain
local. Subsequent M05 results are in [M05 evidence](m05-resource-advisory-evidence-2026-12-15.md).

## Source custody and headless qualification

Branch `task/joetoo-kwin-v1-0.1.4-maintenance`. Accepted production remains
0.1.3, packaging 0.1.3-r1. M01/M03 checkpoint `1f8743149e04394f4c28af014b05724ef1292eb6`;
renewed lint checkpoint `5d62c7c2f67ac801b07a8d2ca199843a005bae36`.
M02 v3 delivery `joetoo-kwin-v1-0.1.4-m02-logging-v3.zip`, SHA256
`2365b0405edcc25a4e652b936707088c71b2cbe82f3c0df83c747f473308392e`:
complete pinned-source preflight and actual application 13/13 paths; six
source-resolution directives and all 17 local Python context modules
verified; negative SC2086 canary rejected; contextual and direct ShellCheck
passed; VNC Pylint 10.00/10. This resolved the v1/v2 fixture/static-context
findings without changing their intended runtime contract. Full-source
syntax, exact candidate modes/bytes and 13 focused tests passed; actual
checkout regression 1295 Python (185.489 s), 180 JS (226.562 ms) passed.
Published signed checkpoint `85d08899728691125bc71910ef3bf811acf063da`.

Subsequent presentation changes and test reconciliation were published at
`2a1e5563ae0ed966f8dbef940a13cabcd0054cc6` (4 files, +77/-34; signed and
pushed, GitHub reported valid signature). The commit message repeats M03;
its scope is M01/M02/M03 acceptance progress. Retain signed history.

## Native development provenance and recovery

The first new Konsole launch at 01:53:54 registered successfully and had
correct application output routing, but the still-running installed 0.1.3-r1
broker timed out on fractional frame confirmation. The installed broker
and checkout source were not identical. This is not acceptance of M03.
The maintainer subsequently stopped the user service, updated the development
runtime via the legacy POC installer (25 files), and started it with the
bounded readiness gate. The installed native effect remained in use.
At 08:22:16 the development broker ran from the user-local libexec path
(PID 3870768; D-Bus owner :1.4094). Readiness and synchronized observation
were established before registry acceptance. All 60 original managed
registrations were present, no missing/uncertain records, 64 observations;
revision 4090 before to 4155 after, same observation source. Sorted
managed ID, UUID and intended-association comparison was identical.
Recovery reconstructed 60 successful active requests; transient transaction
history need not survive. Original clients survived; no bulk relaunch or
sweep was performed. Maintainer later restarted again during presentation
experiments; checkout and installed development broker hashes matched
(`ea8e551b7e291995f19a0b7829b7f86d9530328187a65833520a736f8433ddd1`).
This qualification used a legacy development-runtime copy, not a newly
installed package. Do not repeat the POC installer as routine maintenance;
see the approved tooling scope in [SCOPE](SCOPE.md).

KWin built/installed `6.7.6-r1`, running version reports `6.7.6`; the protected
`/proc/PID/exe` executable-freshness WARN remained. The graphical session
was not restarted merely to suppress that warning. Final `-V` reports
installed BUILD 0.1.3-r1, KWin/KWinX11 SDK 6.7.6, Wayland package 6.7.6-r1
and X11 package 6.7.6. This is installed build metadata, not source identity
or evidence of current native-X11 qualification.

## M01 — structured response capture

The ordinary-user `LC_ALL=C` qdbus6 canary produced the multiline Qt
non-UTF-8 locale diagnostic on stderr while RegistryStatus stdout remained
valid JSON. Checkout `LC_ALL=C ./joetoo-kwin -v -m 1` completed submission,
shortcut and verification without false UNKNOWN or implicit retry. The
active Konsole moved from all-desktops membership to desktop 1, preserving
its fractional frame (331.58650110851687,270.75206385905653),
948 x 805.1666666666667. This is a successful desktop-only move, not a
position change; sticky membership can be changed by the requested move.
Raw benign status-poll diagnostics can still interleave with AAR output.
No claim that every legacy numeric Submit path uses the new capture helper.
Headless tests cover malformed/empty IDs, exact polling ID, failed dispatch
and known/unknown diagnostic classification.

Snapshot normal and locale-canary saves used private separate state roots.
Both produced 57 recipes, identical 10438-byte files, SHA256
`4c8564dd4cef8c2a9106c50bfdc6dcd9f670db9c86047014496fef7b69fc35d3`;
state directories 0700, lock and snapshot 0600, relative last-session.conf
symlink. Config validation was dry-run only; no restore/relaunch performed.
A subsequent maintainer edit routed the sanitized successful-export warning
through `j_msg` at warn severity rather than direct stderr. Retest at
12:46:42 showed the sanitized terminal warning and log line 4; new
snapshot at 12:46:53 had the same SHA256. Private diagnostic contents
remain withheld; manual geometry and remote authentication are not saved.
Snapshot validation/planning performance is deferred; no optimization or
new retention policy approved here.

## M02 — diagnostic routing and native lifecycle

| Native exercise | Maintainer result |
| --- | --- |
| Default CLI `-c`, 01:51 | User-state CLI log 0600, 16936 bytes; no app log created by dry run; 59 planned entries; debug detail in log independently of notice terminal threshold |
| Konsole launch, 01:53 | Both GUI descriptors shared private application log 0600; interactive Bash/btop PTY worked; app log initially empty; old broker geometry timeout distinguished above |
| Dolphin local, 10:00 | Registered win-068, PID 4020759; literal `--new-window -- /tmp`, location confirmed; both descriptors in shared app log 0600, 85 bytes; actual Solid fstab watch failure retained |
| VNC over SSH, 11:53 | win-069; worker 4184709, SSH 4184722, viewer 4184725; worker/viewer FD1/2 same private app log, grew from 85 to 752 bytes; TigerVNC protocol/auth and diagnostic output retained; no structured response contamination |
| VNC titlebar close | All three owned PIDs gone, registration retired; sorted remaining 58 managed ID/UUID/intended records unchanged across that close, recovery ready and no cleanup uncertainty |
| SDL RDP, 12:08 | win-070, worker 12746/viewer 12747; local placement and stack/focus verified; both streams in its own private per-mission stdout.log; older unrelated viewers' descriptor routing unchanged |
| RDP titlebar close | Owned worker/viewer gone, other viewer processes survived the observed close; registry ready, no cleanup uncertainty |

Remote authentication/usability is not guaranteed by local placement or
registry presence. VNC logs support successful protocol authentication;
RDP local outcome explicitly says remote login unverified. Operator observed
and interacted with the remote RDP session. A missing viewer later does not
prove a local ownership defect. Historical fstab diagnostic in shared log was
not newly emitted by every subsequent launch. Existing apps retain already
open descriptors; no wholesale rerouting or log rotation was attempted.
Qt placeholder-screen trigger remains unproved; no Qt/KWin/kernel/display
correction was made. Centralized logging and retention remain V2 considerations.

The initial Dolphin Solid `Failed to acquire watch file descriptor Too many
open files` observation led to M05; see [M05 evidence](m05-resource-advisory-evidence-2026-12-15.md).
The KIO systemd-detection warning is not established as a placement defect.

## M03 — fractional verification on gmki91

Native dual-output arrangement includes the Dell logical origin at 1.2 scale;
configured 1920x1080 layout remains a zero-origin V1 policy. No multi-output
schema, per-output desktop/slot handling or physical display-size inference
was introduced. Operator retains the arrangement and V2 deferral.

| Exercise | Requested or preserved frame | Observed result |
| --- | --- | --- |
| 08:27/08:50/09:13 managed Konsole launches | (19,32), 1785x972 | (19,32), 1784.666666666667x971.8333333333334/5; placement OK |
| Explicit move reassertion | (19,32), 1785x972 | Same fractional frame; reissuing integers does not eliminate fractions |
| Explicit resize | (19,32), 1780x977 | 1779.6666666666667x976.8333333333334; OK |
| Optional move | desktop 1, (19,32), preserve size | 1779.6666666666667x976.8333333333334; OK |
| Dolphin and RDP | (19,32), 1785x972 | Native placement and initial stacking/focus completed |
| VNC | (19,32), 1785x972 | (19.166666666666668,31.666666666666668), 1785x971.6666666666667; OK |

These demonstrate fractional position as well as size acceptance without
rounding or retries, preserving exact identity and other placement contracts.
Integer-scale Wayland/XWayland and native X11 regression remain outstanding
for 0.1.4. They are not inferred from earlier releases or the installed SDK.

## Presentation reconciliation and final M01–M03 regression

Maintainer refined successful launch/explicit/optional move status into an
identity line and indented before/after lines, saving regex captures before
calling header functions; unrecognized result formats retain original text
at result severity. Optional-move `report_action` closes the verification
announcement once; original return status remains. RDP local outcome no
longer leaves the line open (`-n` removed); operator relaunched and verified.
Snapshot sanitized warning now uses `j_msg`. No broker protocol change.
The first complete regression after presentation changes ran 1295 tests in
213.011 s with four obsolete assertions (one snapshot stderr expectation,
three notice/indentation subtests). Ordinary standalone library ShellCheck
reported five SC2154 header variables; contextual library mission passed.
Updated tests retain privacy, exact snapshot, result ordering and geometry
checks. The whitespace and mixed-tabs import failures were corrected before
acceptance. Focused snapshot 31/31 (10.897 s) and move 28/28 (9.082 s) passed.
Final `validate_scripts-1.0.28` CLI contextual/direct (5.161/5.031 s) and
launch-library contextual (0.803 s), Bash syntax and diff whitespace passed.
Complete 1295 Python (215.354 s) and 180 JS (238.952 ms), all passed, at
published presentation checkpoint `2a1e556`. No tests removed.

## Registry reconciliation and acceptance limits

The final configured plan had 59 recipes; native list and snapshot had 57.
The absent recipes were the desktop 5 VNC and desktop 23 RDP endpoints used
in representative testing. Operator confirmed the former was no longer
visible and had previously seen same-endpoint VNC replacement. For RDP the
operator initiated an Ubuntu OS upgrade during the temporary connection;
possible disruption is not proven. Do not infer a general single-client
RDP restriction or a joetoo-kwin lifecycle defect. No missing/uncertain
records were reported; snapshot faithfully represents the actual managed
arrangement. The final M05 native check returns to 57 present, 62 observed,
67 successful requests and synchronized recovery ready (see M05 evidence).

Disposition: M01/M02/M03 representative gmki91 development and headless
qualification accepted; M02-D evidence-only; M04 deferred. No installed
0.1.4 release, full fleet coverage, remote connection health or KWin
executable freshness acceptance claimed. Remaining platform and production
checks, maintenance runtime tooling, administrative closure and release
remain active in [HANDOFF](HANDOFF.md).
