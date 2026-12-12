# V1 0.1.3 installed production acceptance — December 12, 2026 (EST)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

## Decision and evidence custody

The maintainer expressly approved ending native qualification and accepting
0.1.3 as the Version 1 production baseline on December 12, 2026 (EST).
This completes the bounded maintenance task begun December 10. It supersedes
0.1.2 as the accepted installed baseline, not the historical acceptance
records. Step 1.9 remains archived. Neither a further V1 corrective release,
fleet rollout nor opening V2 is authorized by this record.

This record summarizes maintainer-supplied terminal transcripts and direct
visual observations from December 11–12 (EST); full raw logs, screenshots,
remote endpoint details, runtime IDs and private snapshot contents remain
with the maintainer. Native tests were performed by the maintainer; the
collaborator reviewed the evidence, not the live hosts. Prior development
qualification (1270 Python and 180 JavaScript passes) remains in the
[implementation evidence](implementation-acceptance-evidence-2026-12-11.md)
and [development native evidence](native-qualification-evidence-2026-12-11.md).
Those suites were not rerun as part of this documentation-only closure.

## Publication and installation

| Repository | Evidence |
| --- | --- |
| joetoo-ai | [PR #42](https://github.com/JosephBrendler/joetoo-ai/pull/42), merged `362933612e0336ff2f4d489c826497e42b4d08a7` |
| joetoo-upstream | [Signed source release](https://github.com/JosephBrendler/joetoo-upstream/commit/0c8f34c822d0b3053cdf9e8cfb01d98300b446c6) |
| joetoo | [Signed ebuild release](https://github.com/JosephBrendler/joetoo/commit/064efaa4e2bf686d6eb88c613165d969dfc50637) |

The human-operated staging plan, transfer, verification and release-check
reported respectively 114, 283, 114 and 118 operations, all with zero failures
(629 total). The 93-row MANIFEST yielded 56 curated transfer entries: 21
updates, 3 additions and 32 unchanged. Release-check accepted license
manifests, native CMake copyright heading, packaged lookup paths and absence
of unlisted files. The subsequent `tarup` created `joetoo-kwin-0.1.3.tbz2`
with 58 files and 16 directories (56 curated files plus two license files),
retained 0.1.2 and archived 0.1.1. The upstream publication and ebuild commit
excluded unrelated working-tree changes. The ebuild Manifest was refreshed;
Portage downloaded and merged the actual 0.1.3 source. The Python 3.15
compatibility scan advisory was not a new release blocker.

On gmki91, the installed package and version-generated BUILD matched 0.1.3;
`jk` resolved through the alias to `/usr/bin/joetoo-kwin`. Python isolated
imports of `dbus` and `gi.repository.GLib` passed. Both native SDKs 6.7.6
compiled and installed, with one common X11 close helper, the Wayland and
optional native-X11 effects and their build records. The merge completed;
CMake warnings were nonfatal. Packaged paths were selected, with the prior
development broker override commented out. The post-install message stated
that no user services or configuration files had been activated. No pending
joetoo-kwind CONFIG_PROTECT files were found in the inspected `/etc/conf.d`
and `/etc/user/conf.d` directories.

On all three installed hosts, `-V` reported package 0.1.3 and the distinct
Wayland `KWin` and X11 `KWinX11` records at 6.7.6. Native X11 `-s` reported
MATCH. Wayland `-s` reported matching built/installed/running versions with
WARN because protected `/proc/PID/exe` prevented independent executable
freshness verification; this persisted after a power cycle. Kernel
protections were not relaxed. `-V` is recorded build information, not live
remote health or proof of the loaded executable's freshness.

The three inactive installed Plasma examples had the required modes on each
host: README 0644, `.desktop` 0644 and shutdown script 0755. On gmki91,
account hooks initially differed from installed examples only by copyright
and SPDX comments; the maintainer deliberately copied the packaged examples
and verified identical contents and modes. No user runlevel activation or
competing session bus was needed. This does not imply automatic account
configuration on other hosts.

## gmki91 — installed Wayland qualification (1920x1080)

- Existing 57-window registry was synchronized, with all 57 present and
  requests successful. The 0.1.3 managed clean sweep returned complete
  aggregate JSON, all 57 closed, verified and retired (55 Wayland, two X11
  windows under Wayland); no reservations retained. This is positive evidence
  for the corrected former 8192-character result ceiling, not an exhaustive
  maximum-response test.
- One-shot SSH Konsole and SDL RDP on desktop 15 succeeded, with the viewer
  below the Konsole. The maintainer moved the covering terminal to inspect
  the viewer and confirmed authenticated remote use at 1024x768. Both were
  subsequently verified retired. Local frame geometry is distinct from the
  remote desktop resolution.
- Configured `-o`: 59/59 windows across desktops 2–24, all 23 initial desktop
  cohorts completed; no failed, skipped or incomplete entries. Elapsed
  2m29.202s (includes confirmation and interactive launch time). This included
  SSH Konsole, local btop, Dolphin SFTP, three VNC and two SDL RDP viewers.
  CLI registration/placement is not a universal assertion of remote login.
- Effective generic CLI placement and registration cadence both 100 ms;
  account broker `JOETOO_KWIND_CORRELATION_SETTLE_MS=100` over system 500 ms.
  The three controls are independent; the account environment override does
  not set CLI polling. The 500 ms broker and 100 ms CLI defaults are retained.
  An explicit 100 ms override on this account is not a fleet recommendation.
- `-S` saved 59 recipes privately. Same-compositor restart preserved all
  59 managed IDs and UUIDs. Immediate `-s` after OpenRC restart returned
  `Broker status unavailable: RegistryStatus failed`; later queries recovered
  with synchronized inventory and all windows present. A subsequent restart
  with `milli_sleep 200` before querying succeeded. Historical request counts
  fell from 118 to 59 on recovery; this is not loss of the active registry.
- A 59-target clean sweep returned complete JSON (56 Wayland, three X11),
  all verified/retired, zero retained registrations/reservations. Elapsed
  8.504s, including confirmation. `-s` and `-l` confirmed empty registry.
  `-r` restored 59/59 with fresh identities in 2m7.483s; 23/23 desktop
  cohorts completed. The three explicit `-m` tests were visually verified,
  including the moved terminal remaining above other windows.
- Automatic graphical startup demonstrated through logout/login, Plasma
  restart and shutdown/power-on. The maintainer did not manually start the
  broker after login. `rc-service -U joetoo-kwind status` reported started;
  `mw r` successfully submitted, invoked and verified an active-window move.
  New session bus and distinct boot times established session/host restart;
  after power-on, recovery ready, synchronized inventory, zero managed
  windows or reservations, and all capabilities present. This demonstrates
  functional auto-start and clean subsequent session state; separate direct
  instrumentation of shutdown-hook invocation was not captured.
- Unequal SDL test used a private temporary copy of the per-run configuration,
  initial client 800x600, remote 1024x768, smart sizing true, NLA and strict
  certificate policy. `-vv -f ... -c` showed the selected config and settings.
  One-shot SSH over and SDL under each completed. Live `/proc/PID/cmdline`
  showed `/sec:nla`, `/cert:deny`, `/size:800x600`,
  `/smart-sizing:1024x768`; viewer was visually below the equal-sized terminal.
  The actual remote resolution was observed in the earlier authenticated
  1024x768 run; the provided unequal-dimension Wayland excerpt establishes
  argument semantics and stacking, not an independent remote resolution
  reading in that same unequal-dimension instance. The temporary file was
  removed by the maintainer.
- After actual Plasma shutdown and power-on, `-r` recovered the durable
  59-recipe snapshot from the prior session, using a private runtime config.
  All 59 new windows present, no missing/uncertain, 59 successful requests,
  all 23 cohorts complete; elapsed 2m26.281s (user 48.785s, sys 14.862s).
  New window UUIDs and IDs beginning at win-001 show fresh instances, not
  reuse of the former compositor registry. A nonfatal KIO D-Bus owner
  diagnostic occurred during Dolphin placement. Local completion is not
  proof of SFTP authentication or remote listing. The maintainer ended with
  the 59-window layout available for normal use.

## q552u01 — installed Wayland/XWayland regression (1920x1080)

This secondary workstation previously encountered a large 0.1.2 sweep
failure. The installed 0.1.3 `-c` planned 58 windows on desktops 2–24;
`-o` completed all 58, all 23 desktop cohorts, zero failed/skipped/incomplete.
The mix included SSH and local terminals, three VNC and two SDL RDP viewers.
The native managed-close effect was available and owned by KWin after service
restart. `-x` returned a complete aggregate response, 55 Wayland and three
X11 targets, all closed/verified/retired. Aggregate state succeeded, reason
verified; `registration_retained=false`, `reservations_retained=false`,
`self_terminal=excluded`. Follow-up output transferred by the maintainer
confirmed zero managed windows or reservations, 58 succeeded launch
requests, synchronized observation (three remaining observed windows,
revision 1090), placement OK and recovery ready. The controller survived.
This is an independent production-scale confirmation of the reporting fix;
it does not prove the precise root cause of the historical 0.1.2 failure.

## slim2 — installed native X11 qualification (1366x768)

The pre-upgrade seven-window 0.1.2 sweep succeeded. After emerging 0.1.3,
`XDG_SESSION_TYPE=x11` and `/usr/bin/kwin_x11` confirmed native X11;
`-V` and `-s` confirmed package/build records and live MATCH. The previous
geometry profile remained user-specific: 90% terminal width, 92% height,
2% offsets, 1% gaps, graphical 1/1/98/94 percent. The gmki91 profile instead
uses 90/94 terminal width/height and graphical 1/3/93/90 percent. The fixed
32-pixel exposure policy and compositor decorations/work area mean
percentages do not imply equivalent usable hit targets on all displays.
No shared default change is accepted on the basis of this comparison.

### Active-window moves

Individual verbose moves succeeded, including desktop 1 left/right
(27,15 and 648,15, 608x706), cross-desktop to desktop 2, left on desktop 2,
and move to desktop 6. Cross-desktop results reported controller focus
`off_desktop`, whereas same-desktop moves reported `already_active`.
An immediate chained sequence succeeded for the first three operations,
then failed for the last two with `Optional move target/source missing or
request stale`. Individual subsequent commands succeeded when the intended
window was active. This is consistent with the active-window contract and
operator selection context; it is not evidence that the broker preserves
an implicit reference to the invoking terminal across desktops, nor proof
of a newly introduced regression. Record the observed diagnostic and
prefer explicit active-target selection in future tests.

### Configured launch, recovery, snapshot and close

`-c` planned 15 SSH Konsole windows, five three-panel cohorts on desktops
4–8 (401x706 each, x=27/441/855, y=15). `-o` completed 15/15 and all five
cohorts in 25.465s. Unmanaged-window exposure warnings on desktop 6 were
consistent with the controller on that desktop; warnings did not admit
unrelated windows to managed ownership. Inventory contained 15/15 present,
all placement succeeded. `-S` saved private last-good recipes.

Two consecutive broker restarts occurred in the supplied command sequence;
the second was followed by direct readiness polling. The exact readiness
predicate was `.recovery == "ready" and .observation.synchronized == true`
on `org.joetoo.KWinBridge.RegistryStatus`, checked using `qdbus6` and `jq -e`.
Probe 7 of 300 passed after six 50 ms sleeps (300 ms accumulated sleep,
not total elapsed time). All 15 original managed IDs and UUIDs were
retained, with synchronized observation and placement IDLE. Future native
instructions must use the bounded [project readiness procedure](../../README.md#native-broker-readiness-after-service-start-or-restart)
instead of assuming a fixed 200 ms delay is sufficient.

First clean sweep: 14/15 verified and retired in 4.979s. The sole unretired
window (win-053, desktop 7 slot 1) reported:

```text
state: dispatch_failed
reason: native_dispatch_failed
helper_exit_code: 4
helper_exit_status: normal
helper_receipt_ok: false
retired: false
aggregate state: partial
registration_retained: true
reservations_retained: true
```

The remaining window was present, not missing or uncertain, with a retained
slot. `-r` correctly refused `managed desktop/slot conflict [win-053]` in
0.890s and launched nothing. A subsequent one-target `-vv -x` succeeded
with verified closure and retirement; the registry and reservations were
empty. The initial helper failure's cause was not determined. The failure
was explicit and non-destructive, rather than lost reporting or an unsafe
retirement. The maintainer accepted the remaining observation without
requiring another corrective release or root-cause investigation.

The next `-r` restored all 15 fresh registrations, all placement successful,
in 22.350s (30 cumulative successful launch requests). A following `-vv -x`
returned all 15 verified closed/retired, no retained registration/reservation,
with `-s`/`-l` empty. A subsequent restore preview of the same snapshot was
explicitly declined at confirmation; no windows launched. This declined
preview does not invalidate the prior successful fresh restore and sweep.

### SDL unequal-dimension native-X11 test

The maintainer copied the selected per-run config to a private temporary file,
appended 800x600 initial client, 1024x768 remote, smart sizing true, NLA and
strict certificate policy, and checked the effective settings with `-vv -c`.
`-L 9 konsole ssh ...` launched an over terminal and `-L 9 sdl-freerdp rdp
... under` launched the SDL viewer. Both placed successfully, native SDL
profile `sdl-x11-a1c-v1`; planned frame (13,7) 1338x721. Initial layout
verified stacking with peer-raise method, peers intact and settled, on
inactive desktop 9. The maintainer visually confirmed viewer under the
same-sized terminal, moved the terminal aside and entered an authenticated
remote GNOME session reporting `Display (MetaVendor): 1024x768, 60 Hz`.
The installed `/usr/bin/sdl-freerdp` process arguments were:

```text
/sec:nla
/cert:deny
/size:800x600
/smart-sizing:1024x768
```

This jointly establishes unequal argument semantics, native-X11 registration,
placement and under stacking, and actual remote resolution for this instance.
The launcher itself continued to report remote authentication unverified,
correctly distinguishing local placement from the independent observation.
Final `-s`/`-l` showed zero managed windows/reservations, 32 successful
requests and synchronized inventory; the temporary config was removed.
The final excerpt confirms cleanup state, not a separate per-target close
receipt for those two particular windows.

## Accepted residual observations and next step

The successful large aggregate close results on two Wayland hosts resolve
the targeted reporting defect at the tested production scale. Native-X11
partial close and retry evidence establishes conservative retention and
subsequent successful complete sweep, not a proven explanation for the
initial dispatch failure. The existing active-window selection contract,
startup readiness gap, resolution-dependent exposure, protected executable
freshness WARN, nonblocking KIO diagnostic and separate remote health
limitations are recorded, not silently waived. Potential targeted V2
investigation belongs in [architecture section 12](../../ARCHITECTURE.md#12-version-2-considerations),
not an automatically opened implementation task. Preserve original V1 safety
invariants and account-specific configuration.

The only remaining action for this maintenance record is review and
integration of the documentation-only administrative closure. The
maintainer's explicit acceptance ends this native testing round. See the
[final handoff](HANDOFF.md) and [task outcome](README.md).
