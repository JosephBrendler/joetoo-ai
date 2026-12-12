# Supplemental 0.1.2 production-scale Wayland evidence — 2026-12-10

**Source:** maintainer's terminal transcript and screenshot, December 10, 2026
(EST). This records observed results, not a rerun of the historical V1 suite.
The raw transcript and original screenshot contain local machine/account
information; retain the originals privately unless the maintainer reviews
and explicitly approves public copies. The screenshot and a normalized 58-entry launch-log transcription are
supplied separately in the private delivery archive. The transcription retains
the plan, timestamps, PIDs, geometry, managed ordinals and reported outcomes,
but omits opaque request/UUID fields and is not a byte-for-byte capture. The
complete raw log remains in the original conversation; export it privately
if needed for exact archival custody.

## Session lifecycle investigation

- Initially OpenRC user default ran before graphical KWin was ready. A
  temporary independent probe demonstrated PAM-time runlevel execution with
  no graphical D-Bus address. The standard user bus socket was absent.
- OpenRC user boot D-Bus plus a guarded login-shell export successfully
  established a common bus. Broker startup still failed because KWin could
  not yet be queried. Plasma lifecycle hooks subsequently started the broker.
- Graphical reboot and shutdown left the display black. A system-bus trace
  captured `PowerOff` (serial 14) followed by the matching reply
  `org.freedesktop.DBus.Error.InteractiveAuthorizationRequired`. The caller
  was plasma-shutdown in an OpenRC background session; pkcheck required
  authentication there. Earlier plasmashell authorization had passed.
  Surviving shutdown processes were also observed. Kernel uptime and boot
  history established that the initial apparent reboot had not occurred.
- The maintainer removed user D-Bus from user boot, restored the shell
  profile and retained both Plasma hooks plus OpenRC user supervision.
  After session reentry Plasma's dbus-run-session and its private `/tmp/dbus-*`
  address were present; no OpenRC user D-Bus service was running. Broker
  autostart and three reported left/right move operations succeeded without
  manual startup. Final graphical shutdown/power-on/restart after rollback
  remain unverified in the supplied evidence. No Polkit changes were needed
  for the restored login and placement behavior.

## Production-scale `-o` result

| Metric | Observed |
| --- | --- |
| Package | 0.1.2 |
| Compositor | KWin/Plasma 6.7.6, native Wayland |
| Display | 1920x1080, scale 1 |
| Planned windows | 58 |
| Existing/provisioned desktops | 20/24 |
| Configured desktop cohorts | 23 (2 through 24) |
| SSH Konsole / local Konsole | 51 / 2 |
| VNC / SDL RDP | 3 / 2 |
| Completed / failed / skipped | 58 / 0 / 0 |
| Incomplete cohorts | 0 |
| First / last launch timestamps | 16:45:57 / 16:48:45 |

Exact terminal summary:

```text
✨ Entries: completed [58], failed [0], skipped [0]; incomplete desktop cohorts [0]
✨ Configured layout: [58/58] windows completed ... (completed) [ ✅ ]
```

The interval from first to last launch is 168 seconds (final completion
not separately timestamped). Viewer-to-next-entry intervals were about
14, 12, 12, 33 and 17 seconds respectively, including interactive readiness
and other processing. They are not isolated authentication measurements.
The other intervals sum to about 80 seconds, including Konsole startup,
validation, correlation and group initialization. At the 500 ms nominal
settlement interval, 53 serial generic Konsole registrations require at
least 26.5 seconds of observation, in addition to IPC and poll granularity.
The maintainer reported especially slow RDP readiness after authentication.
No remote authentication claim follows merely from local registration/placement.
The screenshot corroborates the populated pager and two visible SSH terminals
on a managed desktop; the launch log, not the screenshot alone, reports
all 58 successful entries and all cohort completions.

## Maintainer's local overrides (not release defaults)

- Terminal width/height: 90/94%; horizontal/vertical gaps: 1/1%; left/top: 2/2%.
- Graphical region left/top: 1/3%; width/height: 93/90%.
- Initial RDP client: 1024x768; desktop_limit: 24 in the per-run plan.
- Representative two panels: `(38,21) 854x1015`, `(911,21) 854x1015`;
  graphical frame `(19,32) 1785x972`. Nominal vertical exposure 11 px above,
  32 px below; graphical horizontal exposure 19 px left and 39 px right.
  Actual clickable exposure requires native validation.

These results are supplemental V1 evidence and a future V2 comparison
baseline, not an acceptance result for 0.1.3 or a mandate to change layout.
