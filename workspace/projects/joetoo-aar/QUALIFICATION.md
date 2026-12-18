# Qualification by source revision

The maintainer's [native correction run](evidence/native-pre-acceptance-qualification-2026-12-17.md)
supersedes the pending rerun request at the end of the correction record.
It does not qualify the [new design](ARCHITECTURE.md).

## Step 7C

**Passed on gmki91, 2026-12-17.** The maintainer ran `sh tests/run.sh`
against published upstream source with the unstaged PR #44 candidate
based on `60c5bb8`. The project checksums passed before the run.
The candidate and tests were unchanged by the preceding evidence update.

- Upstream `master` and `origin/master` pointed to `c9a48535`
  (script_header_joetoo 1.0.15). Git reported no changes for the header.
- `TEST_HEADER_DIR=$HOME/joetoo-upstream/dev-util/script_header_joetoo`
  selected the source tree. The main header passed SHA-256 verification
  against `d64d4565a0945562220c3d74a4dda077f6271485fbe5f5ae3e0c3cb44a4e3111`.
- Candidate `aar.sh` SHA-256 was
  `c200eed95555ce4e59f02dec7829530b84a253939422ac289df55ff17804b9af`.
- The earlier digest check stopped before testing. Its expected bytes
  omitted the published comment above the revised sourcing guard.
  The guard expands an unset `JOETOO_ENVIRONMENT_ALREADY_SOURCED` to
  an empty string, avoiding the earlier line 45 failure under `set -u`.

The following results summarize the maintainer's local logs in
`evidence/run.lpHDhK/` and `evidence/run.summary.LGg41l/qualification.log`.
Generated logs stay outside the publication inventory.

| Interpreter | Suite | Normal | Cursor | Metadata | Text fault | Log fault | Source under -u | Calls under -u |
|---|---|---|---|---|---|---|---:|---:|
| sh | PASS | PASS | PASS | PASS | PASS | PASS | 0 | 0 |
| bash --posix | PASS | PASS | PASS | PASS | PASS | PASS | 0 | 0 |
| busybox ash | PASS | PASS | PASS | PASS | PASS | PASS | 0 | 0 |

The maintainer checked all 18 named passes and six probe exits explicitly.
A zero failure count alone can miss blocked integration or a failed probe.
Each interpreter also passed syntax checks for `aar.sh` and the four test
scripts. Bare success, implicit success and the test without errexit
returned zero. Bare action, report and combined failures returned the
expected 37, 1 and 37 respectively.

Default Bash log-fault and POSIX ShellCheck passed. No case was blocked.
Dash, ksh, mksh, yash and zsh were unavailable on gmki91.
**Qualification failures were 0 and the final exit status was 0.**

This closes the native dependency checks through Step 7C for the tested
paths. Unexercised header paths, installed-package behavior and consumer
policy remain outside this result. See [next steps](HANDOFF.md).

## Native Step 7 checkpoint

These earlier runs document the failures resolved in [Step 7C](#step-7c).

On 2026-12-17 the maintainer qualified the unstaged readability-v2 and
lint-followup-v1 changes on gmki91, based on `60c5bb8`. Candidate checksums,
independent verification and whitespace checks passed. The lint follow-up
preserved all executable lines. This record summarizes the supplied runs.
Raw run directories are local and ignored by Git.

| Run | Header | Result |
|---|---|---|
| `run.plMBvH` | Installed | Filtered context resolved SC2154. SC2034 and SC2329 remained. |
| `run.Lu9jrc` | Installed | ShellCheck passed. sh and Bash integration passed. BusyBox suite passed, header blocked at 3823. |
| `run.KaCF0m` | Development | All three shell invocations passed integration. ShellCheck passed. Zero qualification failures. |

The final summary is `evidence/run.summary.nQrxxE/qualification.log`.
The explicit BusyBox gate required suite, normal, cursor, metadata,
text-fault and log-fault passes. All six passed and the gate exited 0.
Each shell invocation also passed syntax checks, bare success, implicit
failure handling, operation without errexit and the expected bare failure
statuses 37, 1 and 37 for action, report and combined failures. The runner
uses Bash in POSIX mode and separately passed the default Bash log-fault
case. It tests thirteen functions through the metadata extractor. The
controlled suite has 6,909 checks. The identity of sh was not recorded.
Dash, ksh, mksh, yash and zsh were unavailable on gmki91.

### Comparing the headers

The maintainer selected `~/joetoo-upstream/dev-util/script_header_joetoo`
through TEST_HEADER_DIR, based on upstream `b8b077fb` with local edits.
Both arithmetic expressions in j_msg now shift bare notice in place of
quoted "$notice" at lines 3823 and 3830. All four companion modules
matched by cmp and SHA-256. The producer's corrected fixture has the
same primary header hash. BusyBox was /usr/bin/busybox 1.36.1, built
2026-12-12 14:44:53 EST. The two edits together cleared the observed
ash block. The runs do not isolate each expression or qualify an installed
replacement.

| Input | SHA-256 |
|---|---|
| Installed header | `917da816dfe1c478c74fd6809a54f02df38c0ec38019009f585ed557983ae59b` |
| Development header | `2c0063be9d76ecc2b6d74ac53ffcb4de81dffa3bd2cf4967a2b8373a1ff316d5` |
| uiassets | `705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15` |
| unicode | `8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600` |
| registries | `28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b` |
| compat | `cbbff39706c10303f1592bd90d0bb51ca268cc2c814fa3cd3be3178af1faf574` |

### Nounset boundary

| Native probe | sh | Bash POSIX | BusyBox ash |
|---|---:|---:|---:|
| Enable set -u before sourcing the header | 1 | 1 | 2 |
| Enable set -u after loading the header and candidate | 0 | 0 | 0 |

These are separate dependency probes. The first deliberately unsets
JOETOO_ENVIRONMENT_ALREADY_SOURCED. The producer reproduced the unguarded
read at header line 45 in Bash POSIX mode and dash. Supplying the variable
as empty allowed both to load j_msg and emit. The maintainer subsequently inspected
`run.KaCF0m`. At line 45, sh and Bash reported “unbound variable” and
BusyBox ash reported “parameter not set” for the same guard variable.
All three calls-nounset logs confirmed message policy, state, output
and logging checks passed after initialization.

The remaining Step 7 work includes representative consumer failure policy,
legacy status gates, embedded header copies and visual terminal checks.

## Initial development qualification

See [results and limits](evidence/family-candidate-2026-12-17.md).
Run each command separately from the project directory. Check the
reported evidence directory, blocked dependencies and unavailable tools
even when the failure count is zero. Use the second command only with
a reviewed source directory containing the header and its four companions.

```sh
sh tests/run.sh

# End of commands

```

```sh
TEST_HEADER_DIR="$HOME/joetoo-upstream/dev-util/script_header_joetoo" sh tests/run.sh

# End of commands

```

## Redesign coverage and remaining acceptance criteria

- Exercise legacy operand counts including status only, default severity,
  explicit empty strings, quoted sentinel, malformed arguments and both
  modes. Compare output channels, logging, suppression and primary returns.
- Inject text-only, indicator-only, combined, cursor, asset, log and
  diagnostic failures. Prove each reachable bit and fallback. Test every
  raw mask with successful and failed actions, including mismatched bit 0,
  original statuses 1, 2, 42, 127 and 255 and extended flags above 255.
- Check zero initialization, early cleanup, stale results and nested calls
  through actions and diagnostics. Verify one diagnostic owner, no recursive
  fault loop and no duplicated action. Test literal argv, empty operands,
  current-shell changes and guarded versus bare strict-mode calls.
- Compare unchanged and candidate header functions in disposable fixtures.
  Require native Bash and BusyBox ash checks, POSIX ShellCheck and actual
  metadata extraction. Separate inherited limitations, unavailable shells
  and unexpected failures. Retest the corrected arithmetic independently.
- Exercise [consumer patterns](evidence/upstream-consumer-compatibility-audit-2026-12-17.md)
  with harmless stubs. Check legacy control flow, especially nonzero gates
  and reset recovery. No live service or application operations.

## Qualification result — 2026-12-15

The results below are the original 2026-12-15 qualification of the candidate
published at `a0a914b970747f4942783a1f93808edf39b7c1b0`. The current corrected
candidate has separate [pre-acceptance evidence](evidence/pre-acceptance-correction-2026-12-17.md).
Shared-header migration remains a proposal; original passes do not establish
qualification of changed source or fleet portability.

| Check | Observed result |
| --- | --- |
| `/bin/sh` (Bash 5.3.20 in sh mode) | 3,167 suite assertions passed |
| `bash --posix` (same Bash binary) | 3,167 suite assertions passed |
| BusyBox 1.36.1 `ash` | 3,167 suite assertions passed |
| All five shell files, each available shell's `-n` | Passed |
| ShellCheck 0.11.0, `-x -P SCRIPTDIR -s sh` | Passed, zero diagnostics |
| Bare `-eu` success / implicit action error / `+e -u` | Expected state/status observed |
| Bare `-eu` action, reporting, combined failures | Exited 37, 1, 37 respectively, including injected decoder status 93 |
| Actual complete header, sh and Bash POSIX | Passed ordinary success/failure, custom/sentinel text, state, action output, visible/logged output |
| Actual `summarize_header`, sh and Bash POSIX | Parsed all six candidate functions, usage/returns and append/continuation text |
| Full header on ash | **Inherited failure**, arithmetic error in `j_msg`; candidate-only ash suite passes |
| dash, ksh, mksh, yash, zsh | Not installed; not tested |

Reproduce using `sh tests/run.sh` as shown in README. The runner returns 0 for
the candidate checks, verified Bash integration and the specifically observed
ash dependency failure. It prints dependency probes separately; their failures
are **not integration passes**. If an optional shell is available on another
host, it is tested too. Changes in the known ash outcome require inspection.

The main matrix exhausts reporting masks 0..255 for action 0 and action 37.
It verifies whole-mask consistency, raw status, expected mask, classification,
decoder invocation and aggregate precedence. Additional tests cover original
statuses 1, 2, 42, 126, 127 and 255; independent first/second announcements;
combined faults; diagnostic/decoder returns; text/severity; empty, whitespace,
newline, glob and option-like argv; source-without-initialization; current-shell
variables/cwd/IFS; nested action/report/decoder calls; former scratch collisions;
configuration snapshots; invalid input; literal dispatch; external commands;
silent/output presentation; and conditional, inverted, OR-list and bare calls.

Strict-mode tests explicitly demonstrate that an unguarded `false` followed by
successful work inside an action function can yield success under guarded
invocation. An explicitly propagated internal failure remains 41. This is a
documented interface limitation, not a promise to restore arbitrary errexit.

## Verified inherited defects

1. **Ash arithmetic:** header line 3823 includes `"$notice"` inside arithmetic
   expansion. BusyBox ash rejects it with `arithmetic syntax error` (exit 2).
   The candidate itself has no quoted arithmetic operand. This prevents full
   actual-header ash qualification; stub-based candidate portability is separate.
2. **Fatal logging redirection:** `right_status` line 4069 attempts
   `: >>"$logFile"`. A missing parent directory terminates the tested POSIX
   shells on this special-builtin redirection error, before the candidate can
   receive a mask or publish results. The identical default-Bash probe recovers
   and returns the expected reporting-only aggregate 1. No wrapper guard fixes
   a shell-fatal dependency error.
3. **Lost descriptive-text failure:** `handle_result` line 4126 emits text,
   then returns only `right_status`. A targeted test with those actual header
   functions and only `emit` fault-injected proves first-emit failure can be
   lost: raw reporting status and candidate aggregate are both 0. Fully unchanged
   header runs and this partial dependency-injection test are distinguished.

No repair or contract change to those dependencies was made. Eventual integration
should account for these defects in a separate header-maintainer decision; they
must not be represented as guarantees supplied by this family.

## Limitations and unresolved decisions

The original header failed during initialization under nounset.
[Step 7C](#step-7c) supersedes this limitation for the tested 1.0.15 paths.

Candidate limitations (conditional-function errexit, synchronous result lifetime,
dependency state and shell-fatal errors) and unresolved API/policy choices are
separate from those verified defects; see [CONTRACT](CONTRACT.md). The maintainer approved the corrected result names and message policy;
mode/announcement policy and overall acceptance remain review decisions.

## Evidence and source audit

- [qualification.log](evidence/qualification.log): final named checks and probe
  exit statuses; its first line identifies the retained local raw-run directory.
- [dependencies.log](evidence/dependencies.log): selected original probe output
  and per-shell assertion totals, retained for cloud review.
- [source-identities.log](evidence/source-identities.log): exact commits,
  reference blobs and header/asset hashes.
- [maintainability audit](evidence/maintainability.md): all six production
  functions and supporting test code reviewed from initial drafting onward.
- [delivery verification](evidence/delivery-verification.log): final isolated
  application, byte/mode checks for the original 18-file review snapshot, and
  qualification of that applied candidate. These records describe the original source/test bytes; publication inventory
  and the subsequent correction have their own identities.
- [MANIFEST](MANIFEST) and [checksums](evidence/SHA256SUMS): exact current
  publication inventory and its file identities. The local generated patch,
  six raw run directories and two delivery fixture directories are excluded.
  The published Git/PR diff provides the candidate changes without duplicating
  the source as a committed patch. Paths in execution logs identify retained
  local fixtures; those fixtures are not publication prerequisites.

Initial qualification exposed two test-fixture errors (a missing pre-created
writable log and reused metadata directory) and lint issues. They were corrected
and the affected complete suite rerun. The final evidence above supersedes those
exploratory runs; they remain in ignored local scratch directories.

No installed header edits, application regression workflows, Portage operations,
host configuration changes, native fleet tests, commits or publication occurred.
The existing KWin and protected-repository files were not changed.

## Step 7 follow-up at 60c5bb8

On gmki91, run `evidence/run.jmj3Wx` reported 13 SC2154 warnings across
aar.sh and tests/integration.sh. All twelve distinct names occur in the
committed filtered stub. The maintainer's `validate_scripts -lC aar.sh`
passed on the earlier library alone. The runner now checks a disposable
copy of aar.sh with a static stub import, retaining the original body
with a one-line offset. The integration source directive points to the
same stub. The real tests still source the selected header. Never execute
the lint copy or stub. Check `shellcheck-posix.log` after the native run.
No global SC2154 suppression is used.

The producer reproduced legacy d_do returning zero after action status
42 in both command forms. The multiword form preserved spaces. A Bash
write to /dev/full returned zero through legacy CUF and 1 through the
candidate. The controlled suite now has 6,909 checks per invocation.
The cursor integration test verifies actual bytes and an injected status
42. The extractor checks thirteen functions. Published-header integration
passed in Bash POSIX mode. The arithmetic change at lines 3823 and 3830
also let dash pass in an isolated header copy. The zsh header parse block
at line 1304 remains. The native checkpoint above records the subsequent reruns.
