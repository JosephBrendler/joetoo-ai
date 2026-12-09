# Step 1.9 — Supplemental BI build-info reporting: final acceptance

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition (2026-12-04 EST): ACCEPTED.** BI.1–BI.11 technical verification
passed and the maintainer explicitly accepted all three changed production
scripts (BI.12). The final runtime-integration engineering checkpoint is
signed/pushed; documentation-only closure and PR/merge remain maintainer
operations. This closes the previously outstanding personal commentary review
of the build-info helper, not the remaining Phase 1 source release gates or
Phase 2 packaged-path QA.

## 1. Scope, source identity and evidence continuity

- Repository `JosephBrendler/joetoo-ai`, project
  `workspace/projects/joetoo-kwin/`, branch
  `task/joetoo-kwin-step1.9-runtime-integration`.
- R1–R6 administrative closure and BI starting baseline:
  `195cd2da777b8e02325c27f61e664f459bd9eda3`.
- Accepted BI engineering checkpoint:
  `942e3c983894913a618aa4d70b6ff4614a7288c5`, parent the R1–R6 closure.
  GitHub branch HEAD and commit signature independently verified (`valid`);
  commit message `build info runtime integration acceptance`, sign-off present.
  Maintainer reported `git commit -s -S`, 13 files, +372/-43, and successful
  push (`195cd2d..942e3c9`). No PR/merge is claimed yet.
- [Original BI baseline evidence](step1.9-BI-build-info-baseline-evidence-2026-12-04.md)
  retains BI.1–BI.3: actual Pylint 10.00/10, eight focused tests, original
  source/installed SHA256 parity, real native-X11 comparison against staged
  matching records and deliberately mismatched metadata (exit 2).
- [Native build evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md),
  [R1–R5 evidence](step1.9-R1-R5-runtime-acceptance-evidence-2026-12-04.md),
  [R6A evidence](step1.9-R6A-acceptance-evidence-2026-12-04.md) and
  [R6B evidence](step1.9-R6B-acceptance-evidence-2026-12-04.md) remain historical
  evidence of their respective accepted checkpoints and resolved blockers.

The approved BI scope was limited to explicit reporting of the built SDK CPV,
installed host CPV and running KWin version in both `rc-service -U joetoo-kwind status`
and `joetoo-kwin -s`; the checker remains the single comparison authority.
Guard mode stays quiet on a match, warns/allows revision drift or absent
ordinary POC records, and refuses incompatible or unverified production
provenance. `--report` displays the outcome without altering the checker's
exit-code policy. Each status caller preserves its own service/registry
result. No broker, native C++, JavaScript, persistence, registry or MANIFEST
change; no new installed runtime file.

## 2. BI.4 — actual preflight, patch application and independent static checks

Maintainer supplied preflight and actual application transcript. Archive and
all delivered/generated checksums passed; complete pinned project preflight
used an isolated nested Git fixture; actual syntax, link, lint and full
regression checks passed. Selected actual output:

```text
PASS: actual static checks and full regressions: 1184 Python, 180 JavaScript
PASS: full baseline, isolated nested application, syntax, links, actual lint, full regressions and exact bytes; real checkout unchanged.
PASS: exact branch, HEAD, clean working bytes and regenerated patch parity
PASS: complete tracked project file bytes, executable bits and changed-path parity
```

All 13 actual patch paths reported `Applied patch ... cleanly.` No skipped
path or unexpected change. `git diff --check` passed. Changed-path inventory:

| Path | Change |
| --- | --- |
| `joetoo-kwin` | CLI status wrapper and helper forwarding |
| `libexec/joetoo_kwin_build_info.py` | report mode and commentary |
| `user-init.d/joetoo-kwind` | shared guard/report and supervisor status |
| `tests/test_kwin_build_info.py` | reporting/guard regression coverage |
| `tests/test_step1_2a.py` | service status regression coverage |
| `tests/test_step1_8_readonly_cli.py` | independent registry/status coverage |
| `ARCHITECTURE.md` | helper contract |
| `docs/joetoo-kwin_user_manual.md` | status contract |
| `release/README.md` | release instructions |
| `task_1.9/HANDOFF.md` | candidate dispatch |
| `task_1.9/README.md` | candidate scope |
| `task_1.9/step1.9-comment-readability-audit-ledger.md` | candidate review |
| `task_1.9/step1.9-BI-build-info-baseline-evidence-2026-12-04.md` | new baseline evidence |

Actual independent real-checkout `validate_scripts FILE -lC` output on gmki91,
validator 1.0.22 (not merely ingestion/exit status):

| File | Actual result | Real check time | Total validator time |
| --- | --- | --- | --- |
| `libexec/joetoo_kwin_build_info.py` | Pylint 10.00/10, Ok | 0.836 s | 0.933 s |
| `user-init.d/joetoo-kwind` | ShellCheck Ok | 0.157 s | 0.262 s |
| `joetoo-kwin` | ShellCheck Ok | 4.440 s | 4.559 s |

The full suites ran in the complete disposable preflight fixture and the real
applied file bytes/modes matched it; no separate full-suite real-checkout run
is claimed. Nine new Python tests increase R6B's 1,175 to 1,184. JavaScript
remains 180. Total **1,364 passing regressions** (do not add the overlapping
focused suites). Existing comparison and enforcement decisions were retained.

Post-application SHA256 values (maintainer transcript):

```text
775e0a56646a30b2f235dbd96a61b397ddff125d81fa50c3bc94a445fe1b60a9  ARCHITECTURE.md
b4813e8f069c87d2d33b27c3122dc31d6479070f4cddf11ebd3e9fdde74ad6f3  docs/joetoo-kwin_user_manual.md
0b261b74b3124bfcadc3897a42dbd6a299228501f29f6dda8ee0e8d7b8e7c22b  joetoo-kwin
40ea39ebe4acac0432766501322992737a21ea1f267ee78de85986a6e0f8ec3d  libexec/joetoo_kwin_build_info.py
9d6a942aacd545eb981abac7d04a3dc037002b026140a9051904a39387df641a  release/README.md
0ca9b95056d866e9d1a5a4e6858b3ee477ba4739858cffd543835237deeee655  task_1.9/HANDOFF.md
feca1dd94a82c1176fd67f12854c9fdae5272bd551bc2cd0f8cc35d5421305c2  task_1.9/README.md
1cb52a2e88b19bbcf8045aee249c4a818c27ce647de6d8da8994e3d19a964373  task_1.9/step1.9-BI-build-info-baseline-evidence-2026-12-04.md
246d6a8a32e7ccb9da5b6684cd72d7fcbdd7c14cf07afd90e5a7ef57c995332a  task_1.9/step1.9-comment-readability-audit-ledger.md
ad06dcb5f4e2ef9371fa24b04a6c2a1a855a791612a624579defb28c06a43ce9  tests/test_kwin_build_info.py
d440ae4a5419c55c097f7e292b38b7db67fe90dab1f62f01394b1e3abcf09660  tests/test_step1_2a.py
6748d630c16c1c5217964ee7b95af4b4c0f2f07395932bc1c09bcc6b0425c0cb  tests/test_step1_8_readonly_cli.py
be189d151ac676fe9981f423cbbb70ba1af2f6d70d464e99099b3ca19c0358de  user-init.d/joetoo-kwind
```

These identities describe the engineering checkpoint, before this final
Markdown-only closure; documentation hashes are expected to change in closure.

## 3. BI.5 — installed development POC and no-record control

Maintainer stopped the user service, ran the POC installer's `--update` and
`--check`, then compared source and installed CLI, helper and user service.
The installer reported 25 current user-owned components and an already correct
OpenRC allowlist. Three superseded files were archived by digest:

```text
164a00406ca557a73fb72c3c95c782836bbba62af849ec58cb0c83e8891fcb49  service/joetoo-kwind
be44c29f1f4712e581b5b5390c8ea968aefd9a5823d8480342c9840fc52e9c12  cli/joetoo-kwin
4da6be43ab593cc2f08bfd761742664d431e8ef46b093fc4c824c019ddb0e268  build_info/joetoo_kwin_build_info.py
```

All three installed comparisons passed, with the new hashes in section 2.
The broker started without installed build records, preserving the existing
warning and development fallback. Selected output:

```text
PASS: three installed components match source
joetoo-kwin: WARN: development build-info absent; native loader checks still apply
 * Starting joetoo-kwind ... [ ok ]
 * status: started
KWin build-info: UNVERIFIED: development build-info absent; native loader checks still apply
Broker registry status (snapshot; not remote connection health)
State: No reported Busy/uncertain flags
Managed windows: 2 (present=2, missing=0, uncertain=0)
Launch requests: 2 (pending=0, running=0, succeeded=2, failed=0, timeout=0, ambiguous=0)
Observation: synchronized; observed=11; revision=410
Placement transaction: IDLE
Recovery: ready
Capabilities: managed_close=1, snapshot=1, viewer=1, initial_layout=1, single_raise=1
KWin build-info: UNVERIFIED: development build-info absent; native loader checks still apply
```

UNVERIFIED is the intended ordinary POC disposition: the installer supplies
the checker, not the generated per-variant records. The maintainer queried
this result and its expected meaning was confirmed. Production installs the
actual generated records at `/usr/share/joetoo-kwin/build-info/`; do not
permanently point status checks at stale scratch metadata.

## 4. BI.6–BI.10 — native status reporting and independent return codes

The existing staged B1–B4 native build records were reused. A disposable
copy of the X11 record was intentionally changed to SDK version `0.0.0`,
CPV `kde-plasma/kwin-x11-0.0.0`. No installed KWin package, running compositor
or original staged record was modified. This tests the comparison against real
running and installed values, not a real incompatible compiled effect.

The CLI and direct checker used a subshell-local
`JOETOO_KWIN_BUILD_INFO_DIR` override with `--development`. Native output:

```text
=== MATCHING BUILD RECORDS ===
KWin build-info: MATCH: built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
Broker registry status (snapshot; not remote connection health)
State: No reported Busy/uncertain flags
Managed windows: 2 (present=2, missing=0, uncertain=0)
Launch requests: 2 (pending=0, running=0, succeeded=2, failed=0, timeout=0, ambiguous=0)
Observation: synchronized; observed=11; revision=422
Placement transaction: IDLE
Recovery: ready
Capabilities: managed_close=1, snapshot=1, viewer=1, initial_layout=1, single_raise=1
KWin build-info: MATCH: built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
=== INCOMPATIBLE BUILD RECORDS ===
Broker registry status (snapshot; not remote connection health)
State: No reported Busy/uncertain flags
Managed windows: 2 (present=2, missing=0, uncertain=0)
Observation: synchronized; observed=11; revision=422
Placement transaction: IDLE
Recovery: ready
KWin build-info: ERROR: KWin SDK mismatch (built=kde-plasma/kwin-x11-0.0.0; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6). Rebuild from source: emerge -av --usepkg=n dev-util/joetoo-kwin; restart graphical session.
PASS: registry query remains usable despite provenance error
```

For OpenRC, the user-service override file was backed up preserving bytes and
permissions, temporarily appended with the selected development directory, and
restored by explicit copy/compare and an EXIT trap. No permanent allowlist or
configuration change. Both native service status invocations succeeded:

```text
=== MATCHING PROVENANCE ===
 * status: started
KWin build-info: MATCH: built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
=== INCOMPATIBLE PROVENANCE ===
 * status: started
KWin build-info: ERROR: KWin SDK mismatch (built=kde-plasma/kwin-x11-0.0.0; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6). Rebuild from source: emerge -av --usepkg=n dev-util/joetoo-kwin; restart graphical session.
PASS: service remains started despite provenance error
=== RESTORE ORIGINAL SERVICE CONFIGURATION ===
```

The `set -euo pipefail` test blocks continued past both status commands and
printed the PASS markers; this establishes successful native registry/service
status despite the incompatible report. Other return-code cases, including
failed registry/service queries, are covered by automated regressions, not a
new native stopped-service or unavailable-broker matrix. No claim of native
`--status` alias testing beyond the demonstrated ordinary `status` form.

## 5. BI.11 — native guard enforcement and recovery

CLI graphical mutation with incompatible staged metadata was refused:

```text
=== MUTATION GUARD ===
joetoo-kwin: ERROR: KWin SDK mismatch (built=kde-plasma/kwin-x11-0.0.0; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6). Rebuild from source: emerge -av --usepkg=n dev-util/joetoo-kwin; restart graphical session.
Exit status: 2; expected: 2
```

OpenRC negative/positive startup cycle (selected output):

```text
 * Stopping joetoo-kwind ... [ ok ]
=== INCOMPATIBLE STARTUP ===
joetoo-kwin: ERROR: KWin SDK mismatch (built=kde-plasma/kwin-x11-0.0.0; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6). Rebuild from source: emerge -av --usepkg=n dev-util/joetoo-kwin; restart graphical session.
 * ERROR: joetoo-kwind failed to start
PASS: incompatible startup refused
=== MATCHING STARTUP ===
 * Starting joetoo-kwind ... [ ok ]
 * status: started
KWin build-info: MATCH: built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
Broker registry status (snapshot; not remote connection health)
State: No reported Busy/uncertain flags
Managed windows: 2 (present=2, missing=0, uncertain=0)
Launch requests: 2 (pending=0, running=0, succeeded=2, failed=0, timeout=0, ambiguous=0)
Observation: synchronized; observed=11; revision=434
Placement transaction: IDLE
Recovery: ready
Capabilities: managed_close=1, snapshot=1, viewer=1, initial_layout=1, single_raise=1
KWin build-info: MATCH: built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
=== RESTORE ORIGINAL SERVICE CONFIGURATION ===
```

No numeric OpenRC start failure status was captured; the conditional refusal
branch and error message establish nonzero. Original service configuration
was restored and byte-compared. Both original managed registrations survived:

| Managed ID | Desktop | Slot | Presence/placement | UUID |
| --- | ---: | ---: | --- | --- |
| win-091 | 2 | 1 | present/succeeded | 8cd3793c-8f2b-4951-bf31-30aee1a011f9 |
| win-090 | 8 | 1 | present/succeeded | 6e6beef1-df43-4252-bec8-c13411f91c5b |

This confirms same-session recovery across the BI test service cycles, not
remote connection health. No application close, native rebuild or KWin
restart is required for this reporting increment. Endpoint details and
private filesystem values unrelated to the proof are omitted from this record.

## 6. BI.12 — explicit personal review and final gate disposition

Maintainer reviewed the complete 184-line revised checker and the two
shell-script diffs, supplied actual lint results, and explicitly responded
`accepted; pushed` to the three-file source-acceptance request. The signed
checkpoint in section 1 followed. See the
[comment/readability ledger](step1.9-comment-readability-audit-ledger.md).

| Gate | Disposition |
| --- | --- |
| BI.1 — Original static checks and parity | PASS (baseline evidence) |
| BI.2 — Original native provenance match | PASS (baseline evidence) |
| BI.3 — Original native mismatch rejection | PASS (baseline evidence) |
| BI.4 — Complete candidate lint and regressions | PASS (1,364) |
| BI.5 — Updated POC installation and parity | PASS (25/25, three changed files) |
| BI.6 — Matching service startup | PASS |
| BI.7 — OpenRC provenance display | PASS |
| BI.8 — CLI provenance display | PASS |
| BI.9 — Incompatible provenance displayed | PASS |
| BI.10 — Independent native status results | PASS |
| BI.11 — Startup and mutation guards | PASS |
| BI.12 — Personal source review | ACCEPTED; final evidence closure supplied here |

**Remaining boundaries:** match establishes the three compared identities,
not a binary fingerprint or ABI proof of the loaded effect. Revision-only
drift and stale process cases retain automated coverage; no live KWin upgrade
was undertaken. Only native X11 was tested live, even though staged Wayland
and X11 records exist. Production record placement, strict packaged-mode
behavior, actual installed effect/loader identity and native Wayland/X11
smoke acceptance remain Phase 2 QA. No new runtime files or MANIFEST entries.

Next: review the Markdown-only final closure, sign/commit/push, complete
runtime-integration PR review and maintainer merge; record actual merge
identity. From the merged baseline, complete final copyright/SPDX and
third-party/header provenance, release-relative links, curated upstream
source transfer plan/apply/verify/release-check and maintainer tarup/archive
verification. These are the remaining Phase 1 release gates. Then perform
Phase 2 EAPI-8 ebuild and installed-image/native QA. See [HANDOFF](HANDOFF.md)
for the authoritative dispatch and [revised packaging contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md).
