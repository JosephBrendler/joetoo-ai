# Step 1.9 — managed-close source readability audit evidence (2026-11-30)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition: REVIEW CANDIDATE — not accepted.** This file accompanies a
comment/docstring-only proposal for audit #12. Maintainer review, full-source
preflight and the focused regression runs are still required. Do not change
the ordered audit ledger to ACCEPTED until the maintainer explicitly accepts it.

## Pinned source and permitted scope

- Repository: `JosephBrendler/joetoo-ai`; branch
  `task/joetoo-kwin-step1.9-packaging-integration`
- Pushed checkpoint examined: `3a3ceb9e469c41d3b223aba0fd19c6e6ef15566f`
- Target: `libexec/joetoo_kwin_managed_close.py`; original Git blob
  `4f2f22569de0822b0f5986e151d1005394b3650a` (680 source lines)
- Source code change: explanatory comments/docstrings only; no new imports,
  condition changes, API changes, calls, defaults, timeouts or data fields
- New task record: this evidence file; HANDOFF/README/ledger remain unchanged
  pending maintainer review and acceptance

## Reviewed interfaces and dependencies

The full module was inspected with its broker-facing methods in
`libexec/joetoo-kwind`, `joetoo-kwin` Bash CLI close caller and the existing
managed-close test inventory. This service is intentionally different from
ordinary application-process supervision: it authenticates the original
D-Bus caller and the KWin native adapter, previews a fixed registry snapshot,
requires explicit confirmation, dispatches serial native close requests and
never supplies a force-kill fallback.

| Function/block | Documentation emphasis |
|---|---|
| constants, `settings`, `payload.unique` | bounded policy, exact int/bool rules, duplicate JSON keys, decoder shape boundary |
| `CloseRuntime.__init__`, `busy`, `other_busy`, `synchronized` | one broker-owned job, competing-operation checks, observation source and revision, injected dependencies |
| `report`, `remember`, `release`, `finish`, `current` | redacted receipt, bounded retention, identity-FD cleanup, idempotent completion, unresolved ownership |
| `adapter` and reply guards | pinned unique KWin name, phase/index fences, native reply shape, timeout/error paths |
| `prepare` and nested callback chain | fixed scope and records, D-Bus caller credentials, owner pinning, lost callback/expiration handling |
| `observation`, `owner_changed` | observer revisions only reject untrusted continuity, owner-loss boundaries |
| `identify_terminal` and nested callbacks | optional Konsole service/session/window/PID ancestry chain; ambiguous self-terminal warnings remain unknown |
| `inspect_next` | native preview, strict UUID/PID/class/backend evidence, missing-entry handling and exclusions |
| `commit`, `dispatch_next`, `matching_record` | confirmation by original caller, live identity recheck, ordered retirement or close, time budgets |
| `target_failed`, `retire_verified`, `uncertain` | safe failure continuation only for bulk, native absence before retirement, unresolved reservation |
| `native_result`, `tick`, `_tick`, `status` | native receipt states, reaped-helper requirement, polling, deadlines, retained receipts |
| `frontend`, module CLI dispatcher | private pipes, exact `CONFIRM`, detached owner, bounded report polling, exit codes and local modes |

**Coverage exceptions:** straightforward assignments, simple `return`/`raise`
statements and basic field reads rely on their immediate function contract and
adjacent block explanation. The existing `adapter`, `identify_terminal`,
`observation` and `frontend` docstrings remain intact; the patch supplements
them with inline explanations instead of duplicating them.

## Producer-side verification and limitations

- Verified exact source/ref from the connected repository and inspected the
  corresponding broker, CLI and tests before authoring the proposal
- Generated 58 combined Git hunks with 62 exact pinned source anchors;
  all proposals are insertion-only comments or Python docstrings
- `git apply --check --whitespace=error` and actual `git apply --verbose`
  passed in a **synthetic anchor fixture**, with all intended hunks applied
- The synthetic fixture is **not the full source**; it does not prove that the
  complete candidate parses, preserves AST, passes pylint or passes tests
- The included preflight copies the **actual complete working-file bytes** to
  an isolated Git fixture, checks its Git blob identity, checks/applies the
  patch, compiles the complete source and candidate in memory, and compares
  Python ASTs after removing docstring-only changes
- **Do not report that full-source preflight passed until the maintainer runs
  it and supplies the PASS output.** It never modifies the real checkout

### Existing tests identified, not yet executed for this candidate

- `tests/test_managed_close.py`: 46 test methods
- `tests/test_managed_close_cli.py`: 8 test methods
- `tests/test_managed_close_native.py`: 9 test methods

The previously reported 1,117 Python / 180 JavaScript suite success predates
this proposed documentation patch and is not a post-patch test result. No live
KWin, installed-path, OpenRC restart, native close or package QA is claimed.

## Separate observations — not executable changes

1. `retire_verified()` marks presence missing before calling
   `registry.retire_missing()`. A subsequent retirement guard exception may
   leave a changed presence flag; do not describe this as atomic rollback
2. `other_busy()` may advance broker placement/correlation state; it is not
   a pure predicate. Its separate `time.monotonic()` use differs from the
   injected `self.clock` in the close job; review only if deterministic
   deadline policy is changed, not as part of this comment audit
3. `_tick()` checks `current()` before the `cleanup_uncertain` case;
   because `current()` excludes that state, the later branch is redundant
   in the currently visible call path. No refactor is proposed here
4. The source checkout and POC installation layouts are not equivalent;
   existing runtime-path reconciliation is separate Step 1.9 packaging work

## Pending maintainer gate

Run the bundled complete-file preflight first. If PASS, inspect the entire
diff, apply to the real source checkout and execute the focused tests and
`validate_scripts -l`. Record any pre-existing lint findings separately.
Only explicit semantic/inline-comment acceptance should change ledger #12
from PENDING to ACCEPTED. Do not reopen already accepted #1–#11 audits.
