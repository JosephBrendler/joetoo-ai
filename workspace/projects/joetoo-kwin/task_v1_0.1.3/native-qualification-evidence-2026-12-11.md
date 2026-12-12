# V1 0.1.3 — native development qualification, December 10–11, 2026 (EST)

**Evidence basis:** maintainer terminal transcripts, screenshots, and reported
observations after the [December 10 production baseline](production-scale-evidence-2026-12-10.md).
The final qualified source is `15f63cfcc717a3bc36f1c6ca7c677af338cdd5e4`;
intermediate timings precede the later SDL and version corrections. The
installed release remained 0.1.2 throughout. The primary Wayland workstation
(W), native X11 laptop (X), and secondary workstation (Q) are test-host
labels; actual network and account identifiers remain in private originals.
Dates/times below are local EST unless explicitly UTC. PASS records the
stated evidence, not generalized compatibility or remote-health guarantees.

## N1–N2 — restored Plasma lifecycle and service timing

The previous record left final graphical shutdown/power-on/restart open.
Maintainer subsequently reported successful graphical shutdown/power-on and
restart with Plasma's own D-Bus session and the autostart/shutdown hooks.
No separate OpenRC user bus or Polkit relaxation was needed. Empty user
runlevels were retained. The account's OpenRC environment allowlist includes
DBUS_SESSION_BUS_ADDRESS, JOETOO_KWIND_EXEC, DISPLAY, XAUTHORITY and
XDG_SESSION_TYPE. The inactive desktop entry is 0644 and shutdown script
0755. Service startup and broker readiness are distinct; readiness required
an authenticated synchronized registry with recovery ready, not merely
OpenRC's started state. The new service settle override was exercised on W.
An account setting alone does not prove that an older installed broker uses
it. Manual broker restart and graphical-session lifecycle are separate tests.

## N3 — generic launch timing (W, Wayland)

20 local Konsole recipes across ten desktops, distinct IDs/UUIDs, verified
placement and desktop cohort completion. The following timed successful
runs are directly recoverable from attached logs (additional successful
run reported in the earlier benchmark discussion; not assigned a fabricated
time). The control used default CLI polling; fast/min-poll varied the CLI
cadence, with 100 ms settle for the final experiments. All 20 entries in
each listed run completed, zero failures/skips or incomplete cohorts.

| Configuration/run | Wall time (s) | First-to-last launch (s) |
| --- | ---: | ---: |
| 500 ms settle, control polling | 24.806 | 16 |
| 100 ms settle, control polling | 18.887 | 11 |
| Later control retry | 20.432 | 11 |
| Fast-poll experiment | 19.625 | 12 |
| Min-poll experiment (10/10 ms) | 16.905 | 12 |

Several attempts exited before launch when state/configuration/readiness
preconditions were not met; they are not completed-run benchmarks. Retain
those failures as procedural evidence rather than counting them as successful
launches. Actual settled identity observations are not guaranteed to be
universally safe at reduced intervals; choose conservative defaults for
release. This small sample includes process startup, IPC, validation and
operator confirmation, not isolated correlation latency. The production
qualification used 100 ms settle and 100/100 ms CLI polling rather than
requiring minimum polling. No default timing or geometry change is proposed.

## N4 — 58-window Wayland workload, recovery and aggregate close

W: KWin 6.7.6 Wayland, 1920x1080, 51 SSH Konsole + 2 local Konsole +
3 TigerVNC + 2 SDL RDP windows, desktops 2..24 (23 cohorts). Custom account
geometry from the prior baseline retained (90/94% panel width/height,
1% gaps, 2/2% left/top; graphical 1/3% left/top and 93/90% width/height).

| Run | Completed | Wall time (s) | First-to-last launch (s) |
| --- | ---: | ---: | ---: |
| Installed 0.1.2 baseline, Dec 10 | 58/58 | Not separately recorded | 168 |
| N4a candidate 100/100/100 policy | 58/58 | 143.752 | 129 |
| N4c last-good restore | 58/58 | 144.670 | 129 |

The first-to-last span decreased by 39 s (~23.2%), not a controlled
end-to-end speedup or isolated authentication measure. All 23 cohorts
completed. N4b same-KWin broker restart preserved all 58 managed identities.
The initial large managed-sweep failure exposed the 8192-character CLI
aggregate response limit. The corrective source allowed the verified
aggregate close result (~15,104 characters); all 58 closed/retired, no
uncertain registrations, and the last-good snapshot remained unchanged
through sweep/restore. Restore produced new identities win-199..256 and
preserved recipes/policy. N4d installed broker transition preserved all 58.
N4e installed operation with restored Plasma hooks and empty user runlevels
was reported successful. See [implementation evidence](implementation-acceptance-evidence-2026-12-11.md)
for the separately qualified source correction.

## N5 — native X11 laptop

X: Inspiron 5523, Intel i7-3537U, 7.61 GiB RAM, 1366x768, KWin X11
6.7.6, OpenRC 0.64.1-r1, Python 3.14.10, FreeRDP 3.32.1. Installed native
components and TigerVNC available. N5a–d environment, graphical lifecycle,
checkpoint recovery and development broker verified. Across a different
KWin session, recovery refused the obsolete checkpoint; explicit `-z`
archived/reset it. Same-session restart must not be conflated with that
operation. Account broker settle 100 ms; CLI polling 100/100 ms.

### Diagnostic findings and correction

- Initial missing SSH agent keys and unavailable RDP endpoint corrected
  by maintainer. The larger workstation's account defaults did not fit the
  laptop: VNC maximization/stacking failed. Removing that override from the
  active defaults restored built-in geometry; subsequent run completed 6/7
  with only RDP failing. This is not a reason to change global defaults.
- RDP logs showed `unable to get local issuer certificate (20)` followed
  by TLS refusal and a host-key-change warning. The old cached self-signed
  certificate was not a substitute for the new CA-issued leaf. The local
  trust-directory traversal/record readability problem was corrected by
  the maintainer (directories 0755 and public CA certificates 0644; existing
  hashed CA links retained). The FQDN then worked with NLA and strict policy;
  no trust bypass or CA bundle replacement was needed.
- With remote 1024x768 and initial client 1024x768, the viewer registered
  but exceeded the 1366x732 work area vertically and entered maximized mode;
  placement rejected that special mode. Merely requesting a smaller initial
  client through the old mapping did not solve the problem. Verified SDL3
  3.32.1 source (`client/SDL/SDL3/sdl_context.cpp`, lines 194–213) saves
  DesktopWidth/Height for the local window and uses SmartSizingWidth/Height
  for the remote desktop. Reversed-setting diagnostic (remote 800x600,
  initial 1024x768) generated `/size:800x600 /smart-sizing:1024x768` and
  succeeded, with remote fastfetch 1024x768. This was diagnostic only, not
  the intended configuration semantics. The correction was source-qualified
  and synchronized before final N5e.

### Corrected N5e–i results

Original private plan `N5-x11.conf` SHA-256
`6d561a51ae8509896df10d5d5ed7c26a0eea6d490cb43bd05775150685e73424`;
corrected `N5-x11-corrected.conf` SHA-256
`4bb6e570d2a903518111fddf32ac6701283172312697cbdb5e302f15c925384b`.
Original retained; corrected plan uses FQDN, remote 1024x768, initial
800x600, smart sizing enabled, strict/NLA. It uses unchanged built-in
geometry (90/92% terminal, 1% gaps, 2/2% origin; 1/1% graphical origin,
98/94% graphical size). Two panels at (27,15) and (648,15), 608x706;
full panel (27,15) 1229x706; viewer (13,7) 1338x721. These defaults differ
from W's custom geometry. No geometry redesign or maximization bypass.

| Gate | Result |
| --- | --- |
| N5e | Retired prior seven diagnostic registrations; empty registry; launched seven new windows win-030..036 across desktops 2..5, all four cohorts verified. Wall time 55.786 s, launch span 47 s. |
| N5e RDP | Actual `/size:800x600` and `/smart-sizing:1024x768`; remote Ubuntu 26.04.1 GNOME 50.1/Mutter Wayland display 1024x768 at 60 Hz independently observed at 17:48. Viewer under SSH panel and usable. |
| N5f | Same-compositor development broker restart preserved all seven IDs, UUIDs, assignments and recipes; ready/synchronized/no uncertainty. |
| N5g | Private last-good snapshot saved at 17:54:12; all seven eligible recipes and policy, no runtime identity or credential persistence. |
| N5h | Seven verified removals, empty registry, restore win-037..043 with new identities and exact recipe/slot/placement parity; four cohorts, same corrected SDL args. Wall 103.092 s, launch span 33 s. |
| N5i | Exact seven managed identities retained on transition to installed 0.1.2 broker. Service override disabled, 100 ms setting retained for later upgrade, build-info MATCH. |

Initial local client rectangle before placement was not independently
measured. Broker remote session state remains unverified by design. The
maintainer visually confirmed restored arrangement parity; restored remote
credentials are not saved or implied by placement. Operator estimates ~30 s
of restoration time was confirmation delay; retain measured 103.092 s,
not a substituted adjusted benchmark.

N5h emitted repeated Qt locale warnings because the test block set
`LC_ALL=C`. Qt fell back to C.UTF-8; the maintainer's locale verifier
confirmed intentional system baseline LANG=en_US.UTF-8, LC_CTYPE=C and
LC_COLLATE=C, with interactive LC_CTYPE=en_US.UTF-8 and LC_ALL unset.
The verifier itself notes inherited interactive LC_CTYPE can produce a false
negative. No system or software change indicated. Preserve the graphical
interactive locale in native commands; use LC_COLLATE=C selectively.

## N6 — targeted corrected Wayland regression

W retained 57/57 of the earlier 58 restored registrations (one VNC viewer
had independently exited). X and Q workloads could be cleared by maintainer;
competing RDP connections were released. On Q, installed 0.1.2 `-x` rejected
with `Managed close rejected or native adapter unavailable; nothing authorized`;
individual `-d` succeeded and maintainer swept using a loop. This is consistent
with the already corrected aggregate limit, **not a proved diagnosis on Q**.
Git synchronization alone does not update installed software. Carry a large
installed sweep on Q forward to release acceptance, not another development
change. The maintainer reported newer VNC authentication displaces older
viewers of the same server; sharing policy is a plausible explanation,
not proved server configuration or joetoo-kwin defect. No sharing redesign.

| Gate | Result |
| --- | --- |
| N6a–b | Clean source, native Wayland; installed broker ready, 57 present, competing RDP sessions released. |
| N6c | Installed-to-development broker restart preserved all 57 exact identities. |
| N6d | Private `N6-wayland-rdp-corrected.conf`, SHA-256 `2d00510027fdfa752838ad049dea79f37718fa2bfb76d4bd964f7c455664165b`; dry run verified 1920x1080, unequal 800x600 local / 1024x768 remote, strict/NLA, explicit Wayland, 100/100 polls. |
| N6e | Old viewer win-231 closed; win-257 created in desktop 15 slot 2, frame (19,32) 1785x972, under SSH panel. 56 peers unchanged. `raise_peers` settled, peers intact; local placement and stacking verified. Actual SDL arguments `/size:800x600 /smart-sizing:1024x768`; elapsed 30.367 s. |
| N6f | win-257 individually closed/retired, exact 56-peer parity, no failures, recovery ready. |
| N6g | Original account service configuration restored byte-for-byte; installed broker recovered all 56 identities, no uncertainty; source clean at 15f63cf. |

The protected `/proc/PID/exe` freshness warning was present on W; built,
installed and running KWin 6.7.6 agreed. It is a documented limitation,
not proof of a binary freshness match or reported version mismatch.

### Independent additional remote observations (Dec 11)

| Launch | CLI / broker | Policy | Actual remote observation |
| --- | --- | --- | --- |
| N6e | Development / development | Explicit unequal N6 config | Maintainer observed 1024x768/usability; intended screenshot/transcript did not arrive. Local argv and placement independently recorded. |
| 20:08:35 | Installed / installed | Account defaults | 20:10:26 remote fastfetch 1024x768 at 60 Hz, GNOME 50.1, usable; initial under stacking shown, win-258 later closed/retired. |
| 20:14:05 | Development / installed | Account defaults | 20:15:20 remote fastfetch 1024x768 at 60 Hz, same GNOME; under stacking and manual activation shown. |

The latter two distinct screenshots are not evidence of the explicit
unequal N6 settings; no argv capture for those two. The final development
CLI/installed broker observation establishes useful cross-version behavior.
Taken together with X's independent corrected-argv and remote display proof,
W's corrected-argv/geometry/stacking/closure and maintainer confirmation,
this is sufficient for development acceptance as agreed in review. During
installed 0.1.3 acceptance capture unequal arguments and remote resolution
in the same Wayland run. No repeated development test required solely for
lost attachments.

## Private evidence index

These are original conversation attachment names, not repository paths or
public raw logs. Retain privately; normalized evidence in this document
omits accounts, endpoints, credentials, private paths and opaque UUIDs.

- N3/N4: `Pasted text(20261211-011625).txt`,
  `Pasted text (2)(20261211-012012).txt`, `Pasted text(20261211-013102).txt`,
  `Pasted text(20261211-013605).txt`, `Pasted text(20261211-014057).txt`,
  `Pasted text (2)(20261211-014735).txt`, `Pasted text(20261211-030014).txt`;
  inline restart/lifecycle and timing results from the ongoing conversation.
- N5: `Pasted text(20261211-043414).txt`, `Pasted text(20261211-052958).txt`,
  `Pasted text(20261211-055647).txt`, `Screenshot_20261211_021333.png`,
  `Screenshot_20261211_173814.png`, `Screenshot_20261211_173834.png`,
  `Screenshot_20261211_173850.png`, `Screenshot_20261211_173904.png`,
  `image(20261211-224906).png`, `Pasted text(20261211-234509).txt`; inline
  corrected plan, launch, argv, restart, save and installed rollback outputs.
- N6: `Pasted text(20261212-001037).txt`, `Pasted text(20261212-004534).txt`,
  `image(20261212-004604).png`; inline restart, config, close and rollback.
  The later `005417` text and `005357` screenshot duplicated the earlier
  attachments, not independent remote-resolution evidence. The later genuine
  `image(20261212-010940).png`, `image(20261212-011123).png`,
  `image(20261212-011458).png`, `image(20261212-011601).png` and inline dated
  fastfetch output distinguish the two subsequent runs.

## Disposition

N1–N6 development qualification complete with the evidence qualifications
above. W and X returned to installed brokers without unintended loss; X/Q
later swept by maintainer to release endpoints, W subsequently launched an
additional RDP viewer. These are point-in-time observations, not guarantees
of future window counts. No further pre-merge native experiments or code
changes indicated. See [task status and release checklist](README.md) for
maintainer acceptance, PR/merge, official integration and installed QA.
