# Step 1.9 P6 — 0.1.2 corrective source acceptance and pre-release checkpoint

Date: 2026-12-08 EST (several transcript filenames use UTC 2026-12-09).
Status: **maintainer accepted B2/C/D/E corrective development in joetoo-ai;
0.1.2 source/ebuild publication and installed native qualification remain open.**
This supplements the [December 7 installed 0.1.1 findings and approved scope](step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).
It does not revise historical results, accept 0.1.1 for deployment or close
Step 1.9. [HANDOFF](HANDOFF.md) controls the next action; [README](README.md)
records task history and the [audit ledger](step1.9-comment-readability-audit-ledger.md)
records maintainer source acceptance.

## 1. Evidence provenance and publication checkpoints

All execution results below are maintainer-reported gmki91 transcripts or
explicit maintainer acceptance in the collaboration conversation. The cloud
agent inspected pinned GitHub source and commit metadata read-only. It did not
perform native runs, source emerges, signing, commits or protected-repository
integration. Selected terminal excerpts appear below; repetitive progress,
local paths not necessary to reproduce results, and unrelated host details are
omitted. No private checkpoint bytes or remote login records are included.

| Published checkpoint | Disposition |
| --- | --- |
| [`64bc458`](https://github.com/JosephBrendler/joetoo-ai/commit/64bc458c5df5590117fbb9a598b07c17b65d912a) | Previous P6 native evidence and administrative checkpoint (December 7 findings) |
| [`f28680a`](https://github.com/JosephBrendler/joetoo-ai/commit/f28680ad4f7234746f716b8a5b33eceec09ace73) | B2 first candidate checkpoint; passed headless tests but maintainer requested a simpler Bash design/readability revision; not final acceptance |
| [`0e35162`](https://github.com/JosephBrendler/joetoo-ai/commit/0e35162a4268b7bd17f66b09e585350ae7f67e70) | B2 revised implementation and maintainer CLI review; fixture regressions remained |
| [`cac08d4`](https://github.com/JosephBrendler/joetoo-ai/commit/cac08d40855e51a174695c060fc28ae2d6d98736) | B2 corrective source acceptance, signed-off/signed and pushed; fixture repairs complete |
| [`ed02a51`](https://github.com/JosephBrendler/joetoo-ai/commit/ed02a51549b60b71dbf37bfabd17348a1fbc7f09) | B2/C/D/E combined corrective source acceptance, signed-off/signed and pushed; accepted engineering baseline for 0.1.2 release integration |

Active branch: `task/joetoo-kwin-step1.9-source-release`. The full accepted
engineering commit is `ed02a51549b60b71dbf37bfabd17348a1fbc7f09`; parent
`cac08d40855e51a174695c060fc28ae2d6d98736`. Publication confirmed by the
maintainer's push transcript and retrieval of the exact commit from GitHub.
The last reported protected-repository publications remain 0.1.1 upstream
`faf8e4f1`, overlay `bf7037fc`, restored previous 0.1.0 archive `9c9d1032`.
No 0.1.2 tarball, ebuild, image or installed-package acceptance is claimed.
A remains accepted; P1–P5 and the original 27/27 source audit remain accepted.

## 2. B2 — obsolete checkpoint reset source acceptance

The 0.1.1 Python implementation failed a genuine obsolete-checkpoint native
reset safely. The approved B2 design uses the maintainer's original Bash zap
workflow, normal CLI dispatch, `confirm_continue_or_exit()`, explicit AAR,
and independent historical process identity, rather than requiring pre-reset
broker recovery classification. The final source removes the superseded
Python reset-specific orchestration while preserving ordinary recovery.
It validates and revalidates the obsolete checkpoint, verifies stopped service
and broker, preserves exact private archived bytes before removing the active
file, restarts and boundedly polls an empty synchronized ready broker.
Do not infer absence merely from inaccessible procfs; no broad process scan,
`/proc/PID/exe` requirement or broker-dependent reset authorization was added.
Reset does not close/relaunch windows or change durable snapshots/configuration.

The maintainer asked for readable ordinary CLI control flow, separated timing
and resource settings into a pending-configuration-disposition section, and
reviewed the complete CLI. The package BUILD change was made by the maintainer
as part of this review (D below). The three-patch B2 revision comprised Bash
reset and removal of Python reset orchestration, AAR/defaults integration,
and CLI readability. The v2 intermediate preflight failed five tests (reporting
message compatibility and managed launch fixture); the corrected v3 preserved
reporting-failure status/diagnostics and adapted the fixtures. No failed
preflight was authorization to apply that candidate.

| Maintainer-run source verification | Python | JavaScript | Result |
| --- | ---: | ---: | --- |
| First B2 checkpoint v1 working tree | 1,235 (177.087 s) | 180 | PASS; superseded by requested simplification |
| Three-patch v2 stage 1 | 1,230 (191.653 s) | 180 | PASS |
| Three-patch v2 stage 2 | 1,232 (205.515 s) | not reached for stage | FAIL, 5 failures; not applied |
| Three-patch v3 stage 1 | 1,230 (193.117 s) | 180 | PASS |
| Three-patch v3 stage 2 | 1,232 (211.807 s) | 180 | PASS |
| Three-patch v3 stage 3 | 1,232 (207.084 s) | 180 | PASS |
| Maintainer manual CLI edits before fixture repair | 1,232 (184.227 s) | not established | 19 failures, 2 errors |
| Fixture repair full-source preflight | 1,232 (207.632 s) | not part of this preflight | PASS |
| Actual fixture-repaired working tree | 1,232 (193.832 s) | 180 | PASS; B2 accepted |

Three-patch v3 verified the six source/index identities, surviving Recovery
class/module definitions, complete-script parsed Bash parity for readability,
all sequential actual application paths, checksums/modes and whitespace.
The v3 aggregate diff was six files +841/-674. Before the manual review,
`validate_scripts-1.0.26` CLI and libexec runs passed (5.044 s and 20.918 s
elapsed respectively); all checked Python modules rated 10.00/10.

The later manual review exposed test-fixture coupling: the original
`#-----[ main script ]` marker appeared in the definition region as well as
at the actual main entry, so replacement-based test injection could occur
twice and override more-specific test doubles. The new dedicated
`#-----[ test fixture injection marker ]` separates injection from the true
main heading; the added decorative `separator` also needed a test double.
The 19 failures/2 errors were investigated from the supplied transcript
(missing `separator`, missing intent traces, wrong continuation outcomes,
extra inventory/export observations). The repair scanned the complete active
test tree: ten Python fixture consumers (22 marker substitutions) and the
shared `tests/fixtures/step1_5a_header.bash` silent separator double. This
changed no production code and relaxed no assertions. Contextual CLI lint,
Bash syntax, exact candidate modes/bytes and all regression tests passed.

The B2 acceptance commit was created and pushed by the maintainer:

```text
[task/joetoo-kwin-step1.9-source-release cac08d4] 1.9 phase2 P6  B2 correction acceptance
 11 files changed, 23 insertions(+), 21 deletions(-)
   0e35162..cac08d4  HEAD -> task/joetoo-kwin-step1.9-source-release
```

The accepted source satisfies the approved reset design; the genuine
historical-checkpoint positive installed test is still required. The known
previously preserved checkpoint fixture and current failed-reset evidence
must remain private. No repeat reboot ceremony is required just to recreate it.
Do not infer that an obsolete fixture has been archived/reset in production
from the headless tests or from the acceptance commit.

## 3. C/D/E — source implementation and accepted boundaries

**C — native effect activation.** `user-init.d/joetoo-kwind` now calls
`ensure_native_close_effect()` after `check_native_build_info()` in `start_pre()`.
Pin the current unique KWin owner, query support/load state, load only if
supported and unloaded, verify the loaded state and matching native-service
owner, and reject replacement or unavailable ownership. A lost/false load
reply is reconciled by bounded readback, not treated as proof of failure.
The separate service parking-lot defaults are query 1s, load 2s, kill grace
0.25s, five polls and 0.2s poll interval. The helper's intended budget fits
B2's 30s service-start allowance; measure complete native startup (including
build-info) rather than assume that bound proves native readiness. Ordinary
service stop does not unload the effect. No C++/resident/broker API change.
Do not load effects or start services from package install hooks.

**D — package BUILD.** The CLI sources `/usr/share/${PN}/BUILD` or uses
`0.0.0` if absent; this is separate from toolkit BUILD and native SDK JSON.
The new regression tests fallback and a revisioned version. The production
BUILD file is an ebuild-generated install artifact, not a new curated source.
The maintainer must integrate the following reviewed advice into 0.1.2's
`src_install()` immediately after the existing `insinto "/usr/share/${PN}"`
for the resident/templates block:

```bash
    # generate package-owned version/revision, not a configuration file
    printf 'BUILD="%s"\n' "${PVR}" > "${T}/BUILD" || die "failed to generate BUILD"
    doins "${T}/BUILD" || die "failed to install BUILD"

# End of commands

```

Correct the 0.1.1 `pkg_postinst()` duplicated `--usepkg-exclude=` message
(second instance should be `--buildpkg-exclude=`), if still present. This is
advice only; neither ebuild nor Manifest/cache has been changed by the agent.
The source CLI does not prove the installed BUILD until the image/merge check.

**E — RDP mission housekeeping.** The approved policy is local resource
completion, not successful broker registration or an unavailable KWin window
query. The existing worker owns and reaps its direct child and releases its
resources; `on_released` receives the conjunction of child-reaped and
resources-released evidence. New private records `frontend_done` and
`mission_resolved` distinguish receipt consumption and final resource release.
The worker retains active files; normal completed/consumed missions can be
removed when the viewer exits, after a bounded wait for a fast-exiting viewer's
frontend. Later actual frontend invocations sweep resolved successes and
apply diagnostic age/count limits to resolved unsuccessful missions. A failed
registration/broker outcome alone is not indefinite local retention authority.
No broker reservation, continuation authorization or viewer signal is changed
by local directory cleanup. Positive absence (ESRCH, PID start-time mismatch,
pidfd exit) differs from failed inspection. Preserve and report missing final
proof, unsafe entries and failed inspection rather than delete by age alone.
Check directory identity/nonce, private entries and cooperating cleanup lock.

Temporary defaults in `plan_defaults()`:

```text
rdp_mission_retention_seconds=86400
rdp_mission_retention_limit=20
```

The scoped environment transport is `JOETOO_RDP_MISSION_RETENTION_SECONDS`
and `JOETOO_RDP_MISSION_RETENTION_LIMIT`. The helper validates canonical
nonnegative decimal values, maximum 31536000 seconds and 1000 directories.
Either zero retains no resolved unsuccessful missions. These policies are not
saved launch intent or registration bounds. Housekeeping is opportunistic
before/after actual configured frontend work, not preflight-only operations
or a periodic service; an idle session need not prune at exactly 24 hours.
Old 0.1.1 directories and abrupt worker termination before final proof can
leave unproved runtime records until session/runtime cleanup or safe operator
resolution. The age/count limits apply only to resolved diagnostics, not
unproved records. The maintainer explicitly requested avoiding vague
uncertainty-as-inaction and premature deletion due to normal IPC latency.
Native tests must demonstrate normal automatic removal, not merely absence
of a test assertion failure or a decreasing directory count.

## 4. C/D/E v1/v2 and final lint remediation evidence

The v1 bundle passed all 14 new focused tests, but the full suite had one
error (1,248 tests, 207.930 s). `test_step1_2a.ServiceTests.test_start_pre_accepts_owned_runtime_and_never_launches_apps`
used a deliberately nonexistent session bus and mocked only the old build-info
check. The new native-effect prerequisite correctly refused startup. The v2
fixture supplies a matching test double and asserts that effect readiness
follows build compatibility; no production implementation change between
v1 and v2. v2 passed 14 focused tests (0.312 s), 11 existing OpenRC tests
(0.284 s), 1,248 Python (208.920 s) and 180 JS (218.197 ms). One mistaken
application command referenced the old B2 fixture repair bundle; its exact
HEAD guard refused the stale source before application. Correct v2 application
verified all nine paths and exact resulting bytes/modes. Patch +745/-25.
Actual v2 working-tree Python passed 1,248 (195.289 s). The earlier attachment
ended at the start of the diff, so its actual JS result was not established;
the final post-lint actual JS result below resolves that evidence gap.

Actual v2 `validate_scripts-1.0.26 -lC`: CLI Ok (5.021 s elapsed), OpenRC
service Ok (0.303 s), libexec scan (21.134 s) showed all other checked Python
modules 10.00/10 and shell libraries Ok, but RDP module 9.89/10, 13 findings.
A one-file incremental lint patch addressed these, without redesigning the
lifecycle or altering unrelated v2 changes. The maintainer reviewed the patch
and accepted the combined implementation.

| Pylint diagnostic | Corrected | Locally suppressed |
| --- | ---: | ---: |
| C0301 line-too-long | 3 | 0 |
| R1735 use-dict-literal | 3 | 0 |
| R0913 too-many-arguments | 0 | 2 |
| R0917 too-many-positional-arguments | 0 | 1 |
| R0914 too-many-locals | 0 | 1 |
| R0912 too-many-branches | 0 | 2 |
| R0915 too-many-statements | 0 | 1 |
| Total | 6 | 7 |

Four function-local directive sites: `_finish_worker_mission()` (2 findings),
`_prune_resolved_missions()` (3), `configured_worker()` (1 added branch
finding), `configured_frontend()` (1 added argument finding). No new global
or module-wide suppressions. Preserve explicit ownership/timeout arguments and
ordered classification/exception handling; `_prune_resolved_missions()`
(20 locals, 24 branches, 68 statements) is a particularly useful V2
maintainability candidate. A 10.00/10 score does not remove this complexity.
The full module AST comparison allowed precisely three keyword-dict to literal
conversions; wrapping and directives do not alter executable AST. Tests support
behavioral parity but do not substitute for the installed native checks.

| Exact RDP module SHA-256 | Value |
| --- | --- |
| Applied C/D/E v2 | `33a42481357679d09f9d96a8adbb54a8921d6a4e7e93e672cf48de2ffa67e34c` |
| Remediated accepted candidate | `13c978f1ace960c465e8b44dc280a27e55329369162900ffb5dc609b80f1a083` |

The final incremental patch was +39/-13, one file, mode 0644. Preflight
reconstructed all nine already-applied v2 files from pinned `cac08d4`,
verified the dirty baseline, reproduced 13 original findings, then verified
zero candidate findings (actual contextual linter). The first lint-preflight
run was interrupted after the candidate lint and 14 focused tests passed
because the displayed baseline findings were mistaken for residual findings.
Re-extraction was correctly refused because the directory already existed.
The maintainer reran the existing extraction after checksum verification;
complete preflight passed. Actual application (`--ready`, verbose Git apply,
checksums, `--post`) verified candidate bytes/modes/path and preserved all
other v2 edits. Actual working-tree lint and full regressions passed.

| Final validation on gmki91 | Result |
| --- | --- |
| Baseline contextual lint | 13 findings, 9.89/10, reproduced |
| Candidate contextual lint | zero findings, 10.00/10, Ok |
| Focused `test_p6_corrective.py` | 14 PASS, 0.345 s |
| Focused `test_rdp_configured.py` | 55 PASS, 25.436 s |
| Focused `test_rdp_launch.py` | 50 PASS, 0.445 s |
| Full lint preflight Python | 1,248 PASS, 208.032 s |
| Full lint preflight JS | 180 PASS, 228.505 ms, no failures/skips |
| Actual working-tree RDP Pylint | 10.00/10, Ok, 2.345 s elapsed |
| Actual working-tree Python | 1,248 PASS, 195.081 s |
| Actual working-tree JS | 180 PASS, 226.519 ms, no failures/skips |
| Actual whitespace and exact post-apply file checks | PASS |
| Explicit maintainer source acceptance | B2/C/D/E accepted and pushed `ed02a51` |

Focused tests overlap the full suites; do not sum them as additional unique
regressions. Final full suite: **1,428 passes**. Runtime retention warnings
in `test_rdp_configured.py` and full regression runs concern deliberate adverse
and synthetic cases (e.g. workers without final lifecycle proof); no assertion
failed. The transcript does not individually attribute every warning. The
warnings must not be dismissed if they recur during ordinary installed
successful missions; a retained normal mission is an E qualification finding.

### Accepted nine-file C/D/E diff (against B2 `cac08d4`)

| Source | Disposition |
| --- | --- |
| `joetoo-kwin` | D comment, package BUILD implementation already in B2 |
| `libexec/joetoo-kwin-plan-functions` | E retention defaults |
| `libexec/joetoo-kwin-launch-functions` | E scoped policy transport |
| `libexec/joetoo_kwin_rdp_launch.py` | E lifecycle and final lint correction |
| `user-init.d/joetoo-kwind` | C production activation |
| `tests/test_p6_corrective.py` | New C/D/E test module (not curated) |
| `tests/test_rdp_configured.py` | E lifecycle integration fixtures |
| `tests/test_rdp_launch.py` | E resource-release tests |
| `tests/test_step1_2a.py` | C legacy fixture adaptation |

No new production file, MANIFEST entry or native SDK dependency. The working
`git diff --stat` before staging omitted the new untracked test; the final
signed commit includes it. Maintainer output:

```text
[task/joetoo-kwin-step1.9-source-release ed02a51] B2, C, D, E corrective development accetptance for step 1.9 phase 2 P6 and pre-release of 0.1.2
 9 files changed, 775 insertions(+), 29 deletions(-)
 create mode 100644 workspace/projects/joetoo-kwin/tests/test_p6_corrective.py
   cac08d4..ed02a51  HEAD -> task/joetoo-kwin-step1.9-source-release
```

The maintainer explicitly stated: "B2, C, D, E corrective development in
joetoo-ai accepted; changes pushed". This is source acceptance, not implied
permission for an agent to integrate, deploy, or merge the official repos.

## 5. Remaining release and installed acceptance — human-run

Source development is closed unless an actual release/native finding requires
correction. Do not reopen the historical audit, repeat full source tests merely
for this documentation patch, or create a separate B2/C/D/E intermediate
release. Follow [HANDOFF](HANDOFF.md) and the existing
[packaging inventory/contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md).

| Existing remaining action | Required evidence |
| --- | --- |
| Curated source transfer | stage plan/apply/verify/release-check; 53-entry baseline reconciled; exact byte/mode parity; review intended docs and existing runtime sources; no test/dev artifact in tarball |
| 0.1.2 source archive | tarup by maintainer; compression/inventory/content/license parity, hash, retain 0.1.1; signed upstream publication |
| 0.1.2 ebuild/image | D generated PVR BUILD, 0644 package-owned file; Manifest/cache; both native USE variants and one common XCB helper, installed private paths/imports/license/modes, source-only per-host SDK policy; no automatic HOME/service/effect changes at install |
| A preservation | current build-info under applicable native backends; match or established protected Wayland WARN, no kernel/capability relaxation; no POC bypass |
| C fresh graphical sessions | start actual `/etc/user/init.d/joetoo-kwind` with production helpers; no manual load prerequisite, loaded effect + same unique KWin owner, broker/resident ready; ordinary restart reuses effect, stop does not unload |
| D actual package | verify installed `/usr/share/joetoo-kwin/BUILD` and actual `/usr/bin/joetoo-kwin` banner match PVR (including revision when applicable), distinct native SDK records |
| B2 native reset | existing genuine obsolete checkpoint; decline and current/live-historical refusal unchanged; confirmed obsolete reset, verified stopped broker/service, private exact archive before active deletion, restart empty/synchronized/ready; subsequent launch and restore; preserve windows and durable history/configuration |
| E native cleanup | launch RDP, observe live worker/viewer and coordination directory; close one normally and one via managed close; verify own worker/viewer gone and directory removed without another invocation, other active viewer untouched; exercise resolved unsuccessful diagnostics/age-count policy and latency as appropriate; report unproved cases, no blind age deletion |
| Installed closure | gmki91 native X11 and q552u01 Wayland/XWayland; actual production package paths, bounded affected functionality including managed `-d`/`-x`, inventory, `-S`/`-r` and launch where appropriate; record gaps and failures rather than infer pass |

Maintain KWin 6.7.6-family qualification and automatic local SDK selection;
KWin 6.8 qualification is later compatibility work. `tarup-001` and broader
refactors are separate. If the preserved fixture or required native environment
is unavailable, record the gap and reconcile with the maintainer; do not
manufacture positive evidence. Only after installed acceptance: final release
and native evidence, Step 1.9 archive/link repair, signed checkpoint and PR/merge.

## 6. Deferred maintainability and workflow lessons

[ARCHITECTURE §12](../../ARCHITECTURE.md#12-version-2-considerations) records
configuration parking-lot disposition, common CLI validation/option grammar,
shared AAR semantics, RDP lifecycle decomposition and VNC/RDP asymmetry
considerations. These are evaluations, not new authorized Version 1 work.
Demonstrated correctness defects remain Version 1 issues. Legacy POC retirement
is optional, not approved deletion. Retain existing source-only SDK policy.

Proposed reusable skill improvements (recorded here, not changes to the skills):
show explicit baseline-lint and candidate-lint headings and expected outcomes;
inspect the generated patch before actual application, then inspect resulting
working tree after verification; give complete copyable commands with one
versioned delivery name, including resume from already verified extraction;
recognize exact verified dirty-source baselines; recognize prior bounded
maintainer authorization instead of requiring redundant decision rounds.
The failed/obsolete extraction/application paths above illustrate why these
matter. No repeat test or authorization gate is introduced by these lessons.

## 7. Selected maintainer transcript excerpts

The following are extracts from the supplied terminal captures (capture names
identify the user's supplied evidence, not files shipped in the source archive).

### B2 three-patch v2 failed preflight

Capture: `Pasted text(20261208-140628).txt`. Selected lines, in transcript order.

```text
Ran 1230 tests in 191.653s
ℹ tests 180
ℹ pass 180
ℹ fail 0
Ran 1232 tests in 205.515s
FAILED (failures=5)
```

### B2 three-patch v3 successful preflight and application

Capture: `Pasted text(20261208-151518).txt`. Selected lines, in transcript order.

```text
PASS: exact six committed/index source identities verified
PASS: existing Recovery class and all surviving module definitions unchanged
PASS: patch 3 complete-script parsed Bash parity
 5 files changed, 428 insertions(+), 574 deletions(-)
 3 files changed, 71 insertions(+), 14 deletions(-)
Ran 1230 tests in 193.117s
ℹ tests 180
ℹ pass 180
ℹ fail 0
Ran 1232 tests in 211.807s
ℹ tests 180
ℹ pass 180
ℹ fail 0
Ran 1232 tests in 207.084s
ℹ tests 180
ℹ pass 180
ℹ fail 0
PASS: all three full-source stage regression suites
PASS: exact six committed/index source identities verified
PASS — complete-source three-patch preflight; real checkout unchanged.
PASS: exact six committed/index source identities verified
PASS: existing Recovery class and all surviving module definitions unchanged
PASS: patch 3 complete-script parsed Bash parity
PASS — exact baseline clean; ready for deliberate application.
 5 files changed, 428 insertions(+), 574 deletions(-)
PASS: exact six committed/index source identities verified
PASS: existing Recovery class and all surviving module definitions unchanged
PASS: patch 3 complete-script parsed Bash parity
PASS — real working-tree stage 1 verified; no staging or commit performed.
 3 files changed, 71 insertions(+), 14 deletions(-)
PASS: exact six committed/index source identities verified
PASS: existing Recovery class and all surviving module definitions unchanged
PASS: patch 3 complete-script parsed Bash parity
PASS — real working-tree stage 2 verified; no staging or commit performed.
PASS: exact six committed/index source identities verified
PASS: existing Recovery class and all surviving module definitions unchanged
PASS: patch 3 complete-script parsed Bash parity
PASS — real working-tree stage 3 verified; no staging or commit performed.
```

### Manual CLI regression before fixture repair

Capture: `Pasted text(20261208-232332).txt`. Selected lines, in transcript order.

```text
ERROR: test_clean_rdp_failure_continues_and_finalizes_only_successes (test_rdp_configured.PlanTests.test_clean_rdp_failure_continues_and_finalizes_only_successes)
ERROR: test_new_foreign_missing_reservation_stops_second_rdp (test_rdp_configured.PlanTests.test_new_foreign_missing_reservation_stops_second_rdp)
Ran 1232 tests in 184.227s
FAILED (failures=19, errors=2)
```

### B2 fixture repair preflight/application

Capture: `Pasted text(20261209-000047).txt`. Selected lines, in transcript order.

```text
tests/test_grouped_layers_launch.py: 2 marker replacement(s)
tests/test_layers_and_xdg.py: 2 marker replacement(s)
tests/test_rdp_configured.py: 2 marker replacement(s)
tests/test_rdp_target.py: 2 marker replacement(s)
tests/test_sftp.py: 2 marker replacement(s)
tests/test_single_recipe_launch.py: 2 marker replacement(s)
tests/test_step1_5a_plan.py: 2 marker replacement(s)
tests/test_step1_5b_cli.py: 4 marker replacement(s)
tests/test_step1_5c_corrections.py: 2 marker replacement(s)
tests/test_step1_5c_launch.py: 2 marker replacement(s)
tests/fixtures/step1_5a_header.bash: add silent separator test double
 11 files changed, 23 insertions(+), 21 deletions(-)
Ran 1232 tests in 207.632s
PASS — full-source preflight; generated patch verified; real checkout unchanged.
tests/test_grouped_layers_launch.py: 2 marker replacement(s)
tests/test_layers_and_xdg.py: 2 marker replacement(s)
tests/test_rdp_configured.py: 2 marker replacement(s)
tests/test_rdp_target.py: 2 marker replacement(s)
tests/test_sftp.py: 2 marker replacement(s)
tests/test_single_recipe_launch.py: 2 marker replacement(s)
tests/test_step1_5a_plan.py: 2 marker replacement(s)
tests/test_step1_5b_cli.py: 4 marker replacement(s)
tests/test_step1_5c_corrections.py: 2 marker replacement(s)
tests/test_step1_5c_launch.py: 2 marker replacement(s)
tests/fixtures/step1_5a_header.bash: add silent separator test double
PASS — exact baseline; ready for deliberate application
 11 files changed, 23 insertions(+), 21 deletions(-)
tests/test_grouped_layers_launch.py: 2 marker replacement(s)
tests/test_layers_and_xdg.py: 2 marker replacement(s)
tests/test_rdp_configured.py: 2 marker replacement(s)
tests/test_rdp_target.py: 2 marker replacement(s)
tests/test_sftp.py: 2 marker replacement(s)
tests/test_single_recipe_launch.py: 2 marker replacement(s)
tests/test_step1_5a_plan.py: 2 marker replacement(s)
tests/test_step1_5b_cli.py: 4 marker replacement(s)
tests/test_step1_5c_corrections.py: 2 marker replacement(s)
tests/test_step1_5c_launch.py: 2 marker replacement(s)
tests/fixtures/step1_5a_header.bash: add silent separator test double
PASS — exact post-application bytes, modes and paths
```

### B2 actual working-tree validation

Capture: `Pasted text (2)(20261209-001650).txt`. Selected lines, in transcript order.

```text
 ✨ done; result: (Ok ✅)                                                                                  [ ✅ ]
Ran 1232 tests in 193.832s
ℹ tests 180
ℹ pass 180
ℹ fail 0
ℹ skipped 0
```

### C/D/E v1 unsuccessful preflight

Capture: `Pasted text(20261209-024146).txt`. Selected lines, in transcript order.

```text
Ran 14 tests in 0.272s
ERROR: test_start_pre_accepts_owned_runtime_and_never_launches_apps (test_step1_2a.ServiceTests.test_start_pre_accepts_owned_runtime_and_never_launches_apps)
Ran 1248 tests in 207.930s
FAILED (errors=1)
```

### C/D/E v2 successful preflight and rejected stale application

Capture: `Pasted text(20261209-025446).txt`. Selected lines, in transcript order.

```text
Ran 14 tests in 0.312s
Ran 11 tests in 0.284s
Ran 1248 tests in 208.920s
ℹ tests 180
ℹ pass 180
ℹ fail 0
ℹ skipped 0
PASS — full-source preflight; generated patch verified; real checkout unchanged.
FAILED: expected HEAD 0e35162a4268b7bd17f66b09e585350ae7f67e70
```

### C/D/E v2 contextual RDP findings

Capture: `Pasted text(20261209-030455).txt`. Selected lines, in transcript order.

```text
libexec/joetoo_kwin_rdp_launch.py:4087:0: C0301: Line too long (105/100) (line-too-long)
libexec/joetoo_kwin_rdp_launch.py:4124:0: C0301: Line too long (107/100) (line-too-long)
libexec/joetoo_kwin_rdp_launch.py:4126:0: C0301: Line too long (104/100) (line-too-long)
libexec/joetoo_kwin_rdp_launch.py:3944:19: R1735: Consider using '{"nonce": envelope['nonce'], "frontend_pid": envelope['frontend_pid'], ... }' instead of a call to 'dict'. (use-dict-literal)
libexec/joetoo_kwin_rdp_launch.py:3960:19: R1735: Consider using '{"nonce": envelope['nonce'], "frontend_pid": envelope['frontend_pid'], ... }' instead of a call to 'dict'. (use-dict-literal)
libexec/joetoo_kwin_rdp_launch.py:3968:15: R1735: Consider using '{"nonce": envelope['nonce'], "worker_pid": pid, "worker_start": start, ... }' instead of a call to 'dict'. (use-dict-literal)
libexec/joetoo_kwin_rdp_launch.py:4015:0: R0913: Too many arguments (6/5) (too-many-arguments)
libexec/joetoo_kwin_rdp_launch.py:4015:0: R0917: Too many positional arguments (6/5) (too-many-positional-arguments)
libexec/joetoo_kwin_rdp_launch.py:4044:0: R0914: Too many local variables (20/15) (too-many-locals)
libexec/joetoo_kwin_rdp_launch.py:4044:0: R0912: Too many branches (24/12) (too-many-branches)
libexec/joetoo_kwin_rdp_launch.py:4044:0: R0915: Too many statements (68/50) (too-many-statements)
libexec/joetoo_kwin_rdp_launch.py:4133:0: R0912: Too many branches (13/12) (too-many-branches)
libexec/joetoo_kwin_rdp_launch.py:4958:0: R0913: Too many arguments (6/5) (too-many-arguments)
Your code has been rated at 9.89/10 (previous run: 10.00/10, -0.11)
```

### Final incremental lint preflight

Capture: `Pasted text(20261209-033333).txt`. Selected lines, in transcript order.

```text
Applied v2 source SHA256 33a42481357679d09f9d96a8adbb54a8921d6a4e7e93e672cf48de2ffa67e34c
Lint candidate SHA256    13c978f1ace960c465e8b44dc280a27e55329369162900ffb5dc609b80f1a083
PASS — complete AST: wraps and directives unchanged; precisely three dict literal conversions
PASS — baseline reproduced: Counter({'C0301': 3, 'R1735': 3, 'R0913': 2, 'R0912': 2, 'R0917': 1, 'R0914': 1, 'R0915': 1}), 9.89/10
PASS — candidate lint clean: Counter(), 10.00/10
Ran 14 tests in 0.345s
Ran 55 tests in 25.436s
Ran 50 tests in 0.445s
Ran 1248 tests in 208.032s
ℹ tests 180
ℹ pass 180
ℹ fail 0
ℹ skipped 0
ℹ duration_ms 228.504615
PASS — full-source lint preflight; generated patch verified; real checkout unchanged.
```

### Final actual working-tree validation

Capture: `Pasted text (2)(20261209-033902).txt`. Selected lines, in transcript order.

```text
13c978f1ace960c465e8b44dc280a27e55329369162900ffb5dc609b80f1a083  libexec/joetoo_kwin_rdp_launch.py
Your code has been rated at 10.00/10 (previous run: 10.00/10, +0.00)
Ran 1248 tests in 195.081s
ℹ tests 180
ℹ pass 180
ℹ fail 0
ℹ skipped 0
ℹ duration_ms 226.518796
```
