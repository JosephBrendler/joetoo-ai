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

## M05 — inotify instance capacity advisory (approved December 15, 2026 EST)

During gmki91 native M02 qualification, a Dolphin filesystem-monitoring
warning was retained in the shared application log. An ordinary-user empty
inotify allocation failed with EMFILE at max_user_instances=128 despite
available process descriptor capacity; allocation succeeded after the
maintainer raised that limit to 512. The host-specific value was subsequently
configured for persistence; reboot persistence is not yet demonstrated.
Neither 512 nor any other capacity is a package installation requirement.

Add a read-only, fail-open advisory to the ordinary-user launch-resource helper
and confirmed-launch orchestrator. Probe before confirmation and each actual
launch; immediately close successful descriptors and install no watches.
Keep healthy results silent and deduplicate identical warnings within one
mission. Distinguish probable instance exhaustion from process FD exhaustion,
ambiguous failures, ENFILE, ENOMEM and unavailable probes. When the observed
limit supports a meaningful increase, show its validated current value and
literal doubled (bounded) suggested sysctl command, temporary versus persistent
administrative guidance, and continued operation. No automatic sysctl writes,
privileges, application log scanning, broker polling, watchdog or launch veto.
No resource policy is persisted in recipes, snapshots or broker state.

Acceptance: mock successful allocation/cleanup, both EMFILE interpretations,
ambiguous/unavailable and other resource errors, valid/invalid/boundary limits,
warning deduplication and fail-open behavior; test pre-confirmation and per-entry
call order, cancellation and offline dry-run behavior. Qualify complete changed
files and full regression. Native healthy probe/launch and isolated exhausted
advisory evidence must not lower system-wide limits or disrupt existing windows.
Results: [M05 acceptance evidence](m05-resource-advisory-evidence-2026-12-15.md)
records the completed gmki91 development qualification and final regression.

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

## Current development qualification — December 15, 2026 (EST)

The maintainer accepted representative gmki91 native M01/M02/M03 and M05
and complete regression (1310 Python/180 JS). See
[native corrective evidence](native-corrective-acceptance-evidence-2026-12-15.md)
and [M05 evidence](m05-resource-advisory-evidence-2026-12-15.md).
At that checkpoint integer-scale Wayland/XWayland, native X11 and installed
0.1.4 gates remained. The December 16 bounded platform regression subsequently
passed on gmki91 (both outputs at 100%) and nuthuvia (native X11) at
`11faea4`. See [native platform compatibility evidence](native-platform-compatibility-evidence-2026-12-16.md).
At that checkpoint installed 0.1.4 qualification remained pending. It is
now accepted as recorded in the final disposition below. M04 remains deferred.

## Maintenance runtime re-tooling (approved direction)

After the M01–M03/M05 corrective development evidence checkpoint, replace
legacy POC installation/restart as the routine maintenance workflow. The
maintainer and cloud collaborator agreed this as the final maintenance
engineering increment before release/closure; it is not V2 product work.
At the start of this increment the qualified development runtime was a
user-local POC copy. The controlled transition subsequently passed; do not
reinstall that POC or repeat accepted checks using the retired tools.

- Inspect the exact current `tools/joetoo-kwind-install-poc`,
  `tools/restart_joetoo-kwind`, configuration helper and OpenRC service,
  executable/resident resolution, tests and documentation before editing.
  Legacy installer copies can shadow installed CLI, libexec, resident,
  service and account configuration. Inventory and archive known legacy
  paths with exact identity/mode checks and a reversible, maintainer-reviewed
  transition; never delete or overwrite arbitrary account content.
- Develop a runtime selection tool (working name
  `tools/joetoo-kwind-select-runtime`) with status/check and explicit
  development/production selection. Prefer direct checkout source paths
  for development and the packaged runtime for production, using supported
  account override/service contracts (`JOETOO_KWIND_EXEC`,
  `JOETOO_KWIND_RESIDENT_JS`) after checking actual resolution. Preserve
  existing account settings and installed native build-info/effect policy.
  Refuse mixed or ambiguous runtime provenance rather than silently shadowing.
  No package writes, sudo, or unrequested native effect modifications.
- Replace `tools/restart_joetoo-kwind` with a bounded, non-destructive
  workflow: validate selected runtime and source tests before stopping;
  require synchronized recovery and no active operations; capture managed
  identities and associations; stop/start the appropriate OpenRC user
  service; replace resident only if required by the selected source;
  verify process/source provenance, bounded readiness, recovery and exact
  managed identity/association preservation. Do not stop clients, force
  cleanup, or consider mere D-Bus introspection sufficient readiness.
- Archive superseded installer/restart artifacts and assess the actual
  consumers of the configuration helper and `poc-user-conf.d` before
  relocating anything. Maintain historical references; do not remove
  needed production or test interfaces. Exact paths and migration mechanics
  belong to the next candidate review, not an assumed implementation here.

Acceptance: deterministic status/selection and refusal cases; no native
operations during headless tests; explicit legacy-copy/account-policy
preservation; correct production/development provenance and resident state;
validation-before-stop and safe refusal/recovery; maintainer-operated
transition preserving all existing managed clients. Qualify changed sources,
regression and actual runtime transition. No change to M01–M05 product
contracts, geometry, remote transport, release packaging policy or broker
protocol unless separately approved. Remaining integer-scale Wayland/XWayland
and native X11 regression and installed-package qualification must use a
verified selected runtime, not assume legacy POC copies are production.

The tools inventory, archived paths and candidate transition procedure are
in [tools/README.md](../../tools/README.md). The initial replacement retained
historical installer tests; the December 16 disposition below supersedes
that temporary choice.
Only verified CLI/service shadows are retired during the native migration;
old private helpers/resident bytes are archived and retained while existing
workers may need them. A loaded resident replacement is refused when managed
records remain. Complete source regression precedes stop; all native
operations require operator control.

The maintainer approved optional D-Bus reference delivery on December 16.
MANIFEST mapping: `tools/dbus_tools` to `tools/joetoo-kwin-dbus-tools`;
approved local USE flag `debug-tools` (default off) and intended installed command
`/usr/bin/joetoo-kwin-dbus-tools`. It prints read-only examples, not direct
actions. Ebuild/metadata changes and both flag variants were release-stage maintainer
work; final documentation/evidence review preceded source transfer.

## Retire completed RDP experiments and obsolete test obligations (approved December 16)

Following successful native development migration and production selection,
archive the seven Stage A identity/observation tools and four SDL registration/
placement experiments. Preserve historical bytes and executable modes,
including the maintainer-owned proof and its phase file. Retire dedicated
experiment tests, the superseded installer-specific suite and the dedicated
test of the already retired correlation probe. Preserve
current OpenRC configuration/template tests and production RDP lifecycle,
broker, placement and callback tests by testing runtime functions directly.
Do not modify production code, protocol, MANIFEST, installed software or
the graphical session. Reconcile references and test discovery, document
what was removed and retained, and qualify the new active regression
baseline rather than treating historical test counts as minimum counts.
The [retirement evidence](maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md)
records the native results and completed archival qualification. The initial
retirement retained the configuration helper tests; the following approved
disposition supersedes that temporary choice.

## Complete maintenance-tool stabilization (approved December 16)

Native integrated development starts from a compatible Portage-installed
joetoo-kwin package and completed documented graphical-account configuration.
Verify normal packaged operation and prepare the checkout and development
prerequisites. Both runtimes share the installed OpenRC user service, native
build records/effect and account environment allowlist. The selector requires
byte-for-byte agreement of the installed service/global loader with the
reviewed checkout; divergent contracts require manual integration review.
Offline source editing and independent tests need not use a live broker.
Follow [the tools procedure](../../tools/README.md); no separate POC install.

The installed user configuration instructions already describe literal
`rc_env_allow` setup and merging of existing allowlist entries. The selector
and restart wrapper do not modify that account-wide configuration. Archive
the corrected standalone `joetoo-kwind-configure-openrc-user` and its five
helper-specific tests, preserving the complete final test source separately
from the older archived installer suite. Retain the independent packaged
OpenRC configuration test. Do not change the production MANIFEST or runtime.

Generalize the maintainer's archive inventory script into a read-only
transition manifest utility, defaulting to the most recently modified
transition directory; explicit older archive/manifest selection is supported.
It reports original path, backup name and octal mode, not archive integrity
or transition completion. Preserve historical recovery records. The final
active regression baseline is 1174 Python/134 JS; skill consolidation is
complete. See [stabilization evidence](maintenance-tool-stabilization-evidence-2026-12-16.md).
The remaining development platform checks subsequently passed; see
[native platform compatibility evidence](native-platform-compatibility-evidence-2026-12-16.md). Release and installed-package qualification gates below were subsequently
satisfied (see final disposition).

## Curated source release preparation (approved December 16)

Retain all 57 current MANIFEST mappings. Include the D-Bus reference in the
source archive; the default-off flag controls installation only. Update the
curated release README, incremental licensing record and user manual's
diagnostic reference. Do not add development tools, tests or archives to
the source inventory. The maintainer's read-only plan at `dd6648d` validated
57 entries; 13 updates, one creation, 43 unchanged, zero failures. See
[release preparation evidence](source-release-preparation-evidence-2026-12-16.md).
Repeat the plan after accepting this documentation, preserve unrelated
upstream work, then perform transfer, parity and pre-tarup checks as separate
maintainer gates. Actual archive, ebuild, installed image and native acceptance
were outstanding at this preparation checkpoint; see final disposition.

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

## Final acceptance — December 16, 2026 (EST)

The maintainer accepted 0.1.4 and explicitly closed this bounded maintenance
effort. The completed release and installed qualification are recorded in
[production acceptance evidence](production-release-acceptance-evidence-2026-12-16.md). M01–M03/M05, maintenance
tooling and platform compatibility are accepted; M04 is deferred, not active.
V1 is closed, 0.1.4 is current, and V2 is unopened. No new implementation,
fleet deployment, Python 3.15 support or diagnostic-policy change is authorized.
Archival publication and approval/merge of [PR #45](https://github.com/JosephBrendler/joetoo-ai/pull/45)
into `main` remain maintainer-controlled; this is the designated administrative
closure of the maintenance branch, not a new development task.
