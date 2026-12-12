# V1 0.1.3 — candidate implementation and regression evidence

**Date:** December 11, 2026 (EST). **Qualified source:**
`15f63cfcc717a3bc36f1c6ca7c677af338cdd5e4`, branch
`task/joetoo-kwin-v1-0.1.3-maintenance`. Initial accepted base:
`86d46d82a93bd19f9e7a3573ffd21dd3403e29da` (0.1.2).

This is a normalized record of maintainer-supplied terminal output and review
findings, not a claim that the cloud reviewer executed the native tests.
Raw logs, screenshots, account names, network addresses, certificate contents,
process arguments containing endpoints and opaque runtime identities remain
private. The raw attachments are identified below by their conversation
filenames; they are not additional distributed source files.

## Bounded candidate changes

| Area | Accepted candidate behavior |
| --- | --- |
| Plasma lifecycle | Inactive autostart and shutdown examples; account explicitly copies them. Plasma owns the graphical D-Bus session; OpenRC supervises the broker. |
| Generic correlation | OpenRC `JOETOO_KWIND_CORRELATION_SETTLE_MS`, 500 ms default, 100..2000 ms permitted; identity and deadline checks retained. |
| Generic CLI cadence | `placement_poll_interval_ms` and `managed_registration_poll_interval_ms`, default 100 ms, 10..250 ms exact divisors of 15/5 s nominal sleep budgets. No change to independent RDP/VNC bounds. |
| Configuration presentation | Both new timing fields appear exactly once at debug verbosity; expectations updated, not weakened. |
| Aggregate managed close | Three CLI aggregate response decoding sites accept up to 1,048,576 characters instead of 8192; native authorization, other message bounds, registry ownership and retirement unchanged. |
| SDL sizing | SDL3 3.32.1 with smart sizing: initial local dimensions in `/size:`, remote dimensions in `/smart-sizing:`. Off: remote `/size:` and `/smart-sizing:off`. No change to geometry planner, security, stored setting names or snapshot schema. |
| Version operation | `-V` reports package BUILD and recorded KWin build info, follows normal notice verbosity, no broker/plan/focus query. Optional absent backend records are not errors; invalid/inaccessible records fail. |

The existing geometry defaults, native protocol and ABI are not redesigned.
Account overrides and snapshots deliberately compensating for the old SDL
mapping require review; do not silently rewrite them. The installed BUILD
banner remains 0.1.2 during development-tree testing.

## Source acceptance chronology

| Stage | Maintainer-observed result |
| --- | --- |
| Initial maintenance bundle | Complete-source isolated apply, output parity, syntax and four focused tests passed. |
| First full suite | 1254 Python tests, two configuration-presentation assertion failures; JS 180 passed. The two new debug fields were missing from exact expected lists. |
| Presentation correction | 1254 Python passed (209.759 s), JS 180 passed. |
| Large-close correction | Complete-source preflight on 583 inputs, 584 outputs; negative control reproduced rejection of aggregate response, full AST scope checked; 1261 Python passed (215.817 s), JS 180 passed. |
| SDL sizing v1 | Complete-source isolated application/AST/sizing probes passed, but 1263-test suite stopped with 10 failures and 2 errors; no actual application authorized. |
| SDL sizing v2 | Test-only repair: shared worker argv assertion now checks both corrected sizing arguments; disposable offline planner fixture includes actual RDP launcher dependency. All 56 focused configured-RDP tests and the new snapshot test passed; full 1263 Python and 180 JS passed both before and after application. Both production Python modules rated 10.00/10 by validate_scripts. |
| Version operation | Maintainer integrated `-V`, help and readable incremental jq filter; removed unused legacy function, fixed help typo and aligned comments with j_msg behavior. Existing 1263 Python/180 JS passed. |
| Version documentation and permanent tests v3 | Complete-source preflight: 584 input paths, 585 output paths; 7 new version tests and 5 existing manual tests passed. Actual patch applied to four documentation files plus one new test; exact parity before and after full regression. |
| Final full regression | **1270 Python passed (211.838 s); 180 JS passed (254.805 ms); 1450 total, no failures/errors/skips.** |

The first SDL delivery's stale assertion ran inside simulated registration;
its exception propagated as a conservative unresolved worker result. The new
snapshot test also lacked the real imported launcher in the fixture. Neither
failure justified weakening runtime guards. The v2 patch kept production
bytes unchanged from v1 and fixed only test expectations/dependencies.

The version tests cover both records, quiet behavior, optional records,
invalid JSON/fields, nonregular records and broken links, literal data,
parser restrictions, and no broker interactions. The prior producer fixture
was not a substitute for the complete-source maintainer preflight. A further
v3 revision adjusted the fixture's build-info path count after removal of
an unused legacy function and repinned the source. No production CLI change
was made by that documentation/test delivery.

## Published source milestones

- `a19aaa097475f8a8d30dfb7a30f932537e50950d`: timing, lifecycle, presentation
  and aggregate close corrective source.
- `92a8723c67f9f5020a3a3caac582bdff5e4893b4`: SDL sizing and version operation.
- `8a5bb4b747b5db24c58f609e8058a7c6bfa70133`: version housekeeping and skill
  clarifications (small-patch eligibility; messaging idioms).
- `15f63cfcc717a3bc36f1c6ca7c677af338cdd5e4`: version documentation and permanent
  tests; maintainer signed/pushed and fast-forward synchronized both native
  qualification checkouts. This is the frozen executable-source baseline.

The skills now explicitly apply novice-maintainer readability requirements
when writing new code, distinguish severity from unconditional messaging,
and define the limited interactive small-patch exception. The current
multi-file administrative delivery does not qualify for that exception.

## Evidence custody and remaining boundary

Selected private conversation transcripts (original upload names):

- `Pasted text(20261210-230800).txt`, `Pasted text(20261210-234856).txt`,
  `Pasted text(20261210-235931).txt`: initial preflight/regression/presentation.
- `Pasted text(20261211-023252).txt`: aggregate close complete-source preflight.
- `Pasted text(20261211-140638).txt`, `Pasted text(20261211-141959).txt`:
  failed and corrected SDL sizing preflights.
- `Pasted text(20261211-201238).txt`, `Pasted text(20261211-210806).txt`,
  `Pasted text(20261211-221230).txt`: version regression and final verification.
- Maintainer's inline application output, lint results, Git signed commits
  and push/synchronization transcript in the December 11 conversation.

See [native qualification](native-qualification-evidence-2026-12-11.md)
for the runtime results and limitations. Source and native qualification
support maintainer review and PR/merge; they are not an installed 0.1.3
release acceptance or authorization to deploy. Official source and ebuild
integration remains human-operated.
