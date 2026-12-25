# Modernize and qualify the POSIX Joetoo announce-act-report function family

The maintainer expanded the 2026-12-15 candidate objective on 2026-12-17
after native review. [PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44)
merged at `1c35539`. The [transition evidence](evidence/step8-9-transition-2026-12-20.md)
covers the standalone follow-up on `task/joetoo-aar-upstream-integration`.
The maintainer controls the next integration and release decisions.

Step 9C maintains the six [integration files](integration/README.md) in this
project. Limit edits to integration, compatibility, safety findings and
repeatable qualification. Keep the standalone files in place until tests,
examples, checksums and documentation have an agreed replacement. Separate
module extraction and general CLI modernization remain deferred.

The standalone phase developed reusable POSIX reporting in `aar.sh`, including careful
modernization of `right_status()` and `handle_result()` in a manner that
minimizes (but includes) associated backward compatibility implications.
Keep `decode_right_status()` public. Introduce `j_aar()` and absorb the
previous candidate's standalone `report_action()` responsibilities. Preserve the
original action status, independent reporting outcomes and caller policy.

## Boundaries

- Develop the proposed bit assignments, decoder contract and diagnostic
  ownership only in `workspace/projects/joetoo-aar/`. The implementation and initial tests
  are candidates for review. Preserve the qualified checkpoint in history.
- The approved guidance edits also cover `.agents/skills/` packages
  `joetoo-source-maintainability`, `joetoo-shell-development`,
  `joetoo-patch-delivery`, `announce-act-report` and `script_header_joetoo`.
  This exception covers reusable practices only.
- Examine actual dependencies and callers. Include focused compatibility
  fixtures and propose consumer adaptations only where demonstrated behavior
  requires them. Keep upstream changes advisory. Avoid unrelated header work,
  bulk retrofits, live application workflows and deployment.
- KWin V1 remains closed at 0.1.4. V2 has not opened. Its existing helpers
  remain compatibility references.

## Acceptance criteria

Use the [design](ARCHITECTURE.md), [interfaces](CONTRACT.md) and
[qualification matrix](QUALIFICATION.md). Demonstrate legacy calls, explicit
portability limits, exact-once current-shell execution, guarded failures,
nested state, metadata extraction, suppression and distinct action/report
outcomes. Quantify changed behavior and any required adaptations. Preserve
the original test evidence. Identify unavailable checks and inherited faults.
For 7F.2 qualify all twelve valid diagnostic/presentation combinations,
reject contradictions and no-announcement combinations before execution,
verify both reporter paths and keep one action-priority aggregate.
The archived candidate and upstream header remain unchanged.
The [Step 7 closure record](evidence/step7-closure-2026-12-19.md)
records acceptance of these standalone criteria and the final
risk dispositions. The QEMU-backed initramfs gate remains mandatory
before affected production distribution; it is not a prerequisite to
reviewing or merging the standalone development PR.

The maintainer controls acceptance, signed commits, PR publication and merge.
After qualification the maintainer incorporates selected functions into
`joetoo-upstream/dev-util/script_header_joetoo`, verifies integrations and
publishes the source with `tarup`, then updates the `joetoo` ebuild using
`ebup` and qualifies the installed package. These remain separate decisions.

The maintainer authorized development of a literal-argument companion
`d_do_argv` and a write-status-preserving `CUF` in the AAR candidate.
The CUF repair was published upstream in header 1.0.16; aar.sh now
uses it as a dependency. Keep legacy `d_do` and upstream sources
untouched during qualification.
The committed filtered stub is a static analysis input only.
