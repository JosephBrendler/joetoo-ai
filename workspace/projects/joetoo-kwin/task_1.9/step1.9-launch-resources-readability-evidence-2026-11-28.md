# Step 1.9 — launch-resource helper readability audit evidence

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Status: VALIDATED candidate — maintainer acceptance pending.** This record is
part of a proposed patch; it is not evidence of a maintainer commit or release.

## Exact source and scope

- Repository: `JosephBrendler/joetoo-ai`, branch
  `task/joetoo-kwin-step1.9-packaging-integration`.
- Verified pushed baseline commit: `6847113dba50f3de8b40d61239b62a6e5fb38439`
  (`libexec/joetoo-kwind` readability acceptance, maintainer committed/pushed).
- Target: `libexec/joetoo_kwin_launch_resources.py`, original Git blob
  `70c688d26f31360ec10b643b8a5d8e21d28befad`.
- Allowed change: comments and Python docstrings only; no implementation,
  interface, default, test, caller, installer or packaging behavior changed.
- Related task records updated in this candidate: `HANDOFF.md`, `README.md`,
  `step1.9-comment-readability-audit-ledger.md` and this evidence file.

## Reviewed implementation and adjacent documentation

The whole Python helper was reviewed together with the Bash resource caller
(`launch_resource`), Dolphin-local preflight (`launch_preflight`), desktop
confirmation/provision/verify sequence (`open_plan`), the five focused
resource tests, `MANIFEST` and the Step 1.9 source-maintainability skill.

| Function or component | Inline explanation and contract coverage |
| --- | --- |
| Module, `INTERFACE` | subprocess JSON protocol, local-only versus D-Bus modes, no broker/window ownership, effects of `provision` |
| `local_path(target, config)` | home-relative targets and unused config parameter, rejecting controls/URIs, strict path/symlink resolution, read/search access caveat |
| `Desktops.__init__(bus)` | unique owner pinning, direct proxy, explicit introspection, `createDesktop` D-Bus `(u,s)` input signature and separate interfaces |
| `Desktops.snapshot()` | owner recheck, property shapes, sorting position/ID pairs, contiguous positions, nonempty unique IDs and bounded count |
| `Desktops.append_desktop()` | dbus.UInt32 for an append position, empty name and no client/window effects |
| `Desktops.ensure(required, baseline, create)` | required-count bound, preflight owner and ordered-prefix invariants, concurrent append allowance, verification versus post-confirmation creation, polling and partial additions retained |
| `main()` | CLI modes (`local-path`, `snapshot`, `provision`, `verify`), JSON argument/result contracts, lazy D-Bus use, stderr and exit-code paths |

**Inline coverage exceptions:** straightforward assignments, `return str(path)`,
final `return current`, and `sys.exit(main())` require no additional separate
block comments beyond their adjacent explanations/docstrings. No shell
`summarize_header` tags apply to Python; its extractor does not parse docstrings.

## Checks performed in isolated test fixtures

The exact committed source and the existing focused test module were recovered
and verified by Git blob SHA. The audited file was tested beside the existing
`test_step1_5c4_resources.py` with a small import shim providing only `ROOT`
for `test_step1_5a_plan`; this is **not** the full repository test harness.

- Python AST of the original and audited file, with docstring nodes removed:
  **identical**; executable logic unchanged.
- Python bytecode compilation on original and audited file: **PASS**.
- `python3 -m unittest discover -s tests -p 'test_step1_5c4_resources.py'`
  in the original fixture: **5/5 PASS**.
- Same five tests against the audited file: **5/5 PASS**.
- Unified patch integrity, `git apply --check --whitespace=error`, and
  whitespace validation: **PASS**, in a reconstructed exact-baseline fixture.
- Full 1,117-test Python suite, 180-test JavaScript suite, live KWin desktop
  provisioning, installed-image and package smoke QA: **not run for this patch**.
  Earlier maintainer-reported regression and introspection results belong to
  broker acceptance `6847113`, not to this isolated resource-helper audit.

## Separate existing observations, not source changes

- `Desktops.__init__()` checks that the write-capable `createDesktop` method
  exists even when invoked for a read-only `snapshot` or `verify`; this is
  current code behavior, not a demonstrated failure.
- A supplied `baseline` is the previous caller-captured inventory, not an
  independent authorization credential. Prefix/owner checks permit appends
  by another actor but reject removed or reordered baseline desktops.
- `os.access` checks permissions at preflight time only. The creation polling
  interval uses a monotonic deadline, but a D-Bus query also has its own
  timeout, so the loop is not a strict end-to-end two-second guarantee.

**Proposed audit-ledger disposition:** `VALIDATED` for file #9, pending the
maintainer's review and express acceptance; do not mark `ACCEPTED` yet.
The next ordered production-source audit, after acceptance, is #10
`libexec/joetoo_kwin_registry.py`. Production release integration remains
separate.
