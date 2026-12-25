# Step 9E.2 — inherited emit reporting correction (2026-12-23)

## Disposition and scope

Preliminary correction complete; native behavioral qualification pending.
Step 9D closed with the documentation checkpoint
`99d8cb1e9df11da0bed17072b9d674968ec9a3a4` on
`task/joetoo-aar-upstream-integration`. The
[9D native record](step9d-native-2026-12-22.md) establishes 131 records
(122 PASS, nine reviewed, zero failures), 88 focused gates, 104 metadata
pages, lint and terminal review at `062e72c`. The source correction
below is intentional and does not inherit those results automatically.

The 9E reconciliation targets upstream
`eb473e7352fea15304306c55be517681241e0ada` (1.0.17 baseline).
An initial pasted reconciliation command failed to establish paths and
did not complete a valid six-file comparison. Both inventories were
reported passing at the preliminary checkpoint. Reconcile intervening
upstream edits, package cleanup and the CLI example separately before
transfer. No upstream source or packaging action is authorized here.

## Observations and correction

SHJ-001 originated in the joetoo-kwin staging-tool review of 2026-12-05:
a descriptive `emit()` failure could be lost when subsequently calling
`right_status()`. Integrated AAR already captures a nonzero description
status through `_hr_emit()` in `hr_text_rc` and translates it into
`hr_ret` bit 7 (128) and `hr_detail` bit 8 (256), independently of
the action. But the original inherited `emit()` implementation did
not explicitly return the accumulated result. Its final conditional,
later successful output or pipeline stages could mask a preceding
failure. The maintainer has corrected the engine itself. SHJ-001 is
not yet fully resolved until real caller propagation is demonstrated.

The correction is bounded to `emit()` and its inline metadata in
`integration/script_header_joetoo` (search anchor `emit() #`).
Comparison of the complete uploaded current header against the 9D
header shows 68 insertions and 24 deletions within that function and
metadata only. The documentation delivery does not edit executable
source.

| Return bit | Value | Intended meaning |
| --- | ---: | --- |
| 0 | 1 | Authorized logFile is not writable |
| 1 | 2 | stdout emission failure |
| 2 | 4 | stderr emission failure |
| 3 | 8 | Log classification, filtering or write failure |

Zero means successful emission or intentional suppression. The bits
are ORed and describe reporting health, not the surveilled action.
They occupy a distinct namespace from the AAR reporter mask.
The subshell uses `return "$emit_ret"` to return the result; a function
with a subshell body can use return, and changing options inside that
subshell does not alter the parent shell. The fallback unwritable-log
message avoids recursion through j_msg; its originally selected
screen destinations are still subject to the engine's flags.
Do not claim that every helper failure is represented.

- Test authorized `_LOG_OK`, not merely the requested LOG bit, before
  checking log writability. Intentional loglevel suppression is not a
  fault.
- Guard stdout and stderr printf calls, accumulate faults and continue
  to the other authorized destinations.
- Enable pipefail inside the authorized logging branch; no inverse
  option change is necessary upon leaving the subshell.
- Classify with a POSIX here-document rather than
  `printf ... | grep -q`, which under pipefail can produce false failure
  when grep closes the pipe early. Here-strings are not portable to
  all target sh implementations. Initialize the classifier status and
  distinguish a match (0), no match (1), and classification error (>1).
  GNU grep -q can still report an error if no successful match
  overrides it; its help wording is not proof that errors cannot occur.
  The line-oriented pattern tests non-printable ASCII bytes within
  lines, not the LF delimiters themselves.
- Use `cat && printf '\n'` so a successful trailing printf cannot
  conceal cat failure. Accumulate classification, filter and append
  errors rather than resetting prior fault bits.
- Use literal `tr -d '\n'` for partial-line log output.
  Command substitution removes trailing LF, so the former
  `tr -d "$(printf '\n')"` supplied an empty deletion operand.
  The maintainer demonstrated the distinction interactively. This is
  an intentional log-byte change for partial-line messages containing
  LF; qualify both filtered and unfiltered paths.

## Preliminary evidence received from gmki91

The maintainer demonstrated `return 3` from a function with a subshell
body and observed status 3 in the calling shell. A native capability
probe used `set -o pipefail` followed by `false | true`, requiring the
pipeline to fail. All eight invocations (sh, Bash POSIX, BusyBox ash,
dash, ksh, mksh, yash and zsh sh emulation) passed. This establishes
support for those installed native shell invocations only, not older
versions or all POSIX environments.

The native syntax procedure checked the whole header with `-n`
under the same eight invocations. All passed. ksh retained its
arithmetic optimization advisories and the previously reviewed
line-2812 dollar-anchor warning; no new exact advisory total was
established. The following git diff --check initially failed on
trailing whitespace in line 3618. The maintainer corrected that
comment, clarified LF byte comments and the return/classification
comments; the later exact upload confirms those are comment-only
changes since the syntax-checked upload. The subsequent source review
and inventory checks passed. Selected final transcript:

```text
 workspace/projects/joetoo-aar/evidence/SHA256SUMS              |  4 +--
 workspace/projects/joetoo-aar/integration/script_header_joetoo | 92 ++++++++++++++++++++++++++++++++++++++++++++++-----------------
 2 files changed, 70 insertions(+), 26 deletions(-)
PASS regenerated project checksums
2c0c362a00875f8eefd24446140fcc35ccf206cf32a1286119d5224237c28cc7  integration/script_header_joetoo
 M evidence/SHA256SUMS
 M integration/script_header_joetoo
PASS preliminary emit correction
```

The supplied full header and project inventory match this final
identity. The inventory has two changed entries since HEAD: the
header and the pre-existing maintainer addition to committed HANDOFF
whose checksum had not yet been refreshed at 9D closure. The subsequent
regeneration fixed both; the evidence patch preserves the maintainer
addition and the current source. The complete current inventory
verified in the producer's isolated copy.

| Item | SHA-256 |
| --- | --- |
| 9D integrated header | `a451bc444f8a1e1b6a3a895a092d63f6cef3049d6e7c6daee9af1540ae263061` |
| Current integrated header | `2c0c362a00875f8eefd24446140fcc35ccf206cf32a1286119d5224237c28cc7` |
| Pre-evidence project inventory | `6d034749d31723fa0b7ddfc0f644f04a30c338a8cf0405b332d40df5a3a77303` |

Earlier producer experiments on a temporary corrected variant exercised
14 cases for each of sh, Bash POSIX, dash and zsh sh emulation (56
case invocations, not four distinct implementations). They used
controlled sinks and a synthetic sed filter: normal and partial bytes,
filtered output, /dev/full stdout/stderr/log faults and combined mask,
suppressed and unavailable logs, classifier, sed and cat faults.
These are useful exploratory checks but are not evidence of runtime
qualification of the exact current header or of its full asset filter.
The exact candidate still needs the native tests specified below.

## Upstream maintenance dispositions

The maintainer reported updating the upstream package ISSUE_tracker
for SHJ-001 and adding SHJ-002 (wider Unicode width portability) and
SHJ-003 (structural major/minor section metadata for summarize_header
and toc). Keep these two enhancements separate. Proposal SHJ-004:
review general j_msg error handling, including aggregation and
preservation of status from multiple emits and helper failures,
and avoid recursive reporting or accidental action replay.
Its insertion into the upstream tracker is not asserted here.
The AAR project does not perform the upstream edits.

The maintainer also corrected SC2034 and quoted the exported TRUE
values in upstream joetoo_cli_example.conf. The native
`validate_scripts -lC joetoo_cli_example.conf` run reported Ok
(validate_scripts 1.0.28). This is separate upstream config lint,
not candidate-header lint or integrated acceptance. The legacy
ShellCheck stubs were restored pending a separate decision about
combined stub maintenance. Preserve those upstream changes during
reconciliation.

## Remaining qualification and release gates

See [qualification](../QUALIFICATION.md#9e-emit-correction) and
[handoff](../HANDOFF.md) for the remaining direct emission, AAR
propagation and full 9D regression checks on the exact correction,
followed by acceptance and curated upstream reconciliation.
The 9D runner is bound to a different source revision: update pins and
verify extraction ranges instead of bypassing its checks.
Keep raw logs local. No upstream transfer, tarup, ebup, installation
or QEMU-based boot test is established by this record. The maintainer
will review and sign the source/evidence checkpoint before continuing.
