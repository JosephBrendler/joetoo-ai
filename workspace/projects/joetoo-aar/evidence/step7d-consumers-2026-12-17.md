# Step 7D consumer compatibility — 2026-12-17

**Producer result** — 42 cases matched their expected exit status, stdout
and stderr. Some cases reproduce defects. This is characterization evidence,
not approval to deploy. Native confirmation on gmki91 is pending.

The [fixture](../tests/consumers.py) pins ten complete upstream files by
SHA-256 before selecting reviewed lines from
[upstream c9a48535](https://github.com/JosephBrendler/joetoo-upstream/tree/c9a48535358b249491b17ed081440f10b94e287f).
The [candidate](../aar.sh) and [stubs](../tests/stubs.sh) are unchanged
from joetoo-ai 5149f91. See the [earlier audit](upstream-consumer-compatibility-audit-2026-12-17.md)
for scope. The default POSIX suite remains independent.

Each case uses a fresh Bash process in a temporary directory with external
command lookup disabled. Synthetic actions and a sentinel exit 77 for
`die` expose control flow. No application entry point, service, session,
mount, archive or file transfer runs. The reported results cover selected
fragments with injected faults. They do not establish whole-program behavior.

## Decoder ownership

**tmux-workflow** lines 9, 181–201 and 351. With errexit active and bare
dispatch, a successful attach reached the end. Action 37 alone reached
the intended failure message. Injecting text failure 42 produced 128
after success or 129 after action 37. The decoder returned that mask
and Bash exited before the following `die` in both branches. The 1.0.15
decoder also returned 128 in a separate probe. The return convention
predates the candidate. Detecting a text failure exposes another way
to enter the branch.

Keep the public return convention. In a future consumer change, retain
the availability test and guard both decoder calls. The fixture tested
`decode_right_status "$_hr_result" || :` inside a group. Both paths then
reached the intended message, including original action 37. This guard
consumes the expected mask. Inspect `drs_detail` separately if delivery
of the explanation matters. A failure in the preceding message itself
is a separate risk. Normal mode leaves diagnosis to the caller.

## KWin 0.1.4

- Lines 632–652 returned 0 for clean success, 1 for reporting failure
  alone and 37 for action 37 with or without text failure. With hypothetical
  bare errexit the combined case terminated at 129. Conditional invocation
  preserved 37. Keep the saved action and guard secondary diagnostics.
- Lines 2261–2342 ran after simulated confirmation, with one readiness
  attempt. Success returned 0. Text failure at each of stop, archive,
  start or readiness returned 2 after one stop, one archive, one start
  and one readiness report. The trace would reject any duplicate step.
  Status 2 alone cannot safely authorize replay.
- Stop failure prevented archive and restart. Archive failure allowed
  one recovery start only while the broker remained stopped. A returning
  writer prevented it. A failed start skipped readiness. Failed readiness
  ended at 2. These results do not cover an external retry or live timing.

No KWin changes are proposed for V1. Preserve these decisions in any
separately authorized adoption.

## Legacy gates and cursor failures

With successful action and indicator, failed text delivery changes the
mask from 0 to 128. The comparison swaps only the 1.0.15 and candidate
`handle_result` bodies, with common indicator and dependency behavior.

| Caller and line | Published wrapper | Candidate wrapper |
|---|---|---|
| tarup 329 | returns 0 | returns 1 |
| kernelupdate 287 | flag remains empty | sets flag to TRUE (0) |
| mkinitramfs/init 30 | continues | reaches die for a successful BUILD load |

The kernelupdate ending at 1386–1387 still exited with saved action 0.
Review each gate before deployment. Where the caller means to reject
only action failure, save the action status first, capture the reporting
mask conditionally and handle reporting faults separately. Decide explicitly
whether a failed report should halt boot. Never repeat a successful action
to repair presentation.

A cursor-only printf failure of 42 returned 0 through published CUF and
42 through candidate CUF. With valid width and carriage return, substituting
the candidate CUF in the reporting path changed masks 0 and 1 to 32 and
33. Review bare CUF calls under errexit, including the header's margin
drawing routines at 1498–1572. The fixture does not assess visual alignment.

## Embedded copies and a separate caller defect

Both crossbuild-tools mkenv and mkimg common headers are byte-identical.
Their wrappers at 1617–1631 returned 0 after a successful action and an
injected right_status fault of 32. The joetoobuild-tools generic amd64
copy at 4581–4611 returned the global rs_ret of 32. The candidate also
returned 32. Treat these as distinct contracts. Check actual image contents
and overwrite order before replacing a copy. The init script sources a
root-relative header at line 21. Its final bytes and crossbuild image
contents have not been verified.

The jb-mksys sequence at 179 and 222–223 selects the generic tree then
a second image tree. In install_files_from_source (609–626), result starts
at 0. A stub rsync returning 37 still passed 0 to handle_result and the
function returned 0. Adding `|| result=$?` immediately to the rsync call
in the fixture passed 37 and returned 1 via the existing gate. Track
this upstream independently. No reporting primitive can recover an action
status the caller has already lost.

## Disposition

Before shared deployment, resolve the tmux decoder guard, classify the
legacy failure gates and verify shipped copies. Retain the action-first
policy and review any compatibility mechanism in Step 7F. No new default,
bit assignment or runtime contract is approved by this test.
