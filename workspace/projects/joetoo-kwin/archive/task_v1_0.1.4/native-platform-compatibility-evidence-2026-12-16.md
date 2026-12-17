# V1 0.1.4 — native platform compatibility qualification

December 16, 2026 (EST). Maintainer-operated native tests, normalized from
terminal output and maintainer confirmations. The purpose was to complete
the bounded M03 compatibility regression following the previously accepted
[fractional-scale corrective qualification](native-corrective-acceptance-evidence-2026-12-15.md)
and [maintenance tooling acceptance](maintenance-tool-stabilization-evidence-2026-12-16.md).
No full fleet deployment, installed 0.1.4 acceptance or new correction is claimed.

## Source and evidence custody

The maintainer's documentation delivery
`joetoo-kwin-v1-0.1.4-maintenance-evidence-v1.zip`, SHA256
`72788a7f1ae016141faa98c1e94a7d4c6b1c03ead0814701614aa1c77fdb1cae`, passed
archive/checksum verification, complete input identity/index/mode preflight,
nested fixture application, actual application and independent five-file
output verification. Four task documents were updated and one added
(+284/-53); the real checkout was unchanged by preflight. Maintainer
staged the five paths, signed off, signed and pushed
`11faea404e7205fbe527ac17d7134d16ad9a35d8` on
`task/joetoo-kwin-v1-0.1.4-maintenance`. Independent status after the native
exercises on each host showed this branch tracking origin and a clean tree.
No executable or test source changed after the final retirement checkpoint
`70f02f0`: 1174 Python and 134 JS tests (1308 total) passed there. No
comprehensive regression was rerun solely for these bounded native checks.

Both tests used checkout CLI invocations, the installed OpenRC user service,
the direct checkout broker and configured checkout resident. The selector
reported these same SHA256 values on both hosts:

| Configured component | SHA256 |
| --- | --- |
| Broker | `ea8e551b7e291995f19a0b7829b7f86d9530328187a65833520a736f8433ddd1` |
| Resident | `ef37279a90acce5766c2896f2d96c74b43fc128302a3a64c91d1a1c2079186e4` |

The actual running broker script path was the checkout on each host; there
were no legacy CLI or service shadows. PATH still resolved to the installed
CLI and the banner still reported installed BUILD 0.1.3-r1. The resident
file hashes establish configured bytes, not independently read-back loaded
KWin script bytes.

## gmki91 — 100%-scale Wayland/XWayland regression

Rather than use another workstation, the maintainer temporarily selected
100% scaling for both connected outputs in Plasma Display Configuration.
`kscreen-doctor -o` confirmed scale 1 for both:

| Output | Logical geometry | Priority |
| --- | --- | --- |
| HDMI-A-2 (Dell U2515H) | (0,0), 2560x1440 | 2 |
| HDMI-A-1 (Samsung) | (2560,120), 1920x1080 | 1 |

The configured launch region remained 1920x1080 at zero origin. The Dell
owns that origin despite the Samsung's primary priority; this is the
accepted V1 limitation, not multi-output qualification or a new defect.

The user stopped the packaged broker, selected the development runtime
(account candidate mode 0600, verified publication reported PASS), then
started the packaged service. Native managed-close effect availability and
ownership by KWin were confirmed. Status established synchronized recovery
ready, 57 present/0 missing/0 uncertain, 57 successful requests, 63 observed,
revision 6330, idle placement. The original 57 ID/UUID/desktop/slot mappings
were unchanged in the final supplied listings.

| Native exercise | Observed outcome |
| --- | --- |
| Right panel move | (911,21), 854x1015, exact; prior frame had fractional components |
| Left panel move | (38,21), 854x1015, exact |
| Local btop Konsole (18:06:09, win-073) | (19,32), 1785x972, exact; registration, placement and stack/focus succeeded |
| Manual close of win-073 | Maintainer confirmed intentional; no retained record, desktop 1 slot 1 subsequently reused |
| Configured dry run | 59 recipes on desktops 2–24; no application launch |
| VNC over SSH (18:07:54, win-074) | Placement and stack/focus completed; recorded frame (19,32), 1785x972 |
| Managed close of win-074 | X11 backend in Wayland session, verified closed/retired; no registration/reservation retained; controller excluded |

The final development broker PID 4032098, bus owner :1.6332, reported
57 present and no missing/uncertain windows; 59 successful requests
(two more than the initial 57), 63 observations at revision 6352, synchronized,
recovery ready, placement OK, viewer_cleanup_uncertain false. No pending,
running, failed, timeout or ambiguous launches. The initial fractional frame
at 100% scale was not independently attributed; both requested moves were
exact. The scope requires exact requested-frame acceptance at this scale,
not that every possible observed frame have integer coordinates.

Built/installed Wayland KWin 6.7.6-r1, running version 6.7.6; the
previously recorded protected executable-freshness WARN remains. No
graphical-session restart was needed for this development qualification.

## nuthuvia — production prerequisite and obsolete checkpoint recovery

The maintainer cloned joetoo-ai, selected the published maintenance branch,
and switched from Plasma Wayland to the installed Plasma X11 session using
SDDM. Native platform evidence: Gentoo x86_64, Plasma 6.7.6, 1920x1080,
`XDG_SESSION_TYPE=x11`, running `/usr/bin/kwin_x11`, PID 139226;
KWinX11 SDK 6.7.6 and built/installed/running native X11 6.7.6 MATCH.
The installed 0.1.3-r1 had the optional X11 effect and relevant viewer support.
The existing account allowlist exactly contained the four documented names
(DBUS_SESSION_BUS_ADDRESS, JOETOO_KWIND_EXEC, DISPLAY, XAUTHORITY); no
account service override existed and no allowlist modification was needed.
The five-recipe dry run on desktop 4 passed with an advisory explicit-layer
budget warning (5/4), not a plan failure.

The initial installed production broker (PID 139584, owner :1.58) and
resident used package paths, no legacy shadows. Observation was synchronized
at revision 8 with two observed and zero managed windows, but recovery was
`awaiting_authenticated_inventory`. An explicit existing resident inventory
refresh via KGlobalAccel `joetoo_bridge_observe` advanced revision to 157;
the bounded 300-probe readiness check did not pass, and recovery reported
`different_compositor_session`. The previous checkpoint belonged to a
different compositor session; the exact cause of the initial awaiting
classification was not established. This was observed before selecting
0.1.4, not a demonstrated corrective-candidate regression.

The maintainer ran the installed `/usr/bin/joetoo-kwin -z` at 18:41,
confirmed the obsolete checkpoint archival, and observed verified stop,
private archive, effect readiness and restart. The tool's existing
obsolete-process identity and private checkpoint guards permitted reset.
Readiness passed on check 4/200 after 150 ms accumulated polling sleep
(not elapsed wall time). Independent `-s` reported 0 managed/0 requests,
2 observed, revision 165, synchronized, recovery ready and no Busy/uncertain
flags, KWin X11 MATCH. No snapshots or clients were intentionally changed.
The archive remains private; its bytes were not independently rehashed by
the cloud collaborator. No manual deletion or persistence code change was
needed. This is a successful additional installed 0.1.3-r1 administrative
recovery exercise.

## nuthuvia — native X11 development regression

Read-only selector preflight passed, then the maintainer stopped the
production service, selected the development runtime and started the
packaged service. The new account override candidate was 0600 with verified
publication reported PASS; no legacy shadows. The native effect remained
available and owned by KWin. Bounded readiness passed on check 5/300,
200 ms accumulated polling sleep. The actual running checkout broker
(PID 155991, owner :1.454) recovered an empty registry; two observations
at revision 168 in the same resident generation, recovery ready, placement
idle and KWin X11 MATCH.

| Native exercise | Observed outcome |
| --- | --- |
| Right panel | (911,21), 854x1015, exact |
| Left panel | (38,21), 854x1015, exact |
| Explicit resize | (38,21), 854x900, exact |
| Right panel after resize | (911,21), 854x1015, exact |
| Local btop Konsole (18:45:41, win-001) | (19,32), 1785x972, exact; initial stack/focus succeeded |
| Manual closure and replacement | Maintainer confirmed win-001 closed; win-002 reused desktop 1 slot 1; recorded exact frame (19,32), 1785x972 |
| Managed close of win-002 | Native X11 backend, verified closed/retired, no registration or reservation retained; controller excluded |
| SDL RDP viewer (18:50:45, win-003) | Desktop 1 slot 1, present, placement succeeded, initial stack/focus completed; no independent recorded-frame or remote login proof asserted |
| Managed close of win-003 | Native X11 backend, verified closed/retired, no registration or reservation retained; controller excluded |

After the two Konsole launches and the RDP launch, final verbose list
reported no managed windows or retained reservations. Final `-s`: zero
managed/missing/uncertain, three successful requests and zero pending,
running, failed, timeout or ambiguous; synchronized, two observations at
revision 395, placement OK, recovery ready, no reported Busy/uncertain
flags, native X11 build-info MATCH. The control terminal survived.
Local RDP placement and managed close do not independently establish remote
authentication/usability or the exit status of every owned process.

## Disposition and next steps

The bounded 100%-scale Wayland/XWayland and native X11 checks satisfy the
remaining development platform qualification criteria; no further host or
large-cohort repeat is indicated. Prior accepted fractional-scale and
corrective evidence remains authoritative. No new candidate defect or
code/skill change is indicated. Final development source acceptance and
publication remain with the maintainer.

At the last supplied status both hosts were using the selected development
runtime over installed 0.1.3-r1. Restoration of the preferred display/session
configuration or return to production was not reported for these runs. Use
the existing [maintenance workflow](../../tools/README.md) when appropriate;
never discard recovery state or managed ownership to change runtimes.

Next: final development source acceptance, curated MANIFEST review, official
source transfer/parity, tarball and ebuild integration, optional debug-tools
packaging disposition and both flag image checks, installed 0.1.4 acceptance,
administrative closure/archive and PR/merge. Keep M04/V2 and the independent
joetoo-aar project outside this task. See [HANDOFF](HANDOFF.md), [scope](SCOPE.md)
and [task status](README.md). Raw terminal logs, screenshots, checkpoint
contents, UUIDs and remote recipes remain private.
