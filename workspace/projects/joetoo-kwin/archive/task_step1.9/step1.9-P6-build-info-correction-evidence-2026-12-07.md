# Step 1.9 P6 — Correction A acceptance evidence (2026-12-07 EST)

## Scope and custody

The maintainer signed and published the P6 qualification documentation at
`fbf2e22499517d77b59e2e09c23ce99d9f386a17` (2026-12-06 23:43:56 EST;
reported good EDDSA signature and sign-off). The six-file Correction A
engineering checkpoint was signed with `git commit -s -S`, accepted and pushed
as [`c5ae9f724fd1425c483fed42d9971ec42ee4e037`](https://github.com/JosephBrendler/joetoo-ai/commit/c5ae9f724fd1425c483fed42d9971ec42ee4e037)
on branch `task/joetoo-kwin-step1.9-source-release`. The maintainer explicitly
reported readiness for Correction B. The commit/push transcripts identify the
published source; final installed 0.1.1 qualification remains outstanding.
See [original P6 findings and approved scope](step1.9-P6-production-qualification-evidence-2026-12-06.md).

## Manual obsolete checkpoint reset (gmki91)

Maintainer stopped the installed 0.1.0 OpenRC user service, checked for
remaining broker/supervisor processes, copied the old runtime checkpoint to
private persistent storage, verified its bytes with `cmp`, and removed only
the active `managed-windows.json`. Archived file:

```
/home/joe/.local/state/joetoo-kwin/checkpoint-archive/managed-windows-abandoned-20261206-235111-EgW5yyxB.json
```

Restart/status/list output: service started; built/installed/running native
X11 KWin 6.7.6 MATCH; managed windows 0 (present/missing/uncertain all 0);
requests 0; synchronized observation (observed=10, revision=268); placement
IDLE; recovery ready; no retained reservations. No application closure or
persistent snapshot change was requested. This demonstrates the approved
manual reference procedure, not native acceptance of the new `-z` operation.

## Build-info correction and tests

The patch preserves mandatory package records, exact CPV and upstream
version comparisons and pinned owner checks. Permission-denied Wayland
executable access now permits a corroborated D-Bus mode/version and readable
process-metadata fallback. Newer installed executable ctime requires restart;
matching versions with inaccessible executable freshness produce WARN, not
MATCH. Timestamps do not prove inode continuity, and wall-clock changes
limit their evidentiary value. No security policy or capability was changed.

Maintainer complete-source preflight verified five full baseline blobs/modes,
actual isolated application, all candidate hashes, 33 focused tests and the
real checkout's unchanged state. All five paths subsequently applied cleanly;
post-application validation and `git diff --check` passed. `validate_scripts`
1.0.25 reported actual Pylint 10.00/10 on `joetoo_kwin_build_info.py`.
Focused build-info 33/33 and OpenRC user setup 54/54 passed.

Candidate SHA-256 on q552u01:
`f2652939b49d33b164d69b68738ae81f0260f4e802a90b283a9b58e5bc57f7cf`.
Both tests used required production records without `--development`:

```
gmki91: KWin build-info: MATCH: built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
Report exit status: 0
Guard exit status: 0
q552u01: KWin build-info: WARN: built=kde-plasma/kwin-6.7.6; installed=kde-plasma/kwin-6.7.6; running=6.7.6; Executable freshness unverified (protected /proc/PID/exe); restart graphical session after KWin package changes.
Report exit status: 0
Guard exit status: 0
```

These are actual native checker observations, not a claim that the installed
0.1.0 Wayland service (which still contains the old checker) starts.

## Full suite and headless fixture repair

An initial maintainer `tools/restart_joetoo-kwind test` run reinstalled the
25 POC components, reloaded the resident, started the POC broker and loaded
the native effect. Python 1,204 tests ran in 179.652 s with one error;
JavaScript 180/180 passed; POC parity and D-Bus readiness passed. The error
was `test_step1_2a.ServiceTests.test_start_pre_accepts_owned_runtime_and_never_launches_apps`:
its deliberately nonexistent D-Bus address was now queried by the real
build-info checker because packaged records existed. The maintainer repaired
the fixture by overriding `check_native_build_info` after sourcing the service
and asserting that the mock was called. The production service/checker was
not weakened. Focused Step 1.2a 11/11 passed twice (0.049 s each).

Direct headless commands (no installer or broker restart):

```
python3 -B -m unittest discover -s tests -p 'test_*.py'
node --test tests/test_*.js
```

Results: **1,204 Python PASS** (178.623 s), **180 JavaScript PASS**, total
**1,384 PASS**, no failures or skips reported. Six-file diff: +306/-13;
whitespace clean. Maintainer reported these exact SHA-256 values before
signing the engineering checkpoint:

```
7cb173193c9af95d503eefad0823af08940708d510a5f66ac8532b1c947717d4  ARCHITECTURE.md
a4e1d089f686b46455dfb0dcaccc2b04a6d365d293f61ef1c0d95cc9a430f721  docs/joetoo-kwin_user_manual.md
f2652939b49d33b164d69b68738ae81f0260f4e802a90b283a9b58e5bc57f7cf  libexec/joetoo_kwin_build_info.py
497b142ee00ea1dde611ad5700bd76fbe8954619c8ef66d0ac3c4c91a996d3f9  native/managed-close/README.md
13f7252a443db96adf7f3f75474616cc225dbeb4e512dd577714be41f3022018  tests/test_kwin_build_info.py
b491974abccae1703851acadba0f9ea5f822b505305800e8b123c148d94af4b3  tests/test_step1_2a.py
```

## gmki91 account re-sanitization (2026-12-07)

The maintainer stopped the POC broker, observed status stopped (3), no
reported runlevel entries or broker/supervisor processes. Sanitizer v2
identified 24 account-local move candidates including the explicit POC
service override and retained the shared `joetoo_python.py`. All 24 moved
successfully after confirmation. Manifest:

```
/home/joe/joetoo-kwin-quarantine/gmki91-20261207T055313Z-k2fgtcdp/manifest.json
```

Post-inventory: 0 move candidates, 1 KEEP, native X11 PID 2639103, stopped
production service, no enabled user runlevels, CLI `/usr/bin/joetoo-kwin`,
Portage `dev-util/joetoo-kwin-0.1.0`. Retained local and packaged private
`joetoo_python.py` both SHA-256
`42881f33ec25016b8a9849407d329e83ecd2fe5208f8a444e1146f63be05585d`.
No system quarantine or further emerge was necessary. Fresh graphical
session required before production QA (resident/effect had been loaded).
The other three hosts were not changed by this POC run. Use direct headless
commands for regression testing to avoid reinstalling development files.

## Disposition

Correction A accepted by the maintainer at `c5ae9f7`. Correction B remains
an approved separate implementation increment. Final 0.1.1 source transfer,
tarball, ebuild, installed-path checks and native X11/Wayland/XWayland
functional acceptance remain open. Preserve 0.1.0 publication and earlier
acceptance evidence; no final PR/merge yet.
