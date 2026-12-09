# Step 1.9 — readonly helper audit #11 acceptance evidence (2026-11-29)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition: ACCEPTED by the maintainer.** The source readability review
and bounded pylint cleanup for `libexec/joetoo_kwin_readonly.py` were
explicitly accepted; the maintainer ran `git commit -s -S` with subject
`libexec/joetoo_kwin_readonly.py acceptance`, then pushed `3cef660`
(`3cef660a63433739a6de6bbd328b0833c1d5b6b0`) on
`task/joetoo-kwin-step1.9-packaging-integration` (2026-11-29,
America/New_York). GitHub lists four paths in that commit: the helper,
`HANDOFF.md`, `README.md`, and the audit ledger. The separate root
`.agents/skills/joetoo-patch-delivery/SKILL.md` modification was **not**
included in this commit; do not infer that it was pushed by `git add .`
from within the nested project directory. The subsequent pushed
`a8a5529` changed only the next-audit prompt to `managed_close.py`;
this evidence update does not repeat that already-committed edit.

## Source scope and readability work

The module is the CLI's read-only JSON response validator and renderer for
`joetoo-kwin -s` (`RegistryStatus`) and `-i MANAGED_ID` (`GetManaged`).
The Bash CLI makes the D-Bus call and supplies JSON on inherited descriptor
3; the helper validates types and relationships and prints only selected
fields. It does not perform D-Bus operations or modify managed windows.

The maintainer reviewed and approved the module-level contract and all eight
functions: `unique_keys`, `obj`, `integer`, `boolean`, `token`,
`validate_status`, `validate_info`, and `main`. The audit documented:

- duplicate-key rejection via `json.load(object_pairs_hook=unique_keys)`;
  strict integer/boolean validation rather than coercion
- full-token matching, inclusive bounds, exact category sets and sum
  invariants for managed windows and launch requests
- placement ID/state and observation synchronization requirements;
  advisory concern reporting versus malformed-response rejection
- positive managed-ID and canonical UUID checks, intended desktop/slot,
  and absence of remote-connection or current-window-health proof
- historical observation display limits, safe resource-class tokens,
  optional bounded geometry, and restricted output fields
- descriptor 3 lifetime, generic validation failures and distinct
  exit statuses: 0 valid display, 1 explicitly UNKNOWN, 2 invalid input
  or malformed/inconsistent broker response

Readability edits included explanatory docstrings/inline comments and
long-line formatting. A subsequent narrowly scoped pylint cleanup renamed
the local `obj` dictionary in `unique_keys()` to `result`, retained the
security-intended exact type checks, and used targeted suppressions for
complexity and intentional type comparisons. The duplicate geometry
superset explanation and hypothetical extra-field examples were removed.
This was not a general refactor or a protocol change.

## Maintainer-supplied validation on gmki91

| Check | Reported result | Scope/timing |
|---|---|---|
| Original `validate_scripts libexec/joetoo_kwin_readonly.py -l` | pylint **9.55/10**, seven findings; result **errors** | Before final lint cleanup |
| Corrected same command, `validate_scripts-1.0.22` | pylint **10.00/10** with no reported findings; result **Ok** | After patch |
| `python3 -m unittest discover -s tests -p 'test_step1_8_readonly_cli.py' -v` | **9/9 tests passed**, `OK` | After patch; CLI/helper integration and validation |
| Patch checksum and Git application | SHA-256 `93b7eb257f46832033cf32aa62d28022ea4cbcafd0a9f8ea5cc49703ebd7ccdd`: OK; applied cleanly | Lint-cleanup patch |
| Resulting Git blob | `473ce4cbb8a5d7c161fab079151da38b137a2d1a`: verified by the user's command | Lint-cleanup candidate |
| `git diff --check` | Passed | After patch |
| `./tools/restart_joetoo-kwind test` | **1,117/1,117 Python** and **180/180 JavaScript** tests; development `--check` and both D-Bus introspections passed | **Before** final readonly lint patch; broad development checks |

The nine focused test methods cover empty/status snapshots, transaction
terminal and active states, uncertainty advisories, invalid JSON/types and
duplicate keys, found/historical records and private-field exclusion,
UNKNOWN versus malformed responses, CLI argument rejection, missing helper,
and broker unavailability. The broader test run was not repeated after the
final readonly lint edit; no claim of post-edit full-suite execution is made.
A separate broker contract suite is `tests/test_step1_4c_queries.py`, but
no separately timed, post-edit run of it was reported.

## Separate installation-path finding; not a readability blocker

A source review at `e44ec95` (still applicable to the inspected CLI/POC
installer) found a specific development-install integration gap:

- `tools/joetoo-kwind-install-poc` deploys the CLI to
  `~/.local/bin/joetoo-kwin` and 14 other declared files; it does **not**
  install `joetoo_kwin_readonly.py` or check it
- the CLI's `readonly_managed_query()` resolves its helper beside the CLI
  in `libexec/`, then falls back to
  `/usr/libexec/joetoo-kwin/joetoo_kwin_readonly.py`; it does not look in
  the POC installer module directory `~/.local/libexec/`
- other CLI modes use source-tree-relative launch/persistence helpers;
  these require a complete installed-path inventory audit rather than
  assuming all installed CLI operations are deployable

Therefore the successful 15-file POC `--check` confirms only the files in
that installer's own inventory. It does **not** prove that the deployed CLI
can resolve every helper, nor does it prove that the eventual Gentoo
installed image is complete. No native installed-CLI failure was reproduced
as part of this evidence, and no POC/packaging files were changed.

This remains **Step 1.9 source-to-installed contract reconciliation**, not
an acceptance blocker for the audited source comments. Review the CLI,
POC inventory, MANIFEST, packaging contract, OpenRC paths and package image
together; then run separate installed-path smoke checks.

## Audit ledger and next work

- #11 `libexec/joetoo_kwin_readonly.py`: **ACCEPTED**, commit `3cef660`
- production readability progress: **11/26 accepted**, **15 pending**
- next #12: `libexec/joetoo_kwin_managed_close.py`, **PENDING**;
  [audit prompt](step1.9-source-stabilization_comment_audit_prompt.md)
  now targets that file, based on the maintainer's supplied instructions
- preserve the distinction between source-comment acceptance and release
  provenance, runtime-path fixes, `tarup`, ebuild and packaged-path QA
