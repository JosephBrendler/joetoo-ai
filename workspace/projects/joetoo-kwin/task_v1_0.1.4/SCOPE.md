# 0.1.4 corrective scope and acceptance

## M01 — structured IPC response capture

Inspect the current CLI and private helpers for structured qdbus6 responses
combined with diagnostics. The demonstrated candidate is move_window() in
`joetoo-kwin`: SubmitMove uses `2>&1` and subsequently passes the captured
string to Status. Separate stdout (request ID) from stderr, preserve exit
status and diagnostic classification, retain actionable nonfatal diagnostics,
and validate the response against the actual broker identifier contract.
Do not hide errors, retry submissions implicitly, invoke a shortcut following
failed/invalid submission, or alter authorization/ownership semantics.
Correct analogous cases only where source inspection demonstrates the same
risk. No generic IPC framework is required.

Acceptance: clean successful response, success with stderr (including
multiline Qt locale warning), malformed/empty response, known and unknown
D-Bus errors, and failed dispatch. Prove exact ID reaches Status and no false
UNKNOWN; retain original diagnostics and failure exit behavior. Audit other
structured captures and record dispositions.

## M03 — fractional geometry confirmation

The maintainer prefers inclusive absolute tolerance of one logical pixel
per requested frame component (x, y, width, height), not relative tolerance
or rounding observations to integers. Evaluate the relevant comparisons in
broker/resident and apply this policy to requested-frame confirmation; retain
actual observed fractional values in reporting. Keep configuration/default
placement and timeout budgets unchanged. Follow project policy for named
configurable operational defaults; establish the minimal appropriate policy
representation and template/documentation impact before implementation.
Do not blindly relax unchanged-frame, preservation, identity or ownership
comparisons. Preserve exact UUID, observation source, desktop/sticky state,
managed ownership and genuine mismatch rejection. Reject invalid/nonfinite
geometry under the existing validation contract; do not extend deadlines to
conceal a mismatch.

Acceptance: exact geometry; both signs of fractional deltas, including
0.500000000001 and 0.999999999999999; exactly one logical pixel accepted;
values outside the bound rejected; actual gmki91 frame values; earlier
near-integer case; incorrect desktop, UUID/source, removed window and
terminal transaction non-revival. Exercise shared generic and viewer paths
as applicable, retaining existing safety regressions. Native qualification
must include repeated fractional-scale moves and representative managed
placements, plus integer-scale Wayland/XWayland and native X11 regression.

## M02 — asynchronous Qt diagnostics

Determine if launched Qt clients retain the launch terminal's output
file descriptors, and whether that explains the observed placeholder-screen
messages. Inspect launch paths and existing diagnostic logging; use read-only
process/FD and output-state evidence when available. Hardware/Qt output loss
and diagnostic delivery are related questions within one investigation.
No defect or required code change is presumed. Preserve usable diagnostics;
no indiscriminate suppression or speculative lifetime redesign. If a bounded
routing correction is warranted, identify affected paths and impacts on
terminal/application lifetime, error capture and existing logging before
changing behavior. An evidence-based no-change disposition is acceptable.

### M02 approved disposition — December 15, 2026 (EST)

The maintainer authorized a bounded logging/routing candidate after read-only
process/FD and log observations. M02-A: reuse `j_msg` logging variables with
private user-state defaults, existing config precedence and CLI verbosity;
include commented override examples in both launch templates. M02-B/C:
use a separate configurable shared private application log for Konsole,
Dolphin and VNC, append only. On setup/open failure warn and retain previous
routing/operation; no sudo, automatic rotation or new logging service.
Preserve the interactive Konsole PTY, actual child PID, FD 9 closure, VNC
frontend JSON, worker/tunnel ownership, broker correlation and RDP logs.
M02-D is evidence only: no speculative display, Qt, KWin or kernel changes.
Add centralized logging/retention/`logger` as deferred V2 considerations.

Acceptance: verify defaults and explicit overrides, opt-out, append/privacy,
invalid destinations/fallback, unchanged PID/lock and VNC JSON/lifecycle;
qualify actual changed files using validator 1.0.28 and full regression.
Native tests must confirm CLI log, new generic/VNC diagnostic FD routing,
interactive terminal output and remote-viewer survival/cleanup. See
[M02 evidence](m02-diagnostic-routing-evidence-2026-12-15.md).

## Renewed static qualification — approved December 14, 2026 (EST)

Corrected validate_scripts-1.0.28 exposes previously omitted sourced-target
ShellCheck diagnostics. The maintainer approved S01–S06 for the three shell
sources: quote BUILD pathnames, simplify one arithmetic bound, preserve
literal jq strings and right-hand comments, preserve archive mkdir/umask
semantics, and retain verified caller/consumer variables with local suppressions.
See [warning disposition and acceptance evidence](shellcheck-remediation-evidence-2026-12-14.md).
Add the DRAFT companion ShellCheck remediation skill and update active records.
Require complete-source candidate lint, independent library and integrated CLI
checks, full regression, and actual coverage of remaining curated shell sources.
New findings require separate disposition; no blanket exclusions or refactoring.

## Boundaries and progression

M04 is not in V1 implementation scope. No output-origin configuration,
per-output registry schema, independent-desktop architecture, compositor
portability, broad cleanup, new native dependencies or timing redesign.
Retain current source-only SDK packaging, OpenRC user ownership, lifecycle,
configuration precedence, recovery/snapshot and managed-close contracts.

1. Inspect pinned current source, tests and governing instructions; prepare
   focused candidate diffs in joetoo-ai only. Identify actual touched paths
   and preserve unrelated changes. Review complete diff and run applicable
   syntax/static checks, focused regressions and complete Python/JS suites.
2. Maintainer-operated native verification after review; use the project's
   bounded broker-readiness gate after service start/restart. Verify broker
   stop/restart preserves managed clients, placement and registry, and no
   unsafe fallback. Preserve evidence of actual test counts and limitations.
3. Record implementation and native acceptance in dated evidence; maintainer
   reviews, signs and publishes via normal task branch/PR/merge workflow.
4. Maintainer alone performs curated transfer/parity, release checks, tarup
   and official source/ebuild integration. Preserve 0.1.3-r1 deployment
   instructions in subsequent packaging. Verify installed BUILD/-V, SDK
   records, README and modes, and packaged-path native smoke/regression.
5. Record actual source/overlay identities and installed acceptance before
   closure. Fleet deployment and opening V2 remain separate decisions.

At task opening no new development test had been run. Subsequent checkpoint
and qualification evidence is indexed in [task status](README.md).
