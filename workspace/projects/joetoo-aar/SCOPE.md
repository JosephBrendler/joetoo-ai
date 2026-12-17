# Authorized development scope

The maintainer's 2026-12-15 task authorizes this bounded, independent candidate
development under `workspace/projects/joetoo-aar/`: source comparison, proposed
contracts, implementation, automated qualification, readability audit and handoff.
These proposals are not maintainer acceptance decisions.

Only this directory may change. Use the existing separate task branch
`task/joetoo-aar-development`; preserve the KWin maintenance branch and all
reference repositories. Do not install, retrofit applications, administer hosts,
run reference application workflows, or change header contracts. Acceptance,
signed commits, publication, integration and fleet deployment remain reserved.

Acceptance targets for review:

- Preserve original action failure, distinguish raw reporting results and
  inconsistent masks, guard decoder returns, support severity and custom text.
- Offer same-line silent and separate-line output presentation; independently
  capture both announcement calls, without cancelling or repeating an action.
- Provide independent statuses for caller recovery/accounting without an engine.
- Use POSIX syntax, literal argv, current-shell execution and nested-call storage
  without scratch globals. Document reserved results and errexit limitations.
- Test actual candidate functions with injected failures, all reporting masks,
  strict-mode contexts, nesting, arguments, state, available shells, actual
  unchanged header dependencies and actual metadata extraction where practicable.
- Record source identities, unavailable checks and inherited defects accurately.

On 2026-12-17 the maintainer authorized the bounded PR #44 correction:
lowercase result and optional message variables, header-owned defaults and
suppression, focused tests, documentation and evidence. No header changes.

No integration acceptance, native fleet qualification or application regression
execution is part of this effort. Existing KWin regressions do not exercise
these independent candidates; the focused suite is their regression suite.
