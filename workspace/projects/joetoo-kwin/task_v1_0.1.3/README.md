# joetoo-kwin V1 maintenance — 0.1.3 candidate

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

## Verification and release progression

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

## Status

0.1.2 is the accepted release. This is a candidate, not released or deployed.
The supplied focused tests are not a substitute for the full regression or
native gates. Maintainer retains decisions on release and fleet rollout.
