# PR #44 — reporting family modernization

**Current checkpoint.** Keep [PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44)
in draft. The maintainer signed the 7E acceptance checkpoint `959c932`,
removed the now-upstream CUF in `c601059`, and archived an exact copy
of the current aar.sh in `b8eb4cf`. The dependency-migration patch
changes tests, launch pins and documentation only.

**Next actor — native baseline gate.** Run the reconciled regression,
focused consumer checks and visual example against trusted header 1.0.16
on gmki91, including Zsh sh emulation and BusyBox ash. See the
[baseline evidence](evidence/step7f-baseline-2026-12-19.md).
Record results before changing aar.sh. The original 7E evidence remains
[here](evidence/step7e-native-2026-12-19.md).

**7F.1 decisions.** Use four independent pseudobooleans for diagnostics,
before/after announcements and descriptive reporting. Both announcement
flags default true; reject neither enabled and contradictory option pairs.
Descriptive reports use handle_result; indicator-only reports use
right_status directly. Diagnostics default off; announce labels verbatim.
Use either order of option categories, with no superseded option aliases.
Preserve published action status and a common reporting result, and keep
the outer positional frame and its maintainable comments. An indicator-only
report permits any valid announcement configuration. Preserve the current
common finishing helper where appropriate.

**7F.2 implementation and reconciliation.** After the native baseline gate,
develop in canonical aar.sh, retaining the timestamped archive. Reconcile
the complete contract, architecture, tests, configuration, examples and
metadata against the new interface; relocate the old contract to evidence.
Requalify the changed candidate and review residual risks before acceptance.
Retain [Strategy A](QUALIFICATION.md#7d3-transition-assessment) and the
[consumer dispositions](QUALIFICATION.md#7d2-findings-triaged).

Follow [project instructions](AGENTS.md). Obtain explicit authorization
before running or editing aar.sh. Keep crossbuild refactoring deferred.
Steps 8–10 remain reserved for maintainer acceptance and merge, upstream
integration and source publication, then ebuild and installed qualification.
