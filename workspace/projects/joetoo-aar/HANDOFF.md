# Joetoo AAR | Step 9 handoff

## Current checkpoint

On `task/joetoo-aar-upstream-integration`, the last reported pushed
revision is `37f7ef2` (9C.3). Work in [integration](integration/README.md).
The [final 9C.4 run](evidence/step9c4-focused.md#final-native-run-on-gmki91)
passed contextual ShellCheck, native Python lint and all 88 focused gates.
The ksh review accounted for all 292 syntax warnings. Keep the POSIX
arithmetic and the intentional grep anchor. No header edit is needed.

## Next actions

1. **Sign the 9C.4 checkpoint after review.** Verify both inventories and
   review the staged diff including the caller guide, focused evidence
   and shell test. Match all six integrated files and both tests to the
   final run. Requalify changes to executable inputs. Record the signed
   revision after pushing.
2. **9D.** Run [integrated qualification](QUALIFICATION.md#9d-acceptance-record)
   against that revision on gmki91. Preserve logs locally and record
   failures, missing tools and unexpected diagnostics separately. Stop on
   source drift. Keep standalone results separate. See [scope](SCOPE.md).
3. **9E.** Compare with upstream 1.0.17 (`eb473e73`) and review intervening
   changes. Select source and [publication documents](evidence/step9c4-focused.md#publication-review)
   separately. Preserve CUF and legacy d_do. Verify parity, consumers and
   terminal behavior before tarup. The maintainer owns upstream changes.
4. **Step 10.** Prepare the ebuild via ebup and qualify the installation.
   Require QEMU-backed initramfs checks before affected production use.

## Earlier evidence and boundaries

[PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44) merged at
`1c35539` after reconciliation with PR #45. The [standalone transition](evidence/step8-9-transition-2026-12-20.md)
was pushed at `264d486`. The [six-file import](evidence/step9c-integration-baseline.md)
followed at `b94da41`. Keep the Downloads fixtures historical.
Retain [Strategy A](QUALIFICATION.md#7d3-transition-assessment) and
[D01–D06](QUALIFICATION.md#7d2-findings-triaged). Crossbuild modernization
remains deferred. Reconcile the [draft graphic](docs/j_aar-execution-flow.png)
before publication. Follow [project instructions](AGENTS.md).
