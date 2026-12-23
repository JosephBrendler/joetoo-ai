# Joetoo AAR | Step 9 handoff

## Current checkpoint

Step 9C.4 was signed and pushed at `d5c90de` on
`task/joetoo-aar-upstream-integration`. Work in [integration](integration/README.md).
The [native 9D run](QUALIFICATION.md#9d-native-diagnostics) exposed a yash
failure rendering metadata. The proposed change covers three long-word
slices only. The wider experiment is excluded. Step 9D remains open.

## Next actions

1. Verify the narrow candidate against the original Bash pages, exercise
   long words and retain native results. Keep section ownership and Unicode
   width work separate. Leave upstream files under maintainer control.
2. After review and a signed checkpoint, pin the runner to the new revision,
   inventory and header. Verify extraction ranges. Repeat the 131 records,
   native lint and interactive visual review on gmki91. Retain raw diagnostics
   and review each exception before [9D acceptance](QUALIFICATION.md#9d-acceptance-record).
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
