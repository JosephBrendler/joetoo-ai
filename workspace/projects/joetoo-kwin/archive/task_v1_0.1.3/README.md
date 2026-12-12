# joetoo-kwin V1 maintenance — 0.1.3 (accepted and archived)

## Approved scope (2026-12-10)

1. Ship inactive Plasma autostart and shutdown examples; update the manual,
   configuration reference, companion READMEs and curated MANIFEST.
2. Replace obsolete ebuild post-install guidance with positive instructions
   to copy those examples as the graphical account; never auto-activate them.
   The maintainer alone integrates the official sources and ebuild.
3. Make generic broker identity observation timing configurable through the
   existing global/admin/account OpenRC service layers; preserve 500 ms.
4. Expose generic CLI registration and placement polling cadence through
   existing CLI config sources. Preserve 100 ms and nominal 5/15 s budgets.
   The candidate accepts exact divisors of the budgets in 10..250 ms. No
   alteration of the broker's 15-second deadline, identity/ownership guards,
   remote-viewer policy, serialized workflow, persistence or layout defaults.
5. Preserve supplemental 0.1.2 production-scale evidence. See the [native
   baseline](production-scale-evidence-2026-12-10.md). Preserve original log
   and screenshot privately pending maintainer review for public disclosure.

The V1 default behavior must remain unchanged. Deliberately reduced settlement
intervals shorten the time available to detect competing same-PID candidates;
no performance improvement is guaranteed. Do not interpret bounds as a proof
of safe identity qualification for every application. V2 should investigate
and deliver intrinsically more efficient correlation, preflight and execution;
local geometry experiments are also V2 input, not V1 default changes.

## Original verification and release progression (historical requirements)

- Preflight against the pinned full files; inspect complete diff and verify
  all output bytes/modes before real application. No fixture commits.
- Test valid/default/missing/malformed/boundary broker values and existing
  correlation/registration safety regressions, including ambiguity, stale
  source, evicted history and no premature match. Test CLI default/override,
  invalid cadence and unchanged sleep budgets; run existing complete Python
  and JS regression suites. Run validate_scripts and applicable static checks;
  retain actual per-file diagnostics. Compare documented methods to source.
- Native development-tree tests as authorized by maintainer: baseline 500 ms,
  then 250/50 ms experimental policy, repeated generic launches, mixed
  adapters, verified UUID/placement and no false matches; compare elapsed
  intervals without claiming interactive authentication latency improvements.
  Exercise both Wayland/XWayland and native X11. Stop/restart must preserve
  managed applications. Review the effect of changed timing on recovery.
- On the final restored Plasma-managed session bus, prove startup, clean
  graphical logout, graphical shutdown/power-on and graphical restart; no
  unnecessary second user bus or Polkit relaxation. Verify hook invocation
  independently if necessary. Do not confuse logout with a kernel reboot.
- Review and obtain explicit publication authorization; maintainer signs,
  pushes and merges. Do not reopen archived Step 1.9 or claim 0.1.3 accepted
  before release QA. Follow normal stage-upstream plan, transfer/parity and
  release-check, then tarup in the official source repo (human-operated).
- Human integrates ebuild 0.1.3 with preserved modes and elog guidance;
  validate installed paths, dependencies, CONFIG_PROTECT and native tests.
  Return actual release commits and acceptance evidence to this task.

## Status — December 11, 2026 (EST)

The maintainer authorized bounded corrective work within this maintenance task:
configuration presentation expectations, aggregate managed-close response
capacity, corrected SDL sizing semantics and the local `-V` version operation.
No change to V1 geometry defaults, native protocol, authentication/ownership
requirements or snapshot schema. The existing source and test baseline is
`15f63cfcc717a3bc36f1c6ca7c677af338cdd5e4`, signed and pushed on the active
maintenance branch. Development qualification is complete with the evidence
limitations recorded below. Administrative closure was signed and pushed at
`98ae2fd782e2d6708ffc1f7cf6429a02afd2794c` after complete-source preflight,
verified application to all seven paths, 587 exact output fingerprints and
12 focused tests passing. The maintainer requested archival before PR/merge;
the development record was closed before release acceptance.

| Gate | Disposition |
| --- | --- |
| Lifecycle and timing implementation | PASS; 500 ms settle and 100 ms polling defaults retained |
| Complete-source regression | PASS: 1270 Python and 180 JS, zero failures/errors/skips |
| N1–N4 Wayland lifecycle, timing, 58-window launch, recovery, sweep and restore | PASS |
| N5 native X11 corrected seven-window launch and full recovery/restore | PASS |
| N6 targeted native Wayland corrected sizing, under stacking, close and broker rollback | PASS, with remote-observation qualification in native evidence |
| `-V` and documentation | PASS; installed BUILD unchanged during development |
| Administrative evidence and branch review | PASS; signed and pushed at `98ae2fd`; archive transition before PR/merge |
| PR/merge and official 0.1.3 source/ebuild release | PASS; PR #42, upstream `0c8f34c8`, overlay `064efaa4` |
| Installed 0.1.3 acceptance | ACCEPTED by maintainer, 2026-12-12; qualification closed |
| Fleet rollout | Separate maintainer decision; not authorized by this record |

## Final installed-production acceptance — December 12, 2026 (EST)

The maintenance task merged in [PR #42](https://github.com/JosephBrendler/joetoo-ai/pull/42)
at `362933612e0336ff2f4d489c826497e42b4d08a7`. The official
signed source release and overlay integration are `0c8f34c8` and
`064efaa4`. Installed 0.1.3 is the accepted V1 production baseline.
All authorized native qualification is closed: 59-window gmki91 Wayland
recovery/sweep/restore including power-cycle restoration; 58/58 q552u01
launch and verified close/retirement; 15-window slim2 native-X11 recovery,
snapshot and fresh restore, with one retained dispatch failure, successful
retry and a subsequent complete sweep. Strict/NLA unequal SDL sizing was
verified in both backends, including actual remote resolution on slim2.
The documented residual observations, protected executable-freshness WARN,
and scope of remote-connection evidence remain in the
[installed acceptance evidence](installed-production-acceptance-evidence-2026-12-12.md). No further
native testing or corrective release is required by this approval. V2
remains unopened.

### Evidence index

- [0.1.2 production-scale baseline, December 10](production-scale-evidence-2026-12-10.md)
  — historical baseline; subsequent lifecycle completion is in the native record.
- [Candidate implementation and regression evidence, December 11](implementation-acceptance-evidence-2026-12-11.md)
  — corrections, failed preflight gates, final complete regression and commits.
- [Native qualification evidence, December 11](native-qualification-evidence-2026-12-11.md)
  — N1–N6, timing, diagnostic findings, corrected native X11/Wayland,
  snapshot/restoration, broker rollback and evidence qualifications.
- [Installed production acceptance, December 12](installed-production-acceptance-evidence-2026-12-12.md)
  — published source/ebuild, three-host native qualification, residual findings,
  and explicit maintainer acceptance.
- [Archived handoff](HANDOFF.md) — final status and historical dispatcher.

Original terminal logs and screenshots remain private; public evidence is
normalized. No fleet deployment is implied by this record.

## Remaining release gates

Historical release checklist retained for traceability. The gates below are
completed or explicitly dispositioned by the final installed acceptance above;
they are not outstanding instructions. Fleet rollout remains separate.

1. Administrative closure is signed and pushed. Maintainer reviews the
   archive transition and complete branch diff, verifies source parity,
   signs off/signs and pushes the archive commit, processes PR/merge and
   records actual identities. Step 1.9 remains archived; V2 is not opened.
2. Human-operated `joetoo-kwin-stage-upstream` plan, curated transfer,
   parity and release checks, MANIFEST/license/provenance/mode review of
   additions, then official source tarup/release for 0.1.3. No development
   evidence, raw private logs, fixtures or closure-delivery tools in tarball.
3. Human integrates 0.1.3 ebuild in joetoo: install the three inactive Plasma
   example files under `/usr/share/joetoo-kwin/config-examples/plasma/`,
   preserve shutdown script 0755 (desktop entry and README 0644), replace
   obsolete runlevel activation elog with graphical-user opt-in copy/start
   guidance. No automatic HOME writes, user bus creation or service start.
   Preserve CONFIG_PROTECT, native SDK selection, source-only packaging,
   version-generated BUILD, existing dependencies and installed paths.
4. Emerge and verify installed 0.1.3 on representative Wayland and native
   X11 hosts, using packaged CLI/helpers and broker (no development override).
   Verify BUILD/`-V`, optional backend records and separate `-s` compatibility
   report; preserve documented executable-freshness limitation. Check default
   and explicit 100 ms settle/cadence behavior, preserved config and inactive
   lifecycle example modes, explicit account setup, graphical logout,
   shutdown/power-on and restart on the Plasma-owned bus. Verify managed
   launches, move/stacking, same-compositor restart, snapshot/sweep/restore
   and no unrelated closure. On the secondary workstation that rejected the
   0.1.2 large sweep, explicitly exercise a comparable large installed `-x`
   and verify all targeted removals/retirements; the earlier failure's cause
   was plausible but not confirmed on that host. Capture strict/NLA unequal
   SDL arguments and actual 1024x768 remote resolution together in an installed
   Wayland run (and confirm native X11); verify final frame and close. Do not
   infer authenticated remote usability from registration alone. Retain
   ordinary interactive locale and account-specific geometry.
5. Return actual official commits, source archive/ebuild and installed QA
   evidence; maintainer accepts 0.1.3 or authorizes a bounded corrective round.
   Fleet rollout is a separate decision. No V2 work authorized.
