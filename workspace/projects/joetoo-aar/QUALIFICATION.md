# Qualification by source revision

## Step 9C and 9D

The [import ledger](evidence/step9c-integration-baseline.md) separates the
earlier tests from the six files in version control. Start with the
[integrated smoke check](integration/README.md). Run the standalone matrix
separately. Setting TEST_HEADER_DIR alone still permits the standalone
overlay and cannot prove which implementation passed.

### 9C.4 focused run

Run from the project root after verifying the patch. Bash pipefail retains
the driver failure if tee succeeds. A complete run prints eight smoke passes
and 80 case passes. Inspect warnings in the retained log.

```bash
(
    set -euo pipefail
    export LC_ALL=C.UTF-8 GIT_PAGER=cat PAGER=cat
    sha256sum --quiet -c evidence/SHA256SUMS
    log=$(mktemp -d evidence/run.9c4.XXXXXX)/focused.log
    printf 'Evidence %s\n' "$log"
    {
        git --no-pager rev-parse HEAD
        sha256sum integration/script_header_joetoo* integration/joetoo_cli_example
        sha256sum tests/integration-candidate.py tests/focused.sh
        python3 -B tests/integration-candidate.py --focused
    } 2>&1 | tee "$log" | grep -v 'is slower than'
    [[ $(grep -c '^PASS ' "$log") -eq 88 ]]
    sha256sum --quiet -c evidence/SHA256SUMS
)

# End of commands

```

For individual failures append one shell name to --focused. A subset cannot
close the native gate. See the [record](evidence/step9c4-focused.md) for
the separation between fixtures and native results. Keep the following
coverage goals through 9D.

- Cover action success and failure crossed with delivery success and failure.
  Assert the action's return, the caller's decision, the mask and detail
  from that call, and the number of invocations. Include an earlier failed
  action followed by success. Test standalone errexit in a child process
  as well as a guarded call. An outer conditional can suppress errexit.
- Use temporary files, synthetic commands and simulated privileged actions.
  Cover logging state, config file overrides and high bits, progress write
  failure, resume, each validation branch and individual rotation failures.
- Mock device selection, mount, unmount and unlock. Check unset values,
  prompt fallback, later candidates, aggregate failure and cleanup.
  Test refusal with an inert sentinel and no path to real device writes.

### Carrying 9C.4 evidence forward

The [native record](evidence/step9c4-focused.md#native-run-on-gmki91)
identifies six sources and two test files. Compare their hashes with
the signed checkpoint. The [guide verification](evidence/step9c4-focused.md#guide-verification-on-gmki91)
rechecked sh and Bash. It supplies no additional eight-shell run. If an
executable input changes, record new identities and rerun affected checks.
Use the [final run](evidence/step9c4-focused.md#final-native-run-on-gmki91)
for the revised test hashes and warning dispositions. From the project
root, check the fixture against the integrated definitions.

```sh
shellcheck -x -P "$PWD/integration" -s sh tests/focused.sh
validate_scripts -l tests/integration-candidate.py
```

The Python driver prepares a private HOME and working directory per case.
Run the driver above for execution. Do not launch the fixture directly.
Group multiline ksh diagnostics before counting arithmetic advice.

### 9D acceptance record

Record commit, local changes, exact six hashes, driver versions, selected
header path, locale and shell versions. Require sh, Bash POSIX, BusyBox ash,
dash, ksh, mksh, yash and zsh sh-emulation. Check syntax, direct sourcing,
nounset, wrappers, metadata, cursor and reporting faults. Distinguish
unavailable or timed-out cases from passes. Run native lint, the complete
suite, 4,096 decoder combinations per invocation, reviewed consumer cases
and terminal checks. Identify extracted definitions separately from full
header runs. Preserve stderr by case and explain intentional diagnostics.
Retain curated evidence and record the QEMU gate separately. The smoke
driver implements only the subset described in its README.

The [9D native record](evidence/step9d-native-2026-12-22.md) satisfies
these integrated development criteria at `062e72c`. All 131 records
met expectations, all 104 metadata pages matched, native lint passed
and the maintainer confirmed visual behavior. Nine intentional stderr
records were reviewed. Step 9D closed at `99d8cb1`. This acceptance applies to the earlier
source identity. Upstream reconciliation, release checks and QEMU
remain outstanding; the 9E correction was subsequently requalified (see below).

## Step 8 to Step 9 — 2026-12-20

The [native transition record](evidence/step8-9-transition-2026-12-20.md) identifies
the tested candidate, header release, local logs and expected failure exits.
On gmki91, all eight invocations passed against header 1.0.17 with zero
qualification failures. Both nounset probes passed per shell. The maintainer
confirmed the ANSI colors in the demonstration and help review. The decoder
sweep covered 4,096 inputs per invocation, and all 39 consumer cases passed.

For a repeat, unset `TEST_LOCALE` and run `LC_ALL=C sh tests/run.sh`.
Confirm the runner selects its UTF-8 default and check each expected gate.
An unavailable interpreter or failed dependency probe can otherwise escape
the aggregate count. The external decoder sweep is separate from this runner.
Integration into the authoritative header and installed-package qualification
remain open. Earlier sections describe the revisions named in them.

## Step 7 acceptance — 2026-12-19

The [final closure record](evidence/step7-closure-2026-12-19.md) is the
authoritative summary for the native-qualified 7F.2 interface and signed
checkpoint `1531f72`. All four required shell invocations, both nounset
probes per invocation, ShellCheck, contextual lint and 39 focused
consumer cases passed. The nine-case native visual review passed.
Qualification failures: 0. Dash passed producer testing; ksh, mksh and
yash were still unqualified at that checkpoint. The sole post-regression source change is a
comment; exact equivalence and final native lint permit carrying the
functional results forward. The acceptance is for the standalone
candidate, not an installed revised shared header.

The maintainer approved all six residual dispositions in the closure
record. Commit `c80f935` recorded closure and PR #44 merged at `1c35539`.
The transition record above covers subsequent changes.

## Step 7E

**Native QA passed on 2026-12-19.** The [Step 7E record](evidence/step7e-native-2026-12-19.md)
identifies the qualified tree, retained terminal output, R01–R06 dispositions
and limitations. Use this record for the 7E checkpoint. Earlier entries
describe the revisions they tested.

### 7E.1 Terminal presentation

All seven cases matched at 80 and 292 columns after test reconciliation.
The wider run covers the proposed wide-terminal check. Earlier native
runs covered 129 and 139 columns. Only the producer used 132 columns.
The earlier pseudo-terminal captures establish emitted colors and cursor
movements. Native transcripts preserve text and results.

For a repeat, run `bash --noprofile --norc examples/visual.bash` from
the project root with the launcher-pinned trusted source tree and all standard
streams attached to a UTF-8 terminal. For the original run, check six aligned markers, green
Ok and red !!, prompt reset, separate payload, icon-only and filtering.
For future demonstrate_header integration retain the two portable
functions in [visual.bash](examples/visual.bash) separately from its Bash launcher.

### 7E.2 Maintainer review and regression

Commit `889ca38` plus the Step 7E.2 v2 test changes passed native lint,
the 6,919-check preflight, integration and both nounset probes under sh,
Bash POSIX and BusyBox ash. The focused consumer rerun passed. The local
evidence directory is `evidence/run.7Zqtqr/`. Native failures were zero.

## Step 7F baseline

The maintainer published and installed header 1.0.16, incorporating the
CUF repair and HVP/CUP syntax fixes. Commit `b8eb4cf` preserves the
CUF-free candidate in both aar.sh and a timestamped archive. See the
[dependency migration record](evidence/step7f-baseline-2026-12-19.md).
Native requalification passed with zero failures on gmki91 and was
committed as `57dffb4`. See the [7F.2 record](evidence/step7f-interface-2026-12-19.md)
for the new candidate and its original producer gate. The subsequent
[final native acceptance](evidence/step7-closure-2026-12-19.md) supersedes
the pending gate. Retain [Strategy A](#7d3-transition-assessment).

## Step 7D disposition — 2026-12-18

### 7D.1 Native execution complete

The maintainer ran the Step 7D v1 preflight, application and independent
verification on gmki91 over signed checkpoint `5149f91`. All 6,909 controlled
checks, ten upstream source hashes, 42 focused cases, output parity, syntax,
whitespace and project checksums passed. The post-application native rerun
confirmed both summary gates. This supersedes the pending native confirmation
in the [original case record](evidence/step7d-consumers-2026-12-17.md).

```text
PASS suite: 6909 checks
PASS 10 source pins and 42 consumer cases
PASS actual application and output parity
PASS actual output parity, inventory, index and syntax; no reapplication
PASS project checksums
PASS 10 upstream SHA-256 checks
PASS Step 7D focused consumer checks
```

Several tests require a known failure to reproduce. Unchanged legacy
control flow under all faults was disproved. No field failure rate can
be inferred from these deliberately injected cases.

### 7D.2 Findings triaged

| ID | Disposition reported by the maintainer or demonstrated in tests |
|---|---|
| D01 | Maintainer logged the tmux decoder errexit defect in joetoolkit BUG_tracker. Guard the decoder separately. |
| D02 | The tested KWin reset paths did not replay successful operations. No V1 change. |
| D03 | Retain the demonstrated conservative legacy branches as a migration risk. A reporting fault alone reached the init BUILD failure branch. |
| D04 | Maintainer logged the cursor write defect in script_header_joetoo BUG_tracker. The repair is now published in header 1.0.16; see the Step 7F baseline. |
| D05 | Defer crossbuild-tools to its existing modernization backlog. The maintainer reports authoritative runtime sourcing in newer build tooling. Check the header loaded in any target image separately. |
| D06 | Maintainer logged lost rsync status in joetoobuild-tools BUG_tracker. Only the caller can capture that status in time. |

### 7D.3 Transition assessment

Keep one mask contract for reporting with or without diagnostics.
The former normal/rigorous names are historical; the revised switches
are --no-diagnose and --diagnose. The consumer owns operational policy.
For valid action status passed to handle_result, bit 0 records failure.
A shell OR branch tests the entire return byte. A successful action can
therefore still reach a failure branch when a new reporting fault is visible.
This distinction applies to the reporting mask. j_aar returns an aggregate
and publishes its action status separately.

The maintainer selected Strategy A. Current interactive use is satisfactory.
Adapt ordinary consumers incrementally. Reopen the compatibility mode
question only if qualification shows materially greater regression risk.
There is no fleet-wide measurement of reporting failure frequency.
The maintainer confirmed Strategy A and the remaining dispositions at
[Step 7 closure](evidence/step7-closure-2026-12-19.md).
The maintainer has not authorized deployment. Earlier recommendations to
synchronize all embedded copies now are superseded by the D05 deferral.

During diagnosis preserve the original action code, reporting mask and
detail before another report. A generic error message alone cannot recover
those values. Check actual state before retrying anything non-idempotent.
Review callers that automatically retry, roll back, skip cleanup or abort
boot before relying on correction after deployment.

For initramfs, the required pre-distribution QEMU exercise is a normal boot,
then a disposable image with a successful BUILD load and an isolated forced
text failure, then a genuine BUILD failure as a control. Verify the loaded
header identity, action status, mask and subsequent boot path over serial.
If reporting alone aborts boot, correct that gate before distributing the
affected image. Neither the QEMU exercise nor this adaptation has run.

## Step 7D — historical 1.0.15 procedure

The Step 7 version of the 1.0.16 fixture had ten pins and 39 cases. See the final
closure record above. The following describes the original 42-case run.

Run from the project directory with Python 3.9+, Bash and the reviewed
upstream c9a48535 source files. The optional compatibility test reads
ten files and rejects changed bytes before starting any fragment.

```sh
python3 -B tests/consumers.py "$HOME/joetoo-upstream"

# End of commands

```

Expect 42 cases and a final PASS. The [producer evidence](evidence/step7d-consumers-2026-12-17.md)
explains why some cases deliberately require nonzero exits. Keep the
[Step 7C](#step-7c) native record separate from this Bash caller test.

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

At that checkpoint the remaining Step 7 work included representative
consumer failure policy, legacy status gates, embedded header copies
and visual terminal checks. Subsequent records above supersede that status.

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

## Historical redesign coverage and acceptance criteria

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

## Verified inherited defects at the original checkpoint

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

No repair or contract change to those dependencies was made at that
checkpoint. Subsequent header releases corrected the ash arithmetic
and other tracked defects; see the 7C and 7F records above. Integrated
source requalification remains a separate Step 9 gate, and shell-fatal
dependency errors remain outside the completion guarantee.

## Residual limitations and dispositions

The original header failed during initialization under nounset.
[Step 7C](#step-7c) supersedes this limitation for the tested 1.0.15 paths.

Candidate limitations (conditional-function errexit, synchronous result lifetime,
dependency state and shell-fatal errors) remain separate from inherited
defects; see [CONTRACT](CONTRACT.md). The maintainer approved the revised
API and policy choices and accepted the native standalone candidate.
See the [final risk disposition](evidence/step7-closure-2026-12-19.md).
Upstream and installed qualification must follow in steps 9 and 10.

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

## 9D native diagnostics

Maintainer evidence from gmki91 on 2026-12-22, C.UTF-8, Python 3.14.10.
The clean input was d5c90de8dbbc9d47bd80c10fceb8e3ad47024165.
The header SHA-256 was
`88cbb5c2871be8dc95cf5d2bc8bb983a037a1c032242890de87b242a96101389`.
Contextual ShellCheck passed and validate_scripts 1.0.28 reported
10.00/10 on tests/integration-candidate.py. The project and upstream
inventories passed the subsequent read-only check.

### Initial matrix

The local summary is `evidence/run.9d-summary.JoGZPN/qualification.log`.
In `evidence/run.9d.sd3u6rr1` there were 121 PASS, 9 REVIEW and 1 FAIL.
Eight suite reviews contained the expected usage pairs (18 per invocation)
and one literal missing command each. The zsh suite and direct log fault
also reported the deliberately absent log path. These diagnostics match
the negative tests. The focused and consumer groups passed. Keep their
nested checks separate from the 131 records. sh and bash share a binary.

yash 2.61 rejected the star conversion while rendering j_aar. It produced
11 pages, including a 2090-byte j_aar page versus 2170 in Bash. CUF and
d_do_argv were absent. In `evidence/run.9d-yash.wacf8foo`, replacing
star precision at the three smart_wrap_n slices produced temporary header
`a370adaa1bea42ad07adfce31835d09cf43abe8187dd6246203d0d2e7af240c0`.
Bash and yash exited zero with empty stderr. All 13 pages matched the
initial Bash pages byte for byte. The proposed header updates only three
comments beyond that experiment.

### Wider probe excluded

In `evidence/run.9d-printf.f2gpofg7` the ten-site experiment
`3add9b5642d75230d5ca72e40bfcb8c97f81a194f48914cf4f18c617d16ee075`
passed 29 of 32 checks. All eight invocations passed metadata, boxes
and ASCII wrapping. Width results require separate investigation.

- ksh and mksh stopped at the first accented sample with character
  constant diagnostics. Original width runs also failed. The ksh trace
  points at the first-byte conversion, upstream of the modified slices.
- yash timed out after the accented sample. The probe skipped the original
  on timeout, so regression status is unknown. Compare original and candidate
  under separate per-sample time limits before assigning a cause.
- zsh passed its own baseline comparison but differed from Bash.

Separate follow-up belongs with the header package. Record the proposed
section and subsection tags in its ISSUE_tracker. Keep the existing banner
in the reference pages until toc and summarize_header handle ownership.
No Unicode retuning, heading migration, upstream edit, visual acceptance
or release approval follows from this run.


## 9E emit correction

The [9E.2 record](evidence/step9e2-emit-correction.md) documents the
maintainer's correction to the inherited message engine and preliminary
checks. The supplemental screen-pipeline correction followed at
`f17e9d7`, with inventory synchronized at `d9c7fe5`. The
[9E.5 native record](evidence/step9e5-native-2026-12-23.md) records
requalification rather than carrying forward the 9D result by assumption.
The accepted integrated header SHA-256 is
`381479d6c70f310d8ff275a058244e11996e1773e21e6876a41edb529e352d39`.

### 9E.3 direct emission qualification

Use the actual integrated header and assets in disposable fixtures;
verify the pinned source, shell versions and test environment. Exercise
the eight native invocations in the 9D matrix. Check successful and
intentionally suppressed screen and log output, including severity gates
with an unavailable log, normal and partial lines, ASCII and filtered
messages, embedded LF, long input and combined destination masks.
Inject independently observable stdout, stderr, authorized unwritable
log, log append, classifier and intermediate pipeline faults.
Check the exact return masks 0, 1, 2, 4, 8 and applicable combinations.
Verify the intended output bytes and independent destination attempts;
use /dev/full or controlled disposable sinks, not production logs.
Test bare and guarded calls under errexit, nounset where applicable,
and preservation of the caller's pipefail option and variables.
Verify actual platform support for pipefail; eight native invocations
passed the preliminary capability probe, not every older shell version.
Retain intended stderr as evidence, not as unexplained test noise.

### 9E.4 AAR propagation and regression

Exercise real `emit()` through `handle_result()` and `j_aar()`, with
successful and failed actions, healthy and faulty reporting, and
combined failures. Assert the raw text status, indicator status,
report mask and detail, aggregate status and unchanged action outcome;
verify omission and intentional suppression are not faults. Keep
the diagnostic route nonrecursive. Review any impact on j_msg callers
without expanding this work into a general messaging refactor.

Refresh the 9D runner's revision, source/inventory pins, extraction
ranges and metadata expectations deliberately. Repeat all 131 records,
88 focused gates, 104 metadata pages, reviewed consumer checks, native
lint and terminal review. Any changed output or diagnostic requires
disposition; old reference bytes are evidence for comparison, not
a reason to suppress a genuine new failure. Reconcile upstream source
pins before asserting consumer coverage.

### 9E.5–9E.6 acceptance and transfer

**Native qualification passed on 2026-12-23 at `d9c7fe5`.**
The [9E.5 record](evidence/step9e5-native-2026-12-23.md) documents
368 direct, 144 real propagation and 131 regression records, all
meeting expectations. The 121 REVIEW dispositions are explained
(including deliberate faults and inherited limits), with zero FAIL.
All 88 focused gates and 104 metadata pages matched; contextual
ShellCheck, native Python lint and maintainer visual review passed.
Preserve the exact qualified executable inputs through the evidence-only
checkpoint. No new upstream transfer is implied.

At 9E.6 select the curated upstream source and publication documents,
preserving intervening maintainer changes. Verify source parity,
consumers and terminal appearance after the transfer. SHJ-001 may be
resolved only after real emission and caller propagation are established.
Defer unrelated SHJ-002/003 work and general j_msg reporting follow-up.
Packaging, installation and the QEMU boot gate remain Step 10.
