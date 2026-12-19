# Step 7E — terminal presentation and maintainer QA

**Disposition, 2026-12-19.** Native presentation scenarios and regression
checks passed on gmki91. Proceed to 7F. Shared-header acceptance, rollout
and release remain separate decisions. This record summarizes the
maintainer's terminal transcripts. Raw run directories stay local.

## Which revision passed

- The Step 7E visual delivery over the Step 7D working tree added the
  [example](../examples/visual.bash), corrected the ASCII failure color
  and added three tests (6,909 to 6,912). The maintainer removed a duplicate
  standalone example, repeated isolated preflight and verified application.
- The maintainer revised comments and positional-parameter explanations,
  renamed the decimal validator to `isbyte_val`, and refined the announcement
  format. Commit `bbb8308` includes the reviewed implementation and project
  instructions. Commit `889ca38030426eb59b3c97b375d268b28602dc28` adds
  `drs_ret` to decoder metadata. Both were pushed on
  `task/joetoo-aar-development`.
- The metadata change invalidated the earlier delivery's source pin.
  Preflight stopped before application. The qualified state is the latter
  commit **plus the four unstaged Step 7E.2 v2 changes**. The three test
  files changed along with their checksums and the stale recorded digest
  of the already committed implementation. The patch left `aar.sh` intact.

| Identity | Value |
|---|---|
| Implementation Git blob | `db75f247363258f92cdd70dcaa83c4309d3b04be` |
| Implementation SHA-256 | `323526d13aa8187b1901b0b3f764f5da34c2e32b1220cef765f26a5cda2427cd` |
| Test delivery | `joetoo-aar-pr44-step7e2-tests-v2.zip` |
| Delivery SHA-256 | `28592d3ef0d733233a3b43118dce929c93bc9c88e5311575724d6b68d68fcb98` |
| Native regression logs | `evidence/run.7Zqtqr/` |
| Integration source | `$HOME/joetoo-upstream/dev-util/script_header_joetoo` |

The [7C record](../QUALIFICATION.md#step-7c) identifies the 1.0.15
baseline. The final native runner selected that source directory. The
visual launcher separately verifies the header and four companion files.

## 7E.1 — terminal results

The maintainer ran the seven cases with Bash, `TERM=xterm-256color`,
UTF-8 and Unicode available. Widths below refer to distinct runs across
revisions. No unexpected numeric results appeared in any run.

| Columns | Observation |
|---|---|
| 129 | Original companion and project example after color correction. Announcements still ended in three dots. |
| 139 | Maintainer revision with literal labels and separate result-line options. |
| 80 and 292 | Final v2 checkout. Both narrow and wide transcripts show all six markers without apparent clipping. |

| Case | Expected and observed presentation | rc / action / mask / detail |
|---|---|---|
| 01 | Success with description and check mark | 0 / 0 / 0 / 0 |
| 02 | Deliberate failure with error description and cross | 1 / 1 / 1 / 0 |
| 03 | Payload on its own line followed by a separate result line | 0 / 0 / 0 / 0 |
| 04 | Indicator with descriptive text suppressed | 0 / 0 / 0 / 0 |
| 05 | ASCII success, `[ Ok ]` | 0 / 0 / 0 / 0 |
| 06 | ASCII failure, `[ !! ]` | 1 / 1 / 1 / 0 |
| 07 | Only the numeric line after the test heading | 0 / 0 / 0 / 0 |

Selected lines from the final runs, with spacing normalized:

```text
TERM=xterm-256color columns=80 locale=UTF-8 unicode=yes
✨ 03 Output
Payload on its own line
✨ 03 Output result: (success!) [ ✅ ]
  rc=0 action=0 mask=0 detail=0
Unexpected case results = 0. Inspect colors and alignment.

TERM=xterm-256color columns=292 locale=UTF-8 unicode=yes
* 06 ASCII failure (error!) [ !! ]
  rc=1 action=1 mask=1 detail=0
07 Filtered (only the numeric line should follow)
  rc=0 action=0 mask=0 detail=0
Unexpected case results = 0. Inspect colors and alignment.
```

The 292-column native run covers the wide-terminal objective. The earlier
producer pseudo-terminal checks at 80, 129 and 132 columns captured six
cursor movements of 73, 122 and 125 cells respectively and the green
`Ok` and red `!!` sequences. Only the producer exercised exactly 132 columns.
Pasted text, including the earlier echo-to-od experiment, cannot establish
physical color, font metrics or prompt color reset. No screenshots or
explicit native color confirmation accompanied these results.

## 7E.2 — regression reconciliation

The earlier run `evidence/run.1lwNSE/` reported seven failures. Three
suites stopped at the same trace comparison, three metadata checks
stopped at the old validator name, and POSIX ShellCheck flagged `drs_ret`
(SC2154). The standalone lint of `aar.sh` had passed. This distinction
explains why the complete harness remains necessary.

| Finding | Resolution |
|---|---|
| R01 | The stub expected punctuation and grouped result flags. It missed two messages, producing `JATIATI` instead of `JATIJALTI`. Both action events were present. Preserve literal labels and separate `-p -n` on the result line. Keep the exact-once assertion. |
| R02 | Metadata extraction now requests `isbyte_val` instead of `_aar_byte`. |
| R03 | The maintainer restored `drs_ret` initialization, publication and return. The metadata names the published value. |
| R04 | The decoder guard precedes initialization. Rejected reentry preserves outer state. Scratch cleanup covers invalid input as well as valid masks. |
| R05 | Withdrawn. The initialized header supplies a nonempty sentinel. Quoted `"$no_msg"` suppresses text. Empty messages select header defaults. |
| R06 | The cleanup assertion checks `_ad_ACTIVE` and `_drs_ACTIVE`. The obsolete `_adr_ACTIVE` could pass vacuously. |

Seven new assertions cover invalid-input cleanup, two reentry checks,
subsequent reset, unchanged announcement text, the result label and a
silent label ending in ` result:`. The suite now has 6,919 checks.

### Native evidence

The maintainer verified ZIP and extracted checksums, isolated application,
the four-file patch (48 insertions, 11 deletions), output parity, unchanged
index, syntax and whitespace. Selected output:

```text
PASS suite: 6919 checks
PASS preflight; real checkout unchanged; receipt saved
PASS actual application and output parity
PASS actual output parity, inventory, index and syntax; no reapplication
aar.sh: OK
PASS bash-default-log-fault (exit 0)
PASS shellcheck-posix (exit 0)
Qualification failures: 0
PASS 10 upstream SHA-256 checks
PASS Step 7D focused consumer checks
PASS project checksums
```

`validate_scripts -lC aar.sh` 1.0.28 passed. The native runner reported
the following results. Both nounset columns give the probe exit status.

| Interpreter | Syntax and suite | Normal, cursor, metadata, text and log faults | Source nounset | Calls nounset |
|---|---|---|---:|---:|
| sh | PASS | PASS | 0 | 0 |
| Bash POSIX | PASS | PASS | 0 | 0 |
| BusyBox ash | PASS | PASS | 0 | 0 |

All three interpreters returned the expected bare-call codes. Success,
implicit and without-errexit cases returned 0. Action failure returned
37, reporting failure 1 and combined failure 37. The consumer rerun
confirmed the [focused 7D expectations](step7d-consumers-2026-12-17.md),
including known failure paths. No live consumer workflows ran.

### Limits carried to 7F

Dash, ksh, mksh, yash and Zsh were unavailable on gmki91. In the v2
producer fixture sh, Bash and Dash passed real-header checks. Zsh in sh
emulation passed the controlled suite but failed before loading AAR.
The 1.0.15 header reported a parse error at line 1305 near the closing
brace of HVP. The runner recognizes the earlier line 1304. The producer
reported one failure. Keep that separate from the zero native failures.
Review the dependency and line-specific classification in 7F.

Retain [Strategy A](../QUALIFICATION.md#7d3-transition-assessment).
Reconcile the final public contract and diagnostic ownership, review
high-impact consumer policies and decide how to handle the proposed
initramfs QEMU checks before rollout. No boot qualification, shared
deployment or release acceptance is claimed.
