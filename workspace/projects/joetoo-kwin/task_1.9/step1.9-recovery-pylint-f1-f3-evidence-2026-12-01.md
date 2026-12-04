# Step 1.9 audit #13 — recovery pylint and F1–F3 evidence (2026-12-01)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition:** ACCEPTED by the maintainer, signed off/signed and pushed
in `797f908` (2026-12-01). F1–F3 functional validation is complete for
reported development X11/Wayland and regression scope; final personal
recovery readability review and lint are complete. The ledger advances to
13 of 26 accepted production files. No production package or installed-image
acceptance is claimed.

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
all three affected Python files. CLI static Bash/ShellCheck was subsequently
reported Ok; see final validation below.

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
the later full-suite results are recorded below.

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
The subsequent test-only correction changes those fixtures to unresolved
evidence, retains bounded geometry/caption and legacy unknown-field checks,
and asserts later verified absence empties both managed inventory and
checkpoint. The prior 100/100 focused suites did not include this file.
The corrected focused and full Python runs are recorded below.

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

## Corrected historical-observation tests and final functional validation

On return to gmki91, the maintainer extracted and verified
`joetoo_kwin_319cc46_tests_records-v1.zip`, ran its full-source preflight
(21 tests in 7.938 s, OK), then applied its five-path test/documentation
patch to the real checkout. All five paths applied cleanly; whitespace,
reverse-check and expected SHA-256 checks passed. The patch changed only
`tests/test_snapshot_refinements.py` and four task records; the production
F1–F3 implementation was unchanged. The two tests now distinguish
unverified absence from verified retirement, including legacy identity-only
observations. No tests were removed.

Reported actual working-tree results:

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests -p test_snapshot_refinements.py` | 21/21; 7.721 s; OK |
| `python3 -m unittest discover -s tests` | 1,125/1,125; 161.998 s; OK |
| Full JavaScript run on q552u01 at `319cc46` | 180/180; zero failures |
| `validate_scripts -l ./joetoo-kwin` | Ok; 4.048 s real, 4.130 s total |
| `validate_scripts -l ./joetoo-kwin -lC` | Ok; 4.598 s real, 4.706 s total |

The `-lC` invocation adds context-aware ShellCheck with the discovered
header stub; it does not execute the shell program. Both wrapper outputs
showed actual per-file checks. The 21 tests are included in the full 1,125,
not additional unique cases. The full Python run followed the test fixes
and preceded the final recovery comment edits. The full JS and native
runs preceded those comment edits and the test-only correction.

## Final personal readability review and findings

The maintainer reviewed the recovery module personally, statement by
statement, with explanatory assistance. The final source expands the
module/class/function contracts and inline blocks to the novice-maintainer
standard. Significant reviewed areas and searchable anchors:

| Area | Clarification / rationale |
| --- | --- |
| Imports, initialization and registry hooks | Explain each helper's role, broker-owned Recovery instance and persistence callbacks; independent candidate copies and registration versus reservation terminology. |
| Checkpoint validation, load, change and persistence | Exact schema and type checks, bool/int distinction, ordering of short-circuit guards, private runtime checkpoint versus durable recipe snapshot, fail-closed durability and filtered recipe dictionary comprehension. |
| `authenticate()`, `_native()`, `_retirement_blocked()`, `_retire_absent()` | Previously authenticated unique owner/process identity; no authority transfer on owner replacement; exact registration and absence evidence; preserve conflicting work and reservations. |
| `confirm_removed()` | Ordered resident removal is not native proof; explain `applicable()`, `defer()`, `received(raw)` and `attempt()` closure/callback roles, timeout conversion, retry boundary, and the stop rule for `cleanup_uncertain`. |
| `inventory()` | Generation/source fencing, list of registration references, candidate deep copies, timer callback, per-registration identity checks and minimal completed request reconstruction; ready means reconciliation finished, not universal presence. Explain `r=record`, `previous=prior` and `callback=received` defaults evaluated at definition time, preserving iteration-specific object references for later out-of-order replies. Explain exact PID/class comparison, empty-error reply, completion accounting and deferred retirement. |
| `event()` and `guard()` | Source versus revision versus generation; a gap requires but does not itself request a new full inventory; readiness guard raises rather than returning a Boolean; reauthentication precedes readiness check. |
| `export()` | Distinguish operator ProcessFD and KWin owner; busy-state and desktop admission, synchronous native proof, tuple source/revision check (not a freeze or universal race guarantee), recipe validation, protocol-1 input normalized to protocol-2 output, `finally` descriptor cleanup, no snapshot publication or window action. |

The maintainer and reviewer discussed additional V2 opportunities, not
V1 changes: eager evaluation of the fallback `deepcopy(record)` in
`dict.get`, clearer keyword construction of `LaunchRequest`, terse local
names, decomposition of complex generation-fenced reconciliation, native
interface acquisition duplication, and broader terminology harmonization.
The timer does not zero `remaining` (the next inventory initializes it);
`changed()` can record a checkpoint failure after a ready assignment.
Neither the retry deadline nor the export revision comparison should be
represented as a guarantee against all asynchronous races. These are
explanatory findings and possible future review topics, not new defects
established by this audit. Preserve existing executable semantics and
security boundaries; no new functional work is authorized here.

## Final lint, acceptance and verification boundary

Final personal review expanded the recovery source from 928 to 1,642
lines (pushed blobs at `319cc46` and `797f908`). The first final lint run
reported a single finding, `C0302: Too many lines in module (1634/1000)`;
pylint 9.97/10, errors, real 0.912 s, total 0.997 s. The maintainer added
this targeted module-level waiver following copyright/license headers:

```python
# intentionally waive pylint's default 1000-line module limit;
# extensive docstrings and inline comments support novice-maintainer
# comprehension of the recovery model and its implementation;
# retain the cohesive checkpoint, authentication and reconciliation
# logic in one module rather than split it merely to satisfy a line limit;
# reconsider structural decomposition during the version 2 review
# pylint: disable=too-many-lines
```

Final `validate_scripts-1.0.22 -l libexec/joetoo_kwin_recovery.py` on
gmki91 actually checked the file and reported:

```text
Your code has been rated at 10.00/10 (previous run: 9.97/10, +0.03)
Real: 0m0.908s  User: 0m0.890s  Sys: 0m0.017s (99.00%)
done; result: (Ok)
validate_scripts complete. Total elapsed time: [00:00:00:00:982]
```

`git --no-pager diff --check` produced no diagnostics. Recovery-only stat:
861 insertions, 147 deletions (1,008 changed lines). The maintainer
explicitly accepted with `git commit -s -S -m "libexec/joetoo_kwin_recovery.py acceptance"`
and pushed `319cc46..797f908` to the active branch. The reported commit
changed six files (1,084 insertions, 234 deletions), including the prior
five-path tests/records update. The fetched commit is
`797f90898a7027e8797ab64fe5e1936e6cda0a4a` and includes the sign-off;
the maintainer's command is evidence of requested signing, not an
independent cryptographic verification by the reviewer.

The reviewer compared non-comment/non-docstring source lines of the two
pushed recovery versions; the only differing executable-looking lines
were expanded import formatting. Both committed versions begin with
`#!` at byte zero. This textual comparison is not a complete AST proof.
The acceptance-record bundle's preflight performs complete-module
compilation and AST comparison with docstrings removed, using the actual
Git objects at `319cc46` and `797f908`. That recipient-side check has not
been reported as run at the time this record was drafted. No new full
regression or native run after the final comment edits is claimed. If
structural comparison reveals an unexpected change, stop and review it;
otherwise no repeat native cycle is warranted solely for comment changes.

Both native backend checklists are complete for the bounded F1–F3 revision.
Native last-good snapshot byte parity and native F1 fault injection were
not performed; automated snapshot isolation and F1 focused coverage
passed. No packaged-path QA, tarball or production ebuild acceptance is
claimed. The maintainer's explicit acceptance closes #13; next is #14
`libexec/joetoo_kwin_persistence.py` under the updated maintainer prompt,
with filesystem safety, snapshot validation/publication and failure
handling as focal areas. Keep licensing and installed-image obligations
separate.

### Acceptance-record delivery follow-up

The first acceptance-record bundle stopped in preflight because the
maintainer had already edited the audit prompt to target persistence.py.
No real patch application occurred. The maintainer committed and pushed
that one-line prompt change in `0dd7573` (2026-12-01 local). The replacement
records-only bundle targets that commit and preserves the prompt unchanged;
the four remaining document updates retain the recovery acceptance evidence.
The recovery source acceptance remains `797f908`.
