# Step 7 — final native acceptance and administrative closure

Date: 2026-12-19. Maintainer: Joseph Brendler. Native host: gmki91.
Repository: JosephBrendler/joetoo-ai; branch task/joetoo-aar-development;
draft PR #44. This record supports standalone candidate acceptance, not
approval of the PR, installation, or production deployment.

## Provenance and exact source identities

The maintainer signed and pushed the dependency migration checkpoint
`57dffb4b21507659fd700798ce25c4a54cab3c01` after native 1.0.16
qualification. See [baseline evidence](step7f-baseline-2026-12-19.md).
The subsequent 7F.2 interface delivery
`joetoo-aar-pr44-step7f2-interface-v1.zip` had SHA-256
`1bf3c27d5f595871e7f04d678a43631c0c03c8cd6a21af50b8cb148287bc6ef2`.
The maintainer verified the archive and all member digests, preflighted
the complete isolated fixture (11,930 checks), applied all sixteen
paths without skips, independently verified output bytes, inventory,
modes, index, syntax, whitespace and project checksums. The applied
patch changed 944 lines in and 395 out; no archive or graphic change.
The maintainer then ran the full native regression described below.

Signed, pushed checkpoint `1531f729dc6b05aa163769394c4c3d364ded7d57`
records the reviewed implementation and one additional comment (945
insertions, 395 deletions). The reviewer compared the sixteen changed
paths with the delivered candidate; fifteen match exactly. The only
source difference from the qualified candidate is the added comment
at line 822 of aar.sh:

```sh
    # (LEVEL, LABEL, COMMAND, [ARGS...] convey with "$@"
```

Removing exactly that line from the committed bytes reproduces the
qualified file byte-for-byte. The comment has no effect on execution.
The maintainer instructed that the comment be preserved and accepted
one final native lint check rather than repeating the unchanged
functional qualification. The closure delivery updates the checksum
ledger to match the committed bytes; it changes no executable source,
tests, archive, or graphic.

| Identity | SHA-256 |
|---|---|
| Native-qualified aar.sh before comment | 550c14bdc11c664626d8a7de5b90d784e6f6e2f4621db51315c317ba2533f8e1 |
| Accepted aar.sh at 1531f72 | c7754f1c53cf33ecac5d2285ebcd5894b8761693e6fd5fa5c880a402cda48ff2 |
| Frozen archive/candidates/aar.sh.20261219-16:04:24 | 08a36a48fee305d725474f5cb66932d32a6e190c4179849c0d9cd3655cfb5384 |

Accepted aar.sh Git blob: `5f4e9d1da6e8276ca0e33f48402678d228b6da31`.

## 7F.2 native regression — passed

The maintainer selected the trusted upstream 1.0.16 tree via
TEST_HEADER_DIR and verified all five header SHA-256 pins; each file
also compared byte-identical with its installed /usr/sbin counterpart.
The candidate and frozen archive digests matched, as did all project
inventory checksums at the time of the run.

| Dependency | SHA-256 |
|---|---|
| script_header_joetoo | ba813059002ea2dc6ee20f8c663a2667e9613a5be964ae5b3b81546b0c6df0df |
| script_header_joetoo_compat | cbbff39706c10303f1592bd90d0bb51ca268cc2c814fa3cd3be3178af1faf574 |
| script_header_joetoo_registries | 28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b |
| script_header_joetoo_uiassets | 705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15 |
| script_header_joetoo_unicode | 8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600 |

Native raw logs remain local: `evidence/run.nS4n71/` and
`evidence/run.summary.Nrojt6/qualification.log`. The supplied transcript
reports the following results.

| Invocation | Syntax (5 files) | Suite | Normal | Cursor | Metadata | Text fault | Log fault | Source -u | Calls -u |
|---|---|---|---|---|---|---|---|---:|---:|
| sh | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 | 0 |
| Bash POSIX | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 | 0 |
| BusyBox ash | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 | 0 |
| Zsh 5.9.2 (sh emulation) | PASS | PASS | PASS | PASS | PASS | PASS | PASS | 0 | 0 |

All four passed bare-success, bare-implicit and without-errexit
(exit 0), bare-action (37), bare-report (1), bare-combined (37).
Bash default log-fault and POSIX ShellCheck passed. Every required
suite/integration gate and both nounset probes were explicitly checked.

```text
PASS shellcheck-posix (exit 0)
Qualification failures: 0
PASS 10 upstream SHA-256 checks
PASS Step 7D focused consumer checks
Qualification log: evidence/run.summary.Nrojt6/qualification.log
PASS Step 7F.2 native regression
```

Dash, ksh, mksh and yash were unavailable on gmki91. Dash passed
producer qualification; no qualification of the other unavailable
shells is claimed. The identity behind native sh was not separately
recorded. The controlled suite count is 11,930 per invocation, as
established in the delivery preflight and producer qualification.
The native transcript reports exit gates, not raw assertion counts.

The original native lint (validate_scripts 1.0.28, -lC aar.sh) completed
with Ok in 0.408 seconds. After the comment change, the maintainer
ran the same command again and supplied this result:

```text
looking for shellcheck ... (found)
looking for pylint ... (found)
validate_scripts-1.0.28 (target: aar.sh)
checking aar.sh ...
done; result: (Ok)
validate_scripts complete. Total elapsed time (DD:HH:MM:SS:mmm): [00:00:00:00:383]
```

The last output is transcribed without decorative terminal glyphs.
This confirms contextual lint of the complete accepted file; the
functional results above are carried forward by exact comment-only
equivalence, not represented as another full native execution.

## Interactive presentation — maintainer accepted

The expanded nine-case example was run with
`bash --noprofile --norc examples/visual.bash` on a native terminal,
TERM=xterm-256color, columns=102, locale=UTF-8, unicode=yes.

| Case (as displayed) | rc | action | mask | detail |
|---|---:|---:|---:|---:|
| 01 Success (success!) [ ✅ ] | 0 | 0 | 0 | 0 |
| 02 Expected failure (error!) [ ❌ ] | 1 | 1 | 1 | 0 |
| 03 Output, payload on its own line, Output result: (success!) [ ✅ ] | 0 | 0 | 0 | 0 |
| 04 Icon only [ ✅ ] | 0 | 0 | 0 | 0 |
| 04b Direct indicator [ ✅ ] | 0 | 0 | 0 | 0 |
| 04c After only result: (success!) [ ✅ ], after retrospective payload | 0 | 0 | 0 | 0 |
| 05 ASCII success (success!) [ Ok ] | 0 | 0 | 0 | 0 |
| 06 ASCII failure (error!) [ !! ] | 1 | 1 | 1 | 0 |
| 07 Filtered (only numeric line follows) | 0 | 0 | 0 | 0 |

```text
Unexpected case results = 0. Inspect colors and alignment.
```

The supplied transcript shows aligned indicators; the maintainer
explicitly confirmed visual Unicode and ANSI color output produced
the intended effects. Earlier 7E tested the seven-case version at
multiple widths; no expanded nine-case test at every width is claimed.
The signed checkpoint records review acceptance. The archived
pre-interface contract remains available separately from the active
[contract](../CONTRACT.md).

## 7F final risk disposition — maintainer approved

The current 39 focused consumer cases and ten source pins passed;
the original 42-case 7D record is preserved. Three obsolete 1.0.15
concealed-write cases were retired during 1.0.16 migration, not
reclassified. The current fixtures deliberately reproduce some
nonzero paths. For example, published tarup and init return 0 under
their injected reporting faults; the candidate paths return 1 and 77
respectively. Published and candidate kernelupdate return 0.
The published CUF returns the injected write status 42; the candidate
propagates positioning fault 32 with action success, 33 with action
failure. These are focused fixtures, not live package or boot tests.
See [7D findings](../QUALIFICATION.md#7d2-findings-triaged).

The maintainer expressly agreed to retain these six dispositions:

1. **Strategy A.** Accept the more conservative reporting-failure
   behavior of legacy binary-status consumers. Keep the same reporting
   mask with or without diagnostics. A reporting-only fault may reach
   a legacy operation-failure branch; do not conceal it. No measured
   fleet reporting-failure rate is available.
2. **Initramfs.** Require QEMU-backed integration testing before
   distributing the new shared-header implementation to production
   initramfs environments. Use a normal boot, an injected reporting
   fault after successful BUILD loading, and a genuine BUILD failure
   as a control. Check the loaded header identity, action rc, reporting
   mask and serial boot path. Correct a reporting-only fatal gate
   before distribution of affected images. This test is not yet run.
3. **Crossbuild-tools.** Retain its existing modernization backlog;
   do not require simultaneous conversion of embedded header copies.
4. **Consumer migration.** Improve individual consumers' policy
   handling incrementally rather than requiring a fleet-wide retrofit.
   Retain D01–D06 tracking and dispositions. Preserve the original
   action status before reporting and distinguish operational failure
   from reporting trouble; do not replay successful actions to repair
   reporting.
5. **Header integration.** Requalify the family after insertion into
   the authoritative script_header_joetoo. Header 1.0.16 supplies CUF
   and corrected HVP/CUP/nounset behavior; the complete new family is
   not yet part of that published header.
6. **Documentation graphic.** Preserve the [draft graphic](../docs/j_aar-execution-flow.png)
   for reconciliation during future user documentation development.
   It is not an authoritative illustration of the accepted interface.

The contract retains controlled limitations: conditional action
execution suppresses implicit function errexit; normally returning
functions must explicitly propagate failures; synchronous result
bindings reflect the last completed invocation; fatal shell errors
and asynchronous reentrancy can bypass publication. These are stated
boundaries, not claims of universal shell portability or safety.

## Closure and remaining gates

| Increment | Disposition |
|---|---|
| 7A–7B | Complete; dependency identity and native shell/lint qualification |
| 7C | PASS; nounset corrected upstream and requalified |
| 7D | Closed with recorded consumer dispositions; focused regression PASS |
| 7E.1–7E.2 | PASS; native presentation and maintainer readability QA |
| 7F.1–7F.2 | Accepted decisions, implemented interface, reconciled contract and native PASS |
| 7F final | Risk disposition approved; final comment-only equivalence and lint PASS |

No further standalone native run is required on these unchanged
qualified executable bytes. Administrative closure is complete upon
maintainer verification and signed checkpoint of this evidence update.
Step 8 is PR #44 review, approval and merge of the development branch;
it is not release authorization. Step 9 remains authoritative upstream
integration, requalification and source publication. Step 10 remains
ebuild/installed qualification; the QEMU gate precedes affected
initramfs distribution. No live external-consumer workflows, QEMU boot,
new shared-header insertion, release or PR merge has been performed.
