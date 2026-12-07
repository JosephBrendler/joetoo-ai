# Step 1.9 P6 — 0.1.0 production qualification and 0.1.1 corrective scope

**Status (2026-12-06 EST / 2026-12-07 UTC): P6 OPEN.** The initial package
built and merged successfully on X11 and Wayland hosts. Native installed-path
qualification exposed a compatibility-checker regression and an administrative
checkpoint-reset gap. The maintainer approved both source corrections for
0.1.1; no implementation or acceptance of either is claimed here.

## 1. Baselines and evidence custody

- Development branch `task/joetoo-kwin-step1.9-source-release`, published
  documentation checkpoint `f9e3568c7584bc86b241e2896737194d94e16e1a`;
  original accepted production source checkpoint `c718af5`.
- P1–P5 [source release evidence](step1.9-source-release-acceptance-evidence-2026-12-06.md)
  remains accepted. Published source commit
  [`344fbe7d`](https://github.com/JosephBrendler/joetoo-upstream/commit/344fbe7d0a721c6a651a98a1632d1769cd1ad9bf),
  `joetoo-kwin-0.1.0.tbz2` SHA-256
  `a2638067d3244da24709377ede6c4798fb69b78fde9d442d21a56556bf12dc87`.
- Initial `dev-util/joetoo-kwin-0.1.0` ebuild and metadata published in the
  maintainer's overlay (including commit [`45285b4`](https://github.com/JosephBrendler/joetoo/commit/45285b4b8b55778f191ead7e99d47922266838fe)).
  Unkeyworded qualification uses the maintainer's explicit accept-keywords
  exception. Published does not mean production accepted or fleet-ready.
- The following are selected, normalized excerpts and summaries of
  maintainer-operated terminal output supplied in the Dec 6 conversation,
  including Dec 7 UTC logs; not independent cloud execution or a full raw-log
  archive. Remote targets, personal configuration and credentials are omitted.
  Preserve the original transcripts and quarantine manifests privately.

## 2. Ebuild/build-image qualification (0.1.0)

The maintainer reviewed the initial EAPI-8 ebuild, generated its Manifest,
validated package QA and published it. Dependency resolution selected one
source ebuild, all nine default-on feature flags and Python 3.13/3.14 targets.
No new dependency installation was required on gmki91. `x11` selects the
additional native-X11 effect; the other application flags govern dependency
selection, not removal of shared private runtime files.

The operator ran `ebuild joetoo-kwin-0.1.0.ebuild clean install` on gmki91
and repeated with `USE="-x11"`. Both validated the distfile BLAKE2B, SHA512
and size. Separate Ninja/CMake builds selected KWin SDK 6.7.6, with automatic
SDK version selection, full CPV and common `/usr/libexec/joetoo-kwin-close-x11`
helper. The native X11 build did not duplicate the helper. RESTRICT=test
intentionally skips the ebuild test phase; earlier source regressions are
separate evidence. Nonfatal ECM MANDIR/INFODIR warnings observed; no native
man/info installation requested.

| Check | Default `+x11` | `-x11` |
| --- | --- | --- |
| Clean source build and image install | PASS | PASS |
| Wayland effect and provenance | Present | Present |
| Common XCB helper | Present/executable | Present/executable |
| Native-X11 effect and provenance | Present | Absent as intended |
| Final image size | 2104 KiB | 1972 KiB |

Default image: 53 regular files + 1 documentation symlink; 21 private runtime
files, 3 native artifacts, 2 SDK records, CLI, resident JS, OpenRC service and
configuration, selector, templates/examples, docs and licenses. Observed
root:root, directory mode 0755, six regular executables mode 0755, remaining
regular files mode 0644. All private runtime source bytes and both license
files matched the unpacked source. Documentation link target was
`docs/configuration-reference.md`. No HOME destinations appeared.

```
=== PRIVATE RUNTIME CONTENT PARITY ===
PASS
=== LICENSE CONTENT PARITY ===
PASS
=== DOCUMENTATION SYMLINK ===
docs/configuration-reference.md
```

`readelf -d` showed helper `libxcb.so.1`, Wayland effect `libkwin.so.6`, X11
effect `libkwin-x11.so.6`; no RPATH/RUNPATH and no direct libpython dependency.
This is linkage evidence, not proof of loaded-effect ABI compatibility.
The two generated schema-1 records identified `kwin_wayland`/`KWin` and
`kwin_x11`/`KWinX11`, both SDK 6.7.6, exact corresponding installed CPVs.

Offline Python `-I -B` from `/tmp` with image broker via `runpy.run_path`
passed isolated imports, a synthetic `dolphin/sftp` restore intent and every
loaded `joetoo_` module's origin check, including `joetoo_kwin_sftp_target.py`.
No connection was made. Both image tests required root because Portage's
`joetoo-kwin-0.1.0` parent directory was `portage:portage` mode 0700; image
files themselves had correct modes. Ordinary-user installed-path QA followed.
The `-x11` test occurred with KWinX11 SDK still installed: absence of the SDK
itself was not independently tested.

## 3. Development-to-production migration

Four native platforms had differing POC installations. A development-only
`joetoo-kwin-sanitize` inventory/quarantine utility was used. Its first
revision falsely matched its own `--service-config .../joetoo-kwind` argument
and invoking sudo processes as active broker activity; all attempted moves
were blocked. v2 fixed that false positive and retained actual process and
mapped-effect blockers. Tested v2 SHA-256:
`f98e10f3f722c61657897a1c4bf7437f897e469989b4e325fe4e3582977a6846`.
This tool is not curated application source and is not an ebuild component.

OpenRC user operations ran as the graphical account, not sudo; all four
services stopped or were already stopped, and none was in `default`.
System scans ran as root. All hosts have distinct `/`, `/usr`, `/home`
filesystems: two system passes used same-filesystem backup roots, first
`/usr/joetoo-kwin-quarantine` then `/root/joetoo-kwin-quarantine` for explicitly
selected obsolete global config. Real mapped effects blocked moves until
normal graphical logout/restart. No forced compositor termination.

| Host / session | Account files archived | System native files | Old global conf | Account final candidates |
| --- | ---: | ---: | ---: | ---: |
| gmki91 / X11 | 24 | 2 | 1 | 0 |
| slim2 / X11 | 14 | 2 | 0 | 0 |
| q552u01 / Wayland | 15 | 2 | 1 | 0 |
| iota01 / Wayland | 11 | 0 | 0 | 0 |
| Total | 64 | 6 | 2 | 0 |

Private manifest locations (relative to the indicated backup root; UTC):

| Host | `$HOME/joetoo-kwin-quarantine` basename | `/usr/joetoo-kwin-quarantine` basename | `/root/joetoo-kwin-quarantine` basename |
| --- | --- | --- | --- |
| gmki91 | `gmki91-20261207T024319Z-s9qtuqjw` | `gmki91-20261207T030714Z-8csmgvvt` | `gmki91-20261207T030752Z-576f86tg` |
| slim2 | `slim2-20261207T024516Z-wy7ausje` | `slim2-20261207T025127Z-9ox4cisj` | — |
| q552u01 | `q552u01-20261207T024520Z-khh6smjz` | `q552u01-20261207T031744Z-f83i_jbv` | `q552u01-20261207T031816Z-7lbws5wa` |
| iota01 | `iota01-20261207T024523Z-1czu59tt` | — | — |

Post-quarantine account scans: CLI not found; service does not exist; no
active broker or remaining recognized move candidates. System final scans
on gmki91 and q552u01: zero move candidates/no blockers. slim2 system move
completed, iota01 system no-op succeeded; repeat final system inventory of
slim2 was not supplied. Preserve source checkouts, launch configuration,
shared `joetoo_python.py`, historical service overrides, durable snapshots
and recovery data. The obsolete global config default `/usr/libexec/joetoo-kwind`
was archived on both hosts; inactive administrator overrides retained.
The old runtime checkpoint was deliberately preserved; see section 5.

## 4. Actual Portage installation and installed-path checks

Both gmki91 and q552u01 emerged 0.1.0 from source with all nine flags,
KWin and KWinX11 6.7.6; no collisions reported, no automatic service activation.
On gmki91 54 entries merged; production CLI resolved exclusively to
`/usr/bin/joetoo-kwin`, all 21 private files listed, and production defaults:

```
JOETOO_KWIND_EXEC="/usr/libexec/joetoo-kwin/joetoo-kwind"
JOETOO_KWIND_RESIDENT_JS="/usr/share/joetoo-kwin/joetoo-kwin-resident.js"
```

Ordinary-user `python3 -I -c 'import dbus; from gi.repository import GLib'`
and installed CLI `-h` passed on gmki91. `-h` contained no `-z` operation;
source parser confirms absence. Both installed `eselect joetoo-kwin list`
commands showed the preexisting selected user configuration. Both
`env -u PYTHONPATH -u PYTHONHOME /usr/bin/joetoo-kwin -c` from `/tmp`
completed as joe: gmki91 five recipes (four SSH Konsole panels plus RDP
under, expected explicit-layer budget warning 5/4); q552u01 two Konsole
recipes (local and SSH). No applications launched; sourced trusted Bash
configuration may have side effects. This exercises installed planning and
sibling helper resolution; no comprehensive runtime test claimed.

### q552u01 packaging discrepancies resolved

First merge showed `>>> Creating binpkg` and 48 collision-check entries.
`FEATURES=nodoc` explained exactly six absent documentation entries (five
regular files plus link). The maintainer removed the accidental local
`joetoo-kwin-0.1.0-1.gpkg.tar` (542720 bytes) from PKGDIR, verified no matching
archive, updated both `--usepkg-exclude` and `--buildpkg-exclude`, disabled
`nodoc` for the reinstall and ran `emerge -av joetoo-kwin` again.
Second merge compiled locally, checked 54 files, installed the five docs and
link, safely unmerged the previous instance, and completed without creating
a binpkg. gmki91 already had both exclusions and no matching binpkg.
Recheck local binpkg index/no publication as housekeeping; no index refresh
or remote distribution verification is claimed. Haskell preserved-library
warning after reinstall is unrelated.

## 5. Native startup findings — 0.1.0 is NOT accepted

### A. gmki91 native X11 — service starts; stale runtime checkpoint fences mutations

```
* Starting joetoo-kwind ... [ ok ]
* status: started
KWin build-info: MATCH: built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
State: Busy/uncertain
Managed windows: 2 (present=0, missing=2, uncertain=0)
Observation: synchronized; observed=5; revision=6
Placement transaction: IDLE
Recovery: different_compositor_session
Capabilities: managed_close=1, snapshot=1, viewer=1, initial_layout=1, single_raise=1
Attention: recovery not ready
```

Supervisor PID 2692641 and broker PID 2692642 both used the production
`/usr/libexec/joetoo-kwin/joetoo-kwind` path. `-l` reported `win-091`
and `win-090` missing, with historical slots retained. The 4994-byte
mode-0600 runtime checkpoint `managed-windows.json` is dated Dec 4 21:35;
there is also an older `.abandoned-20261123T015555` file. The graphical
session changed but its XDG runtime directory survived. The observed refusal
is consistent with [accepted same-session recovery](../archive/task_step1.7/README.md):
no old compositor authority may be adopted automatically. Do not change
that invariant. Current operator explicitly authorized removal of the
vestigial active checkpoint; archive its bytes privately, after stopping
and verifying no broker/supervisor remains, and restart only if safe.
No archival/restart result has been supplied yet. Keep all durable snapshot
history, legacy backups and launch configurations intact. Do not use `-x`
against unauthenticated historical registrations.

The maintainer's existing scratch `zap` script stops the broker, accepts only
protocol 1 with an empty records array, archives to
`~/.local/state/joetoo-kwin/checkpoint-archive`, restarts and polls
`RegistryStatus` for recovery ready and observation synchronized. It depends
on the development checkout and refuses the present two-record checkpoint.
It is precedent, not an installed operation. The maintainer approves a
supported `-z` in 0.1.1 (section 6), not an automatic destructive reset.

### B. q552u01 native Wayland — new build-info guard regression

```
joetoo-kwin: ERROR: Cannot establish KWin build compatibility: [Errno 13] Permission denied: '/proc/1688666/exe'. Rebuild from source: emerge -av --usepkg=n dev-util/joetoo-kwin
* ERROR: joetoo-kwind failed to start
* status: stopped
```

`-s` and `-l` could not query a running broker; status independently reported
that build-info error. Maintainer diagnostics as joe in the Wayland session:

```
XDG_SESSION_TYPE=wayland
Name:   kwin_wayland
Uid:    1000    1000    1000    1000
CapPrm: 0000000000800000
CapEff: 0000000000800000
/usr/bin/kwin_wayland cap_sys_nice=ep
/proc rw,nosuid,nodev,noexec,relatime
kernel.yama.ptrace_scope = 1
KWin version: 6.7.6
Operation Mode: Wayland
```

Unprivileged `readlink /proc/1688666/exe` yielded no target, while sudo
returned `/usr/bin/kwin_wayland`. `/proc/1688666/comm` and `cmdline` were
readable. The file and process capability is CAP_SYS_NICE; equal UID is
not sufficient to guarantee ptrace-governed procfs access. This is not
an SDK version mismatch, and another source rebuild of unchanged 0.1.0
will not resolve it. Do not relax capability, ptrace or kernel policy.

Historical root cause: [signed Nov 9 commit `0c9aad7`](https://github.com/JosephBrendler/joetoo-ai/commit/0c9aad7220bc1ea87493c6fdd0ab92dce0734c5b)
explicitly corrected the unnecessary executable lookup in D-Bus
`CallerIdentity` (`include_executable=False`), retaining PIDFD/UID/PID/start
and strict SDL child executable checks. Current RDP code retains the fix.
Archived [Step 1.5](../archive/task_step1.5/README.md),
[1.6](../archive/task_step1.6/README.md), [1.7](../archive/task_step1.7/README.md)
and [1.8](../archive/task_step1.8/README.md) records demonstrate prior native
Wayland/X11 functionality. The [Dec 4 BI acceptance](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md#L283)
expressly limits live build-info tests to native X11; ordinary POC mode
without records intentionally returns UNVERIFIED. The new mandatory packaged
checker reintroduced a known restriction. Source `running()` reads the
unique D-Bus owner's PID and UID, then unconditionally `os.readlink()`s
`/proc/PID/exe` before querying `supportInformation()`. This is the failure
site; the earlier D-Bus identity implementation is not the defect. The
archived evidence review was targeted, not exhaustive (connector lacks a
complete recursive archive enumeration).

## 6. Maintainer-approved corrective scope for 0.1.1

Two bounded source objectives in the development repository; no wholesale
redesign, new native dependency or rework of the accepted source audit.
Implementation, tests and distributed documentation updates remain pending.

1. **Build-info checker.** Retain mandatory production records, pinned
   D-Bus owner and UID/PID/continuity, exact installed CPV and running SDK
   comparison, revision-only warning and actual mismatch/owner-change
   rejection. Accommodate expected EACCES/EPERM on the Wayland executable
   link using trustworthy session-bus compositor information (observed
   `Operation Mode: Wayland`, version field; corroborating `/proc/PID/comm`
   if appropriate). Retain executable/stale detection where accessible;
   explicitly distinguish unavailable inode/staleness evidence from a proven
   match or mismatch, with a documented safe policy for same-version
   replacement. Do not silently bypass checks or elevate privileges.
   Correct misleading rebuild-only diagnostics. Exact fallback/staleness
   policy is an implementation design detail to resolve against the
   existing architecture; approval of the correction is not approval to
   weaken the guard. Test denied lookup, malformed/mismatched identity,
   owner change, stale executable, missing production record, SDK mismatch,
   revision warning and normal X11/Wayland paths. Native strict-record
   Wayland test as ordinary joe is mandatory.
2. **`-z` administrative runtime checkpoint archival/reset.** Approved
   operator-facing operation, not automatic checkpoint abandonment. Reuse
   existing CLI, status/recovery and OpenRC machinery. Require verified
   different-compositor-session state and explicit confirmation including
   record count; refuse current-session live/unresolved records, invalid
   checkpoint and unknown state. Stop broker safely; verify no remaining
   broker/supervisor; archive exact private bytes to a collision-free path
   (handle different runtime/state filesystems with verified copy before
   removal); never close windows or change persistent `-S`/`-r` recipes,
   configuration or history. Restart and boundedly verify recovery ready
   and synchronized inventory; report failure without losing archive.
   Do not rely on repository cwd or POC paths. Update CLI help, architecture
   and installed manual/reference as appropriate under the approved design
   and existing maintainer review process. Test empty and nonempty stale
   checkpoint, confirmation decline, current-session/invalid/unknown
   refusal, stop/archive failure, restart/readiness failure, preservation
   of snapshots and unrelated windows, installed-path operation on both
   variants. Preserve the `-d`/`-x` and same-session restart contracts.

Minor nonblocking observations: displayed CLI BUILD 1.0.24 vs 1.0.20 while
package CPV is 0.1.0 (likely joetoolkit BUILD, verify before changing; no
third source change authorized here); duplicate `--usepkg-exclude` in
postinst message should name `--buildpkg-exclude` on its second occurrence
when drafting 0.1.1 ebuild. Keep other cosmetic cleanup separate. No KWin 6.8
qualification, panel reflow or expanded viewer protocols in this increment.

## 7. Next release and remaining P6 gates

- Archive the old gmki91 runtime checkpoint under operator control; record
  result. Any optional continued 0.1.0 X11 test is historical evidence only.
- Implement and validate both approved corrections in `joetoo-ai`; focused
  regression, full relevant Python/JS/shell checks, updated user docs,
  maintainer review and signed source checkpoint. Do not redo accepted
  unchanged audit work. Record actual identities and outcomes.
- Maintainer stages revised curated source into `joetoo-upstream` using
  plan/apply/verify/release-check; compare against prior release and validate
  provenance/licenses and updated docs. Build and verify new
  `joetoo-kwin-0.1.1.tbz2` with `tarup`; sign/publish upstream. Retain 0.1.0
  archive/evidence; do not overwrite its published identity.
- Maintainer prepares/publishes `joetoo-kwin-0.1.1.ebuild` in `joetoo`, updates
  Manifest/cache as appropriate and validates dependencies, source-only
  policy, both USE variants and complete installed image. Recheck updated
  private runtime/import and CLI helper isolation, SFTP intent and ownership.
  Do not assume a new runtime file is needed; reconcile MANIFEST/install
  inventory only if implementation requires one.
- Emerge 0.1.1 from source, fresh graphical sessions and ordinary-user
  installed tests: gmki91/slim2 X11, q552u01/iota01 Wayland (as available).
  Verify native/XWayland paths and loaded-effect identity, positive and
  negative provenance, recovery readiness, `-z`, disposable managed launch,
  inspection, close, same-session restart, bounded snapshot/restore where
  appropriate. No exhaustive historical RDP/VNC retest required; do not
  claim native functionality until observed. Verify upgrade from 0.1.0 and
  no binpkg generation/use; keep user configuration/snapshot preservation.
- Record final acceptance, keyword only after maintainer approval, archive
  `task_1.9/` under `archive/task_step1.9/` and repair affected links; signed
  review/PR/merge under maintainer control. No final PR/merge yet.

This record and [HANDOFF](HANDOFF.md) supersede the prior assumption that
P6 could conclude with 0.1.0. The already accepted 0.1.0 source/build/image
results remain valid historical evidence; both corrective objectives and
0.1.1 native package acceptance are open.
