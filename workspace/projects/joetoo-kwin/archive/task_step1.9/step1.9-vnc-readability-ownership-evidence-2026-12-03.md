# Step 1.9 — VNC readability and ownership acceptance evidence

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

## Acceptance and boundaries (2026-12-03)

Maintainer explicitly reported personal review complete and accepted #17–#19,
then signed off/signed and pushed [`6ed577d`] (full `6ed577d4e9844e248e990bca1e47d5ff3ece1d39`).
Baseline was `fc05be7919b5bc699de260ab8601c118e912d216`, the RDP records commit;
active branch `task/joetoo-kwin-step1.9-packaging-integration`. The acceptance commit changed six paths (2,441
insertions / 433 deletions): three VNC production modules, two existing
regression modules and the next SFTP audit prompt. No other source or skill
changes. The attached prompt exactly matches the committed blob
`a739eca845bb57f5f0b7b52242d39de8d0aca8f8`. Preserve it; #20–#22 are next.
The audit count advances from 17/27 to **20/27** (74.1%), not a release gate.

[`6ed577d`]: https://github.com/JosephBrendler/joetoo-ai/commit/6ed577d4e9844e248e990bca1e47d5ff3ece1d39

### Local baseline and remediation preflight

The maintainer's gmki91 baseline was clean at `fc05be7`, Python 3.14.10,
pylint 4.1.3, astroid 4.3.4, validate_scripts 1.0.22, production Git modes
100644 and working permissions 644. The original three scores were 5.38,
6.67, 7.24; original warning accounting is in the historical record below.
Baseline focused tests: launch 29 (2.982s), identity 7 (0.008s), broker 14
(0.047s), total 50/50. The maintainer approved all M/J/V dispositions and
F1, F2, F3a, F3b separately, including tests in existing modules.

Version 1 preflight stopped on a false lint-output rejection despite actual
launcher 10.00/10 and Ok. The likely cause was ANSI decoration; raw original
bytes were not retained. The readiness gate refused real application, as
intended. Version 2 changed only the validator, its companion tests and
records, not the two patches. The maintainer's v2 ZIP integrity and checksums
passed; all nine lint-parser tests passed (0.001s). Actual isolated Patch A
application (469 insertions/166 deletions, three paths) passed full-file
hashes, modes, compilation, reverse and approved AST deltas; all three
actual lint runs 10.00/10 Ok. Focused A: 29 (3.092s), 7 (0.008s), 14
(0.521s), 50/50. Patch B (213 insertions/17 deletions, four paths) passed
exact hashes, modes, compilation, reverse and path checks. Negative control
against A with B's test additions: 5 tests, 6 expected assertion failures,
no errors; gate explicitly passed. Observed failure messages:

- F1: `OSError not raised : status descriptor remained open`
- F2 (pipe and clock): `0 != 1 : observer startup cleanup bypassed`
- F3a: `registered viewer supervision was bypassed` (empty order instead
  of viewer exit then tunnel stop)
- F3b write and close: `job transfer failure bypassed cancellation and cleanup`

Corrected B: all three lint scores 10.00/10 Ok; 33 launch (3.028s), 8 identity
(0.010s), 14 broker (0.529s), **55/55**. Final local preflight: `PASS: both
patches, complete local lint and focused regressions; real checkout unchanged`.
The maintainer then ran --check-ready, applied A and B sequentially; each
named path applied cleanly, --verify-a and --verify-applied passed exact
bytes/modes and compilation. Actual combined diff five paths, 671 insertions /
172 deletions; whitespace and mode summary empty. --save-baseline retained
all three corrected source files under
`~/Downloads/joetoo-kwin-vnc-readability-baseline/`, verified SHA256SUMS.

### Source provenance and structural comparison

All hashes below are SHA256 unless explicitly labeled Git blob. The
maintainer's base and corrected hashes match v2's manifest and the retained
source attachments. Patch checksums:

| Artifact | SHA256 |
| --- | --- |
| 01-vnc-pylint.patch | 6e1252f60a449f2bf622504b632bd8865391a366844a754b56fa078976556799 |
| 02-vnc-ownership.patch | 8c8e9dd900031dcbd492dd2d759635ca493bb14739f2f1869c2b5bb5d4d51741 |
| v2 ZIP | a53759df301e068a8af5e80e49155218d91e23d4c4bf568d66653f4f12b4bc8a |
| joetoo_kwin_vnc_target_readability.patch | 3ccf8680b26b850c0ae6b2c369c85f8a5de5ece3dc267e3e3225918f3813b76c |
| joetoo_kwin_vnc_identity_readability.patch | 841987d411097cfff152afa36b5aa99ee8a7b3941432b887b729df58c6557d3f |
| joetoo_kwin_vnc_launch_readability.patch | 1cfc5eaf39149399078c1c1180f44e1349c0cafae9c05d5c4d16cc79cd523ee2 |

| Module | Original at fc05be7 | After lint A | Corrected B / retained baseline |
| --- | --- | --- | --- |
| joetoo_kwin_vnc_launch.py | ca9576fa89cea819334c5ee8c25f74efa692f99d2779a69913ec0277f4a7b2a0 | 1f86a57d93b9b1ab29d823a369bf91a6f5bcf559e196b59497b1d32e47739fbd | 89381434c1039dbfb0ae37ae83ea687da1d4695e98f58e643a035dbff2a255c5 |
| joetoo_kwin_vnc_target.py | 368d1c952f808a898e89975629c70db27b7f09edbbfc4fda6561e00ee2163dcc | c5651d877e9b987f275da7e2eb0a4ee288ff289ff910621123845587f03f1b1d | c5651d877e9b987f275da7e2eb0a4ee288ff289ff910621123845587f03f1b1d |
| joetoo_kwin_vnc_identity.py | 90bef793bfbf52d285e89da3e8d51b0144d107837145d3ade5cca1398c1d5fdd | 52009dd3e6b67cb3ce3deab87736d356d131cf5c45e99ed892b86c75ed5c5325 | 3f81a9ef630efc9e269204f2bdb6f1563a46c9cfa98773a8ef660a7659d6550b |

| Accepted module | Final SHA256 | Git blob at 6ed577d |
| --- | --- | --- |
| joetoo_kwin_vnc_launch.py | 26eda8596f93a19df1452d702f7c7c46792665f79983dde0a5f36907cab81392 | 7621d3a1393f8dc1a7ec8a01f691b18bc2f98d37 |
| joetoo_kwin_vnc_target.py | ed63ff195d5f019c9df4a2d9d1d83fd4dfc3b3334ea2a91c86a46c6f32dc9af3 | 18a06418ac902f8ef3bb3cf1fd533fda6c54bb66 |
| joetoo_kwin_vnc_identity.py | f4af41887974f7984ceb9ccc29858cbff1d3b2d73dd0e3f5d7eda9271d475159 | f6975749839bc0e2a2fdac267c6b3ff3d7ad8f02 |

The accepted test blobs also match the complete corrected producer test files:
`test_vnc_launch.py` Git blob `3678eba6aef6e0607d985924208a61427055e255`,
SHA256 `51dd97ebb18f1740d53769ebaf52c7dc3746a3b43efbf903ad598b32898ed4c2`;
`test_vnc_identity.py` Git blob `e3c14311af58a861066fd8620612fb77d26cc46a`,
SHA256 `a5f6a00b6b20d4afa687f1357b64f7cc17e92f00160de8756b6d344a16d0aaf5`.

For these acceptance records the producer reconstructed accepted source bytes
from the complete prior readability fixture (target and identity unchanged;
launcher plus the exact seven-line C0302 header). All three complete Git
blobs match the pinned connector results at `6ed577d`. Complete compilation
and fresh AST equality against each hash-verified corrected attachment passed;
normalization removes only genuine module/class/function docstrings and source
positions. No approved functional deltas are normalized at this stage; those
belong to B, before the retained baseline. This verifies the final accepted
bytes, not just the pre-waiver launcher candidate. It is producer-side
structural evidence, not a new gmki91 test run.

### Commentary coverage and local results

The three standalone comment patches preserve all executable behavior. The
maintainer reviewed and applied them in the order target, identity, launcher.

- Target (#18): module responsibilities, imports, ten defaults and inclusive
  bounds, positional CLI order verified against Bash planner, strict integer
  validation, timing relationships, URL grammar, IPv4/IPv6 normalization,
  omitted SSH port and display-to-port translation, JSON/stdin/CLI outcomes.
  Local output hash passed; actual lint 10.00/10 Ok (0.629s total), launcher
  regression 33/33 (3.044s).
- Identity (#19): ctypes ABI layout/signatures, masks, native event decoding,
  XCB ownership and error cleanup, child lifetime and F2 startup protection,
  nonblocking buffered JSON event pipe, budget/queue transfer, reaping and
  uncertainty, parent-death signalling and CLI. Actual libxcb socketpair
  regression in identity suite; local hash passed, lint 10.00/10 Ok (0.849s),
  8/8 identity (0.010s), 14/14 broker (0.047s).
- Launcher (#17): D-Bus identity/diagnostic filtering, SSH option/argument
  contracts, private status files and F1, pidfd/cancellation, SSH master
  startup, separate registration/placement/handoff and conservative protected
  viewer retention, cleanup receipts, F3a/F3b and frontend continuation, signal
  callbacks and CLI. Local resulting hash passed. All three suites passed:
  launch 33 (3.066s), identity 8 (0.010s), broker 14 (0.048s), **55/55**.
  Actual lint after commentary reported 9.97/10, only C0302 (1477/1000 lines).
  Maintainer added the documented module-wide `too-many-lines` waiver for
  novice-maintainer explanations and deferred structural decomposition to V2.
  Pinned accepted blob confirms the exact waiver. The first subsequent
  lint transcript named persistence twice, so the original acceptance
  records explicitly left the final launcher lint evidence outstanding.
  The maintainer has now supplied the actual post-waiver check for all
  three VNC files; the missing evidence is closed below.

### Final per-file lint follow-up (gmki91, 2026-12-03)

The maintainer ran `validate_scripts -l` separately for each VNC module
from the project directory, using validate_scripts 1.0.22, after source
acceptance `6ed577d`. Each transcript identifies the actual target and
checking line; all three reported **10.00/10, Ok**, with no reported
Pylint diagnostics. The launcher score improved by 0.03 after the
documented C0302 waiver; the other two scores were unchanged.

| Module | Previous score | Final score | Real / user / sys (s) | Total elapsed (s) | Result |
| --- | ---: | ---: | --- | ---: | --- |
| `joetoo_kwin_vnc_launch.py` | 9.97 | 10.00 | 1.314 / 1.292 / 0.020 | 1.395 | Ok |
| `joetoo_kwin_vnc_target.py` | 10.00 | 10.00 | 0.514 / 0.497 / 0.014 | 0.596 | Ok |
| `joetoo_kwin_vnc_identity.py` | 10.00 | 10.00 | 0.738 / 0.720 / 0.017 | 0.815 | Ok |

The supplied transcript then shows the four-document acceptance-records
patch staged, signed off/signed and pushed as `44432e5` (full
`44432e5d215e9fecbb985a055e80bec5f6bbd5d4`; 495 insertions, 63 deletions).
This follow-up records the measured lint results without changing accepted
source or test files. The 55/55 focused and 1,144 Python / 180 JavaScript
results below remain the earlier measured regression evidence; no new
regression or native VNC exercise is implied by this lint-only follow-up.
All three final source lint results are now recorded; no repeat VNC
readability audit is required.

### Full development regression and installer evidence (gmki91)

`./tools/restart_joetoo-kwind test` build 20261203 stopped the service,
updated the 16-file user-owned development image, unloaded the KWin script,
started the service and found the native managed-close effect available.
The previous VNC installed copies were backed up in
`~/.local/state/joetoo-kwin/archive/` under vnc_identity, vnc_target and
vnc_launch with the original fc05be7 SHA256s in their directory names
(see table above). OpenRC allowlist already correct. Actual full tests:

- **1,144/1,144 Python**, 163.063s, OK
- **180/180 JavaScript**, 225.404639ms, zero failures, cancellations, skips or todo
- `joetoo-kwind-install-poc --check`: all listed installed files Current,
  including three VNC modules and shared helper; OpenRC allowlist correct;
  `Checks done; result: (success!)`

The transcript's bus/path configuration fields are blank; no independent
D-Bus registry/introspection result, new native VNC launch, remote login,
viewer survival/recovery snapshot, or packaged-path QA was supplied. Do not
infer these from restart and automated tests. Earlier accepted RDP native
results remain historical and are not VNC validation. The earlier planned
native VNC exercise was not shown before the maintainer's explicit source
acceptance; retain native/installed-package smoke QA as separate integration
work, not an invented PASS or an instruction to reopen the audit.

### Deferred observations (not new demonstrated defects)

Target: redundant `host.endswith('..')` predicate; direct IP parser errors
may contain details even though CLI errors are redacted; unknown flags fall
through to JSON mode; stdin read has no explicit length limit. Identity:
InternAtom may create an atom; flush result not checked; failed constructor
attempts close without inspecting its Boolean result; stdout.close outside
signal/wait guard; parent-death signal is not authentication. Launcher:
status rename is not fsync durability; free port allocation race; polling
budgets not global execution guarantees; cleanup proof independent of child
reaping; retained-viewer loop ignores frontend marker; interrupt-specific
read catches OSError/ValueError but not RuntimeError; outer CLI redaction
not cleanup proof. No new approved functional corrections beyond F1–F3b.
Do not use these observations to reopen closed accepted modules or redesign
V1 without a distinct maintainer decision. V2 decomposition remains deferred.

## Historical remediation decision and producer record

The following is the v2 bundle's record, retained for exact rationale and
provenance. Its earlier prospective statements and validation limitations
refer to the remediation delivery, not the subsequently measured local
results above. Superseded readiness/count language is historical only.

## Scope and approved baseline

Maintainer approved M1–M6, J1–J7, V1, F1–F2, F3a–F3b and five
regression methods in existing test modules. This bundle is a **review
candidate**, not maintainer source-comment acceptance. Source baseline is
`fc05be7919b5bc699de260ab8601c118e912d216` on
`task/joetoo-kwin-step1.9-packaging-integration`. The maintainer reported
an empty status, exact three production SHA256s and index modes 100644,
working permissions 644. All three full baseline source files were
reconstructed from the pinned GitHub source; their SHA256s and Git blob
IDs matched the maintainer's report exactly. Both full test files and
the shared `joetoo_python.py` dependency also matched the pinned Git blob
IDs. Their mode 644 is used in the producer fixture and must be confirmed
by the recipient preflight. `manifest.json` pins all six files, including
the unchanged shared helper, and both complete candidate stages.

Maintainer baseline: Python 3.14.10, pylint 4.1.3, astroid 4.3.4,
`validate_scripts-1.0.22`; launch 5.38/10, target 6.67/10, identity
7.24/10. Exactly 230 findings: 159 launch, 18 target, 53 identity.
Focused VNC baseline 29 + 7 + 14 = 50 passing tests on gmki91; preceding
accepted full development baseline 1139 Python / 180 JS. The current
bundle does not modify any broker, CLI, SFTP, persistence, RDP, skill,
configuration, packaging or audit-ledger file.

## Approved lint dispositions (Patch A)

`findings.tsv` lists every original diagnostic with source line, column,
exact source anchor and approved disposition. Original findings:
99 C0321, 57 C0301, 26 C0116, 3 C0115, 19 R1735, 2 W0621, 2 W1510,
4 R1732, 1 R0902, 1 R0914, 1 R1702, 2 R0912, 2 R0915, 2 R0916,
1 C0415, 2 R0903, 4 W0613, 1 W0707 and 1 W0611.

- M1–M6: split compact suites including loops, wrap lines, add 29
  docstrings, convert only the 19 reported pure keyword dict constructors,
  rename the frontend's local `sig` and target CLI module-level `data`,
  explicitly use `check=False` for SSH control check/forward operations.
- J1: retain four Popen lifetime scopes, with adjacent rationales and
  narrow `consider-using-with` waivers. Do not wait at context exit.
- J2: retain the existing V1 transaction/state machine and seven complexity
  findings, with localized class/method/block waivers. No V2 redesign.
- J3: retain two cleanup predicates, including their evaluation order;
  add local boolean-complexity waivers.
- J4: retain lazy restore-intent import; ordinary launches do not need
  persistence. No assertion of an unavoidable circular import.
- J5: retain the two ctypes ABI structures; document and waive public
  method count. No ABI field layout change.
- J6: rename the unused worker signal callback arguments, preserve the
  observer interface's `xid`/`mask` names with one local waiver covering
  two findings; the native child installs watches.
- J7: explicit `raise ... from None` in the locally handled foreign
  outcome check; control flow unchanged, traceback display context changes.
- V1: explicit `from ctypes.util import find_library`; retain the helper
  `ctypes_library()` interface. Existing relevant test source does not
  patch the prior C.util lookup. The real libxcb socketpair test passed
  before and after this change. Removing the import would be incorrect.

Proposed disposition accounting: 212 corrected and 18 suppressed original
findings. These are original-warning dispositions, not measured final
pylint diagnostics or a guarantee of the score. The complete AST
comparison removes only genuine module/class/function docstrings and
transforms only the exact approved baseline AST anchors enumerated in
`verify_ast.py`. Every other executable AST node is compared, including
regular expression strings, literal order, compact suites and predicates.

## Separately authorized functional changes (Patch B)

**F1 — `write_status()`:** acquire the raw descriptor explicitly, construct
its text wrapper with `closefd=False`, and close the raw descriptor in
`finally`. Publication remains after serialization and close. Preserve the
fixed private `status.tmp` staging entry policy (may remain on failure);
do not replace the previous status after wrapper construction fails.
Test `DescriptorOwnershipTests.test_status_fdopen_failure_releases_raw_descriptor`
uses a real fd, the original exception object, and independent EBADF
verification. Negative-control cleanup closes the leaked fd.

**F2 — `DesktopObserver.__init__()`:** protect pipe nonblocking setup and
startup clock initialization with the existing exception/cleanup handler
immediately after Popen. Test
`IdentityPrototypeTests.test_observer_setup_failure_cleans_up_acquired_child`
exercises both stages with an injected OSError and verifies terminate,
wait and stdout close. This establishes the cleanup attempt and successful
mocked teardown, not guaranteed teardown if close itself fails. The
existing close() false/uncertain semantics remain unchanged; no new
broker ownership/retry protocol for a failed constructor is introduced.

**F3a — `Supervisor.run()`:** ensure post-registration lifetime supervision
and owned resource cleanup run even if terminal status publication raises.
Extract only the existing post-publication block as private
`_finish_owned_children()` to avoid deepening the existing transaction
nesting. Call it in a `finally` attached to terminal publication; preserve
viewer wait before tunnel stop, do not cancel or kill a registered viewer
because publication failed, and release the parent descriptor even if
final tunnel teardown raises. An earlier exception which reaches terminal
publication also executes this protective cleanup. The existing
`worker-exited` marker/ack removal is reached only if publication and
subsequent cleanup return normally. On publication failure, no completed
receipt is invented; the private records can remain for diagnosis and the
publication exception propagates after supervision/cleanup (a cleanup
exception can replace it, as with ordinary finally semantics). Test
`SupervisorTests.test_terminal_publication_failure_retains_and_supervises_registered_viewer`
uses mocked viewer/tunnel, real parent fd, actual pending status writing,
ordered wait/tunnel stop, EBADF and no false terminal publication.

**F3b — `launch()`:** validate the existing cleanup bounds before acquiring
the detached worker; protect job writing and stream close. On failure of
transfer, attempt the cancellation marker before attempting to close the
pipe again, independently attempt bounded worker wait, and return 2 with
fixed redacted unresolved status and `continuation_eligible=False`.
Never terminate/kill the worker to infer cleanup; it could already own a
registered viewer. A second close/marker/wait failure does not establish
cleanup; retain private records. The tested failure domain is ordinary
pipe/serialization errors and bounded worker wait, not guaranteed handling
of arbitrary repeated asynchronous interruptions. Tests
`FrontendTests.test_job_pipe_write_failure_requests_cancellation` and
`FrontendTests.test_job_pipe_close_failure_requests_cancellation` check
cancellation ordering, pipe release attempt, bounded wait timeout and no
kill/terminate. Both assert the frontend's unresolved result.

No new test module. Four methods added to test_vnc_launch.py and one to
test_vnc_identity.py, plus one test helper and a test class. The new F2
method contains two subtests. A separate pytest or native GUI dependency
is not introduced.

## Producer validation and explicit limits

Python 3.13.5 in the isolated producer container (not gmki91).
Actual complete-file Git patch production in an uncommitted staged-index
fixture and actual ordered application in a second uncommitted fixture,
from the real project-relative nested directory. All 3 then all 4 paths
reported applied cleanly; no skipped patches. Exact hashes, mode 644,
changed-path inventories, complete Python compile, shebang byte zero,
100-column limit, whitespace, reverse applicability, unchanged shared
helper and baseline index all verified. An altered source hash was
rejected. No commits or real checkout changes. Complete approved-AST
comparison passed on all three modules after Patch A.

Actual producer test subset: 31/31 baseline, 31/31 after A, 36/36 after B.
The launch test module's two imported configured-test harness names were
stubbed only for import; the configured test class was excluded, as was
the broker suite whose complete dependencies were not available. The
remaining launch classes and all identity tests ran unchanged, including
the actual isolated libxcb ABI/socketpair test and disposable Python child
process tests. Negative control ran the five new methods against A with
B's test additions, producing six expected assertion failures, no errors
or skips (F2 has two subtests); all five methods passed against B. The
included negative-control script was also run with the same limited
import setup. See `PRODUCER-VALIDATION.txt` for actual output.

**Not run here:** Pylint 4.1.3, validate_scripts, the full 50/55 focused
project suites, full Python/JS regression, native viewer/service tests or
production packaging QA. The recipient preflight uses the actual pinned
local project archive, complete dependencies, and actual local
`validate_scripts` on each file after each stage, then exact 50/55 tests
and negative controls. It refuses application if those checks fail.
Expected final full counts after adding five methods: 1144 Python, 180 JS;
these are projections until measured. No live SSH, VNC, X11/XWayland,
Wayland KWin or service was started by this work.

After successful local preflight and deliberate application, save the
corrected source baseline before personal commentary, using the provided
`--save-baseline` mode. RDP and persistence acceptance remain closed. VNC
readability acceptance requires the maintainer's separate personal
comment audit and validation. This bundle does not advance the 17/27
acceptance ledger.

## Version 2 validator-only correction (2026-12-02, maintainer local time)

The maintainer's gmki91 v1 preflight verified baseline bytes/modes,
complete Patch A nested application, exact output hashes, reverse check
and the approved AST deltas in all three modules. Actual launcher lint
reported 10.00/10 and Ok, but the preflight's raw string checks rejected
the displayed success. The likely cause is ANSI formatting within the
checked substrings; the original raw bytes are unavailable. The subsequent
`--check-ready` correctly refused application because no complete PASS
record existed. The real checkout remained unmodified according to its
baseline verification. The later preflight stages did not run.

Version 2 preserves both patch files, manifest, AST and negative-control
scripts byte-for-byte. Only the output-recognition function and its
reporting, companion parser tests, evidence and instructions change.
The parser normalizes CSI/OSC terminal decoration and requires the actual
per-file checking line, current 10.00/10 score, successful per-file result,
no reported pylint diagnostics and the existing zero subprocess exit code.
Nine synthetic transcript/exit-code regression controls passed in the
producer environment, including colored success, a previous-score-only
false positive, wrong/missing target, absent score, failure result, colored
diagnostic and nonzero exit. The ANSI example reproduces the v1 substring
failure; it is not a byte-for-byte replay of the maintainer's output.
See LINT-GATE-VALIDATION.txt. No actual local lint or full project
regression has been rerun in the producer environment for this revision.
All original producer-side patch verification remains applicable because
both patches and expected source/output bytes are unchanged. Run the full
v2 preflight afresh; do not reuse v1's readiness record or bypass the gate.
