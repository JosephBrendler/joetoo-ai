# Step 1.9 — source staging and AAR maintenance evidence (2026-12-05)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition:** Development-only staging-tool refactoring is technically
validated and ready for explicit maintainer acceptance. Source-release
preflight is still blocked by the native CMake copyright-heading check;
complete provenance and release-relative documentation review remain open.
No new commit, PR, tarball, ebuild or installed-package acceptance is claimed.
This record does not reopen the accepted 27/27 production-source audit.

## 1. Identity and transition

- Repository: `JosephBrendler/joetoo-ai`, `workspace/projects/joetoo-kwin/`.
- Maintainer merged [PR #40](https://github.com/JosephBrendler/joetoo-ai/pull/40)
  and deleted the runtime-integration branch; `main` advanced from `fd6b0e0`
  to `53671af1675e723115a87cb6270589e05001df1f`. The maintainer verified
  that baseline and created `task/joetoo-kwin-step1.9-source-release` with
  a clean working tree. Final runtime-integration administrative closure is
  merged; the accepted R1–R6 and BI evidence remains authoritative.
- Current work: source release and subsequent production packaging after
  development/source-stabilization closure. The existing packaging contract
  labels the source/tarup and ebuild portions Phase 1 and Phase 2 respectively;
  current dispatch follows the same ordered gates without changing that
  contract or the architecture's numbering here.
- Current local HEAD confirmed in the 2026-12-05 preflight excerpt:
  `53671af1675e723115a87cb6270589e05001df1f`.
- Only `tools/joetoo-kwin-stage-upstream` was reported modified in the
  staging-tool application transcript. It is not a curated release input.
  No MANIFEST, runtime, configuration or native implementation change was
  included in the AAR patch.

## 2. Initial human-operated source transfer (2026-12-04)

Full maintainer transcript: [initial native staging and PR #40 transition](step1.9-source-staging-initial-native-2026-12-04.txt).
The tool reported build `1.0.22` on `gmki91`. The source was the development
project and the destination was `/home/joe/joetoo-upstream/dev-util/joetoo-kwin`.
The curated MANIFEST remained 53 entries, including the source README rename.

| Mode | Operations | Failed | Result |
| --- | ---: | ---: | --- |
| `--plan` | 108 | 0 | Read-only plan |
| `--apply` | 268 | 0 | Selected bytes and modes matched |
| `--verify` | 108 | 0 | All selected files matched |
| `--release-check` | 112 | 1 | CMake copyright heading failed; tarup prohibited |

The apply run retained previous file versions at
`/home/joe/.local/state/joetoo-kwin-source-transfer/backups/20261204-224607-AwDHJoWJ`.
License manifests, packaged path markers and unlisted-file check passed the
initial preliminary release checks. This was not a complete licensing review.

## 3. Staging-tool maintenance findings and agreed disposition

The former `run_step()` allocated a temporary stdout/stderr transcript for
every instrumented operation, reported the outer result first, and replayed
the transcript at info severity. At default notice verbosity, this suppressed
planning decisions, internal AAR messages and even error-severity diagnostics.
A higher-verbosity native run demonstrated the nested ingestion message only
*after* the outer success line. The original four-mode run allocated 596
transcripts in total (108 + 268 + 108 + 112), without a need for output capture.

The maintainer revised MANIFEST and release-filename ingestion, converted raw
operational diagnostics to `j_msg`, reviewed comparison severities, and approved
removal of `run_step()` without adding a replacement accounting wrapper.
The final patch uses direct action calls, the established silent-act or
visible-act AAR idioms as appropriate, and explicit application-level counters.
Self-reporting helpers retain their internal reporting while callers announce
and report the whole action. No transcript allocation/replay, extra quietness
argument, or `record_step()` abstraction remains. The actual off-repository
backup directory and rsync update/backup/verification policy remain intact.

`load_manifest()` reads all physical rows directly with `readarray`, preserves
line numbers and the existing grammar, rejects empty/comment-only/invalid or
duplicate-target input, and populates the existing arrays in the current shell.
`check_no_unlisted_files()` reads NUL-delimited filenames with `mapfile`, reports
its count, rejects an empty enumeration, and reports unlisted names as errors.
`file_parity()` checks each stat status independently and distinguishes normal
non-parity from operational failure. Its first-result statuses are:

| Status | Meaning |
| ---: | --- |
| 0 | Content and permission modes match |
| 1 | Content differs (info) |
| 2 | Permission mode differs (info) |
| 3 | Source missing or unsafe (err) |
| 4 | Destination missing or unsafe (err) |
| 5 | Content comparison failed (err) |
| 6 | Source mode determination failed (err) |
| 7 | Destination mode determination failed (err) |

`plan_file()` displays UNCHANGED, WOULD CREATE, WOULD UPDATE or CONFLICT at
appropriate severity, and rejects operational comparison failures rather than
misclassifying them as update candidates. Verification rejects any non-parity.

Action and reporting statuses are distinct. The retrieved upstream header
(`script_header_joetoo`, master source reviewed during this increment) has
right-status bit 0 for action failure and bits 1–7 for reporting faults.
A nonzero action or reporting status counts as one failed application operation,
including combined failures; numeric action status and reporting bitmask are
printed for diagnosis. The caller decides whether to terminate initialization,
skip the affected transfer, or continue independent checks. A successful rsync
followed by a reporting fault still gets read-only parity verification; the
reporting failure remains counted and prevents overall success. An unsuccessful
rsync skips verification of that entry. No reporting failure is treated as
successful release readiness.

## 4. Patch and isolated producer verification

Delivered `joetoo-kwin-stage-upstream-aar-v1.zip` (patch + complete-source
preflight, checksum manifest and producer results). Target was the maintainer's
latest attached working file, not the historical committed version.

| Identity | SHA-256 |
| --- | --- |
| Exact attached working baseline | `6dd3e83031466b9482d1db177d298fd5f690ac9b9d7eff72529f63dca2b5f5e1` |
| Patched complete candidate | `f713f2207f5ed71f872148dfb665ccee73295f5de341e365986c86ccd59448a8` |

Patch inventory: one executable file, +228/-175 against the attachment.
The complete candidate was applied and checked in a disposable nested Git
fixture without a commit. Syntax, whitespace, shebang, mode and unrelated
file preservation passed; the archive and extracted checksums passed.
The retained producer results report 26/26 full-script scenarios and 11/11
parity/plan assertions, plus four identity rejection controls. The scenarios
used a controlled joetoo-header stub with real Git, filesystem and rsync
operations in disposable trees. The evidence-patch preparation independently
reconstructed the complete candidate from the original attachment and AAR v1
patch, confirmed its SHA-256 and passed `bash -n` in a disposable fixture.
All four expected 53-entry mode counts passed
(108, 268, 108, 112); backup preservation, rsync newer-file skip detection,
read-only tree preservation, bad MANIFEST handling, operational comparison
faults, reporting-only and combined failures, and continuation/transition
policies were exercised. This is not native terminal/cursor/logging QA.

## 5. Maintainer application and static verification on gmki91

The supplied local preflight excerpt shows all bundle checksums OK, exact
branch and HEAD, baseline SHA-256 and mode 0755, and all four negative
identity controls. It ends at the temporary fixture cwd; the final local
preflight PASS is not in the supplied excerpt. Subsequent real application
is independently evidenced: `git apply --check --whitespace=error` passed,
verbose apply said `Applied patch workspace/projects/joetoo-kwin/tools/joetoo-kwin-stage-upstream cleanly.`,
and the exact candidate SHA-256 check returned OK. The command block then
passed executable check, `bash -n` and `git diff --check`.

Against the historical HEAD (including prior maintainer edits), the reported
working-tree diff is one file, +351/-205 (556 changed lines); this is not the
smaller attachment-to-candidate patch count. `grep -nE 'run_step|record_step|SC2329'`
returned no matches. The unrelated SC2016 literal-path suppression was retained.

Two actual per-file native checks with `validate_scripts-1.0.22 -lC` reported
ShellCheck found and `tools/joetoo-kwin-stage-upstream` checked, `Ok`:

```text
Real: 0m1.409s  User: 0m1.325s  Sys: 0m0.084s (100.00%)
✨ done; result: (Ok ✅)
✨ validate_scripts complete. Total elapsed time (DD:HH:MM:SS:mmm): [00:00:00:01:525]

Real: 0m1.492s  User: 0m1.405s  Sys: 0m0.087s (99.00%)
✨ done; result: (Ok ✅)
✨ validate_scripts complete. Total elapsed time (DD:HH:MM:SS:mmm): [00:00:00:01:566]
```

## 6. Native post-patch reporting and functional verification (2026-12-05)

Full maintainer transcript: [native post-patch plan, verify and release check](step1.9-source-staging-aar-native-2026-12-05.txt).
All three native read-only runs used the installed joetoo header, tool build
1.0.22 and the actual source/destination repositories. Each reported 88
physical MANIFEST rows and 53 validated entries. Plan printed all 53
UNCHANGED decisions at normal verbosity; both verification passes checked
all 53 selected files. The observed operation counts are:

| Mode | Operations | Failed | Result |
| --- | ---: | ---: | --- |
| `--plan` | 108 | 0 | 53 unchanged |
| `--verify` | 108 | 0 | All selected files match |
| `--release-check` | 112 | 1 | 111 passed; expected CMake failure |

Representative output (spacing compacted):

```text
✨ Validate project-root curated MANIFEST
✨ Ingesting manifest (Ingested [88]) [ ✅ ]
✨ Validated [53] manifest entries from [/home/joe/joetoo-ai/workspace/projects/joetoo-kwin/MANIFEST]
✨ Validate project-root curated MANIFEST complete: (ok) [ ✅ ]
...
✨ Native CMake source copyright heading
✨ Native CMake source copyright heading complete: (Copyright heading check failed) [ ❌ ]
💥 Native CMake source copyright heading: action status [1]; reporting bitmask [1]
✨ Packaged CLI/service lookup paths updated
✨ Packaged CLI/service lookup paths updated complete: (ok) [ ✅ ]
✨ No unlisted files in tarup source tree
✨ Ingesting release input filenames in [/home/joe/joetoo-upstream/dev-util/joetoo-kwin] (ingested 53) [ ✅ ]
✨ No unlisted files in tarup source tree complete: (ok) [ ✅ ]
...
✨ Operations [112]; failed [1]
💥 Incomplete or conflicting transfer: do NOT run tarup.
```

The actual action-failed bit (1), correct temporal order, visible helper
messages and continued independent checks are observed. Native tests address
ordinary real-header rendering and action-failure reporting; they do not
inject an actual terminal/logging/reporting fault. No new native `--apply`
was run after the AAR patch. The earlier native apply and isolated post-patch
apply tests provide complementary evidence; run the next native apply when
reviewed source changes actually need transfer. No new full runtime-regression
or installed-package QA is inferred from this development-tool work.

## 7. Deferred findings and release blockers

- **Open, suspected framework issue (proposed SHJ-001):** `handle_result()`
  emits descriptive text using `emit`, then calls `right_status` and returns
  the latter status. If the first emit can fail without exiting and the later
  call succeeds, the first failure may be masked. This is a source observation,
  not a reproduced defect. Inspect emit's actual failure/termination behavior
  and exercise independent/combined failure paths before deciding on a fix.
  A component-local `dev-util/script_header_joetoo/ISSUE_tracker.md` entry in
  `joetoo-upstream` is proposed; maintainer incorporation is separate. No
  framework source change or actual tracker creation is claimed here.
- **Deferred staging hardening:** `find` errors in process substitution may
  yield a nonempty partial inventory without propagating the traversal error
  to mapfile. The documented human tarup listing/audit remains required.
  Negative `grep` checks in `check_packaged_paths()` conflate no match (1)
  and an execution error (2); prior byte/mode verification reduces risk but
  is not proof of successful grep. The CMake head/grep pipeline also retains
  its documented status limitation. These are existing bounded limitations,
  not regressions introduced by the AAR increment; investigate separately.
- **Current release blocker:** native CMake copyright-heading check fails.
  The preliminary review also identified missing copyright/SPDX headings in
  `ARCHITECTURE.md` and `joetoo-kwin-resident.js`; complete source provenance
  and exception/license consistency review of all 53 entries is still needed.
  Do not assign attribution merely to satisfy a checker. Review release-relative
  links and source README; then transfer reviewed corrections and repeat
  verification/release-check. No tarup until all required release gates pass.

The appropriate next actor is the maintainer: review and explicitly accept the
staging-tool source and these evidence updates, then resume final provenance
and documentation review on the source-release branch. Source tarball and
production Gentoo ebuild/installed-image QA remain distinct later gates.

## 8. Evidence custody

The linked native transcripts retain supplied content with trailing horizontal
whitespace removed and a final newline ensured for Git whitespace validation.
Original supplied-file SHA-256 (before that whitespace-only normalization):

- Initial transcript `Pasted text(20261205-035915).txt`:
  `e7ee9fe9cd97c1a6d95034a3d9af3242a1bd85d46f692ec82aefe1608a06103d`.
- Post-patch transcript `Pasted text(20261205-160111).txt`:
  `56aff27c6c5f23cb3338aacbbbb8cb3c058d18780295992e3fb8b0ccebf8fdab`.

The application/lint excerpts are from the maintainer's 2026-12-05 message;
producer test results are from the delivered AAR v1 bundle. All acceptance
and publication decisions remain with the maintainer.
