# Step 1.9 — native C++ readability acceptance (#24–#26), 2026-12-03

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

## Scope and disposition

**ACCEPTED: 27/27 curated production source files.** The maintainer completed
personal review of #24 `adapter.cpp`, #25 `x11.cpp`, #26 `channel.h`, ran the
native validation on gmki91, and signed off, signed, committed and pushed all
three files at `6b972b9a90fc87ddfada3474d15620e911f4e713` (2026-12-03, 21:35:32
-0500). The parent was `49fe2f6b11e139938384a7e210c7d33f26b64aa0`.
GitHub independently reported a valid cryptographic signature, the expected
parent, the exact three changed paths and tree
`1bb30220a7bcf4d9ee845d79a8364ebaee1ea715`. The reported status after push
was clean. This closes the **production-source
comment/readability audit**, not Step 1.9, source transfer or packaged-path QA.
See [ordered audit ledger](step1.9-comment-readability-audit-ledger.md) and
[prior remediation/F1 evidence](step1.9-native-cpp-remediation-evidence-2026-12-03.md).
The historical remediation acceptance at `c5388fc` remains unchanged.

The source review included full-file formatting, dependency rationales,
Doxygen contracts and inline educational explanations: pointer/reference
syntax, lambda captures, Qt connection lifetime, short-circuit ordering,
JSON initializer lists, casts, XCB ownership and asynchronous request/reply
semantics, RAII and the authenticated helper protocol. No protocol, ABI,
application-signal policy, deadline, dependency or build-policy change was
intended. CMake commentary was validated earlier; B1–B4 are separate.

## Chronology since the earlier handoff

1. `3d6106a8b751617bb8a1c88ab43e149a64ddbec7`: initial C++ commentary and
   reusable Cppcheck workflow. Maintainer evidence reports 174/76/29 added
   comment lines (279 total), all original lines and suppression targets
   retained, eight compiler-preprocessed translation units identical after
   normalization, both compositor builds, four expected unsuppressed
   findings, zero residual project findings, 31/11 external SDK findings
   and 65/65 focused regressions. The baseline and candidate isolated
   checks both passed, as did the actual checkout. Logs under
   `~/scratch/joetoo-kwin-cpp-audit/` include
   `comments-validation-e0yp1kzp/baseline/cppcheck-unpwhqfr`,
   `comments-validation-e0yp1kzp/candidate/cppcheck-vdlpm22w`, and
   `cppcheck-8oo_qbot`. Separate CMake comment verification is recorded in
   the prior handoff (both builds, pinned report, 65 regressions).
2. `477f03fa33bbf90321e7ecade26aff7219f7e409`: maintained native README and
   exact archived historical predecessor, archive index, task records and
   strategy. The maintainer supplied the v3 generator/preflight, actual
   application and independent verification transcript: seven documents
   changed, nine pinned native/workflow inputs preserved, checksums and
   whitespace checks passed. Earlier v1/v2 preflights stopped on missing
   prior bundle and changed CMake baseline, respectively; do not reuse them.
   The maintained README is curated; its archived predecessor is not.
3. `49fe2f6b11e139938384a7e210c7d33f26b64aa0`: signed/pushed metadata.json and
   native README readability acceptance. Metadata uses an ordered string
   array `X-Joetoo-Purpose` (JSON does not permit comments) and standard
   `KPlugin.Copyright` with `Copyright 2026 Joseph Brendler`, preserving
   `License`, `EnabledByDefault: false` and the existing plugin identity.
   Maintainer `python3 -m json.tool`, copyright grep and diff check passed;
   both builds, moc 69, expected suppression controls and 65 regressions
   passed (`cppcheck-i7nc7nsv`). The new metadata Git blob is
   `ada3a5a36ddc9110e1275e33c0d3cf3c930fa802`; native README blob
   `8e9a4e3d804da8eb21d1b6d9d0a20429148b8742`.
4. `step1.9-native-readability-v1.zip`: full-file readability continuation
   against the exact maintainer-uploaded adapter/helper working copies.
   The preflight and actual nested application succeeded with two target
   files, +486/-198, leaving the manually modified `channel.h` intact.
   It removed a duplicate `auto *w = effects->findWindow(m_uuid);` declaration
   inadvertently introduced during block-by-block review, restoring the
   single lookup from the earlier valid baseline; redundant comments were
   consolidated. Candidate hashes were verified. The initial actual lint
   run stopped in Wayland (`cppcheck-eh_mt2qb`) on an unmatched
   `useStlAlgorithm` suppression: wrapping the nonce loop moved the actual
   diagnostic to line 471 while the suppression targeted line 470. This was
   a delivery formatting defect, not maintainer application error.
5. The maintainer restored the one-line nonce loop immediately after its
   suppression, retaining rationale. Corrected hashes matched
   `572d7a31ea56927a21a6fd0afb2fce51e9ff73df81be2066d51ea650c940fd1b`
   (adapter) and `f9e76ab5a7efb93bc430b2b5ab0cc3147f3aa8440d04cf6a1a76fb8783ca5dda`
   (helper). Diff check and both variants, exact suppression controls,
   zero helper diagnostics and 65 regressions passed (`cppcheck-6cbbp7md`).
   The original v1 candidate checksums intentionally no longer describe
   the corrected adapter; do not reapply the original bundle.
6. Maintainer finished the personal review, adding further accurate C++
   and XCB educational comments, then ran the final wrapper
   (`cppcheck-ha_noiw9`). The final diff check was clean and the maintainer
   signed and pushed `6b972b9`, +616/-227 across the three files. All three
   files are formally accepted; no repeat of the 27-file audit is required.

## Accepted source identity

| File (mode 644) | SHA-256 from maintainer before commit | Git blob at `6b972b9` |
| --- | --- | --- |
| `adapter.cpp` | `f19cfa4a126bc589533f497748491414bccdc13047a253b17b4ed7948163b8d2` | `ea86fdddad1a501e0bb2095ff8fecf94e424b6dd` |
| `x11.cpp` | `f9e76ab5a7efb93bc430b2b5ab0cc3147f3aa8440d04cf6a1a76fb8783ca5dda` | `8810d5cc0b8da415bfa2f5858c5a8953c78a1b08` |
| `channel.h` | `ef62dd3e53fa03dd9e583690fe29d7b727629c9c38848e1e4056d1bdcc1651bb` | `48cc52a48c7234706e4a1884784abc0635fbcd43` |

The cloud collaborator retrieved all three complete files from GitHub at
`3d6106a` and `6b972b9` and compared lexical tokens (excluding whitespace and
comments, preserving literals). `x11.cpp` (1,598 tokens) and `channel.h`
(231 tokens) matched; `adapter.cpp` (3,379 → 3,383 tokens) differed only by
these two brace pairs around existing single-statement conditionals:

- Destructor: `if (m_atomSequence && effects->xcbConnection())` encloses
  the existing `xcb_discard_reply(...)` statement.
- `Inspect()`: `if (!valid(w) || w->window()->resourceClass().toUtf8().size() > 256)`
  encloses the existing unsupported-state return.

This is a full-source lexical comparison, not a new compiler-expanded
translation-unit comparison. The eight-unit preprocessor parity above
belongs to the earlier comment-only checkpoint, not the final accepted
bytes. The final host build and focused tests independently validate the
accepted sources; no fresh full Python/JavaScript suite, live close,
installation or packaged-path QA is claimed for this checkpoint.

## Final maintainer validation (gmki91)

Command: `tools/joetoo-kwin-cppcheck --variant both`

Logs: `~/scratch/joetoo-kwin-cpp-audit/cppcheck-ha_noiw9`.

| Check | Wayland | Native X11 |
| --- | --- | --- |
| CMake configure/build | exit 0 | exit 0 |
| Qt moc revision | 69 | 69 |
| Adapter preprocessing/check-config | exit 0 | exit 0 |
| Raw project diagnostics | 4 expected | 4 expected |
| Inline-suppression project diagnostics | 0 | 0 |
| External SDK diagnostics | 31 | 11 |
| Helper unsuppressed diagnostics | 0 (exit 0) | 0 (exit 0) |
| Shared focused regressions | 65/65 | same run |

The adapter raw and suppressed Cppcheck subprocesses exited 2 due to the
expected inventory (raw project and/or external SDK findings); the wrapper
classified them and passed. No unmatched suppression remains. Final project
findings without suppression in both variants:

| File | Line | Rule | Count |
| --- | ---: | --- | ---: |
| `adapter.cpp` | 490 | `useStlAlgorithm` | 1 |
| `channel.h` | 47 | `cstyleCast` | 1 |
| `channel.h` | 62 | `cstyleCast` | 1 |
| `channel.h` | 62 | `dangerousTypeCast` | 1 |

Wayland compilation database SHA-256 (original, derived):
`8f3453c23f49299d81efcbe26baff79b7fec9d3b4d20e402f1847757296c1195`,
`4a098ead2276fd9e5f6c1a8f661b8660477dd5c2e763766ef69fafef3399755c`.
Native X11 (original, derived):
`9986cbfb927b518f74305f08918270bbe70ee5b62062782a1a63d90bfdac19bc`,
`ef44e1e5778f00ed652ae95529d6339d1ca9d4de1e701df7b79567d2ba2f73ff`.
These are identities of validation databases, not source hashes.

Selected verbatim final transcript lines (full logs retained on gmki91):

```text
Verified Qt moc revision: 69
Project diagnostics: [{'file': 'adapter.cpp', 'line': 490, 'rule': 'useStlAlgorithm', 'count': 1}, {'file': 'channel.h', 'line': 47, 'rule': 'cstyleCast', 'count': 1}, {'file': 'channel.h', 'line': 62, 'rule': 'cstyleCast', 'count': 1}, {'file': 'channel.h', 'line': 62, 'rule': 'dangerousTypeCast', 'count': 1}]
Project diagnostics: []
PASS: wayland, x11; 65 regressions; logs /home/joe/scratch/joetoo-kwin-cpp-audit/cppcheck-ha_noiw9
```

Maintainer commit/push excerpt (personal email omitted):

```text
[task/joetoo-kwin-step1.9-packaging-integration 6b972b9] Accept native C++ comment and readability audit (#24-26)
 3 files changed, 616 insertions(+), 227 deletions(-)
   49fe2f6..6b972b9  task/joetoo-kwin-step1.9-packaging-integration -> task/joetoo-kwin-step1.9-packaging-integration
commit 6b972b9a90fc87ddfada3474d15620e911f4e713 (HEAD -> task/joetoo-kwin-step1.9-packaging-integration, origin/task/joetoo-kwin-step1.9-packaging-integration)
Date:   Thu Dec 3 21:35:32 2026 -0500

    Accept native C++ comment and readability audit (#24-26)
```

## Findings, dispositions and lessons

- Keep suppression rationale, directive and diagnostic target coupled.
  A whitespace-only transformation may preserve executable tokens while
  breaking a line-sensitive static-analysis directive; validate both the
  suppressed and unsuppressed configurations and reject unmatched directives.
- Base patch generation on the exact pinned Git objects and working bytes,
  not a previous candidate or a presumed old checkpoint. Verify preserved
  inputs, new paths, all applied messages and final hashes. Use isolated,
  commit-free fixtures; distinguish temporary from actual application.
- In structured commentless metadata, use supported descriptive copyright
  and license fields and validated namespaced extension properties. An
  ordered string array can carry multiline explanatory metadata without
  inventing JSON comments or numbered property names. Verify actual consumer
  compatibility, build and attribution checks. These lessons are proposed
  for the relevant reusable skills; no skill rewrite is implied here.
- Optional separate dependency review: `<fcntl.h>` in adapter and
  `<limits>`/`<string>` in helper appear unused directly; some adapter
  system declarations are reached through `channel.h`. Do not remove or add
  dependencies without checking exact SDKs and both builds.
- Separate correctness/portability candidate: `x11.cpp::sync()` compares
  the reply pointer with `nullptr` after `free(r)`. No correction was
  authorized or made in this readability pass. Investigate separately if
  warranted, not as a reopened comment audit.
- Provenance remains open: at `6b972b9`, `COPYRIGHT.exceptions` still lists
  `./native/managed-close/metadata.json` despite its new copyright field.
  Re-audit the exception and curated attribution with the real tarup gate;
  the metadata review and copyright grep alone do not establish tarball QA.

## Next action and boundary

Review and commit the administrative closure records on the current branch,
then maintainer PR/review/merge to `main` (regular merge preferred to preserve
individual signed acceptance commits). No merge has yet been claimed.
After merge and synchronization with `origin/main`, start the proposed
`task/joetoo-kwin-step1.9-native-build-integration` branch for the separately
reviewed B1–B4 build-policy work. Keep `task_1.9/` as the active task.

B1 KDEInstallDirs ordering and path comparison; B2 mandatory C++20;
B3 configurable exact SDK selection retaining the validated KWin 6.7.6
boundary; B4 coordinated common-helper build/install once. Verify both
variants and staged installation; reconcile the native README to actual
policy and paths. Preserve runtime inventory/CLI/OpenRC reconciliation,
SFTP/RDP documentation, release provenance, MANIFEST and upstream staging,
tarup, ebuild and installed-path/native smoke acceptance as separate gates.
No KWin 6.8 upgrade or Version 2 redesign is required by this record.
