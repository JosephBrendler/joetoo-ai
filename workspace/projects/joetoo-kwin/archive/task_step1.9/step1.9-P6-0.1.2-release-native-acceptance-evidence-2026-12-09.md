# Step 1.9 P6 — 0.1.2 release and installed native acceptance

**2026-12-09 EST — functional qualification complete; accepted V1 production
baseline with explicit residual findings; subsequent administrative closure
and merge completed (see archival note below).** This record consolidates maintainer-reported commands, outputs and
observations since the signed pre-release documentation checkpoint. It does
not authorize deployment, repository changes by agents or future V2 work.

## 1. Baseline and evidence custody

- Development branch `task/joetoo-kwin-step1.9-source-release` in `joetoo-ai`;
  B2 `cac08d4`, combined B2/C/D/E source acceptance
  `ed02a51549b60b71dbf37bfabd17348a1fbc7f09`; pre-release administrative
  checkpoint `58f20dd960bf1218e95ba4cb12cfb736cac33f65` signed/pushed.
  The latter is the verified branch head at preparation of this record.
- [Corrective source acceptance and original installed checklist](step1.9-P6-0.1.2-corrective-source-acceptance-evidence-2026-12-08.md):
  actual final 1,248 Python and 180 JavaScript regressions passed; actual
  contextual lint accepted. No new source file or MANIFEST entry required.
- Earlier [0.1.0 production qualification](step1.9-P6-production-qualification-evidence-2026-12-06.md),
  [0.1.1 native findings](step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md),
  [Correction A](step1.9-P6-build-info-correction-evidence-2026-12-07.md)
  and [source release acceptance](step1.9-source-release-acceptance-evidence-2026-12-06.md)
  remain historical evidence, not open implementation instructions.
- Release/native operations were performed by the maintainer, not the cloud
  agent. The selected outputs below are transcribed or summarized from the
  December 8–9 conversation and its attached staging, tarup, overlay, emerge
  and native launch logs. The q552u01 configured launch transcript and desktop
  screenshot dated December 9 corroborate the integrated test. Raw private
  logs, screenshot, runtime checkpoint, authentication material and remote
  session contents are not published in this public repository.

## 2. Curated source release (December 8–9)

Maintainer ran `tools/joetoo-kwin-stage-upstream` using joetoolkit 1.0.26 from
its development project, targeting `joetoo-upstream/dev-util/joetoo-kwin`.
The MANIFEST ingested 88 rows, validated 53 transfer entries, and remained
unchanged at target. All four pre-release checks passed: license manifests,
native CMake copyright heading, packaged CLI/service lookup paths, and no
unlisted source files. The four operation summaries were:

| Mode | Operations | Failed |
| --- | ---: | ---: |
| plan | 108 | 0 |
| apply | 268 | 0 |
| verify | 108 | 0 |
| release-check | 112 | 0 |
| Total | 596 | 0 |

The nine expected updated target paths were `ARCHITECTURE.md`, `README.md`,
`docs/joetoo-kwin_user_manual.md`, `joetoo-kwin`,
`libexec/joetoo-kwin-launch-functions`, `libexec/joetoo-kwin-plan-functions`,
`libexec/joetoo_kwin_rdp_launch.py`, `libexec/joetoo_kwin_recovery.py`, and
`user-init.d/joetoo-kwind`. Staging verified bytes and modes, and the release
check ingested 53 files. A timestamped private backup was retained. Unrelated
existing upstream edits and untracked files were excluded from the release
commit. There was no new production source inventory path.

`tarup joetoo-kwin` ran as the maintainer from `joetoo-upstream/dev-util`:
SPDX cache v3.29.0, 708 identifiers, HTTP 304 validated; 15 staged directories,
55 files, archive rooted at `joetoo-kwin/`, bzip2 archive creation and cleanup
succeeded. The 55 files are the 53 curated inputs plus root `LICENSE` and
`LICENSES/GPL-3.0-or-later.txt`. No historical task, test, POC or compiled
artifact was included. `tarup-001` remains separate toolkit work.

| Archive custody / publication | Observed result |
| --- | --- |
| `joetoo-kwin-0.1.2.tbz2` | 366,134 bytes |
| SHA-256 | `ae3b1b6d9902756bc04055d61f97daa40df063e4995c31bc2912e7ef9f01df09` |
| `bzip2 -t` | PASS |
| Extracted non-directory inventory | 55 files |
| Extracted source byte comparison excluding generated license payload | PASS (`diff -qr`) |
| Root LICENSE / packaged license bytes | Root comparison PASS; tarup license payload present |
| Retention | 0.1.1 retained (356,545 bytes); 0.1.0 moved outside release tree with maintainer approval |
| Signed upstream commit | [`e1c94bf7`](https://github.com/JosephBrendler/joetoo-upstream/commit/e1c94bf7) (11 files, +1,615/-542), pushed from `9c9d1032` to master |

Independent archive mode parity was not separately measured after extraction;
staged source mode parity was verified by the transfer tool. No claim is made
that the tarup log itself proves every license byte or future tool behavior.

## 3. Overlay integration and installed package identity

The maintainer published [`2497227f`](https://github.com/JosephBrendler/joetoo/commit/2497227f)
from `bf7037fc` (five files, +24/-14, including Git's rename heuristics for
0.1.0 to 0.1.2 ebuild/cache). The installed package now generates its version
from `${PVR}` in `src_install`:

```bash
printf 'BUILD="%s"\n' "${PVR}" > "${T}/BUILD" || die
# installed via doins into /usr/share/${PN}
```

The maintainer subsequently corrected the duplicate binpkg-use guidance to
include `--buildpkg-exclude` in signed/pushed overlay commit
[`28b29337`](https://github.com/JosephBrendler/joetoo/commit/28b29337)
(two files, +2/-2; ebuild and cache, no Manifest change). Intervening unrelated
labwc metadata commit `336fe402` was not part of joetoo-kwin. The older 0.1.1
guidance still has the duplicate option; no change to that historical release
is required for 0.1.2 acceptance. `pkgcheck` reported only PythonCompatUpdate
for python3_15 on 0.1.1 and 0.1.2. KEYWORDS remains empty; local maintainer
acceptance is not a general Gentoo stabilization claim.

### gmki91 (native X11)

- Overlay sync reached `28b2933`; actual `emerge -av joetoo-kwin` selected
  source ebuild upgrade from 0.1.1 to 0.1.2 (not a binary package).
  USE `dolphin konsole rdp sdl-freerdp sftp ssh tigervnc vnc x11`,
  PYTHON_TARGETS python3_13 and python3_14. Both native variants compiled
  against automatically selected KWin 6.7.6 SDKs (GCC 16.2.1, Qt 6.11.3).
- Wayland build used `JOETOO_KWIN_X11=OFF`, native X11 used `ON`;
  `JOETOO_KWIN_X11_BUILD_HELPER=OFF` in both. The Wayland build nevertheless
  built the common helper (8 Ninja steps); X11 built only its effect (4 steps).
  CMake MANDIR/INFODIR warnings were nonfatal. Package test phase restricted;
  source acceptance tests were not rerun by Portage.
- Portage checked 55 files for collisions, merged 0.1.2 and safely unmerged
  0.1.1. Installed `/usr/bin/joetoo-kwin`, `/etc/user/init.d/joetoo-kwind`,
  `/usr/libexec/joetoo-kwin-close-x11` and both effect files under
  `/usr/lib64/qt6/plugins/{kwin,kwin-x11}/effects/plugins/joetoo_managed_close.so`.
  Installed BUILD was root:root 0644, 14 bytes, `BUILD="0.1.2"`; actual CLI
  banner 0.1.2. Both schema-1 build-info records name their matching SDK,
  compositor and installed package. No automatic user service or config
  activation was reported by Portage.
- Actual `portageq envvar` confirmed `--usepkg-exclude` and
  `--buildpkg-exclude` include `dev-util/joetoo-kwin` despite global
  buildpkg/getbinpkg/binpkg-signing features. Initial GPG pinentry was seen;
  no 0.1.2 package was found under the binpkg directory for gpkg, tbz2 or xpak
  in the two maintainer checks. This is the concrete gmki91 source-only
  verification, not a universal Portage guarantee.
- Fresh logout/login, KDE 6.7.6 native X11; kernel
  `6.18.62-gentoo-dist-hardened-joetoo`. `XDG_SESSION_TYPE=tty` did not
  identify the actual compositor; installed build-info reported MATCH.

### q552u01 (Wayland, with XWayland client)

- Maintainer reported 0.1.2 installed and fresh logout/login; `eix -Ic` shows
  0.1.2 dated December 9. `cat` verifies `BUILD="0.1.2"` and both schema-1
  build records: `kwin_wayland`/`KWin`/`kde-plasma/kwin-6.7.6` and
  `kwin_x11`/`KWinX11`/`kde-plasma/kwin-x11-6.7.6`, SDK version 6.7.6 each.
  CLI banner 0.1.2. KDE 6.7.6 Wayland, `XDG_SESSION_TYPE=wayland`, kernel
  `6.18.63-gentoo-dist-hardened-joetoo`. Toolkit aliases refreshed and used.
- Full q552u01 emerge transcript, effective USE flags, independent binpkg
  exclusion and generated package absence were not supplied for this round.
  Both records are installed, so do not infer a `-x11` build on this host.
  Prior installed-image and source-tree evidence remains separate.
- A reports accepted WARN with built/installed/running versions all 6.7.6:
  `Executable freshness unverified (protected /proc/PID/exe); restart graphical session after KWin package changes.`
  Actual fresh session established operational assurance; executable freshness
  was not independently verified. No permissions/kernel/ptrace change.

## 4. C automatic native effect activation and reuse; A/D preserved

On gmki91, before actual OpenRC user-service start, supported=true,
loaded=false, KWin unique owner `:1.11`, no native close owner, broker
RegistryStatus unavailable. Actual service start printed:

```text
* Loading native KWin effect [joetoo_managed_close]
* Native managed-close effect available and owned by KWin
* Starting joetoo-kwind ... [ ok ]
```

Effect then loaded=true, both unique owners `:1.11`. Stop left the effect
loaded, start reused it, broker synchronized (three historical reservations
still fenced pending B2). No manual load or development restart/install.

On q552u01, `mw l` before user-service start failed because SubmitMove was
unavailable. The actual OpenRC start automatically loaded the native effect,
created the private runtime directory and started the broker. Effect loaded
true, both owners `:1.9`, service started. At 16:07 EST, following a roughly
14-hour interval, stop preserved loaded=true and restart printed native
availability/ownership (no load needed). Immediate `jk -s` failed with
`Broker status unavailable: RegistryStatus failed`; subsequent production
launch and all subsequent status queries succeeded. No intervening manual
effect activation or service remediation. This observed readiness gap is
accepted for V1 and retained for later improvement; exact latency/cause not
measured. A warning and D banner remained correct throughout.

## 5. B2 positive obsolete reset and current-session refusal

### gmki91 genuine obsolete checkpoint

The maintainer retained a real obsolete 0.1.1 checkpoint privately, 7,336
bytes, regular file mode 0600, uid/gid 1000, one link. Before reset, active
bytes matched the genuine saved fixture, SHA-256
`baad30045397043101384d99ce8bf5cb916d8119b6ac810d493ee39202aab765`.
Three missing historical managed records were reserved, observation synced,
recovery `different_compositor_session`. No corresponding actual windows
were observed by the maintainer. This is not a fabricated checkpoint or a
restorable recipe snapshot.

- Decline `-z` with `n`: exit 1; service started, exact checkpoint bytes
  unchanged, historical records and recovery fence preserved.
- Confirm `-z` with `y`: stop, exact private archival, restart and bounded
  readiness check succeeded; ready on check 3/200 (not a wall-time
  measurement); exit 0. Archive name
  `managed-windows-abandoned-20261209-003234-8BX9DFv3.json` under private
  XDG state `joetoo-kwin/checkpoint-archive/`; 7,336 bytes, owner and mode
  preserved, one link, matching SHA-256 and `cmp` against fixture. The
  fixture and archive remain privately retained. Broker synced, ready,
  zero retained reservations, observation revision 28.
- Post-reset `-L 7 konsole local bash`: `win-001`, desktop 7 slot 1, layer
  over, frame `(19,10) 1881x1015`; all placement/focus checks passed.
- Live current-session `-z`: refused before confirmation, exit 2,
  `Historical compositor may still be live; checkpoint preserved`;
  checkpoint hash unchanged
  `6b45ddf2f8eb8e0b186ec01be0433c968679d6196d2f25cab1f677cbd614e57e`.
  Managed window remained present, broker ready. `-d win-001` then returned
  verified close, backend x11, retired true, no retained reservation.

### q552u01 current-session protection

At 16:07:23 EST, `-L 7 konsole local bash` registered `win-001`, desktop 7
slot 1, frame `(19,10) 1881x1015`, placement/focus verified. `-z` refused
current/live-historical state before confirmation, exit 2, identical
SHA-256 before/after:
`38202903083eee221b6e4c86d9cc2aaa192b602587a965a0d723b1c8f3bf8c53`.
Window remained present, broker ready. `-d win-001` exit 0, close receipt
`ff1f885578b24e36a52745fd656d62e5` reports `backend=wayland`, verified,
closed, retired=true, no retained registration/reservation. Native Wayland
managed-close proof. Broker observation revision 41, empty and ready.

Positive obsolete reset and decline were intentionally not repeated on
q552u01. The two-host integrated snapshot workflow below demonstrates
subsequent functioning, not a byte comparison of pre-existing durable
snapshot/history or configuration before and after B2. The independent
before/after durable data checksum and original pre-reset snapshot restore
were not performed in this round; do not overstate those preservation checks.
The source contract and earlier regressions remain applicable.

## 6. E configured RDP mission lifecycle and retention

### gmki91, native X11, 00:40–01:05 EST

Baseline: no RDP worker/viewer and no `joetoo-rdp-*` mission directories.
Two independent successful configured launches:

| Managed ID / desktop | Worker PID | Viewer PID | Mission directory |
| --- | ---: | ---: | --- |
| win-002 / 7 | 2786315 | 2786316 | `joetoo-rdp-waaghciw` |
| win-003 / 6 | 2787464 | 2787465 | `joetoo-rdp-d9rvrj6r` |

Manual titlebar closure of win-002 removed its worker/viewer/directory and
retired registration, with win-003 and its original PIDs/directory intact.
`-d win-003` returned verified native x11 close, retired=true and no retained
reservation. Both coordination directories gone without another RDP launch;
final `ps -p` confirmed all four PIDs absent. Broker empty, 3 successful
requests, synchronized, revision 81, recovery ready. The private empty
`joetoo-kwin-launch.lock` is intentionally retained for serial launch
exclusion; `flock -n ... echo ...` passed, exit 0. Do not unlink its inode.

Controlled unsuccessful mission: `ss -ltn 'sport = :1'` showed no listener;
`-L 7 sdl-freerdp rdp rdp://joe@127.0.0.1:1` was confirmed and failed with
exit 1 at 00:58:30. CLI correctly reported `Window failed; layout is incomplete`
and `Owned pending mission ended cleanly; continuing incomplete serial plan`.
No worker/viewer survived, no reservation retained, 4 requests (3 succeeded,
1 failed), revision 100, ready. Under defaults (86,400 s / 20), private
`joetoo-rdp-vvgkbfi_` remained (0700, files 0600, reported total 24 KiB):
`ack`, `job`, `status`, `worker.stderr`, `mission_resolved`, `frontend_done`,
`worker_exited`. Lifecycle records agreed on the nonce and worker identity:

```text
mission_resolved: normal=false, worker_pid=2799326, worker_start=10429676
frontend_done: completed=false, frontend_pid=2799325, frontend_start=10429669
worker_exited: worker_pid=2799326, worker_start=10429676
```

Created a private disposable copy of the per-run config, appended
`rdp_mission_retention_limit=0`, `bash -n` passed. Actual `-f` RDP launch at
01:04:35 returned 0, registered `win-004` on desktop 7; old diagnostic
`joetoo-rdp-vvgkbfi_` was pruned, new live `joetoo-rdp-ktuhzekc` preserved.
Manual closure removed the new mission directory and all processes; no
managed registrations, revision 118, 5 requests (4 successes, 1 deliberate
failure), no Busy/uncertain, ready. Temporary config removed; ordinary config
not edited. This tests the count-zero override natively. Default nonzero
count and age limits are covered by previously accepted focused source
regressions; not independently stressed natively. No deletion of unproved
or active missions is authorized. Housekeeping is opportunistic at actual
RDP frontend invocation, not a background periodic service.

### q552u01, native Wayland, 16:16 EST

Baseline empty. Two independent configured launches succeeded:

| Managed ID / desktop | Worker PID | Viewer PID | Mission directory |
| --- | ---: | ---: | --- |
| win-002 / 7 | 1300877 | 1300878 | `joetoo-rdp-ccmyxb9x` |
| win-003 / 6 | 1301840 | 1301841 | `joetoo-rdp-3lrz_y5f` |

Manual titlebar close of win-002 removed its directory, worker, viewer and
registration; win-003 and original PIDs/directory remained. `-d win-003`
exit 0, close receipt `c6ccf56a13194824b3851360a39038b8`, backend **wayland**,
verified closed/retired, no registration/reservation retained. Both processes
and directories absent in subsequent find/ps. Broker empty, 3/3 requests
succeeded, synchronized revision 57, ready. This is native Wayland SDL,
not XWayland; do not force explicit RDP x11 backend against a Wayland
compositor. Native unsuccessful diagnostic retention/count-limit test was
not repeated on q552u01 because gmki91 already established that behavior.

### Explicit XWayland close, q552u01, 16:58 EST

`-L 7 vncviewer ssh ssh://joe@x401/display/2` succeeded, win-004, live
`joetoo-vnc-_lxq7fwc`. `-d win-004` exit 0, receipt
`4f530d361ccb496085927f2e9a789ae6` reports backend **x11** while KWin is
native Wayland, verified closed/retired, no reservations. Mission directory
absent, broker empty, 4/4 successful requests, revision 67, ready. This
establishes XWayland managed-close coverage. VNC dedicated SSH process exit
was not independently sampled in this test; directory removal and verified
close are the observed results.

## 7. Integrated production launch/save/sweep/restore on both hosts

The maintained aliases now use `jk=joetoo-kwin`, `ow=joetoo-kwin -o`,
`cw=joetoo-kwin -x`, `mw=joetoo-kwin -m`. These are a separate joetoolkit
release/upgrade, not joetoo-kwin source changes. Both hosts successfully
exercised `-c`, `-o`, `-l/-s`, `-S`, `-x`, `-r` with six supported
application/mode pairs and nine windows. Original desktop groups 14,5,7;
restore canonical order 5,7,14. Display 1920x1080, terminal width budget
90%; 20 desktops on gmki91, 18 on q552u01. Frames in plan on both hosts:

| Desktop/slot | Recipe category | Layer | Frame (x,y,w,h) |
| --- | --- | --- | --- |
| 14/1 | Konsole local btop | panel | 38,21,854,491 |
| 14/2 | Konsole SSH | panel | 911,21,854,491 |
| 14/3 | Konsole SSH | panel | 38,522,854,491 |
| 14/4 | Konsole SSH | panel | 911,522,854,491 |
| 14/5 | TigerVNC SSH | under | 19,10,1881,1015 |
| 5/1 | Konsole SSH | panel | 38,21,854,993 |
| 5/2 | Dolphin local /tmp | panel | 911,21,854,993 |
| 5/3 | Dolphin SFTP | under | 19,10,1881,1015 |
| 7/1 | SDL FreeRDP | under | 19,10,1881,1015 |

| Stage | gmki91 (00:35–01:11 EST) | q552u01 (16:07–17:05 EST) |
| --- | --- | --- |
| Dry run | 9 recipes, no launches | 9 recipes, no launches |
| Configured launch | 9/9, win-005..013; rev 168 | 9/9, win-005..013; rev 100 |
| Stacking/focus | 3/3 groups | 3/3 groups |
| Save | exit 0 | exit 0 |
| Sweep | exit 0, 9/9 x11, receipt `f8e27a27fc564df8948b6671f39ff032` | exit 0, 8 wayland + 1 x11, receipt `c4eebbad92c3497791b3e93175d93d19` |
| After sweep | zero records, directories absent, rev 181 | zero records, directories absent, rev 186 |
| Restore | exit 0, 9/9 win-014..022, new UUIDs | exit 0, 9/9 win-014..022, new UUIDs |
| Final requests | 23: 22 succeeded, 1 deliberate failure | 22: 22 succeeded |
| Final broker | 9 present, no missing/uncertain, synchronized rev 229 | 9 present, no missing/uncertain, synchronized rev 219 |
| Placement/recovery | OK / ready | OK / ready |

Private snapshot names recorded by maintainer:

- gmki91 `snapshot-20261209T060939.302812907Z-6c997d646fe729baa16cfbe34ce5dee0.conf`
- q552u01 `snapshot-20261209T220331.900461208Z-fa77f991dc268890791415eb7d194461.conf`

Both saves reported that manual geometry and remote authentication are not
saved. Restore recalculates the intended frames from saved recipes/policy and
sorts by desktop, then slot (`joetoo_kwin_persistence.py` `entries.sort`),
not original inter-desktop execution chronology. Original recipes, slots,
layers and planned geometry reproduced. Both hosts left the restored layout
available for normal use. Launch/placement proof is not proof of remote
connection health. The q552u01 17:02 screenshot shows the SFTP Dolphin
remote listing and a connected SSH terminal on nuthuvia. Maintainer manually
resized Konsole to expose underlying SFTP content; restore returned to
854x993 calculated panel geometry. Other remote application health not
independently exhaustively verified. Do not publish raw screenshot.

## 8. Residual findings and maintainer dispositions (December 9)

The maintainer explicitly agreed to the proposed dispositions in conversation
after the integrated tests. No additional V1 corrective release is required
for this bounded acceptance. These are not authorizations to start V2 work.

| Finding | Evidence and disposition |
| --- | --- |
| Fractional geometry verification timeout | q552u01 first post-service-start `mw l` reported `placement confirmation timed out: desktops=[1] geometry={'x': 38, 'y': 21, 'width': 854, 'height': 992.9999999999999}`. Seven subsequent moves passed, including four verbose alternating moves with exact 854x993 and expected x=38/911; gmki91 l/r passed. Broker `_advance_placement()` uses `all(geo[key] == r[key] ...)`; 992.9999999999999 differs from 993 by ~1.14e-13 logical pixel. Known intermittent verification defect/false-negative risk, retain for targeted remediation. Exact equality is a plausible causal mechanism, not a reproduced root-cause proof; startup timing cannot be excluded. Review other affected geometry comparisons and use tightly bounded precision handling with exact UUID/desktop/identity gates unchanged. Do not simply increase timeout or introduce broad pixel rounding/tolerance. |
| OpenRC startup readiness | q552u01 immediately after service restart `RegistryStatus failed`, then operations succeeded; also observed in 0.1.1. Native effect startup/owner proof passed. Defer readiness improvement; distinguish service-started from broker-ready, no measured gap duration or confirmed cause. No repeated startup failure is inferred. |
| gmki91 KIO socket diagnostics | During initial launch and restore, `kf.kio.core.connection: Socket not connected QLocalSocket::PeerClosedError` and `An error occurred during write. The worker terminates now.` Dolphin windows registered/placed; cause and gmki91 remote listing health not independently established. Nonblocking diagnostic. q552u01 screenshot corroborates SFTP functionality there, not gmki91 warning cause. |
| Additional gmki91 KIO PreviewJob output | After successful 01:11 restore and before separate joetoolkit tarup work: missing `/tmp/distccd_db1ff294.o`, `/tmp/distcc_d9ccf294.stderr`, `/tmp/distcc_d916f294.stdout` in `kf.kio.gui: PreviewJob subjob had an error`. Likely transient local distcc files removed before preview, not qdbus output or evidence of a failed broker operation. Exact cause unproved. Nonblocking; separate from KIO socket diagnostic. |
| Separate `/tmp/joetoo-sdl-registration-*` retention | q552u01 local Dolphin /tmp screenshot shows multiple registration diagnostic directories, including older ones. These are SDL registration/backend evidence, e.g. stdout.log, not XDG runtime RDP mission coordination. Correction E intentionally does not prune them. V2 review: assess necessary retention and bounded ownership-aware cleanup, preserve useful failure diagnostics and live/unproved resources. No indiscriminate deletion. |
| Restore desktop group order | Expected: configured order 14,5,7 versus snapshot canonical desktop/slot order 5,7,14; same intended per-desktop recipes, geometry and slots. |
| Unmanaged exposure warning | q552u01 restore warned of unmanaged overlap for desktop 5 slots 1..3; launch succeeded. Maintainer believes the unmanaged window was Spectacle left on desktop 5 after screenshot; not independently identified. Expected advisory, not permission to move/close unmanaged windows. |
| Desktop 14 layer budget 5/4 | Expected explicit-layer advisory; four panels and one underlay allowed and verified. |
| Protected `/proc/PID/exe` | Previously accepted A warning/compatibility decision: all version records match, executable freshness unverified due to protected link. Fresh graphical session corroborated; no kernel weakening. |

Retain the first, second and separate registration-diagnostic lifecycle
items in future V2 considerations, along with existing deferrals. Keep the
KIO diagnostics as observed nonblocking notes, not a demonstrated product
correctness defect. No change to accepted architecture/authority boundaries.

## 9. Final acceptance matrix and evidence limits

| Item | gmki91 X11 | q552u01 Wayland/XWayland |
| --- | --- | --- |
| 0.1.2 installed version, D BUILD | PASS | PASS |
| A compatibility | MATCH | accepted WARN |
| B2 genuine obsolete reset / decline / archive | PASS | not repeated |
| B2 live/current refusal | PASS | PASS |
| C automatic activation, pinned KWin owner, reuse | PASS | PASS; immediate status gap noted |
| Native X11 / Wayland close | X11 PASS | Wayland PASS |
| XWayland close | not applicable | PASS via TigerVNC |
| E normal / managed RDP cleanup and isolation | PASS | PASS |
| E failed-mission diagnostic retention / zero-count pruning | PASS | not repeated |
| `-m l/r` | PASS | PASS on repeat; one intermittent finding |
| Configured launch/save/sweep/restore | 9/9 | 9/9 |

Acceptance is for the installed tested V1 package and applicable KWin 6.7.6
native backends, not all conceivable configurations, fleet-wide deployment,
KWin 6.8 or future SDK revisions. Keep the per-host source rebuild policy.
No root broker, manual effect prerequisite, permission relaxation or POC
bypass was needed. Preserve earlier installed-image/source QA records;
this round did not independently re-audit every installed file/mode/license,
run a new ebuild `-x11` variant, or capture q552u01's full emerge/binpkg
policy verification. See Sections 2–7 for the exact observed coverage,
including archive mode limits, B2 durable-history comparison gap, remote
connection-health limits and VNC transport sampling gap. These are evidence
limitations, not additional demonstrated failures. Do not imply that absence
of a log proves an unperformed check passed.

## 10. Administrative disposition and next actor

P1–P5 remain accepted; P6 release integration and native functional
qualification complete with agreed limitations. Version 1 production
baseline 0.1.2 accepted. The original 27/27 audit and supplemental corrective
source acceptance remain closed. No new production source modifications,
regressions or repeat native testing are required solely to record this
checkpoint. Both restored nine-window arrangements may remain in use.

1. Maintainer reviews this evidence and status-only patch, signs and publishes
   it on the active branch, while evidence remains in `task_1.9/`.
2. Prepare a separate administrative patch against that accepted checkpoint:
   archive the complete task directory at `archive/task_step1.9/`, repair
   all live references (including relative paths from the archive), preserve
   historical pinned URLs, mark Step 1.9/V1 complete and carry forward the
   agreed deferred findings. Archived HANDOFF is historical, not active.
3. Maintainer reviews, signs and publishes the archival checkpoint, then
   completes the final PR/merge. Do not claim merged before actual merge.
   Fleet deployment and V2 work remain separate maintainer decisions.

Dispatcher at the evidence checkpoint: [HANDOFF](HANDOFF.md). See [task README](README.md),
[project status](../../README.md), [development plan](../../DEVELOPMENT_PLAN_V1.md)
and [architecture](../../ARCHITECTURE.md). The production source-release
MANIFEST and protected repositories remain unchanged by this record.

## Archival note (2026-12-09 EST)

The maintainer reviewed, signed and pushed this evidence at
`124b0c4cd69cec082173abe88e73032361675a67`. The sequence in Section 10 is the
historical plan at that checkpoint. The separate administrative closure
`6f38420` archived all 44 task files and repaired 72 links. Complete-source
preflight and actual candidate/index verification passed. The maintainer
merged [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41) at `f1b9d17779efb2466ebf85154eff7ddce158c2bc`
on December 9, 2026 (EST). See [historical closure](HANDOFF.md). Step 1.9
and Version 1 development are closed; Version 2 is pending, not opened.
The original acceptance results and evidence limits are unchanged.
