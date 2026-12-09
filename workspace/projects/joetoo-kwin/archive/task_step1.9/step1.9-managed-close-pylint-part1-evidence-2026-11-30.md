# Step 1.9 — managed-close pylint remediation Part 1 evidence (2026-11-30)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition: VALIDATED local candidate; maintainer acceptance pending.**
This remediation follows the audit #12 comment/docstring patch, which the
maintainer applied but had not committed when proposing Part 1. It does **not**
accept the full #12 readability audit, change the release manifest, or establish
installed-package QA. No commit, push, merge or deployment was performed by
the patch producer.

## Exact source and permitted scope

- Repository: `JosephBrendler/joetoo-ai`, branch
  `task/joetoo-kwin-step1.9-packaging-integration`, committed HEAD
  `3a3ceb9e469c41d3b223aba0fd19c6e6ef15566f`.
- The patch input is the **uncommitted audit #12 source**
  `libexec/joetoo_kwin_managed_close.py`, SHA-256
  `749cbab202adb1d83c43278948ff739e203f2ee139a1b07dfa7efc54347ad2c3`;
  it is **not** the older file at Git HEAD, whose Git blob is
  `4f2f22569de0822b0f5986e151d1005394b3650a`.
- Proposed Part 1 source output SHA-256:
  `721b5ad9c10166f42bc755f5fabc21c32455d61574460ede6633cf5cad38f27f`.
- The original untracked `task_1.9/step1.9-managed-close-readability-evidence-2026-11-30.md`
  is preserved, as is the unrelated root-level patch-delivery `SKILL.md` edit.
- This patch modifies the single Python source and **creates** this separate
  Part 1 evidence file. HANDOFF, README and audit ledger are left unchanged
  pending explicit review/acceptance.

## Part 1 treatment and rationale

| Pylint messages | Treatment |
|---|---|
| `C0301` | format all source lines to at most 100 characters; retain expressions and callback arguments |
| `R1735` | convert ten `dict(name=value, ...)` calls to dictionary literals; retain `dict(DEFAULTS)` copy |
| `W0621`, `W0613` | move `sys` import to module scope; rename a callback's unused `*unused` argument to `*_unused` |
| `W0201` | initialize `_owner_watch = None` in `CloseRuntime.__init__` before first use |
| `C0415` | move ordinary `sys` and `select` imports to module scope; preserve and document lazy `dbus`, `CallerIdentity`, `_proc_info`, and `RegistryError` imports with targeted annotations to keep the lightweight standalone settings commands and runtime dependency boundaries intact |
| `C0123` | keep exact `type(x) is int`/`is not int` checks for strict settings, protocol, native PID and helper exit-code validation; bool subclasses int and must not satisfy integer schemas; use idiomatic `isinstance(..., bool)` where it is semantically equivalent because `bool` cannot be subclassed |
| `R0904`, `R0911`, `R0912`, `R0914`, `R0915`, `R0916`, `R1710` | retain serial close state-machine logic, guard predicates and callback/return patterns; use narrowly located suppressions, with Version 2 simplification review notes in the class and high-complexity functions |

Version 2 planning is **not** an authorization to change Version 1 close
semantics. Any future decomposition must retain pinned bus ownership,
confirmation, identity matching, source/revision continuity, helper-reaped
uncertainty, fixed bulk-sweep membership, and no forced process termination.

## Deferred to remediation Part 2 — deliberately untouched

- `W0718`: individual review of broad catches, especially asynchronous D-Bus
  callbacks and fail-closed cleanup/uncertainty outcomes.
- `W0707`: individual review of CLI exception chaining and redacted exit paths.
- `W0212`: individual review of broker-owned protected members and interface
  boundaries; no new public facade or broad suppression is introduced here.

Do not interpret this Part 1 patch as a claim of pylint 10.00/10; the three
categories above are intentionally still open. The user's pre-remediation
`validate_scripts-1.0.22 -l` run reported pylint **7.16/10** and **errors**.
The script's shell exit allowed the user's concluding `PASS` echo despite
that lint failure; inspect the validator's actual diagnostics, not the echo.

## Producer validation

- Reconstructed the complete committed source and actually applied the
  existing audit #12 readability patch inside a disposable Git repository;
  audited working source SHA-256 matches the maintainer's full-source preflight.
- Compiled the whole Part 1 candidate successfully; **zero lines over 100
  characters** (an actual source check, not a claimed pylint run).
- Full-module Python ASTs compare identically **after explicit normalization
  of only the approved changes**: keyword-only `dict` literals, two exact-bool
  predicates, `sys`/`select` import relocation, one constructor field
  initialization, one unused vararg spelling and docstrings. This is not a
  blanket normalization of methods or control-flow branches.
- A small isolated comparative smoke check gave identical results for
  **9 settings probes, 8 JSON parsing probes and 3 command-line invocations**
  on the audited baseline and Part 1 candidate. This is not the full test suite.
- Bundle producer tests verify actual patch application from a nested cwd,
  no skipped paths, source and evidence output byte parity, compile, and
  whitespace checks without touching the maintainer's checkout.
- The maintainer previously reported **46/46 broker + 8/8 CLI + 9/9 native**
  focused tests passing **on the audit #12 readability candidate before Part 1**.
  Those tests and `validate_scripts` must be rerun **after actual Part 1 apply**;
  they have not been run by the patch producer on this new candidate.

## Acceptance boundary

Review the exact patch, then run its full-source preflight before applying.
After application run the three focused suites, review `validate_scripts -l`
remaining diagnostics by category, and preserve the open Part 2 decisions.
Only the maintainer may accept, stage, commit or publish this remediation.
