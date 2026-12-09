# Step 1.9 — persistence audit #14 and targeted cleanup acceptance (2026-12-02)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition: ACCEPTED.** The maintainer completed the personal comment
and docstring audit, signed and pushed `0225234`; separately authorized,
reviewed and signed the targeted correctness changes and existing-test
extensions in `865751c`. Audit #27 (shared Python helper) is independently
accepted in `1349e43`; see [incubation evidence](step1.9-joetoo-python-incubation-evidence-2026-12-01.md).
The next source audits are #15 and #16 (RDP launch and target); the updated
[maintainer prompt](step1.9-source-stabilization_comment_audit_prompt.md)
was signed/pushed at `fa99776`.

## Scope and accepted source checkpoints

Repository `JosephBrendler/joetoo-ai`, project
`workspace/projects/joetoo-kwin/`, branch
`task/joetoo-kwin-step1.9-packaging-integration`.

| Commit | Maintainer disposition |
| --- | --- |
| [`1349e43`](https://github.com/JosephBrendler/joetoo-ai/commit/1349e43ae45d6a650534be3f9e888c865d902bf6) | #27 accepted; starting source for #14 pylint remediation |
| [`0225234`](https://github.com/JosephBrendler/joetoo-ai/commit/0225234392464991b55f3cdd411e4cc1a54b21af) | #14 personal readability and pylint acceptance |
| [`865751c`](https://github.com/JosephBrendler/joetoo-ai/commit/865751c3d837b6633127b2a4544a2725ece9f195) | #14 bounded cleanup correctness task accepted; six new tests in existing refinement suite |
| [`fa99776`](https://github.com/JosephBrendler/joetoo-ai/commit/fa997763b52131244fa507e8fddb6f7534a5366b) | New audit prompt, RDP launch and target files |

The persistence module provides private runtime checkpoint and durable recipe
snapshot storage; neither establishes live-window authority. Preserve the
runtime/durable distinction, exact-int and recipe-policy validation, redacted
CLI errors, bounded offline planner validation, private files, atomic last-good
selection, legacy migration and retention behavior. No new dependencies,
configuration variables, public interfaces or snapshot schema are introduced
by the cleanup; no architectural decomposition in Version 1.

## Lint remediation and personal source review (separate from cleanup)

Initial lint: 8.57/10, 48 findings. Shared exact-int migration removed three
C0123 findings; actual lint at `1349e43`: 8.66/10, 45 findings. The
`joetoo_kwin_1349e43_persistence_remediation-v1.zip` delivery addressed the
agreed M1–M5 and J2–J7; J1 was already implemented by #27.

- Mechanical changes: 21 long-line wraps, eight function docstrings,
  three fixed-key dictionary literal rewrites, remove the unused
  `normalized` binding while retaining validation, split two semicolon lines.
- Retain the three lazy target parser imports, cohesive `intent()` and
  `publish_snapshot()` validation/transaction boundaries and final redacted
  CLI exception handler; use narrow documented suppressions. Make dangling
  selection exception chaining and subprocess `check=False` explicit.
- Producer verification: full-file patch application, syntax, enumerated AST
  changes (six executable changes, eight new docstrings), whitespace and
  reverse check, eight isolated filesystem/synthetic planner parity tests.
  Actual project lint and regression are maintainer evidence below.

The maintainer then completed the full module-level and function-by-function
personal commentary audit, including inline block explanations and resource
ownership, dictionary/JSON contracts, Bash serialization, file permissions,
locking, publication/durability and CLI boundaries. `validate_scripts-1.0.22 -l`
reported 10.00/10 after the original remediation. After expanded comments
it reported C0302 only (2,166/1,000 lines, 9.97/10); the maintainer added the
justified module-level `too-many-lines` waiver (physical source length
includes novice-maintainer documentation; no structural split just for lint).
Final result: **10.00/10, Ok**, elapsed 1.175s, and `git diff --check` passed.

The maintainer reconstructed the original 622-line remediated candidate in
an isolated fixture from `1349e43` and verified its expected SHA-256:

```
1c6ace725aafd1803cd66298707ab12e00e72f4e2809de7397580ab6e2e83b5b
=== VERIFY RECONSTRUCTED CANDIDATE ===
.../libexec/joetoo_kwin_persistence.py: OK
=== COMPARE EXECUTABLE ASTs ===
PASS: executable ASTs are identical, excluding docstrings
```

Only actual docstrings and source locations were excluded. This establishes
executable structural parity of the readability edits against the remediated
candidate, not arbitrary runtime equivalence. Existing applied-working-tree
focused tests on gmki91:

| Suite | Tests | Elapsed | Result |
| --- | ---: | ---: | --- |
| `test_recovery_snapshot.py` | 44 | 2.259s | OK |
| `test_snapshot_refinements.py` | 21 | 7.697s | OK |
| **Total** | **65** | | **PASS** |

Signed/pushed readability commit `0225234`: one file, 1,842 insertions and
100 deletions relative to `1349e43`; working tree reported clean.

## Separately authorized Version 1 persistence cleanup

The original descriptor-lifetime investigation in the incubation evidence
was distinct from the already accepted recovery/retirement F1–F3 revision.
The personal audit expanded the former into observations about descriptor
release, ownership of temporary entries and cleanup/error ordering. Do not
interpret these observations as eleven independent new tasks. The maintainer
approved one bounded investigation/correction using existing fixtures.

Delivery: `joetoo_kwin_0225234_persistence_cleanup-v1.zip`, pinned to
`0225234392464991b55f3cdd411e4cc1a54b21af`. The new methods were added to
`tests/test_snapshot_refinements.py`'s existing `SnapshotHistoryTests`;
there is no new fixture infrastructure. Six tests exposed baseline failures
and passed after the correction, including subtests on relevant code paths:

| Added test method | Verified responsibility |
| --- | --- |
| `test_cleanup_entropy_failure_releases_parent` | No directory descriptor retained when random-name generation fails |
| `test_cleanup_collision_preserves_unowned_entries` | Preserve colliding pre-existing pending file/symlink and earlier selection/history |
| `test_cleanup_fdopen_failure_releases_file_descriptor` | Release descriptors on file-object construction failure for checkpoint/history/validation files |
| `test_cleanup_checkpoint_unlink_failure_preserves_error_and_closes_parent` | Preserve primary replacement error and release parent despite failed cleanup |
| `test_cleanup_lock_close_failure_still_releases_parent` | Attempt independent parent release even if lock close raises |
| `test_cleanup_validation_unlink_failure_cannot_obscure_publication` | Valid plan with failed temporary removal rejects before publication; invalid plan retains its original diagnostic; prior selection/history preserved |

Only `atomic_private()`, `publish_snapshot()` and `save_snapshot()` change
in production. Obtain entropy before acquiring the directory; track ownership
of temporary names and remove only owned, unconsumed entries; keep descriptor
ownership explicit (`closefd=False`) with independent release; preserve the
primary error during best-effort rollback. Remove the validation file before
calling publication: a failure to clean up an otherwise valid plan aborts
before modifying last-good or pruning; an already absent file needs no
cleanup, and a failed plan retains its original exception. No additional JSON
warning field or changed retention semantics. Existing comments/docstrings
are revised only as needed to reflect the corrected behavior.

Producer red/green evidence used the checksum-verified executable-equivalent
622-line candidate with real filesystem operations and minimal planner
substitute (six failures, then six passes). The maintainer's preflight used
complete project sources and existing planner harness, required all six
new methods to expose baseline failures, and ran both suites after correction.
It verified syntax, unaffected module ASTs, whitespace, two exact paths,
actual nested Git application and resulting byte parity. The reported final
output on gmki91 was:

```
Ran 27 tests in 9.021s
OK
SHA256 c7ec5b83877cbefe3a38dc4c1ceeaa1d45da431ba64cf8852a5140fa0215e0c8 workspace/projects/joetoo-kwin/libexec/joetoo_kwin_persistence.py
SHA256 dd164450cbb052ff6e93c7f5ae7979c0a709217879d093ea3526a04349d696dc workspace/projects/joetoo-kwin/tests/test_snapshot_refinements.py
PASS: 71 focused tests, two exact paths, nested apply and output parity
```

The 71 tests comprise 44 recovery/snapshot and 27 refinement tests (21
existing plus six new). The maintainer then checked/applied the patch on
gmki91 and reported actual `validate_scripts-1.0.22 -l` for persistence:
**10.00/10, Ok**, elapsed 1.164s; Git whitespace check passed; exactly the
two expected files changed (263 insertions, 64 deletions combined).

This bounded correction and its six tests were signed off, signed and pushed
as `865751c`, subject `formal acceptance of libexec/joetoo_kwin_persistence.py
and inclusion of tests/test_snapshot_refinements.py`. Both signed source
acceptances and the maintainer's request to record them establish the
acceptance disposition. No further
persistence cleanup or repeat audit is required to advance to #15/#16.

## Maintainer development integration run on gmki91 (2026-12-02)

The supplied `./tools/restart_joetoo-kwind` transcript starts with Git HEAD
`0225234`; the cleanup was applied to the working tree before the later
`865751c` commit. The transcript includes the six added tests in the full
count, but does not itself repeat the candidate SHA-256 checks during restart.
Do not label this a post-commit test at `865751c` or `fa99776`.

| Operation | Observed result |
| --- | --- |
| Stop OpenRC user service | Success |
| `joetoo-kwind-install-poc --update` | Success; sixteen user-owned files installed, including `~/.local/libexec/joetoo_python.py` and `joetoo_kwin_persistence.py` |
| Unload resident KWin script and restart service | Success; native managed-close effect already available |
| Full Python discovery | **1,135/1,135**, 163.422s, `OK` |
| Full JavaScript suite | **180/180**, 0 fail/cancelled/skipped/todo, 237.640734ms |
| `joetoo-kwind-install-poc --check` | Success; shared library and persistence among reported `Current` destinations, OpenRC allowlist correct |
| KWinBridge readiness and D-Bus introspection | Success; includes `ExportManagedSnapshot`, `SubmitManagedLaunchIntent` and existing RDP/registry methods |
| KWinCloseNative readiness and D-Bus introspection | Success; includes `Close`, `Inspect`, `Status`, `Terminal` |

The earlier #27 incubation preflight's 1,129 tests plus six cleanup methods
are consistent with this full count. The installed library is now directly
evidenced by the development installer update/check and broker startup;
no isolated installed import or production-package test was claimed.

## Remaining boundaries, not new source-audit gates

- The bounded persistence correctness work is accepted. Best-effort rollback
  may leave an orphan when the filesystem refuses deletion; this task is
  not a guarantee against all possible filesystem/descriptor failures or
  arbitrary same-user namespace races. Other speculative pathname/encoding/
  schema observations were not expanded into release tasks or asserted fixed.
- The Version 2 decomposition considerations for `intent()` and
  `publish_snapshot()` remain documented in ARCHITECTURE §12. Recovery
  F1–F3 acceptance and prior native X11/Wayland results are unchanged; no
  fresh native save/restore or desktop-mode test matrix is inferred here.
- Development installation and source tests are not Gentoo production
  packaging, complete installed CLI dependency closure, `tarup`, ebuild
  installed-image QA, or packaged-path native smoke QA. Keep those separate
  obligations in [HANDOFF.md](HANDOFF.md) and [README.md](README.md).
- See [the ordered ledger](step1.9-comment-readability-audit-ledger.md):
  **15/27 production source files accepted**, 12 remaining (#15–#26).
  Next: RDP launch and target review per the prompt at `fa99776`.
