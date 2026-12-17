# joetoo-kwin

Development workspace for replacing joetoo's X11 `xdotool_*` window workflows
with KWin-compatible tools on **X11 and Wayland**. Version 1 source release
0.1.0 and 0.1.1 were published and qualified as corrective-round baselines.
0.1.4 is the current accepted V1 production source and Gentoo package on
the tested KWin 6.7.6 hosts, superseding 0.1.3/0.1.3-r1. Step 1.9 and Version 1 development are closed
following [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41); Version 2 development is pending, not opened.
See [ARCHITECTURE.md](ARCHITECTURE.md) for product contracts
and [DEVELOPMENT_PLAN_V1.md](DEVELOPMENT_PLAN_V1.md) for development gates.

## Current production baseline — December 16, 2026 (EST)

The maintainer accepted installed 0.1.4 on gmki91 Wayland and nuthuvia
native X11, closing the bounded V1 maintenance effort. Official source
`b8b077fb` and overlay `3cc1736c` publish 0.1.4. Development source
checkpoint `75ba2d1` includes the corrected D-Bus reference. Final active
regression was 1174 Python and 134 JS passes after intentional test retirement.
The packaged broker recovered all 57 managed windows on gmki91, accepted
fractional placement and verified native Wayland close. Native X11 on
nuthuvia passed four exact moves, Konsole and SDL RDP registration/placement
and both verified closes, with no retained registrations or reservations.
Both optional diagnostic installation variants passed.
See [production release and installed acceptance](archive/task_v1_0.1.4/production-release-acceptance-evidence-2026-12-16.md) and
[archived handoff](archive/task_v1_0.1.4/HANDOFF.md).
V1 is closed; V2 is not opened. The closure documentation is prepared for
maintainer review, signed commit and push. The designated final approval and
merge of `task/joetoo-kwin-v1-0.1.4-maintenance` into `main` is [PR #45](https://github.com/JosephBrendler/joetoo-ai/pull/45).
No completed merge or broader fleet rollout is claimed.

## Previous production baseline — December 12, 2026 (EST)

The maintainer accepted installed 0.1.3 and ended native qualification.
The bounded maintenance task was merged in [PR #42](https://github.com/JosephBrendler/joetoo-ai/pull/42)
at `362933612e0336ff2f4d489c826497e42b4d08a7`; source release `0c8f34c8`
and overlay release `064efaa4` are published. The release adds opt-in Plasma
lifecycle integration, configurable generic correlation settlement and CLI
polling, corrected aggregate close reporting and SDL sizing, and local `-V`.
Development qualification retained 1270 Python and 180 JS passes.
Installed qualification demonstrated 59-window launch/recovery/sweep/restore
and graphical lifecycle on gmki91 Wayland, 58/58 launch/close retirement on
q552u01 Wayland, and 15-window launch/recovery/restore plus corrected SDL sizing
on slim2 native X11. The native-X11 partial close, safe retention, successful
retry and subsequent complete sweep remain recorded, as do active-window
sequencing, readiness, and geometry limitations.
See [installed production acceptance](archive/task_v1_0.1.3/installed-production-acceptance-evidence-2026-12-12.md)
and [archived maintenance task](archive/task_v1_0.1.3/README.md).
That acceptance closed the 0.1.3 task. The subsequent bounded 0.1.4
maintenance is now accepted and closed as recorded above; fleet rollout
and opening Version 2 remain separate maintainer decisions.

## Current status — December 9, 2026 (EST)

**Step 1.5 is accepted and archived** (RDP [PR #29](https://github.com/JosephBrendler/joetoo-ai/pull/29),
`-L` and `-l` [PR #30](https://github.com/JosephBrendler/joetoo-ai/pull/30),
archive transition [PR #31](https://github.com/JosephBrendler/joetoo-ai/pull/31)).

**Step 1.6 was ACCEPTED and MERGED on 2026-11-18** through
[PR #32](https://github.com/JosephBrendler/joetoo-ai/pull/32) at `a6999e2`.
The original `-d MANAGED_ID` gracefully closed only the authenticated window and
**retained** its registration/slot; confirmed `-x` **progressively retired**
authenticated missing windows and verified graceful closes, without force
killing or restarting the broker. Native evidence: q552u01 Wayland/XWayland
9/9 retired, slim2 X11 16/16 retired and empty `-l`, real refusal/timeouts
without forced close, declined operations unchanged, 1,016 Python and 163
JavaScript tests passing on each tested host. The maintainer accepted with
explicitly documented, nonblocking live-edge coverage limits.
The Step 1.9 recovery/retirement revision supersedes the historical `-d`
retention rule: see ARCHITECTURE.md §8.1 and §9.

**Step 1.7 (including former Step 1.8) was FORMALLY ACCEPTED and MERGED on
2026-11-19** through [PR #33](https://github.com/JosephBrendler/joetoo-ai/pull/33)
(`main` merge commit `df118da`). The combined milestone delivers private
same-KWin-session checkpoint/reconciliation, historical managed observations,
validated `-S` last-good launch intent with private immutable history/retention,
and confirmed `-r` fresh-instance restore. Maintainer-operated `q552u01`
Wayland and `slim2` X11 tests passed the central recovery/snapshot contracts;
see the [archived Step 1.7 closure](archive/task_step1.7/README.md),
[formal acceptance](archive/task_step1.7/step1.7-maintainer-acceptance-2026-11-19.md)
and [PR #33 merge record](archive/task_step1.7/step1.7-pr33-merge-closure-2026-11-19.md).

**Step 1.8 (new CLI completion) was ACCEPTED and MERGED on
2026-11-23** through [PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36)
(`main` commit `67c054c`). It adds `-s` broker status, `-i MANAGED_ID`
read-only detail and one-shot `-L ... under` with X11/Wayland native
validation, and returns keyboard focus to the eligible launching Konsole
following serialized launches. The accepted Version 1 focus-race limitation
is deferred to Version 2. See [Step 1.8 archive](archive/task_step1.8/README.md)
and [merge closure](archive/task_step1.8/step1.8-pr36-merge-closure-2026-11-23.md).

**Step 1.9 and Version 1 development are accepted, closed, archived and merged (2026-12-09, [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41), `f1b9d17`).** The original 27/27
production-source audit and closure records were accepted and merged through
[PR #38](https://github.com/JosephBrendler/joetoo-ai/pull/38) at `abcbbc6`
on 2026-12-03 (EST). B1–B4 native build integration and the supplemental
Cppcheck wrapper review are accepted and signed/pushed at `34f353e`
(2026-12-04); merged through [PR #39](https://github.com/JosephBrendler/joetoo-ai/pull/39) at `fd6b0e0`. Both SDKs 6.7.6
compiled and staged, one common helper installed in the staging image,
exact Cppcheck report equivalence passed, Python 1,156 and JS 180 tests
passed, and live native-X11 provenance matched. See
[native build integration evidence](archive/task_step1.9/step1.9-native-build-acceptance-evidence-2026-12-04.md).
R1–R5 runtime integration is validated at `0b6209e`; see [acceptance evidence](archive/task_step1.9/step1.9-R1-R5-runtime-acceptance-evidence-2026-12-04.md). R6A and R6B are now accepted at signed `2e269e5`; the previously blocked retention tests passed on the original mixed-ceiling registrations. All 1,175 Python and 180 JavaScript regressions, five static checks, 25 installed components and the bounded native R6B plan passed. The maintainer accepted all six changed production/configuration files. See [R6B acceptance evidence](archive/task_step1.9/step1.9-R6B-acceptance-evidence-2026-12-04.md). R1–R6 documentation-only closure was signed at `195cd2d`. Supplemental BI reporting and personal source review are accepted at signed `942e3c9`: 1,184 Python + 180 JavaScript = 1,364 regressions, three actual static checks, 25/25 POC components and native-X11 positive/negative reporting and startup/mutation enforcement. See [BI final acceptance evidence](archive/task_step1.9/step1.9-BI-build-info-acceptance-evidence-2026-12-04.md). All bounded production-source reviews are complete; PR #40 merged runtime-integration closure at `53671af1675e723115a87cb6270589e05001df1f`.
P1–P5 are accepted. Provenance/licensing was signed at `8d3a2fa` and
architecture/development-plan separation at `c718af5`. Final maintainer-run
source transfer passed plan 108/108, apply 268/268, verify 108/108 and
release-check 112/112 (596 operations, zero failures); only `ARCHITECTURE.md`
changed. Replacement `joetoo-kwin-0.1.0.tbz2` has 53 curated files plus two
license files; compression, archive/source and both license-byte comparisons
passed. The previous unpublished archive was retained outside the release tree;
only `ARCHITECTURE.md` differed between extracted archives. The maintainer
accepted the final archive, SHA-256:
`a2638067d3244da24709377ede6c4798fb69b78fde9d442d21a56556bf12dc87`.
Signed upstream commit [`344fbe7d`](https://github.com/JosephBrendler/joetoo-upstream/commit/344fbe7d0a721c6a651a98a1632d1769cd1ad9bf)
was verified locally and its publication confirmed by GitHub ancestry. P6
0.1.0 build/image qualification and actual merges on gmki91 and q552u01
passed in that initial round; native startup qualification was then open. The maintainer approved
the build-info compatibility correction and `-z` administrative checkpoint
archival/reset for 0.1.1.
See the [P6 qualification evidence](archive/task_step1.9/step1.9-P6-production-qualification-evidence-2026-12-06.md).
Correction A was accepted and published at `c5ae9f7`: Pylint 10.00,
1,384 regressions passed, strict-record native X11 MATCH and Wayland WARN
(both guards exit 0); gmki91 manual checkpoint reset and re-sanitization
passed. See [Correction A evidence](archive/task_step1.9/step1.9-P6-build-info-correction-evidence-2026-12-07.md).
Correction B (`-z`) and combined corrective source work were accepted and
published at `7fb1257`: 1,228 Python + 180 JavaScript = 1,408 passes;
modified CLI/recovery lint and full contextual libexec lint passed.
See [Correction B and combined source acceptance evidence](archive/task_step1.9/step1.9-P6-corrective-source-acceptance-evidence-2026-12-07.md).
0.1.1 was published upstream at `faf8e4f1` and in joetoo at `bf7037fc`;
0.1.0 tarball retention was restored at `9c9d1032`. Installed X11 and Wayland
source merges and extensive native operations passed with manual native-effect
activation. Correction A passed; confirmed obsolete `-z` reset failed safely
(B2). Automatic native-effect activation (C) and package BUILD reporting (D)
were defective in 0.1.1. RDP workers exited but completed mission directories remained;
E addresses bounded retention. The maintainer approved the original Bash zap
workflow as B2's design reference, normal header confirmation and improved
readability/QA. See [0.1.1 installed qualification and corrective scope](archive/task_step1.9/step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).
B2 source acceptance was signed/pushed at `cac08d4`; combined B2/C/D/E
source acceptance at `ed02a51`. The Bash reset, OpenRC effect activation,
package-specific CLI BUILD lookup and RDP mission housekeeping passed full
source preflight and actual contextual lint/regressions (1,248 Python +
180 JavaScript); see [0.1.2 corrective source acceptance evidence](archive/task_step1.9/step1.9-P6-0.1.2-corrective-source-acceptance-evidence-2026-12-08.md).
The 0.1.2 source transfer passed 596 operations with zero failures; signed
upstream release `e1c94bf7`, overlay `2497227f` and guidance correction
`28b29337` are published. Installed native qualification passed on gmki91
X11 and q552u01 Wayland/XWayland for A/B2/C/D/E and the nine-window
launch/save/sweep/restore workflow on each host. The maintainer accepted
the documented residual findings on 2026-12-09: fractional geometry
verification false-negative risk, transient startup readiness, KIO diagnostics
and separate SDL registration diagnostic retention. No further V1 corrective
release is required for this acceptance. Fleet deployment remains a separate
maintainer decision.
See [0.1.2 final release and native acceptance evidence](archive/task_step1.9/step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md).
The final evidence was reviewed, signed and pushed at `124b0c4`. The
administrative closure `6f38420` archived all 44 task files and repaired live
references (72 link rewrites). Preflight and actual candidate verification
passed; the maintainer merged [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41) at `f1b9d17779efb2466ebf85154eff7ddce158c2bc`
on December 9, 2026 (EST). No fleet deployment is claimed.
See the [source-release acceptance evidence](archive/task_step1.9/step1.9-source-release-acceptance-evidence-2026-12-06.md) and
[historical Step 1.9 HANDOFF](archive/task_step1.9/HANDOFF.md), [task scope/history](archive/task_step1.9/README.md),
[merge evidence](archive/task_step1.9/step1.9-pr38-merge-closure-2026-12-03.md),
[architecture](ARCHITECTURE.md) and
[Version 2 Considerations](ARCHITECTURE.md#12-version-2-considerations).

## Future development and maintenance

The maintainer accepted and closed [0.1.4 corrective maintenance](archive/task_v1_0.1.4/README.md).
M01/M02/M03 and M05, maintenance tooling, native platform compatibility and
official installed acceptance are complete. M04 remains deferred.
See [final production evidence](archive/task_v1_0.1.4/production-release-acceptance-evidence-2026-12-16.md) and the
[archived handoff](archive/task_v1_0.1.4/HANDOFF.md).
There is no active V1 task. V2 is pending, not opened.
The [Version 2 Considerations](ARCHITECTURE.md#12-version-2-considerations)
are a record of deferred items and design questions, not an approved work plan.

This closure does not preclude further Version 1 corrective development. Before
Version 2 begins, the maintainer may explicitly reopen Version 1 for a bounded
corrective task. Begin that work in a new branch from the appropriate accepted
baseline and assign a new, separately identified development step and task
record, distinct from Step 1.9. Do not reopen the archived Step 1.9 task or
reuse its branch. The maintainer determines the step identifier, scope,
acceptance criteria and release requirements when authorizing the work.

After Version 2 development begins, Version 1 corrections may be incorporated
into the authorized Version 2 work when appropriate. Urgent corrections may
instead be addressed in a separate maintainer-authorized Version 1 corrective
branch and task, with any necessary reconciliation into Version 2. Preserve
review, regression/native qualification as applicable, and the separate
upstream/overlay release and deployment decisions. No correction or Version 2
implementation is authorized by this status record.

## Accepted Version 1 capabilities

| Completed capability | Accepted outcome / evidence |
| --- | --- |
| Configured planning and launches | Shared geometry, confirmation, original local Bash/SSH placeholders, Dolphin local/SFTP and one-shot group layout; [Step 1.5 history](archive/task_step1.5/README.md) |
| TigerVNC over SSH | Positive viewer identity, owned forwarding lifecycle and verified placement on X11 and Wayland/XWayland; retained as a supported peer |
| SDL FreeRDP | Configured serial `-o`, native X11/Wayland registration and exact-UUID placement, finite readiness and verified clean-failure continuation; [final acceptance](archive/task_step1.5/step1.5c5d-increment5-final-native-acceptance-2026-11-11.md) |
| Configuration | Layered defaults/per-run settings, optional user-owned `eselect` configs and severity-sensitive display; [configuration acceptance](archive/task_step1.5/step1.5c5d-increment4-stage4-native-acceptance-2026-11-11.md) |
| Single-window launch and inventory | `-L DESKTOP PROGRAM MODE TARGET [LAYER]` supports verified one-shot `over` and `under` (default `over`); `panel` is unsupported. `-l`, `-s` and `-i MANAGED_ID` are read-only; R6 adds original recipes to `-i` and informational `-l`, consolidates inventory/free-slot validation and removes development-only launch CLI probes; [Step 1.5d over](archive/task_step1.5/step1.5d-native-acceptance-2026-11-12.md) and [Step 1.8 under/status/detail](archive/task_step1.8/README.md) |
| Recovery and restorable layout | Private same-session checkpoint and historical identity/observations; `-S [HISTORY_DEPTH]` protocol-2 last-good snapshots and depth-limited history (optional depth overrides configuration; reconcile only valid original desktop ceilings, reject all other incompatible effective settings with sanitized diagnostics); `-r` creates newly registered windows after confirmation; [Step 1.7 X11/Wayland evidence](archive/task_step1.7/README.md) |

**Final recorded fixture/regression evidence:** 7 focused Python tests,
1,000/1,000 isolated XCB repetitions, an additional 100 leak-check repetitions,
949 full Python tests and 163 JavaScript tests passed after the fixture fix.
These are the [published post-fix results](archive/task_step1.5/step1.5d-xcb-evidence-addendum.md),
not tests rerun for this documentation transition. The earlier
`iota01` 948/949 result and eleven passing reruns remain preserved in the
native record. Production nonblocking libxcb behavior was unchanged.

Native Step 1.5d acceptance used `gmki91` X11 and `iota01` Wayland;
earlier RDP acceptance also used `q552u01` Wayland. Those historical results
are not Step 1.6 acceptance. Local registration/placement does not establish
remote TLS trust, authentication, GDM login or usability. RDP's accepted
built-in defaults remain `/sec:nla` and `/cert:deny`.

### Completed development evidence

Step 1.1–1.4 and 1.5's accepted capabilities, detailed test counts,
intermediate corrections and native limitations are documented in the
[Step 1.4 closure](archive/step1.4/HANDOFF.md),
[Step 1.5 archive](archive/task_step1.5/README.md),
[Step 1.5d native acceptance](archive/task_step1.5/step1.5d-native-acceptance-2026-11-12.md),
[Step 1.6 evidence](archive/task_step1.6/README.md), and
[Step 1.7 closure](archive/task_step1.7/README.md), and
[Step 1.8 closure](archive/task_step1.8/README.md).
Those historical materials remain primary evidence, not active instructions.

## Accepted configuration and lifecycle baseline

RDP registration and VNC viewer-readiness defaults are 300000 ms, with validated
overrides and independently bounded mechanical operations. Serial continuation
requires positive broker/process cleanup evidence; Busy or uncertain ownership
still stops the plan. See the [Stage 3 native record](archive/task_step1.5/step1.5c5d-increment4-stage3-native-acceptance-2026-11-10-11.md).

The short [per-run template](joetoo-kwin-per-run-template.conf) and
[configuration reference](docs/configuration-reference.md) describe the accepted
layering and optional user-owned profile selector. Packaging remains Step 1.9.

## Window configuration at a glance

`desktop_session_list` is an indexed Bash array of pipe-delimited recipes - see ARCHITECTURE.md

For configured `-o`, the optional `LAYER` is `under`, `panel`, or `over`; omitted means `panel`.
**`slot` is not an array field**: the planner derives the one-based entry
number per desktop, including entries of every application/layer. Desktop
groups are executed in first-appearance order and retain within-desktop
configuration order; initial stack order is `under → panel → over`. This is
a one-time layout and does not override later manual KWin operations.

Configuration precedence is built-in defaults, optional
`/etc/joetoo-kwin/defaults.conf`, optional XDG user `joetoo-kwin/defaults.conf`,
selected per-run plan, then supported CLI overrides. Explicit `-f FILE` selects
the per-run plan without suppressing defaults. Otherwise the XDG user
`joetoo-kwin/joetoo-kwin.conf` precedes `/etc/joetoo-kwin/joetoo-kwin.conf`.
`XDG_CONFIG_HOME` defaults to `$HOME/.config`. See the configuration reference
for validation and optional profile selection. OpenRC service configuration
remains separate.

## Future application evaluation

Additional clients such as KRDC, Remmina, QTerminal, alternative file managers
and terminal-hosted `mc` are **not currently supported managed launch recipes**
merely because they were installed or considered. The reported historical
candidate inventory and unresolved choices are consolidated in
[Version 2 Considerations](ARCHITECTURE.md#12-version-2-considerations).
Prior comparisons remain in the [Step 1.5 archive](archive/task_step1.5/README.md).

## Development and validation platforms

| Host | Current maintainer-designated role | Native KWin backend |
| --- | --- | --- |
| `q552u01` | Installed 0.1.3 secondary production-scale launch/sweep | Wayland/XWayland |
| `slim2` | Installed 0.1.3 native X11 qualification | X11 |
| `gmki91` | Installed 0.1.4 primary production acceptance, 57 retained windows; earlier X11 evidence retained | Wayland/XWayland |
| `nuthuvia` | Installed 0.1.4 native X11 qualification | X11 |

These roles do not authorize native execution. Step 1.5d's `iota01` Wayland
acceptance remains attributed to that host in the archived evidence.

The completed graphical-layer acceptance used 1920×1080 configured displays;
this does **not** constitute autodetection or a universal display requirement.

## Development files and checks

The runtime component ownership map and separation of test, native-session,
source-release and installed-package verification are documented in
[ARCHITECTURE §§3 and 13](ARCHITECTURE.md#3-components-and-ownership).
The list below is a development quick reference, not a release inventory.

- `joetoo-kwin`: Bash CLI and launch planner orchestration.
- `libexec/joetoo-kwin-plan-functions`, `libexec/joetoo-kwin-launch-functions`:
  shared plan, geometry and application dispatch.
- `libexec/joetoo-kwind`, `libexec/joetoo_kwin_registry.py`:
  user-session broker and managed registry.
- `libexec/joetoo_kwin_recovery.py`, `libexec/joetoo_kwin_persistence.py`:
  private runtime checkpoint/reconciliation and durable last-good snapshots.
- `joetoo-kwin-resident.js`: KWin observation/placement/initial-layout resident.
- `joetoo-kwin-template.conf`: documented defaults.
- `user-init.d/`, `user-conf.d/`, `conf.d/` and `account-conf.d/`:
  packaged OpenRC and account configuration assets.
- `tests/`: headless regression suites; `archive/`: historical POCs and
  completed tasks, including `archive/step1.4/` and `archive/task_step1.5/`.
- `archive/task_step1.6/`: accepted and merged Step 1.6 records and supporting originals.
- `archive/task_step1.7/`: accepted and merged Step 1.7 evidence, logs and closure.
- `archive/task_step1.8/`: accepted and merged Step 1.8 evidence, screenshots and closure.
- `archive/task_step1.9/`: accepted, closed and merged V1 packaging/integration evidence and historical handoff.
- [Current development tools](tools/README.md): explicit runtime selection,
  validated broker restart, regression and diagnostic references. The
  [legacy POC tools](archive/maintenance-pre-0.1.4/README.md),
  [RDP identity experiments](archive/rdp-identity-experiments/README.md) and
  [SDL registration/placement experiments](archive/sdl-registration-placement-experiments/README.md)
  are archived; use the active tool inventory for current qualification.

From the project directory, suitable headless checks include:

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/*.js
bash -n joetoo-kwin
# End of commands
```

Use the [runtime tool procedure](tools/README.md) for read-only status and
migration previews before selecting the checkout or packaged runtime.
The OpenRC service can be inspected in a real local Plasma user session using
`rc-service -U joetoo-kwind status`. Installation, restart, application
launches, remote network tests, and publication remain **maintainer-operated**
or separately authorized, consistent with applicable repository policy.

### Native broker readiness after service start or restart

An OpenRC `started` result does not prove broker readiness. For maintainer-run
native qualification, run the service start/restart only when the test calls
for it, then use the following read-only gate in the same graphical session.
For an automatic Plasma-startup test, do not manually start/restart the broker.
Use the established Joetoo shell environment (`milli_sleep`, `TRUE`, `FALSE`).
Poll the structured RegistryStatus response directly, not repeated formatted
`-s` output. Require recovery ready and synchronized inventory before issuing
dependent operations.

```bash
(
    bus=org.joetoo.KWinBridge
    path=/org/joetoo/KWinBridge
    sleep_wait=50
    max_attempts=300
    READY=$FALSE

    query=( jq -e )
    query+=( '.recovery == "ready" and .observation.synchronized == true' )

    for (( attempt=1; attempt<=max_attempts; attempt++ )); do
        if status=$(qdbus6 "$bus" "$path" "${bus}.RegistryStatus" 2>/dev/null) &&
           "${query[@]}" <<< "$status" >/dev/null 2>&1; then
            READY=$TRUE
            break
        fi

        if (( attempt < max_attempts )); then
            milli_sleep "$sleep_wait"
        fi
    done

    if [[ $READY ]]; then
        printf 'Broker ready on check [%d/%d]\n' "$attempt" "$max_attempts"
        printf 'Accumulated polling sleep: %d ms\n' \
            "$(( sleep_wait * (attempt - 1) ))"
        /usr/bin/joetoo-kwin -s
    else
        printf 'ERROR: Broker readiness polling exhausted\n' >&2
        exit 1
    fi
)

# End of commands

```

After the gate succeeds, use `-s` and `-l` as appropriate for human review
and compare managed IDs/UUIDs before and after same-compositor recovery.
On failure stop the dependent test and preserve diagnostics. The 300 probes
allow at most 14,950 ms of accumulated sleep; D-Bus query and processing time
are additional, not a hard wall-clock deadline. On slim2, readiness was
observed on probe 7 after 300 ms of polling sleep. A fixed 200 ms delay is
therefore not sufficient evidence of readiness on every host. This is a
native-test procedure, not a new production CLI or service requirement.

## References

- [Version 1 architecture](ARCHITECTURE.md)
- [Version 1 development plan](DEVELOPMENT_PLAN_V1.md)
- [Archived V1 0.1.4 task](archive/task_v1_0.1.4/README.md)
- [Project AI collaboration instructions](AGENTS.md)
- [Historical POCs and probes](archive/README.md)
- [Step 1.4 completion](archive/step1.4/HANDOFF.md)
- [Step 1.5 closure and historical dispatch](archive/task_step1.5/HANDOFF.md)
- [Step 1.5c.4 native evidence](archive/task_step1.5/step1.5c4-native-acceptance.md)
- [Step 1.5c.4 merge-readiness audit](archive/task_step1.5/step1.5c4-review.md)
- [Step 1.8 accepted CLI completion and closure](archive/task_step1.8/README.md)
- [Step 1.9 accepted packaging and V1 closure](archive/task_step1.9/README.md)

Historical proposals and illustrative targets do not authorize new work.
The [archived Step 1.9 HANDOFF](archive/task_step1.9/HANDOFF.md) records V1 closure.
V1 0.1.4 maintenance and installed acceptance are complete; see the
[final archived handoff](archive/task_v1_0.1.4/HANDOFF.md) and
[production evidence](archive/task_v1_0.1.4/production-release-acceptance-evidence-2026-12-16.md). Earlier V1 0.1.3 acceptance remains historical; see the
[archived maintenance handoff](archive/task_v1_0.1.3/HANDOFF.md) and
[installed production evidence](archive/task_v1_0.1.3/installed-production-acceptance-evidence-2026-12-12.md). Step 1.9 remains
archived and V2 is not opened.
[Archived Step 1.7](archive/task_step1.7/README.md) and
[Step 1.6](archive/task_step1.6/README.md), and
[Step 1.8](archive/task_step1.8/README.md) preserve acceptance evidence,
not new authorization.
