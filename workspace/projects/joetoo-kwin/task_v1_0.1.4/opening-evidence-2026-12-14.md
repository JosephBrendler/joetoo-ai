# Opening evidence — December 12–14, 2026 (EST)

## Accepted baseline and packaging maintenance

Prior accepted upstream 0.1.3: [archived evidence](../archive/task_v1_0.1.3/installed-production-acceptance-evidence-2026-12-12.md).
Maintainer reports signed/pushed overlay commit `390fff43`, replacing the
0.1.3 ebuild with 0.1.3-r1, adding README_user_configuration and regenerating
metadata. Manifest unchanged in Git (same source archive); pkgcheck reported
Python 3.15 compatibility suggestions only. Native build and merge completed
on gmki91, both KWin variants and one shared XCB helper; installed README
byte parity, lifecycle modes 0644/0755, Python imports, BUILD and -V passed.
Existing registry showed 58/58 present and succeeded immediately after
upgrade; this is live continuity, not fresh startup proof. Later full launch
completed 59/59, zero failed/skipped/incomplete cohorts; maintainer reports
stable operation. Following KWin update to 6.7.6-r1, source re-emerge of
0.1.3-r1 succeeded; -V shows Wayland SDK package 6.7.6-r1, X11 6.7.6, matching
installed identities. Protected /proc/PID/exe freshness remains unverified.
CMake directory warnings and unrelated preserved libraries were nonblocking.

## M01 — nuthuvia locale and false UNKNOWN

Initial Wayland deployment: missing user OpenRC rc.conf environment allowlist
prevented broker startup (graphical D-Bus address filtered, no runtime bus
socket). Required names: DBUS_SESSION_BUS_ADDRESS JOETOO_KWIND_EXEC DISPLAY
XAUTHORITY. Maintainer added the allowlist; after reboot confirmed autostart
without manual start. Automatic shutdown not independently demonstrated.

Under LC_CTYPE=C, optional move submission and shortcut succeeded, actual
window moved, then verification returned UNKNOWN with Qt ASCII-to-C.UTF-8
fallback diagnostic. Direct qdbus6 introspection independently emitted the
same warning. Comparison with working host .bashrc revealed missing
interactive-only export LC_CTYPE=en_US.UTF-8 after the early noninteractive
return. Maintainer restored it; both mw l and mw r passed submission,
shortcut and verification, locale charmap UTF-8. System baseline and
noninteractive verifier checks passed; verifier's own inherited environment
produced its documented false negative. No system locale policy change.

Pinned joetoo-ai CLI `move_window()` captures SubmitMove stdout and stderr
in _mw_request and passes it to wait_for_request; broker Status requires exact
ID. This is a concrete contamination mechanism; observed before/after results
strongly support causation, although the contaminated ID was not directly
captured. Workaround removes trigger, not defect. See [scope](SCOPE.md).

## M02 — asynchronous placeholder-screen messages

After full 59-window launch, unmanaged launch Konsole displayed many lines:
`qt.qpa.wayland: There are no outputs - creating placeholder screen`.
Maintainer believes they occurred shortly after launch; exact chronology,
process identity, output-state trigger and recurrence are unknown. No launch
failure or instability observed. Qt diagnostic generation and inherited
stdout/stderr routing are hypotheses requiring separate checks within one
finding; do not infer a joetoo-kwin defect or suppress diagnostics.

## M03 — repeatable fractional geometry false negative

Earlier accepted 0.1.2 residual finding recorded height 992.9999999999999
instead of 993; subsequent moves passed (see architecture section 12).
On gmki91 with secondary Dell 120% at origin, configured 1920x1080 panel
geometry requests x=38 or 911, y=21, width=854, height=1015. Both mw l/r
physically moved the unmanaged Konsole, repeatedly failed verification:

| Side | Observed x,y | Observed width | Observed height | Timed run |
| --- | --- | --- | --- | --- |
| Right | 911,21 | 853.8333333333335 | 1015.1666666666667 | 15.332 s |
| Left | 38,21 | 853.8333333333334 | 1015.1666666666667 | 15.458 s |

Broker error: placement confirmation timed out; desktops=[1]. Pinned
`libexec/joetoo-kwind` _advance_placement requires exact equality of all
four geometry components and uses fallback created+15.0 seconds. Source
mechanism explains repeatable mismatch; longer timeout is not corrective.
Explicit `mw 2172 141 854 1015` to 100% Samsung succeeded per maintainer.

Registry snapshot after failures: 59 present, zero missing/uncertain;
62/62 launch requests succeeded, none pending/running/failed/timeout/ambiguous;
65 observed, synchronized, recovery ready; last placement ERROR, aggregate
Busy/uncertain. This is not evidence of lost managed-window ownership.

## Source and evidence custody

Opening baseline joetoo-ai `74f4d4e8a4b544d24c7fc619acf1d99022c148d4`.
Relevant inspected source: `joetoo-kwin` move_window (around 1090–1129),
`libexec/joetoo-kwind` _advance_placement (around 2270–2325); previous
upstream inspection corroborated Status and zero-origin planner behavior.
The archived architecture already records the prior fractional observation.
All native results above are maintainer-provided, not agent-executed tests.
Raw logs/screenshots are not included. No new candidate implementation or
qualification is claimed. See [V2 observations](version-2-multi-output-notes.md).
