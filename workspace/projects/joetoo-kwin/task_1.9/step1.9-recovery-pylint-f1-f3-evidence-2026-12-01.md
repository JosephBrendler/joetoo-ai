# Step 1.9 audit #13 — recovery pylint and F1–F3 evidence (2026-12-01)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition:** VALIDATED for the reported lint, focused regression and
native X11 checks. Maintainer final comment/readability acceptance and
functional closure remain pending. The count remains 12 of 26 accepted
production files. No production package or installed-image acceptance is
claimed.

## Baseline, scope and maintainer decisions

- Repository `JosephBrendler/joetoo-ai`; project
  `workspace/projects/joetoo-kwin/`; branch
  `task/joetoo-kwin-step1.9-packaging-integration`.
- Maintainer pushed `72f9c1c5dd77ac5750201a3f0a3c2b39cbdfa2a8`
  (from `cad70a3`), covering recovery lint cleanup, architecture/design
  preparation, draft pylint skill and managed-close terminology comment.
- Subsequent integrated patch `joetoo_kwin_f1_f3_72f9c1c.patch`, delivered
  in `joetoo_kwin_f1_f3_72f9c1c-v1.zip`, was applied to the working tree;
  no later commit/push was reported in this evidence. Build 1.0.22.
- F1: keep `cleanup_uncertain` active; reject obsolete or uncertain jobs
  in ordinary `finish()` and fence stale exception callbacks. Do not
  infer safe native-helper cleanup from an ordinary failure reason.
- F2: prior positive registration and fresh authenticated exact identity
  support recovery; historical presence alone is not decisive. Prepare
  minimal request reference before publishing `present`. Never invent
  a full original launch history or adopt an unrelated window.
- F3: verified absence retires the registration and releases its slot,
  including manual window removal and `-d`; `-x` retains progressive
  verified retirement. Preserve uncertain entries and active transaction
  guards. No automatic replacement launch; `-S`/`-r` remain separate.
- Maintainer reviewed the revised `ARCHITECTURE.md` favorably. Glossary
  distinguishes request, transaction, job, registration and reservation;
  wider terminology consistency is deferred to Version 2. A separate
  `-D` is unnecessary. No renaming/refactoring beyond approved scope.

## Lint remediation

Before the integrated patch, the maintainer addressed the remaining
recovery `too-many-boolean-expressions` finding at the checkpoint's
ordered schema guard (lines 224–233 of that revision). The specific
suppression preserves short-circuit structure checks and exact integer
validation (JSON bool is not a valid protocol integer). The maintainer
reported `validate_scripts-1.0.22 -l` pylint **10.00/10**, `Ok`, with no
reported findings. This result was included in the `72f9c1c` baseline.

After the F1–F3 patch, on gmki91:

| Source | Observed `validate_scripts-1.0.22 -l` result |
| --- | --- |
| `libexec/joetoo_kwin_recovery.py` | 10.00/10, Ok; real 0.887 s |
| `libexec/joetoo-kwind` | 10.00/10, Ok; real 2.967 s |
| `libexec/joetoo_kwin_managed_close.py` | Invocation ended after ingesting filename (0.013 s total); no per-file checking line, score or Ok result shown. Not evidence of a pylint pass. |

The managed-close Part 1/2 evidence is preserved separately:
[Part 1](step1.9-managed-close-pylint-part1-evidence-2026-11-30.md)
and [Part 2](step1.9-managed-close-pylint-part2-evidence-2026-11-30.md).
Their earlier results precede this functional patch. Do not equate the
wrapper's exit/completion text or a 10.00 score with human readability.
No updated suppression inventory was provided; prior broker counts are
historical. Obtain an actual managed-close lint report and investigate
wrapper target selection if it skips the file again. Check CLI Bash
lint as well, since its help/reporting changed.

## Patch application and focused regression

The maintainer extracted the bundle, verified all three SHA256SUMS entries
(patch, preflight.py, README.txt), and ran its full-source preflight:

```text
PASS: exact baseline, all hunk contexts, paths and expected output hashes
PASS: actual disposable-tree apply, output hashes, whitespace and syntax
PASS: focused regression suites
PREFLIGHT PASS — real checkout unchanged; review and apply separately.
```

All 11 paths reported `Applied patch ... cleanly` in the disposable tree
and again on actual application. `git status --short` listed precisely
those 11 modified tracked paths; `git diff --check` produced no diagnostic.
Reported stat: 452 insertions, 154 deletions. The changed files were
`ARCHITECTURE.md`, project `README.md`, `docs/configuration-reference.md`,
`docs/joetoo-kwin_user_manual.md`, `joetoo-kwin`, `libexec/joetoo-kwind`,
`libexec/joetoo_kwin_managed_close.py`, `libexec/joetoo_kwin_recovery.py`,
`tests/test_managed_close.py`, `tests/test_managed_close_cli.py` and
`tests/test_recovery_snapshot.py`.

| Suite | Isolated preflight | Applied working tree |
| --- | ---: | ---: |
| `test_managed_close.py` | 48/48 (1.276 s) | 48/48 (0.093 s) |
| `test_managed_close_cli.py` | 8/8 (1.212 s) | 8/8 (1.100 s) |
| `test_recovery_snapshot.py` | 44/44 (3.297 s) | 44/44 (2.621 s) |
| Total | 100/100 | 100/100 |

The two runs exercise the same 100 tests, not 200 distinct cases.
Focused regression includes F1 late callback/uncertain state protection,
F2 failed request reconstruction and F3 native-absence simulation, stale/
untrusted observation fencing, deferred removal, persisted retirement,
unchanged last-good snapshot, and single-target retirement after confirmation.
These are synthetic/headless checks, not proof of native Wayland behavior.
The prior 1,117 Python / 180 JavaScript full-suite results preceded F1–F3;
no new full-suite total is claimed.

The maintainer reported an initially black screen during preflight; an
unremembered `q` or Ctrl-C was followed by normal output and PASS. A Git
pager is a plausible explanation, not established. Future preflights
should explicitly disable Git pagers (`git --no-pager` or `GIT_PAGER=cat`)
and flush progress, to avoid unexplained interactive screens. No failed
assertion or skipped application was reported in the captured final run.

## Native development installation and X11 verification

On gmki91, `./tools/restart_joetoo-kwind notest` succeeded: stopped service,
updated the fifteen-file development installation, backed up changed
broker/CLI/close/recovery sources, unloaded the resident, restarted service,
confirmed the existing native managed-close effect and passed installer
`--check`. Both KWinBridge and KWinCloseNative D-Bus readiness/introspection
succeeded, including `Inspect`, `Close`, `Status`, `ListManaged`,
`RegistryStatus` and `ObserveWindow`. The `notest` invocation did not run
full regression. POC installer parity is not production installed-path QA.

The maintainer explicitly identified the session as native X11; the close
receipt also reported backend `x11`. The following is a condensed record
of the reported console output (times local, 2026-12-01):

| Step | Observed result |
| --- | --- |
| 14:52:22 `./joetoo-kwin -L 4 konsole local btop` | 1/1 completed; `win-065`, desktop 4 slot 1, present/succeeded, UUID `13633d53-e88e-41d8-b43f-4df298f47090` |
| Manual titlebar X on win-065 | Next `-l` contained only existing `win-064`, desktop 3 slot 1; win-065 retired |
| 14:56:39–43 `eselect joetoo-kwin set 2`; `./joetoo-kwin -o` | Five-window desktop 4 plan completed 5/5, zero failed/skipped/incomplete cohorts; slot 1 successfully reused by win-066 |
| `./joetoo-kwin -d win-066`, affirmative confirmation | Native close succeeded; `retired=true`, both retention flags false; next `-l` omitted win-066 |
| `rc-service -U joetoo-kwind restart` and status | Started; all five surviving registrations present/succeeded, same IDs/UUIDs/slots; neither retired registration returned |
| 15:02:35 `./joetoo-kwin -L 4 konsole local btop` | 1/1 completed; desktop 4 slot 1 reused by new win-071, UUID `c80f4fdd-b470-45b4-9a57-9179ce9b0fe2` |

The mixed `-o` launch used four Konsole SSH panels (nuthuvia, tahawus,
slim2, yorsqui) and one SDL FreeRDP `under` viewer at slot 5. The provided
screenshot showed the four panels over the viewer; remote authentication
was explicitly unverified. The budget warning `explicit layers exceed
ordinary layout budget [5/4]` was nonblocking, as intended. A later
`Unmanaged window may obscure desktop [4] slot [1]` warning was likewise
nonblocking. These warnings are not evidence of a failed retirement.
The duplicated `-o` transcript in the report is counted once.

The actual close receipt for win-066 (selected fields):

```json
{
  "protocol": 1,
  "request_id": "b1d75af52db44178a5a0431e673cbae6",
  "state": "succeeded",
  "reason": "verified",
  "registration_retained": false,
  "reservations_retained": false,
  "excluded": [],
  "self_terminal": "excluded",
  "targets": [{
    "action": "close",
    "backend": "x11",
    "desktop": 4,
    "slot": 1,
    "managed_id": "win-066",
    "request_id": "d387527c3f2d41b78360e5cf23ad22e1",
    "window_uuid": "fadb0146-d22a-472f-a194-aae63efa2b88",
    "state": "closed",
    "reason": "verified",
    "retired": true
  }]
}
```

The `-l` output after `-d` and after broker restart was identical:

```text
MANAGED_ID  DESKTOP  SLOT  PRESENCE  PLACEMENT  WINDOW_UUID
win-064     3        1     present   succeeded  47ee5d01-613d-4a9f-8f33-19934818a095
win-067     4        2     present   succeeded  1765a9a9-1882-4949-ba17-aa401f7c835c
win-068     4        3     present   succeeded  3b41ed89-fffa-41a9-9e67-6d8e28662cb0
win-069     4        4     present   succeeded  ecbe94c3-4bbf-4f64-b361-0c74fe28223c
win-070     4        5     present   succeeded  51aeb23d-e0bf-4d87-8e7c-f125c91fb797
```

This proves logical slot availability (actual new launches), non-recycling
of managed IDs, persistence of retirement and non-destructive recovery of
surviving registrations. The observed restart followed already-completed
retirement; it does not by itself test a candidate that becomes absent
while the broker is stopped. No automatic replacement was reported. Native
last-good snapshot byte parity, refused/uncertain close outcomes and
`-x` after the new revision were not demonstrated in this transcript.

## Remaining checks and acceptance boundary

The next actor is the maintainer. Audit #13 is ready for the requested
final comment/readability reread, especially `_native()`,
`_retirement_blocked()`, `_retire_absent()`, `confirm_removed()` and the
changed `inventory()` callback. Explain event ordering, sender/native
owner checks, generation fencing, retry budget and stop conditions,
conflicts and checkpoint updates adjacent to each nontrivial block.
Review only changed blocks in earlier accepted files as needed.

Before functional closure, run the following bounded checks:

1. Actual per-file managed-close pylint output (and CLI ShellCheck),
   plus complete current headless Python/JavaScript regressions.
2. A small native Wayland smoke test on the revised development image:
   confirm the session type; launch disposable managed Konsoles; manually
   close one; verify disappearance from `-l` and reuse of its slot; use
   confirmed `-d` on a disposable replacement and check `retired=true`,
   native backend, retention flags and slot availability. Keep a second
   disposable managed window for the recovery check.
3. While the broker is stopped (not KWin), close a disposable managed
   window recorded in the checkpoint, leave another managed window
   open, then start the broker. Verify that the absent record is retired,
   the surviving record retains the same ID/UUID/slot, readiness is
   reported, and the released slot is reusable. Use an unmanaged control
   terminal; do not stop the broker during active close/launch work.
4. If a last-good snapshot already exists, compare its read-only digest
   before and after; do not overwrite it just to test this behavior.
   Confirm no unsolicited replacement. An explicit `-x` check is optional
   if full regression passes; use only a disposable collection if tested.

The short Wayland scenario exercises the backend-specific path and the
native absent-during-downtime branch missing from the X11 run. No wholesale
repeat of earlier RDP/VNC or close acceptance matrices is proposed. F1's
negative callback test is appropriate headless evidence; do not manufacture
unsafe native cleanup failures merely for testing.

Only explicit maintainer acceptance changes audit #13 to ACCEPTED. Record
remaining functional validation independently; do not reopen the twelve
accepted readability audits or claim installed-package closure. Audit #14
`libexec/joetoo_kwin_persistence.py` is the next ordered review after #13.
