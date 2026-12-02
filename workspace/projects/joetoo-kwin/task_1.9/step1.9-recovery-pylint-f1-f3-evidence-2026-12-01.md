# Step 1.9 audit #13 — recovery pylint and F1–F3 evidence (2026-12-01)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition:** VALIDATED for the reported lint, focused regression and
native X11/Wayland checks. Full Python regression rerun, maintainer
final comment/readability acceptance and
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
  initial X11 evidence and subsequent shebang/skill fixes were committed
  and pushed at `319cc46a660ddbdbb2224a98a066829d224331ff`.
  gmki91 reported BUILD 1.0.22; q552u01 reported BUILD 1.0.20.
  Wayland source identity is the Git commit and installer byte check,
  not the host-local BUILD label.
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
| `libexec/joetoo_kwin_managed_close.py` | Initial invocation skipped (0.013 s). Maintainer removed leading blank line before shebang; repeat actually checked file: 10.00/10, Ok; real 1.064 s, total 1.150 s. |

The managed-close Part 1/2 evidence is preserved separately:
[Part 1](step1.9-managed-close-pylint-part1-evidence-2026-11-30.md)
and [Part 2](step1.9-managed-close-pylint-part2-evidence-2026-11-30.md).
Their earlier results precede this functional patch. Do not equate the
wrapper's exit/completion text or a 10.00 score with human readability.
No updated suppression inventory was provided; prior broker counts are
historical. The baseline `72f9c1c` blob already began with a blank
line before the shebang; this prevented validator selection. The
maintainer corrected it before `319cc46`. Actual lint now passes for
all three affected Python files. CLI static Bash/ShellCheck remains
unreported, distinct from the passing native CLI and help tests.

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

## Wayland development and native evidence (q552u01, 2026-12-01)

The maintainer applied the four-path evidence patch after full-document
preflight, applied the root-level patch-delivery skill update (explicit
no-pager and shebang checks), committed/pushed changes on gmki91 and
fast-forwarded q552u01 to `319cc46`. The Wayland development update
installed/checked all 15 known destinations, started the broker, found
the native effect already available and passed both D-Bus introspections.
Initial RegistryStatus: recovery ready, inventory synchronized, zero
managed registrations. The full run reported:

```text
Ran 1125 tests in 187.297s
FAILED (errors=2)
test_identity_only_legacy_checkpoint_getmanaged_omits_unknown_fields
test_missing_record_after_restart_keeps_full_bounded_last_known_observation
KeyError: 'window' (both tests, tests/test_snapshot_refinements.py)
JS: tests 180, pass 180, fail 0
```

Both historical-observation tests supplied empty resident inventory and
native missing proof, then attempted GetManaged on the retired record.
The candidate changes those fixtures to unresolved evidence, retains
bounded geometry/caption and legacy unknown-field checks, and asserts
later verified absence empties both managed inventory and checkpoint.
No production change is included; focused/full reruns are not yet
reported. The prior 100/100 focused suites did not include this file.

### Live removal, slot reuse and explicit close

| Managed ID | Desktop/slot | UUID | Observed outcome |
| --- | --- | --- | --- |
| win-039 | 2/1 | efdc294a-57ee-4efc-b927-96e65d235f6f | -L 16:12:50; titlebar close; empty -l |
| win-040 | 2/1 | ad9e35f4-0151-47e8-ae6c-d27bb890578e | -o 16:28:06 reused slot; -d retired |
| win-041 | 3/1 | b2165410-14ef-4e1b-87fb-6b2eede6e3fd | -o SSH Elrond; -d retired |
| win-042 | 2/1 | 919a706a-e356-4234-8b19-ec3f60cdbb90 | -L 16:33:22; recovered across restart; -d retired |
| win-043 | 3/1 | 8e4e7a9c-f963-4187-97d7-c523d1a97a2e | -L 16:33:26; original identity recovered; -x retired |

The -o launch completed 2/2 without avoidance of the released slot.
All three -d receipts and the single-target -x receipt reported
backend=wayland, state=succeeded, reason=verified, retired=true,
registration_retained=false and reservations_retained=false.
After win-039 removal, RegistryStatus had zero managed, missing or
uncertain entries, recovery ready and synchronized inventory.
After -d win-042 and restart, win-043 alone survived. After -x win-043
and successful readiness, -l remained empty. Help (-h) on both hosts
showed the revised -l/-d/-x contracts.

Direct operator qdbus6 Inspect returned {"state":"denied"} before and
after win-039 closure. This is expected: adapter.cpp authorizes only
the broker's unique D-Bus sender. It is not evidence of missing native
authority inside the broker. The Wayland close receipts prove backend
coverage. Do not weaken native authorization to enable diagnostic calls.

Two immediate post-start queries reported service missing and ListManaged
unavailable. Repeated restart subsequently succeeded, so those initial
trials alone cannot exclude a startup failure. Existing OpenRC service
semantics and restart-tool commentary permit startup before D-Bus
registration. The final bounded readiness check below succeeded without
a second restart. No demonstrated service defect; require actual recovery
readiness and synchronized inventory before native assertions.

### Decisive broker-downtime recovery

At 16:54:24 and 16:54:28, -L created:

```text
MANAGED_ID  DESKTOP SLOT PRESENCE PLACEMENT WINDOW_UUID
win-044     2       1    present  succeeded c8100b0c-eeaf-4092-80be-ddf5d586f9a2
win-045     3       1    present  succeeded fccb920a-5f9b-473a-873f-b83b25f5f898
```

Checkpoint before stopping broker and after manually closing win-044
while stopped (same KWin session): next_id=46; both records above still
present in the file. No checkpoint deletion or edit was performed.

```text
rc-service -U joetoo-kwind start
 * Starting joetoo-kwind ... [ ok ]
Broker ready on check [5/200]
managed_count: 1
observation: synchronized=true, revision=207
presence_counts: missing=0, present=1, uncertain=0
recovery: ready
request_count: 1 (succeeded=1)
win-045  3  1  present  succeeded  fccb920a-5f9b-473a-873f-b83b25f5f898
```

The checkpoint then held next_id=46 and only win-045. At 16:59:24,
-L 2 konsole local btop reused desktop 2/slot 1, registered win-046
(d8cca2dd-353b-49a3-8fa5-9f8b2d3cd156), and completed 1/1.
Win-045 retained the original ID, UUID and slot; no unsolicited
replacement appeared. This is recovery-driven retirement, not merely
persistence of a retirement completed before broker shutdown.

Final two-target -x result (request f52d935517c847de9eb17ffc6e7dd7c2):
both win-046 and win-045 backend=wayland, state=closed, retired=true;
transaction state=succeeded, reason=verified, both retention flags
false, excluded=[], self_terminal=excluded. Subsequent -l:
"No managed windows (no retained managed reservations)."
git status --short was empty on q552u01. Native Wayland test complete.

Native last-good snapshot checksum comparison was not performed; focused
automated snapshot-isolation coverage passed. No native fault injection
for F1 was required. These are development results, not packaged QA.

## Remaining checks and acceptance boundary

The next actor is the maintainer. Audit #13 is ready for the requested
final comment/readability reread, especially `_native()`,
`_retirement_blocked()`, `_retire_absent()`, `confirm_removed()` and the
changed `inventory()` callback. Explain event ordering, sender/native
owner checks, generation fencing, retry budget and stop conditions,
conflicts and checkpoint updates adjacent to each nontrivial block.
Review only changed blocks in earlier accepted files as needed.

Before functional closure, complete the following on gmki91:

1. Preflight/apply the test/documentation candidate against `319cc46`.
2. Run `python3 -m unittest discover -s tests -p test_snapshot_refinements.py`
   and then `python3 -m unittest discover -s tests`. Record actual results;
   1,125 cases are expected if no other tests change.
3. Run `validate_scripts -l ./joetoo-kwin` and inspect actual ShellCheck
   result. Native help, close and launch behavior are already demonstrated.
4. Complete personal recovery-module comment/readability review; recheck
   lint and suitable tests for any subsequent changes. Record final
   results and explicit acceptance before transition to #14.

Both native backend checklists are complete for this bounded revision.
The 180 JavaScript tests already passed at `319cc46`; the test-only
candidate does not change JS or production behavior. No repeat native
cycle is required absent new evidence or functional changes.

Only explicit maintainer acceptance changes audit #13 to ACCEPTED. Record
remaining functional validation independently; do not reopen the twelve
accepted readability audits or claim installed-package closure. Audit #14
`libexec/joetoo_kwin_persistence.py` is the next ordered review after #13.
