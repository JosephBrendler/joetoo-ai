# Modernize and qualify the POSIX Joetoo announce-act-report function family

The maintainer expanded the 2026-12-15 candidate objective on 2026-12-17
after native review. Continue on `task/joetoo-aar-development` in draft
[PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44).

Develop and qualify reusable POSIX reporting in `aar.sh`, including careful
modernization of `right_status()` and `handle_result()` in a manner that
minimizes (but includes) associated backward compatibility implications.
Keep `decode_right_status()` public. Introduce `j_aar()` and absorb the
previous candidate's standalone `report_action()` responsibilities. Preserve the
original action status, independent reporting outcomes and caller policy.

## Boundaries

- Develop the proposed bit assignments, decoder contract and diagnostic
  ownership only in `workspace/projects/joetoo-aar/`. The current revision
  records design and evidence. Executable replacement and test changes follow
  separately. Keep the qualified checkpoint reproducible.
- The approved guidance edits also cover `.agents/skills/` packages
  `joetoo-source-maintainability`, `joetoo-shell-development` and
  `joetoo-patch-delivery`. This exception covers reusable practices only.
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

The maintainer controls acceptance, signed commits, PR publication and merge.
After qualification the maintainer incorporates selected functions into
`joetoo-upstream/dev-util/script_header_joetoo`, verifies integrations and
publishes the source with `tarup`, then updates the `joetoo` ebuild using
`ebup` and qualifies the installed package. These remain separate decisions.
