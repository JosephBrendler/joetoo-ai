# Step 1.9 P6 — Corrective source acceptance (2026-12-07 EST)

## Scope, status and custody

The maintainer accepted and published both corrective source objectives for
0.1.1 on `task/joetoo-kwin-step1.9-source-release`. This is **source acceptance,
not installed-package/native functional acceptance or final Step 1.9 closure**.

- [Original P6 qualification findings and approved scope](step1.9-P6-production-qualification-evidence-2026-12-06.md).
- [Correction A acceptance evidence](step1.9-P6-build-info-correction-evidence-2026-12-07.md): protected Wayland executable access, manual obsolete-checkpoint archival, test-isolation repair, native strict-record checker tests and gmki91 account re-sanitization. The earlier evidence remains unchanged as a record of its own checkpoint.
- Correction A engineering commit [`c5ae9f724fd1425c483fed42d9971ec42ee4e037`](https://github.com/JosephBrendler/joetoo-ai/commit/c5ae9f724fd1425c483fed42d9971ec42ee4e037).
- Combined corrective engineering acceptance [`7fb1257bf5b10c8815bbfe3ad578eddd0bea759e`](https://github.com/JosephBrendler/joetoo-ai/commit/7fb1257bf5b10c8815bbfe3ad578eddd0bea759e). Maintainer transcript shows `git commit -s -S -m "step 1.9 phase 2 correction A & B acceptance"` and successful `git push origin HEAD` (`c5ae9f7..7fb1257`); the exact published commit and sign-off were retrieved from GitHub. No separate local signature-verification output was supplied for this commit.

## Correction B implementation and boundaries

`joetoo-kwin -z` is a confirmed administrative archival/reset of a valid
obsolete runtime checkpoint, not an application close, adoption of historical
windows, general-purpose deletion or durable snapshot restore. It reuses the
recovery validator, existing private-file handling and authenticated session
identity. It requires the obsolete compositor process to be gone, refuses
unsafe/unknown current state and concurrent reset, rechecks evidence following
confirmation, stops the broker, verifies private archive custody before removing
its active checkpoint, restarts and checks readiness. It preserves application
windows, configuration and durable last-good recipes. External concurrent
OpenRC administration is not interlocked and must not occur during reset.
See [architecture](../../ARCHITECTURE.md) and the [user manual](../../docs/joetoo-kwin_user_manual.md).

The changes are confined to the CLI, recovery module, focused tests and
associated documentation. No new runtime file, dependency, native component,
D-Bus method or curated MANIFEST entry is required. The archive operation must
still be exercised under installed production conditions; unit-test temporary
archive messages do not constitute real graphical-session or OpenRC evidence.

## Maintainer complete-source verification and application

The `joetoo-kwin-p6-z-v1.zip` bundle and all six payload checksums passed.
The generator verified pinned full-file blobs, index identities and modes at
`c5ae9f7`; actual isolated application from the nested project directory
reported all ten paths applied cleanly. The isolated focused suites passed:
24 checkpoint-reset (0.077 s), 33 build-info (0.031 s), 11 Step 1.2a
(0.286 s). Complete-source preflight explicitly reported real checkout
unchanged. All three generated output checksums passed.

The maintainer then ran the separate ready check, applied the combined patch
and verified all ten path messages, expected complete candidate bytes and
modes, and clean `git diff --check`. Generated patch inventory: +863/-37,
10 files. The initially unstaged tracked-only diff was +399/-37, eight
files; it omitted the two untracked files as expected.

| Path (relative to project) | Additions | Deletions |
| --- | ---: | ---: |
| ARCHITECTURE.md | 14 | 0 |
| README.md | 7 | 2 |
| docs/joetoo-kwin_user_manual.md | 18 | 0 |
| joetoo-kwin | 13 | 2 |
| libexec/joetoo_kwin_recovery.py | 321 | 13 |
| release/README.md | 5 | 1 |
| task_1.9/HANDOFF.md | 15 | 17 |
| task_1.9/README.md | 6 | 2 |
| task_1.9/step1.9-P6-build-info-correction-evidence-2026-12-07.md | 128 | 0 |
| tests/test_checkpoint_reset.py | 336 | 0 |
| **Total** | **863** | **37** |

The maintainer additionally created `tools/regression_test` (39 added lines,
mode 100644), bringing the signed acceptance commit to 11 files, +902/-37.
That development-only helper was inspected at `7fb1257`; it invokes the same
Python and Node suites, does not call the POC installer, and is not curated.
The recorded full regression runs used direct commands, not this helper.
As committed, the helper neither changes to its declared project directory
nor aggregates the Python/Node exit statuses: invoke the direct commands
for release evidence and check each result independently. No change to that
maintainer-owned helper is part of this administrative increment.

## Static and focused validation (gmki91)

`validate_scripts` 1.0.25 actually checked the modified `joetoo-kwin` CLI
(ShellCheck Ok) and `libexec/joetoo_kwin_recovery.py` (Pylint 10.00/10, Ok).
The complete focused reset suite passed all 24 tests in 0.060 s:

```
test_archive_failure_preserves_checkpoint
test_changed_checkpoint_after_archive_is_preserved
test_checkpoint_change_during_confirmation
test_confirmed_empty_archive
test_confirmed_nonempty_archive_exact_bytes_and_restart
test_current_compositor_refuses_even_if_bus_name_differs
test_decline_preserves_service_and_file
test_empty_and_nonempty_checkpoint_validation
test_failed_readiness_retains_archive
test_failed_restart_retains_archive
test_failed_stop_preserves_checkpoint
test_invalid_json_duplicate_and_record
test_no_checkpoint_does_not_create_archive
test_other_live_compositor_refuses
test_permission_denied_old_process_is_not_assumed_dead
test_remaining_process_refuses
test_symlink_checkpoint_refuses
test_unknown_or_active_state_refuses
test_wait_ready_new_owner_and_timeout
test_parser
test_noninteractive_confirmation_refused
test_owner_replacement_during_pin_releases_processfd
test_pinned_owner_change_refuses
test_status_from_pinned_broker_and_duplicate_refusal
```

All test archive paths were disposable `/tmp/.../state/joetoo-kwin/`
locations. The expected refusal, archived-file retention and successful
readiness messages were part of the fixture exercises.

## Full headless regression evidence

The maintainer ran the suites directly from the project directory:

```bash
python3 -B -m unittest discover -s tests -p 'test_*.py'
node --test tests/test_*.js
# End of commands
```

| Suite | Correction A baseline | Combined A+B result |
| --- | ---: | ---: |
| Python | 1,204 PASS | 1,228 PASS (173.648 s) |
| JavaScript | 180 PASS | 180 PASS (221.283635 ms) |
| Total | 1,384 PASS | **1,408 PASS** |

Python reported `OK` with no errors, failures or skips reported. Node
reported 180 pass, 0 fail, 0 cancelled, 0 skipped, 0 todo. No new POC
installation, live graphical actions or production broker restart was
needed for these headless checks. The additional 24 Python tests account
for the increase from Correction A. The prior 0.1.0 manual recovery and
native checker observations remain accepted at their original scope.

## Separate joetoolkit validation-tool correction

The initial `validate_scripts -lC libexec/` run with 1.0.25 ingested 39
paths. Twelve Python components passed before the first Bash library.
The six Python components after the first shell target failed argument
parsing, not source lint:

```
pylint: error: argument --score/-s: (None, "Invalid yn value 'bash', should be in ('y', 'yes', 'true', 'false', 'n', 'no')")
```

All six then passed individual `-l` invocations, each scoring 10.00/10:
`joetoo_kwin_vnc_launch.py`, `joetoo-kwin-exposure.py`,
`joetoo_kwin_sftp_capability.py`, `joetoo_kwin_persistence.py`,
`joetoo_python.py`, `joetoo_kwin_rdp_target.py`.

Read-only inspection of upstream `dev-util/joetoolkit/devtools/validate_scripts`
(blob `da5b3735e82eb673821e2750b2de8ef79652565b`) established the cause:
`choose_checker()` assigned ShellCheck `arguments=( -x -s "$base_executable" )`,
but the Pylint branch left the array unchanged. Pylint interpreted `-s`
as `--score` and rejected `bash`. The defect was per-target state leakage,
not the `-C` flag. The maintainer separately changed the upstream tool to
initialize `executable=""; arguments=()` at each `choose_checker()` entry.
No joetoo-kwin production source was changed to suppress these errors.

The subsequent 1.0.26 `validate_scripts -lC libexec/` transcript ingested
39 paths and actually checked 20 shebang-selected components: all 18 Python
components at 10.00/10 and both Bash libraries Ok, total 21.602 s. The
context-free `-l libexec/` run (21.113 s) also gave all 18 Python components
10.00/10; the two Bash libraries produced SC2154/SC2034/SC2016/SC2004
context/directive-dependent diagnostics. They had passed with the intended
filtered context. Do not change those libraries to satisfy the context-free
run. The separate toolkit fix is demonstrated locally; no toolkit commit
identity or publication claim is made here. It is not a new joetoo-kwin
release dependency or a reason to repeat the accepted regressions.

## Release scope and remaining qualification

The pinned MANIFEST still has 53 curated source entries (plus the two
license files generated for the source archive). Expected source changes
relative to accepted 0.1.0:

- `joetoo-kwin`
- `libexec/joetoo_kwin_build_info.py`
- `libexec/joetoo_kwin_recovery.py`
- `ARCHITECTURE.md`
- `docs/joetoo-kwin_user_manual.md`
- `native/managed-close/README.md`
- `release/README.md` mapped to upstream `README.md`

The staging helper and actual byte/mode verification, not this explanatory
list, determine the transfer inventory. Development README, task records,
tests and `tools/regression_test` stay in joetoo-ai. Preserve the published
0.1.0 tarball and ebuild. No 0.1.1 transfer, tarball, publication, ebuild,
merge or native functional result has yet been established by this record.

Maintainer next: use the existing staging helper's `--plan`, `--apply`,
`--verify`, `--release-check` modes; resolve nonzero operations and any
newer-target conflicts before tarup. The helper is not version-selecting;
create/verify/publish a separate `joetoo-kwin-0.1.1.tbz2` using the existing
release workflow. Review archive membership, source/license byte parity and
hash; sign/publish only accepted changes. Prepare the 0.1.1 ebuild in joetoo,
update its Manifest/cache as appropriate, and correct the duplicate
`--usepkg-exclude` wording to distinguish `--buildpkg-exclude`. Preserve
source-only local native builds, automatic SDK selection, both USE variants,
private runtime paths, existing configs and no automatic service start.

Emerge 0.1.1 from source on gmki91 and q552u01, with fresh graphical sessions
and production-only paths. Confirm actual installed broker startup/guard
(X11 MATCH, protected Wayland WARN when versions agree), inventory and
configuration, bounded managed launch/placement/close, same-session restart,
snapshot/restore and upgrade behavior. Test `-z` refusal for current-session
records and explicit confirmed archival/reset of a controlled valid obsolete
checkpoint; verify exact private archive bytes, readiness, no unexpected
window closure and unchanged durable snapshots. Do not overwrite an active
registry merely to manufacture a fixture. Additional slim2/iota01 coverage
as directed by the maintainer. Record any unexercised native cases explicitly.

Only after installed functional acceptance: final evidence and status update,
archive `task_1.9/` into `archive/task_step1.9/`, repair affected links, sign
and publish the administrative closure, then final PR/merge to close Step 1.9.
Keep Phase 2/P6 active until that gate. No fleet acceptance/keywording yet.
