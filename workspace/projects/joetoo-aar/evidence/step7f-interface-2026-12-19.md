# Step 7F.2 — interface implementation and initial qualification

Historical producer record. The later [Step 7 closure record](step7-closure-2026-12-19.md)
records native acceptance, the preserved comment-only change and final
maintainer-approved risk dispositions. The original next gate below is
retained for provenance, not as an outstanding task.

## Native baseline accepted before implementation

Maintainer checkpoint `57dffb4b21507659fd700798ce25c4a54cab3c01`
(dir: `workspace/projects/joetoo-aar`) is signed and pushed. The
maintainer's native run on gmki91, using the published 1.0.16 header
and matching installed files, reported:

- All five header-file SHA-256 pins and candidate checksums passed.
- The active candidate and timestamped archive compared byte-for-byte.
- validate_scripts -lC aar.sh: Ok.
- sh, Bash POSIX, BusyBox ash and Zsh 5.9.2 (sh emulation) passed
  syntax, suite, bare-call status gates, normal, cursor, metadata,
  text and log fault tests and both nounset probes.
- ShellCheck POSIX and default Bash log-fault passed; qualification
  failures: 0. Dash, ksh, mksh and yash were unavailable there.
- Ten consumer pins and 39 focused cases passed.
- The seven-case terminal example at 102 columns reported zero
  unexpected results. The recorded terminal was xterm-256color, UTF-8.

Native raw evidence: `evidence/run.HSRQBw/`, summary
`evidence/run.summary.o58oyD/qualification.log`. These local run
directories remain outside the publication inventory. See the
[dependency record](step7f-baseline-2026-12-19.md) for exact header
identities. This is acceptance of the dependency-migration baseline,
not a claim of native acceptance of the revised interface.

## New candidate and retained decisions

The canonical aar.sh now implements independent pseudobooleans for
diagnostics, initial announcement, result announcement and descriptive
reporting. Defaults are no diagnostics, both announcements, and
descriptive reporting. Reject contradictory choices and neither
announcement before execution. Identical repeated choices are accepted.
Initial text is the caller's label without compulsory punctuation;
the retrospective line appends " result:". Enable before-only for a
silent action, after-only or both when output needs a separate result line.

One common finishing helper selects handle_result or direct right_status.
The latter does not consult the descriptive configuration or overwrite
the preceding handle_result record. The common published aar_report_ret
replaces the development-only aar_hr_ret. A direct report keeps the raw
mask even if its action bit disagrees; the detail tracks disagreement.
Exactly-once action execution and action-priority aggregate are retained.
The wrapper owns optional diagnostics; a diagnostic fault does not
change either action status or primary reporting mask. The two legacy
reporting primitives retain their positional style, with new optional
diagnostic names. No aliases for former development switches are provided.

The [active contract](../CONTRACT.md) supersedes the
[historical contract](step7f-pre-interface-contract-2026-12-19.md).
Preserve the maintainer's positional parameter explanations, adapting
the maps to the new frame sizes. Do not reintroduce CUF into aar.sh.
Strategy A and the 7D consumer dispositions remain unchanged.

| Identity | SHA-256 |
|---|---|
| New aar.sh | 550c14bdc11c664626d8a7de5b90d784e6f6e2f4621db51315c317ba2533f8e1 |
| Frozen archive/candidates/aar.sh.20261219-16:04:24 | 08a36a48fee305d725474f5cb66932d32a6e190c4179849c0d9cd3655cfb5384 |
| Main 1.0.16 header | ba813059002ea2dc6ee20f8c663a2667e9613a5be964ae5b3b81546b0c6df0df |

The draft execution-flow PNG is unchanged and inventoried for future
documentation. Reconcile it with the accepted interface before publication.

## Producer verification of the revised candidate

In an isolated project fixture, the migrated original suite passed
6,919 checks. Expanded qualification exercises all twelve valid
combinations of announcement, diagnostic and reporting choices, across
two action outcomes and five injected delivery scenarios (120 cases).
Additional cases cover invalid and repeated options, exact labels,
direct-report configuration bypass, nested callbacks, raw reporting masks
and ownership. Four interpreter invocations each passed 11,930 checks.

Full tests/run.sh against the five pinned 1.0.16 source dependencies:
sh, Bash POSIX, dash and Zsh sh emulation passed syntax, controlled
suite, bare-call status cases, normal, cursor, metadata, text-fault,
log-fault, and source/calls nounset. Bash default log-fault passed.
Qualification failures: 0. Ten source pins and 39 focused consumer
cases passed. Producer BusyBox, ShellCheck, ksh, mksh and yash are
unavailable. The native gate must explicitly require BusyBox and
ShellCheck; an unavailable tool is not a pass. A producer pseudo-terminal
run (xterm-256color, UTF-8, 102 columns) recorded all nine example
cases with zero unexpected results. This is a byte transcript and
numeric check, not a maintainer visual acceptance.

## Next gate

Review the affected code and comments, then run the complete native
suite against the pinned 1.0.16 header, native lint, all four required
interpreter gates (including both nounset probes), focused consumer
fixtures and the expanded nine-case terminal example. Confirm alignment,
colors, direct indicator and retrospective announcement by eye.
Preserve native evidence, reconcile any remaining contract/implementation
discrepancies, and document final residual risk before closing Step 7F.
No consumer, upstream header, installed package or archive was modified.
PR acceptance, upstream integration and ebuild release remain reserved.
