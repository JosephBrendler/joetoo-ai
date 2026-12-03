# Step 1.9 — RDP readability, pylint and descriptor ownership acceptance (#15/#16)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Accepted 2026-12-02 (maintainer local date), signed and pushed.**
Branch `task/joetoo-kwin-step1.9-packaging-integration`; original remediation
baseline `517624c5925b65b2d7ade45090b24f3a78e6a9c4`; accepted commit
[`07c59de40d01b5f963287ee59e5a9ef4ae3893e6`](https://github.com/JosephBrendler/joetoo-ai/commit/07c59de40d01b5f963287ee59e5a9ef4ae3893e6).
The maintainer explicitly reported acceptance, `git commit -s -S` and a
successful push of `517624c..07c59de`. Commit subject: `comment audit acceptance
of libexec/joetoo_kwin_rdp_launch.py and libexec/joetoo_kwin_rdp_target.py`.
The committed change comprises five files, 5,143 insertions and 364 deletions:

- `libexec/joetoo_kwin_rdp_launch.py` (#15)
- `libexec/joetoo_kwin_rdp_target.py` (#16)
- `tests/test_rdp_launch.py` (four added regression methods)
- `.agents/skills/joetoo-pylint-remediation-procedure/SKILL.md`
- `task_1.9/step1.9-source-stabilization_comment_audit_prompt.md` (next VNC targets)

Evidence below consolidates the earlier delivered remediation bundle records
and the maintainer's gmki91 command transcripts, including native development
launch/screenshot, registry inspection, restart and recovery. The documentation
record is subsequent to the signed source commit; it does not change source or
claim new host-side tests by the cloud collaborator. Private endpoint and
session details are omitted. See [ledger](step1.9-comment-readability-audit-ledger.md),
[HANDOFF](HANDOFF.md) and [README](README.md) for current scope and next work.

## 1. Initial lint remediation and separate correctness scope

Original environment: `validate_scripts-1.0.22`, Pylint 4.1.3, astroid 4.3.4,
Python 3.14.10 per earlier remediation evidence. Baseline launcher 243 findings
(7.50/10), target 12 (8.65/10). Original focused RDP suites: 219/219 passed
(18 target, 46 launch, 102 broker, 53 configured).

The accepted lint patch was bounded M1–M8/J1–J8: wrap 99 reported long lines,
expand compact statement suites, convert 29 keyword-only dict constructors,
add 19 missing docstrings plus two named local-function docstrings, replace
two assigned lambdas, remove redundant pass/unused assignment, rename two
unused callback arguments, explicitly chain cancellation `from None`, and
use tuple membership. The original accounting anticipated 189 corrections
and 66 justified suppressions; this is remediation accounting, not a measured
final suppressed-message inventory. A residual C0321 compact `for` suite was
subsequently expanded in `configured_frontend()` with AST parity.

Retained rationale: three duplicate-rejecting dict constructors; nine lazy
imports preserving standalone validators and avoiding eager reciprocal
imports; three exact RuntimeError and one exact str check; 22 broad
exception boundaries; 26 complexity waivers; launcher module-length waiver;
and injected adapter protected access. The Boolean policy uses identity with
the two bool singletons, rejecting numeric booleans, unsupported strings and
objects spoofing `__class__`. This preserves strict Bash/JSON/Python input
policy rather than accepting an arbitrary truthy value. No generic exception
or complexity refactor, protocol change or Version 2 decomposition was
introduced. The final actual lint results, rather than the estimate, establish
both modules at 10.00/10 (Ok, no unsuppressed findings).

The producer's original bounded failure-injection probes demonstrated three
pre-existing raw descriptor leaks on wrapper construction and, in one case,
an incorrectly positive resources-released receipt. These were separated
from the mechanical lint task and corrected with explicit raw ownership:

| Site | Failure/correction and invariant |
|---|---|
| `launch_registration()` | stdout log raw descriptor remains owned independently of its file object; independent cleanup of wrapper, descriptor, pidfd and bus; close failure contributes to negative cleanup receipt; no change to enrollment/continuation authority |
| `_private_json()` | explicit `closefd=False` and raw close on wrapper/write/flush/fsync failure; temporary entry cleanup and prior record preserved on pre-replace failure |
| `configured_frontend()` | raw worker stderr descriptor released in `finally` even when wrapper/spawn fails; no unintended worker startup, cancellation/identity/signal-restoration contract retained |

Three `DescriptorOwnershipTests` methods reproduced four failing assertions
in the producer probes (registration includes a close-error subcase), then
passed after the corrections. The maintainer's complete local preflight and
actual patch application passed, with 222 focused tests, both actual lint
scores at 10.00/10, matching bytes, no changed modes and exact intended paths.
The target was not changed by this second patch. The lint skill was updated
for bounded early comparable failure probes, exact modes, compact suite
accounting, Boolean spoofing and actual lint/full-preflight gating.

## 2. Personal block-level audit and executable-equivalence evidence

The maintainer personally reviewed the complete two modules function by
function, with docstrings and adjacent nontrivial block explanations rather
than merely function metadata. Reviewed contracts include:

- Launcher defaults and validation, development/configured argv/environment,
  native backend/profile resolution, bounded log evidence, `/proc`/pidfd
  identities and lifecycle, executable trust, D-Bus unique-owner pinning,
  registration, cancellation, continuation proof, placement and timeout
  budgets, failure diagnosis, private JSON/control records, frontend/worker
  supervision and handoff, CLI entry/exit behavior.
- Target endpoint grammar and IPv4/IPv6/DNS normalization, redacted errors,
  defaults and strict numerical/Boolean/security policies, sizing and security
  argv mapping, registration-bound delegation and positional offline CLI.
- Documentation distinguishes actual backend evidence from environment policy,
  local registration/placement from remote authentication, temporary
  descriptor ownership from process ownership, and conservative cancellation
  or cleanup uncertainty from successful release. FreeRDP 3.32.1 provenance
  remains; obsolete Stage 2 commentary is removed/reworded where appropriate.
  Intentional lint directives and ordering are retained; the positional
  `DEFAULTS`/`X11_DEFAULTS` declaration order is a shell CLI contract.

During the personal edits a stray `k` in `kdef sizing_arguments(data):` at
then-line 335 caused target parsing to fail and three dependent launcher
import diagnostics (E0001). Removing only the typo restored both actual
10.00/10 pylint ratings. This was a commentary-stage transcription error,
not a runtime-policy redesign. The maintainer's focused suite passed 222/222
and the full development run passed 1,138 Python (164.000s), 180 JS
(222.970ms), and the 16-file installer check. Whitespace and mode checks passed.

The saved pre-commentary source copies were missing at the suggested path.
Previously captured baseline test/hash evidence was not missing. The actual
applied patches were retained, permitting independent full-source
reconstruction without editing the real checkout:

| Artifact | SHA256 |
|---|---|
| `rdp-pylint-remediation.patch` | `c9e215a7462a39a2fcabbe0de86382d83a8014f21bf8ffb5d16c30f56f9e1c97` |
| `rdp-descriptor-correctness.patch` | `e450f75c75f00a004932becdace67ab00b40e5e3da7b51a741afc2a96e2ba799` |
| post-lint launcher | `c93d76807eb05deaf077cd947d07f0a7c1791d3874d2af8c32e780a277c06854` |
| post-lint target (unchanged by descriptor patch) | `c2fbc008daea973f64561d93882f322546c2c898a114d7773e5bc6d10c798391` |
| reconstructed pre-commentary launcher | `af21d8ac6963f2aae30e7e9eefd09c526dc4c00407177fa05100db8935286f87` |
| reconstructed pre-commentary target | `c2fbc008daea973f64561d93882f322546c2c898a114d7773e5bc6d10c798391` |

Reconstruction used `git archive` of the four affected paths at `517624c`,
a temporary Git index with no commit, then `git apply --check --index
--whitespace=error` and actual verbose `--index` application of each patch
in original order. Both patches applied cleanly to every intended path.
The known initial 100644/100755 fixture-mode warnings recurred on the first
patch; actual checkout `git diff --summary` was empty. No mode change was
required or made. Both reconstructed hashes match the prior bundle records.
The retained local fixture is `~/Downloads/joetoo-rdp-baseline.jDd2Fifc`.
The original bundles were `joetoo_kwin_517624c_rdp_pylint_remediation-v1.zip`
and `joetoo_kwin_517624c_rdp_descriptor_correctness-v1.zip`; the latter's
actual patch was generated by its preflight and retained in the extraction
folder, not stored inside the original ZIP.

Complete AST comparisons removed actual module/class/function docstrings
and ignored source positions, not arbitrary executable statements:

```text
PASS: joetoo_kwin_rdp_launch.py: executable AST equivalent
PASS: joetoo_kwin_rdp_target.py: executable AST equivalent
=== BASELINE RECONSTRUCTION AND AST COMPARISON PASSED ===
```

This establishes structural parity for the personal comments prior to the
last separately authorized functional edit below, not raw AST identity or
an assertion of full behavioral equivalence in all environments. For future
audits retain exact corrected source bytes and hashes before personal editing;
retain applied patches and acceptance evidence as independent custody.

## 3. Final distinct `main()` descriptor correction and regression

The personal launcher review identified one additional pre-existing pattern:
`with os.fdopen(os.dup(args.job_fd)) as stream:`. If `dup` succeeds and wrapper
construction raises before taking ownership, the duplicate has no explicit
release path. The maintainer authorized and implemented this narrow change:

```python
fd = os.dup(args.job_fd)
try:
    with os.fdopen(fd, closefd=False) as stream:
        raw = stream.read(65537)
finally:
    os.close(fd)
```

Preserves original caller descriptor ownership, existing text-mode character
read budget and following JSON validation. It does not convert the character
limit to a byte limit, change transaction policy or add a live dependency.
Compilation, whitespace and 10.00/10 launcher lint passed, as did all 49
existing launcher tests. A fourth regression method was then added via
`rdp-main-descriptor-regression.patch` (51 lines; no production edits):
`DescriptorOwnershipTests.test_main_fdopen_failure_releases_duplicate`.
Real descriptors, mocked wrapper failure and fake D-Bus module check that
the original exception propagates, the original descriptor remains open,
the duplicate is closed (`EBADF`), and no bus connection is attempted.
Test cleanup releases the leaked descriptor even during the negative control.

The first attempted negative control did not discover the new method because
the patch had not been installed; no test ran and that attempt is not evidence
of the defect. After installing the patch the maintainer ran the same method
with the reconstructed baseline module injected into the current test suite:

```text
AssertionError: OSError not raised : duplicated job descriptor remained open
Ran 1 test in 0.002s
FAILED (failures=1)
PASS: expected baseline descriptor leak reproduced
```

Against the current corrected working-tree launcher the same method passed
(`Ran 1 test in 0.001s`, `OK`). The negative and positive controls establish
the exact failure and correction; this is not a comment-only AST claim for
the final launcher. No additional identified descriptor-wrapper defect remains
open in the accepted RDP scope. This is not an exhaustive proof against all
possible OS/resource failures.

## 4. Final local validation and deployment transcript summary

| Maintainer check on gmki91 | Result |
|---|---|
| `python3 -m py_compile libexec/joetoo_kwin_rdp_launch.py` | PASS after final functional correction |
| `validate_scripts -l libexec/joetoo_kwin_rdp_launch.py` | 10.00/10, Ok (1.976s real; 2.080s total final invocation) |
| `validate_scripts -l libexec/joetoo_kwin_rdp_target.py` | 10.00/10, Ok (0.607s real; 0.720s total final invocation) |
| `test_rdp_target.py` | 18/18, 5.430s |
| `test_rdp_launch.py` | 50/50, 0.117s |
| `test_rdp_broker.py` | 102/102, 0.550s |
| `test_rdp_configured.py` | 53/53, 24.297s |
| Focused RDP suites (unittest discovery) | **223/223**, all OK |
| Full Python `restart_joetoo-kwind test` | **1,139/1,139**, 163.904s, OK |
| Full JavaScript | **180/180**, 218.270ms, 0 failures/cancellations/skips/todo |
| `git diff --check`; `git diff --summary` | PASS; no output, no file-mode changes |
| Expected pre-record modified paths | Four; 5,140 insertions and 362 deletions before VNC prompt edit |
| POC installer `--update` | Success; 16 user-owned files; OpenRC allowlist correct |
| Broker service stop, script unload, start | Success; native managed-close effect already available |
| Final POC `--check` | Earlier (1,138-test run) success; final excerpt omits the tail, so no new final `--check` result claimed |

Final restart backed up the pre-last-fix installed launcher at SHA256
`faf85b31d47a72eae1fb6fc43961423294c0fb6a33d107d55b8e5a24b6c132d5`.
This is the prior installed version, not the final source hash.

The cloud collaborator reconstructed the final sources from the complete
maintainer-supplied commented attachments, applying only the reported target
typo correction and final `main()` edit. Both compiled in isolation and
matched the commit-pinned GitHub blob IDs exactly:

| Accepted path | Git blob at `07c59de` | SHA256 (complete reconstructed bytes) |
|---|---|---|
| `libexec/joetoo_kwin_rdp_launch.py` | `cecc6dbfbda3f065d6d676c1edf63b748309fdac` | `0d37ba81ca1ff4d290879a468c83977f19f7a74976158a5e0cae418d9b97ebfa` |
| `libexec/joetoo_kwin_rdp_target.py` | `2104d671bbf2c1814a381a662fd0249b4551698a` | `fbc8b0c0bafab22c22d5eedd40f4bb5112cb1b9680fa51307f5d60267238eb92` |

Additional committed blob identities: `tests/test_rdp_launch.py`
`2232fe41a6075ec37a742ebee7e7f5a3aa9bc743`; pylint skill
`058e40e19d01e57483abaeb11bbf8a514775d190`; VNC prompt
`401b9f7760955c5ad50f15f6f50d5002f892da35`.
No new producer lint/full regression or host deployment is claimed.

## 5. Native configured layout and broker restart/recovery

Before the final `main()` edit, the maintainer ran the source CLI
`./joetoo-kwin -o` (build 1.0.22) with configured 1920x1080 display and
90% terminal width budget. The plan on desktop 4 had four panel entries
and an explicit RDP under-layer entry. Warning: explicit layers exceed
ordinary budget 5/4; the maintainer confirmed and continued. Twenty existing
KWin desktops were adequate. The plan and reported panel placement:

| Slot | Role | Planned x,y | Planned width×height | Managed ID |
|---:|---|---|---|---|
| 1 | Konsole SSH panel | 38,21 | 854×491 | win-072 |
| 2 | Konsole SSH panel | 911,21 | 854×491 | win-073 |
| 3 | Konsole SSH panel | 38,522 | 854×491 | win-074 |
| 4 | Konsole SSH panel | 911,522 | 854×491 | win-075 |
| 5 | SDL FreeRDP under | 19,10 | 1881×1015 | win-076 |

Four terminal after-placement geometries matched the plan; the RDP registry
record confirms placement succeeded; no independent measured RDP geometry is
claimed. Screenshot showed the RDP desktop/login interface behind the four
panels after the frontend returned. `Initializing desktop [4] stack/focus`
completed; entries completed 5, failed 0, skipped 0, incomplete cohorts 0;
configured layout 5/5 completed. The warning did not block the intentional
explicit-layer plan. This is native development-window evidence, not a
remote-authentication check. The later final restart is not a new full
configured launch; it recovered the existing cohort.

`ListManaged`, `RegistryStatus`, `./joetoo-kwin -l` and `-s` confirmed:

| Registry property | Before launch | After launch | After final restart |
|---|---:|---:|---:|
| Managed / present | 1/1 | 6/6 | 6/6 |
| Missing / uncertain | 0/0 | 0/0 | 0/0 |
| Successful requests | 1 | 6 | 6 |
| Pending/running/failed/timeout/ambiguous | all 0 | all 0 | all 0 |
| Observed windows | 11 | 17 | 17 |
| Observation revision | 26 | 60 | 38 |
| Observation source | original | unchanged | new after restart |
| Observation synchronized | true | true | true |
| Placement transaction | IDLE | OK | IDLE |
| Recovery | ready | ready | ready |
| Initial layout / managed close active | false/false | false/false | false/false |
| Viewer cleanup uncertain | false | false | false |

The previous desktop 3 slot 1 `win-064` and all five desktop 4 entries retained
identical managed IDs, request IDs, window UUIDs and desktop/slot assignments
across restart. All six remained `present` / placement `succeeded`; connection
status became `unknown`, appropriately not claiming remote connection health.
Post-restart broker returned `recovery: ready` with no uncertainty flags. No
post-restart native remote authentication, new viewer launch or Wayland-specific
run is claimed by this increment. This supports preservation of managed
windows on broker restart, consistent with the existing recovery contract.

## 6. Disposition, limits and next action

Both #15/#16 are **ACCEPTED** by the maintainer, not merely lint/test validated.
The final source commit is signed/pushed; this record closes the task ledger
at 17/27 accepted with 10 pending. No repeat of RDP, recovery F1–F3, persistence
or shared-helper acceptance is required. Preserve documented deliberate
complexity and failure-boundary waivers; Version 2 decomposition remains
separate. Existing default-reference mismatch (plan initial 1024x768 versus
reference 800x600) and complete source/installed helper closure remain separate
Step 1.9 integration tasks, as already tracked in the ledger/HANDOFF.
This evidence does not establish upstream parity, a source tarball, ebuild,
Portage installed-image closure, installed-path native Wayland/X11 smoke QA,
remote authentication or a new release acceptance.

Next: #17 `libexec/joetoo_kwin_vnc_launch.py`, #18
`libexec/joetoo_kwin_vnc_target.py`, #19 `libexec/joetoo_kwin_vnc_identity.py`,
under the maintainer's [already pushed audit prompt](step1.9-source-stabilization_comment_audit_prompt.md)
and repository skills. Establish/retain exact baseline bytes and test/lint
results, cover block-level comprehension, separate lint/functional remediation
from readability, perform scoped regression and complete AST verification,
and obtain explicit maintainer acceptance. Then continue #20–#26 and related
CMake commentary. No VNC source changes or new VNC defect claims in this record.
