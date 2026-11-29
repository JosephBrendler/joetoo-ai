# Step 1.9 — source maintainability/comment audit ledger

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Recorded 2026-11-27; updated 2026-11-29 through `872c59d`.** Source scope
is derived from the project-root `MANIFEST` (rechecked at `a8bb924`), not
an independent release allowlist. This is an **ordered review checklist**,
not a staging manifest.
See [HANDOFF.md](HANDOFF.md), [README.md](README.md), and
[the audit instructions](step1.9-source-stabilization_comment_audit_prompt.md).

Statuses: `PENDING` (not yet accepted), `INSPECTED`, `DRAFTED`, `VALIDATED`,
`ACCEPTED` (explicit maintainer semantic/inline-comment acceptance), and
`BLOCKED`. Lint/tests alone do not constitute `ACCEPTED`.

## Ordered production-source review

| # | Source relative to project root | Language / role | Status | Evidence / next action |
|---:|---|---|---|---|
| 1 | `joetoo-kwin` | Bash CLI | **ACCEPTED** | Maintainer acceptance in `f4e9ba92`, 2026-11-25 |
| 2 | `libexec/joetoo-kwin-plan-functions` | Bash planning library | **ACCEPTED** | Maintainer acceptance in `f4e9ba92`, 2026-11-25 |
| 3 | `libexec/joetoo-kwin-launch-functions` | Bash runtime launches | **ACCEPTED** | Reviewed by maintainer and committed as `98ce0d4`, 2026-11-27 |
| 4 | `libexec/joetoo-kwin-session.bashrc` | Bash session setup | **ACCEPTED** | Reviewed by maintainer and committed as `98ce0d4`, 2026-11-27 |
| 5 | `eselect/joetoo-kwin.eselect` | Gentoo eselect module | **ACCEPTED** | Maintainer accepted comment audit in `fe35801`, 2026-11-28; `configs/` behavior change in `0dd2ba3` |
| 6 | `user-init.d/joetoo-kwind` | OpenRC user-service script | **ACCEPTED** | Maintainer accepted/pushed `875d8ca`, 2026-11-28; readability acceptance is not new OpenRC lifecycle QA |
| 7 | `libexec/joetoo-kwin-exposure.py` | Python | **ACCEPTED** | Maintainer accepted/pushed `a8bb924`, 2026-11-28; comment audit plus separately noted panel-warning behavior; [evidence](step1.9-exposure-readability-panel-warning-evidence-2026-11-28.md) |
| 8 | `libexec/joetoo-kwind` | Python D-Bus broker | **ACCEPTED** | Maintainer accepted, committed and pushed `6847113` (2026-11-28); Python 1,117/1,117 and JavaScript 180/180 passed in maintainer native regression evidence |
| 9 | `libexec/joetoo_kwin_launch_resources.py` | Python | **ACCEPTED** | Maintainer accepted, committed and pushed `fbce73f`, 2026-11-29; [evidence](step1.9-launch-resources-readability-evidence-2026-11-28.md) |
| 10 | `libexec/joetoo_kwin_registry.py` | Python | **ACCEPTED** | Partial acceptance `461c33a`; final maintainer acceptance/push `872c59d`, 2026-11-29; `validate_scripts-1.0.22 -l` pylint 10.00/10 (`Ok`); [evidence](step1.9-registry-readability-evidence-2026-11-29.md) |
| 11 | `libexec/joetoo_kwin_readonly.py` | Python | PENDING | Audit read-only queries; required in package inventory |
| 12 | `libexec/joetoo_kwin_managed_close.py` | Python | PENDING | Audit close and cleanup contracts |
| 13 | `libexec/joetoo_kwin_recovery.py` | Python | PENDING | Audit recovery state and validation |
| 14 | `libexec/joetoo_kwin_persistence.py` | Python | PENDING | Audit snapshots and filesystem safety |
| 15 | `libexec/joetoo_kwin_rdp_launch.py` | Python | PENDING | Audit RDP supervision and cleanup |
| 16 | `libexec/joetoo_kwin_rdp_target.py` | Python | PENDING | Audit target parsing/security |
| 17 | `libexec/joetoo_kwin_vnc_launch.py` | Python | PENDING | Audit VNC supervision and cleanup |
| 18 | `libexec/joetoo_kwin_vnc_target.py` | Python | PENDING | Audit target parsing/security |
| 19 | `libexec/joetoo_kwin_vnc_identity.py` | Python | PENDING | Audit viewer identity evidence |
| 20 | `libexec/joetoo_kwin_sftp_target.py` | Python | PENDING | Audit SFTP target parsing |
| 21 | `libexec/joetoo_kwin_sftp_advisory.py` | Python | PENDING | Audit nonblocking SFTP advice |
| 22 | `libexec/joetoo_kwin_sftp_capability.py` | Python | PENDING | Audit capability preflight |
| 23 | `joetoo-kwin-resident.js` | KWin JavaScript | PENDING | Audit observer, callbacks, KWin APIs and identity |
| 24 | `native/managed-close/adapter.cpp` | C++ | PENDING | Audit native effect and lifetime/ABI assumptions |
| 25 | `native/managed-close/x11.cpp` | C++ | PENDING | Audit X11/XWayland helper and protocol behavior |
| 26 | `native/managed-close/channel.h` | C++ header | PENDING | Audit shared native declarations and contracts |

**Scope accounting:** 10 accepted of 26 production code files; 16 remain
without recorded maintainer acceptance (#11 is next). `native/managed-close/CMakeLists.txt`
needs related build/installation commentary review alongside the C++ files;
`native/managed-close/metadata.json` gets separate accuracy/provenance review.
Test fixtures, archived POCs and unshipped tools are not counted as production
source. Do not infer audit completion from a prior regression pass.

**Additional reference tool (outside the curated release):**
`tools/joetoo-kwin-stage-upstream` was included with the first three
maintainer-accepted readability files in commit `f4e9ba92` (2026-11-25).
It is the explanatory-comment standard, not a 27th release-script entry.

## Accepted selector, OpenRC service, exposure helper and broker evidence

The `configs/` selector behavior update was validated with ShellCheck
and **18/18** focused tests, then committed/pushed as `0dd2ba3`; see
[selector evidence](step1.9-eselect-configs-evidence-2026-11-27.md).
Maintainer comment/readability acceptance of the selector followed in
`fe35801`, and user OpenRC service acceptance in `875d8ca`. These
acceptances do not imply installed-package or OpenRC lifecycle QA.

The exposure-helper audit was accepted/pushed as `a8bb924`; that
commit also deliberately removed the panel-window exposure-check
exclusion (functional change). Native `gmki91` `-o -f` evidence
shows two panel warnings before confirmation when an `over` RDP window
covers the planned panels; the post-`-x` rerun completed **3/3**.
See [exposure acceptance and warning evidence](step1.9-exposure-readability-panel-warning-evidence-2026-11-28.md).
No packaged-path QA or full regression run is claimed for the exposure-only audit.

The broker readability review was accepted by the maintainer and committed/pushed
in `6847113`. The maintainer subsequently reported a successful source-tree
regression of 1,117 Python and 180 JavaScript tests and working D-Bus
introspection; this is not installed-package QA. File #9 was subsequently
accepted and pushed in `fbce73f`, supported by the
[resource-helper evidence](step1.9-launch-resources-readability-evidence-2026-11-28.md).
File #10 was subsequently partially accepted in `461c33a` and accepted/pushed
in `872c59d` after pylint remediation; the maintainer's
`validate_scripts-1.0.22 -l` run reported pylint 10.00/10 and `Ok`. See
[registry evidence](step1.9-registry-readability-evidence-2026-11-29.md).
This source lint result does not establish full regression or packaged-path QA.

## Separate functional issue / policy notes

- `plan_defaults()` now sets both the remote RDP size and the initial local
  RDP client size to `1024x768` (verified at `a8bb924`);
  `joetoo-kwin-template.conf` and `docs/configuration-reference.md` still
  describe initial local `800x600`. Reconcile reference defaults separately
  without reopening accepted comment audits.
- The revised Step 1.9 packaging contract was synchronized to user
  `configs/` in `4d7220f` (verified at `a8bb924`); do not reintroduce
  the obsolete profile-directory terminology during release staging.
- The selector's retained `.profile-selection.lock` filename is intentionally
  left unchanged to coordinate older/newer module instances; it is an internal
  compatibility name, not a user configuration-directory contract.

## Next operator sequence

1. **Current maintainer checks:** run `validate_scripts -l` for the already
   accepted Python files `libexec/joetoo-kwin-exposure.py`,
   `libexec/joetoo-kwind`, and `libexec/joetoo_kwin_launch_resources.py`.
   Review any pylint findings for behavior-preserving adoption versus
   explained, narrow suppression; results have not yet been reported.
   Do not repeat the ten accepted readability audits.
2. **Next new readability audit:** #11 `libexec/joetoo_kwin_readonly.py`,
   using the maintainer's source-maintainability instructions; then the
   remaining Python modules, `joetoo-kwin-resident.js`, three C++ files
   and related CMake commentary. Record focused validation and explicit
   acceptance per file.
3. Separately reconcile runtime installed paths, provenance, packaging
   contract, upstream staging, tarup, ebuild and packaged-path QA.
