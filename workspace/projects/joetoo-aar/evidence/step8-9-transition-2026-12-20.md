# Step 8 to Step 9 — standalone qualification on gmki91

**2026-12-20 · PASS.** The maintainer supplied the native terminal results
and confirmed correct ANSI colors in Phases 5A and 5B. The candidate is
ready for integration review. Header 1.0.17 provided dependencies. The
revised AAR family still came from the standalone candidate.

## 1. Source and review history

[Step 7 closure](step7-closure-2026-12-19.md) preceded merge of PR #44
at `1c3553918a07fc2aef5f1627ad1ba6648677ebde`. The merge reconciled the
shared delivery and maintainability guidance with PR #45. Work continued on
`task/joetoo-aar-upstream-integration` through `862444e`, `eb20ab5` and
`1ccb40b34004cfae1d4252e424cf2c1fbf9fb6db`.

The tested working tree included the three-file consumer patch and the
subsequent updater locale correction. The four differences from HEAD
were MANIFEST, evidence/SHA256SUMS, tests/consumers.py and tools/update-checksums.
The documentation checkpoint updates the inventory and checksums again.

### SHA-256 of the qualified files

```text
481059e0ae359ec0b866a354c3d4878aea56b14109f8b9c8c4f3547502565cbd  aar.sh
9adf64b39f30f1bee9a877161c6949db9532f4804d14ef58b03b6693a5255ce1  examples/visual.bash
b2c5f2a0a3db9324a6c49707e56081f40e82e8c3a4041d6a80a7832cee1df11d  tests/run.sh
efccff7a35892666c79efcadce517d381d29fece02c1c33c597e1653f8dc170f  tests/cases.sh
65f6982ce6e14137a7aba784aafceabc27342c6f1f0d8b50fd2e200527a3a7b8  tests/integration.sh
c5ef84a7714772837ece8eae4ed0245b5e64bd7a464e0c9097ce7b4d65b37efd  tests/stubs.sh
3462ac8f65699a984c84745df0a56efd76fb265450e34b3ad3659b6f73db7b08  tests/consumers.py
de1907a2b802672f9374478e89850eef7bc543c655ec8d4e7427a3502219d043  tools/update-checksums
```

### Upstream and installed dependencies

The upstream release commit was `eb473e7352fea15304306c55be517681241e0ada`.
The maintainer compared each file under `dev-util/script_header_joetoo`
with its `/usr/sbin` counterpart using `cmp`. All five matched byte for byte.

```text
ca28cd6be750e64b2abbf7f869c435b653b24547993822401bd8db5650d83743  script_header_joetoo
cbbff39706c10303f1592bd90d0bb51ca268cc2c814fa3cd3be3178af1faf574  script_header_joetoo_compat
28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b  script_header_joetoo_registries
705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15  script_header_joetoo_uiassets
8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600  script_header_joetoo_unicode
```

## 2. Focused consumer review

The SHA-256 of `joetoo-aar-consumer-1017-v1.zip` was
`ce78c262f53bfbcdd9c7f8b415d630593c1fdb50f2366b798aca98089c8c14f0`.
Preflight, actual application and independent verification passed.
The Python AST changed only at the main header digest. Lines 1337–1348,
4105–4135 and 4149–4189 were unchanged from upstream `3bddd385`.
Retain independent whole-file pins because the test executes selected lines.
Review those ranges again when Step 9 changes definitions.

The maintainer ran `python3 -B tests/consumers.py "$HOME/joetoo-upstream"`.
All ten identities and 39 synthetic Bash cases passed. The table preserves
the observed outcomes including deliberately nonzero exits.

| Cases | Observed outcome |
|---|---|
| Attach and decoder (7) | Attach success 0 and failure 77. Bare decoder exits 128 and 129. Guarded variants reach 77. Published decoder returns 128. |
| KWin helper (6) | For action 0, emit 0/42 yields 0/1. Action 37 retains 37 in both cases. Hypothetical bare errexit yields 129 and conditional invocation yields 37. |
| KWin reset (10) | Clean reset 0. Each of four reporting faults, four action failures and archival failure with a writer yields 2. |
| Legacy gates (7) | Published tarup, kernelupdate and init exit 0. Candidate exits 1, 0 and 77 respectively. Saved final action exits 0. |
| Cursor delivery (3) | Published CUF write fault returns 42. The candidate reports 32 for success and 33 for action 37. |
| Embedded copies (6) | Stale copy status exits 0 and immediate capture exits 1. cb and cbimg ignore position faults. Build tools and candidate propagate 32. |

These outcomes reproduce the [consumer dispositions](../QUALIFICATION.md#7d2-findings-triaged).
Keep Strategy A and migrate consumer policy incrementally. No live consumer
operations or QEMU boot were part of these tests.

## 3. Inventory and lint

Both checksum inventories and Git whitespace checks passed. Native
`validate_scripts` 1.0.28 passed contextual checks on aar.sh and
examples/visual.bash and ordinary lint on tests/run.sh and tools/update-checksums.
The latter initially raised SC2030 and SC2031. One script-level export of
`LC_ALL=C` now supplies both checksum subshells. The maintainer regenerated
the project hashes and verified both inventories after that edit.

The example's ShellCheck source hints resolve from the project root.
Case 04 scopes the no-message overrides to a single call. The launcher
rejects sourcing before initialization and checks both inventories.
The project list includes both static stubs. The separate upstream list
contains host-specific absolute names and is checked independently.

## 4A. Eight-shell regression

The initial run `evidence/run.KAoySJ` stopped at the Yash baseline before
candidate integration. The paired probe `evidence/run.yash.UulIwW` on Yash
2.61 showed that under C (ANSI_X3.4-1968) the main header and UI assets
failed parsing with status 128 and the baseline returned 2. The warning
glyph at UI assets line 202 is intentional. All five parses, asset sourcing
and the baseline passed under C.UTF-8. The explicit UTF-8 run
`evidence/run.HCQAIJ` also passed. Preserve the Unicode assets.

For the final run, TEST_HEADER_DIR pointed to the upstream header directory.
With TEST_LOCALE unset, the maintainer invoked `LC_ALL=C sh tests/run.sh`.
The runner exports `LC_ALL="${TEST_LOCALE:-C.UTF-8}"`. This verifies its
UTF-8 default under an inherited C locale. It makes no claim that Yash
can parse the Unicode source under an explicitly selected ASCII locale.

| Invocation | Syntax and suite | Bare calls | Integration | Nounset source / calls |
|---|---|---|---|---|
| `sh` | PASS | PASS | PASS | 0 / 0 |
| `bash --posix` | PASS | PASS | PASS | 0 / 0 |
| `busybox ash` | PASS | PASS | PASS | 0 / 0 |
| `dash` | PASS | PASS | PASS | 0 / 0 |
| `ksh` | PASS | PASS | PASS | 0 / 0 |
| `mksh` | PASS | PASS | PASS | 0 / 0 |
| `yash` | PASS | PASS | PASS | 0 / 0 |
| `zsh --emulate sh -f` | PASS | PASS | PASS | 0 / 0 |

Each invocation passed five syntax checks plus the suite. Success,
implicit success and without-errexit cases returned 0. Action, reporting
and combined failure returned 37, 1 and 37. Normal, cursor, metadata,
text-fault and log-fault integration tests each returned 0. The maintainer
checked individual pass lines and all 16 probe results separately.

```text
PASS bash-default-log-fault (exit 0)
PASS shellcheck-posix (exit 0)
Qualification failures: 0
Qualification log: evidence/run.summary.u77txR/qualification.log
PASS Phase 4A
```

Detailed native output stayed on gmki91 under `evidence/run.EcP4KA`.
The local run directories are excluded from publication.

## 4B. Decoder sweep

The verified external driver `joetoo-aar-help-pages-v1/extended-checks.sh`
had SHA-256 `fb3655c49fef0a71c09ed0b242f1e97a718d9914b4d4475890b33d0c91128f13`.
It loads the candidate and test stubs. The eight invocations above ran it
with ordinary Bash in place of Bash POSIX mode. Each covered 256 return
bytes times 16 detail combinations, including all flags set. These are
4,096 distinct inputs repeated across eight invocations.

Each invocation printed the following results.

```text
PASS help failed write
PASS paired returns
PASS ordinary vs reporting failure
PASS all 4096 masks, flag presence, counts, returned byte, current delivery
```

The maintainer counted eight completion lines and verified project hashes.

```text
Decoder qualification log: evidence/run.decoder.gTcUAT/decoder.log
PASS 32768 decoder combinations
PASS Phase 4B
```

## 5. Interactive acceptance

Phase 5A ran `./examples/visual.bash` on xterm-256color, 126 columns,
UTF-8 with Unicode enabled. All nine outcomes matched. Numeric columns
below follow the order rc, action, mask and detail.

| Cases | Values | Observation |
|---|---|---|
| 01, 05 | 0 0 0 0 | Unicode and ASCII success |
| 02, 06 | 1 1 1 0 | Expected action failures, both indicator styles |
| 03 | 0 0 0 0 | Payload on its own line between announcements |
| 04, 04b | 0 0 0 0 | Suppressed description and direct indicator |
| 04c | 0 0 0 0 | Payload before retrospective result |
| 07 | 0 0 0 0 | Filtered label absent, numeric summary present |

Phase 5B displayed `--help` for right_status, handle_result,
decode_right_status and j_aar. With UNICODE_DISABLE enabled, `j_aar -h`
displayed ASCII section markers. The maintainer confirmed correct ANSI
colors in both phases. The explicit diagnostic used mask 129 and detail 768.

```text
Unexpected case results = 0. Inspect colors and alignment.

 * report mask 1: action returned nonzero
!! report mask 128: result emission failed
!! report mask 256: descriptive text delivery failed
!! report mask 512: indicator delivery failed

rc=129 drs_ret=129 drs_detail=0
PASS Phase 5B numeric checks
```

The decoder preserved the supplied return byte. The zero delivery detail
describes the current explanation. See [safe techniques](../docs/safe-techniques.md)
for saving related results together. [HANDOFF](../HANDOFF.md) covers the
signed checkpoint, direct integrated testing and release boundaries.
