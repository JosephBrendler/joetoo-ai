# Step 1.9 — source maintainability/comment audit ledger

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**CLOSED — 27/27 accepted and merged on 2026-12-03 (PR #38).**
Final source audit checkpoint `6b972b9`; merge baseline
`abcbbc606de83236b508162b8eaf1c84ece8e480`.
See [merge evidence](step1.9-pr38-merge-closure-2026-12-03.md). Source scope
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
| 8 | `libexec/joetoo-kwind` | Python D-Bus broker | **ACCEPTED** | Readability accepted `6847113`; final pylint cleanup accepted/pushed `e44ec95` (2026-11-29); `validate_scripts -l` 10.00/10 (`Ok`); 1,117 Python and 180 JS tests passed; 189 suppressed messages documented below |
| 9 | `libexec/joetoo_kwin_launch_resources.py` | Python | **ACCEPTED** | Maintainer accepted, committed and pushed `fbce73f`, 2026-11-29; [evidence](step1.9-launch-resources-readability-evidence-2026-11-28.md) |
| 10 | `libexec/joetoo_kwin_registry.py` | Python | **ACCEPTED** | Partial acceptance `461c33a`; final maintainer acceptance/push `872c59d`, 2026-11-29; `validate_scripts-1.0.22 -l` pylint 10.00/10 (`Ok`); [evidence](step1.9-registry-readability-evidence-2026-11-29.md) |
| 11 | `libexec/joetoo_kwin_readonly.py` | Python | **ACCEPTED** | Maintainer accepted, signed off, signed and pushed `3cef660` (2026-11-29); pylint 9.55→10.00/10 (`Ok`); focused readonly CLI tests 9/9; [evidence](step1.9-readonly-readability-evidence-2026-11-29.md) |
| 12 | `libexec/joetoo_kwin_managed_close.py` | Python | **ACCEPTED** | Maintainer signed/pushed `701421c` (2026-11-30), following review checkpoint `862663a`; 1,117 Python / 180 JS development tests, installer check and native D-Bus introspection passed |
| 13 | `libexec/joetoo_kwin_recovery.py` | Python | **ACCEPTED** | Maintainer signed/pushed `797f908`, 2026-12-01; final pylint 10.00/10 (Ok); 1,125 Python after fixture fixes, 180 JS, native X11/Wayland F1–F3; [evidence](step1.9-recovery-pylint-f1-f3-evidence-2026-12-01.md) |
| 14 | `libexec/joetoo_kwin_persistence.py` | Python | **ACCEPTED** | Maintainer signed/pushed `0225234` and `865751c`, 2026-12-02; final pylint 10.00/10, executable AST parity for comments, 71/71 cleanup preflight, 1,135 Python / 180 JS development regression; [evidence](step1.9-persistence-readability-cleanup-evidence-2026-12-02.md) |
| 15 | `libexec/joetoo_kwin_rdp_launch.py` | Python | **ACCEPTED** | Maintainer signed/pushed `07c59de`, 2026-12-02; pylint 10.00/10, pre-final-correction AST parity, four descriptor regressions, 223/223 focused, 1,139 Python / 180 JS, native placement/recovery; [RDP acceptance evidence](step1.9-rdp-readability-descriptor-evidence-2026-12-02.md) |
| 16 | `libexec/joetoo_kwin_rdp_target.py` | Python | **ACCEPTED** | Maintainer signed/pushed `07c59de`, 2026-12-02; pylint 10.00/10, complete AST parity, 18/18 target and shared regression; [RDP acceptance evidence](step1.9-rdp-readability-descriptor-evidence-2026-12-02.md) |
| 17 | `libexec/joetoo_kwin_vnc_launch.py` | Python | **ACCEPTED** | Maintainer signed/pushed `6ed577d`, 2026-12-03; four new launch tests, final 33/33; final lint 10.00/10 (Ok) after documented C0302 waiver; [VNC acceptance evidence](step1.9-vnc-readability-ownership-evidence-2026-12-03.md) |
| 18 | `libexec/joetoo_kwin_vnc_target.py` | Python | **ACCEPTED** | Maintainer signed/pushed `6ed577d`, 2026-12-03; final lint 10.00/10, AST parity and 33/33 launch suite; [VNC acceptance evidence](step1.9-vnc-readability-ownership-evidence-2026-12-03.md) |
| 19 | `libexec/joetoo_kwin_vnc_identity.py` | Python | **ACCEPTED** | Maintainer signed/pushed `6ed577d`, 2026-12-03; final lint 10.00/10, AST parity and 8/8 identity / 14/14 broker; [VNC acceptance evidence](step1.9-vnc-readability-ownership-evidence-2026-12-03.md) |
| 20 | `libexec/joetoo_kwin_sftp_target.py` | Python | **ACCEPTED** | Maintainer signed/pushed `b2950df` remediation and `9542769` readability, 2026-12-03; lint 10.00/10 (Ok), AST parity; URI grammar, redaction and normalization; 28/28 shared focused tests; [SFTP acceptance evidence](step1.9-sftp-readability-remediation-evidence-2026-12-03.md) |
| 21 | `libexec/joetoo_kwin_sftp_advisory.py` | Python | **ACCEPTED** | Maintainer signed/pushed `b2950df` remediation and `9542769` readability, 2026-12-03; lint 10.00/10 (Ok), AST parity; nonvetoing NSS/TCP advisory; 28/28 shared focused tests; [SFTP acceptance evidence](step1.9-sftp-readability-remediation-evidence-2026-12-03.md) |
| 22 | `libexec/joetoo_kwin_sftp_capability.py` | Python | **ACCEPTED** | Maintainer signed/pushed `b2950df` remediation and `9542769` readability, 2026-12-03; lint 10.00/10 (Ok), AST parity; worker metadata, mmap ownership and explicit query argument; 28/28 shared focused tests; [SFTP acceptance evidence](step1.9-sftp-readability-remediation-evidence-2026-12-03.md) |
| 23 | `joetoo-kwin-resident.js` | KWin JavaScript | **ACCEPTED** | Maintainer signed/pushed `5cfd04c` lint and `c144cfd` readability, 2026-12-03; exact final tokens/AST, ESLint 0 unsuppressed, 180/180 JS; [resident JavaScript acceptance evidence](step1.9-resident-js-readability-evidence-2026-12-03.md) |
| 24 | `native/managed-close/adapter.cpp` | C++ | **ACCEPTED** | Maintainer reviewed, signed/pushed `6b972b9` (2026-12-03); both builds, four expected raw findings/zero residual, 65 focused regressions; [evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) |
| 25 | `native/managed-close/x11.cpp` | C++ | **ACCEPTED** | Maintainer reviewed, signed/pushed `6b972b9` (2026-12-03); both builds, four expected raw findings/zero residual, 65 focused regressions; [evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) |
| 26 | `native/managed-close/channel.h` | C++ header | **ACCEPTED** | Maintainer reviewed, signed/pushed `6b972b9` (2026-12-03); both builds, four expected raw findings/zero residual, 65 focused regressions; [evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) |
| 27 | `libexec/joetoo_python.py` | Python shared library | **ACCEPTED** | Maintainer signed/pushed `1349e43`; pylint 10.00/10, 51 exact predicates in 12 consumers, 4/4 helper tests and 1,129 Python preflight; installed development check subsequently passed; [evidence](step1.9-joetoo-python-incubation-evidence-2026-12-01.md) |

**Scope accounting: 27/27 production code files accepted.** The maintainer's
personal review, final validation and signed/pushed `6b972b9` close #24–#26.
`native/managed-close/CMakeLists.txt` has validated commentary and B1–B4
build integration at `34f353e`. Metadata and initial native README review
were accepted at `49fe2f6`; native README build policy is reconciled. Final
release provenance remains open. Test fixtures, archived POCs and unshipped
tools are not counted as production source. This is source readability
acceptance, not installed-package QA.

**Supplemental after PR #38 (2026-12-04; outside original 27-file count):**

| Source | Role | Status | Evidence |
| --- | --- | --- | --- |
| `tools/joetoo-kwin-cppcheck` | Development-only native build/lint validator | **ACCEPTED** | Explicit personal maintainer review; signed/pushed `34f353e`; Pylint 10.00/10, 4/4 self-tests, exact native report equivalence, 65/65 regressions. |
| `libexec/joetoo_kwin_build_info.py` | New curated runtime module, introduced by B3 | **ACCEPTED** | Original signed `34f353e`, Pylint 10.00/10, 8/8 focused tests and live native-X11 match; supplemental BI reporting and personal review accepted at signed `942e3c9`. [BI final evidence](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md). |

See [native build integration evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md). The historical 27/27 acceptance is unchanged; the new module
was separately accepted during BI, not by reopening the original audit.

**Additional reference tool (outside the curated release):**
`tools/joetoo-kwin-stage-upstream` was included with the first three
maintainer-accepted readability files in commit `f4e9ba92` (2026-11-25).
It is the explanatory-comment standard, not a 27th release-script entry.

**December 5 follow-up (development tool only):** `tools/joetoo-kwin-stage-upstream`
was revised for direct Joetoo AAR, reporting severity and parity/error handling.
**VALIDATED; explicit maintainer acceptance pending.** The exact working-file
patch applied cleanly, two native lint runs passed, and native plan/verify
passed 108/108 each. Release-check 111/112 correctly reports the outstanding
CMake copyright issue; no tarup. [Staging/AAR evidence](step1.9-source-staging-aar-evidence-2026-12-05.md).
The original 27/27 closed production audit remains unchanged.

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
in `6847113`. The final pylint remediation was accepted/pushed in
`e44ec95`; on `gmki91`, `validate_scripts-1.0.22 -l` reported
**10.00/10**, no unsuppressed findings and **Ok**. A development
`restart_joetoo-kwind test` run passed **1,117 Python** and
**180 JavaScript** tests, installed development-file checks, and
broker/native-close D-Bus introspection. `grep disable` found
**113 pylint directive lines**, while a separate pylint
`suppressed-message` audit reported **189 suppressed messages**
and **zero useless suppressions**. The commit subject
mentions an **earlier 142-finding estimate** from remediation
accounting, not the measured current total. These results do not
constitute packaged-path QA. File #9 was subsequently
accepted and pushed in `fbce73f`, supported by the
[resource-helper evidence](step1.9-launch-resources-readability-evidence-2026-11-28.md).
File #10 was subsequently partially accepted in `461c33a` and accepted/pushed
in `872c59d` after pylint remediation; the maintainer's
`validate_scripts-1.0.22 -l` run reported pylint 10.00/10 and `Ok`. See
[registry evidence](step1.9-registry-readability-evidence-2026-11-29.md).
This source lint result does not establish full regression or packaged-path QA.

File #11 `libexec/joetoo_kwin_readonly.py` was fully reviewed,
then underwent bounded lint cleanup; the maintainer explicitly
accepted and pushed `3cef660`. On `gmki91`,
`validate_scripts-1.0.22 -l` improved from 9.55/10 (seven findings)
to 10.00/10 (`Ok`). After the cleanup, all **9/9** cases in
`test_step1_8_readonly_cli.py` passed. The earlier 1,117 Python
and 180 JavaScript development test runs preceded the final
readonly cleanup; no packaged-path QA is claimed. See
[readonly acceptance evidence](step1.9-readonly-readability-evidence-2026-11-29.md).

## Managed-close acceptance #12 and recovery acceptance #13

The maintainer accepted `libexec/joetoo_kwin_managed_close.py` and pushed
`701421c` after the expanded comment/docstring audit. The local
`restart_joetoo-kwind test` report on `gmki91` passed 1,117 Python
and 180 JavaScript tests, the 15-file development installer check,
and broker/native-close D-Bus introspection. The `validate_scripts`
transcript did not include a per-file pylint score; no packaged-path
acceptance or real installation parity is inferred.

Audit #13 was explicitly accepted and pushed by the maintainer in `797f908`.
F1–F3 at `319cc46` passed the 100/100 focused tests and native X11/Wayland
retirement, slot reuse and recovery. The initial Wayland full run passed
180/180 JS but exposed two obsolete historical-observation tests; after
correction the maintainer reported 21/21 focused and 1,125/1,125 full Python
passes, followed by plain and context-aware CLI ShellCheck Ok. Final personal
recovery comment review and actual pylint 10.00/10 (Ok) complete #13.
The final comment edits follow the functional regression runs; see
[December 1 recovery evidence](step1.9-recovery-pylint-f1-f3-evidence-2026-12-01.md) for precise boundaries and findings.

## Shared-library acceptance #27 and persistence acceptance #14

#27 was explicitly accepted/pushed as `1349e43`; the bounded shared-helper
migration and full preflight are recorded in [Joetoo Python incubation evidence](step1.9-joetoo-python-incubation-evidence-2026-12-01.md).
#14 was accepted/pushed as `0225234` after personal readability review,
pylint 10.00/10, complete executable AST comparison excluding docstrings
and 65/65 focused tests. The separate failure-injection cleanup was accepted
in `865751c`, with 71/71 focused tests in preflight, lint 10.00/10 and
subsequent development restart evidence of 1,135 Python and 180 JS passes,
16-file installer update/check and both D-Bus introspections.
See [persistence acceptance evidence](step1.9-persistence-readability-cleanup-evidence-2026-12-02.md). Neither audit requires reopening.

## RDP acceptance #15/#16

The maintainer completed the personal block-level review, explicitly accepted
both RDP modules and signed/pushed `07c59de`. Both actual pylint runs were
10.00/10 (Ok). Reconstructed complete pre-commentary sources matched the
recorded hashes; AST comparison excluding docstrings passed for both before
the separately authorized final CLI descriptor fix. Four descriptor test
methods demonstrate bounded correctness improvements; the final method fails
on the reconstructed baseline and passes on the corrected launcher. Final
223/223 focused RDP tests, 1,139/1,139 Python and 180/180 JS passed; native
configured mixed layout 5/5 and recovery of all six managed windows after
restart passed. See [RDP acceptance evidence](step1.9-rdp-readability-descriptor-evidence-2026-12-02.md). This closes #15/#16, not installed-package QA.

## VNC acceptance #17–#19

Maintainer completed personal review and signed/pushed `6ed577d`. Both lint
and correctness preflight stages reached actual 10.00/10 for all modules;
50/50 then 55/55 focused tests passed. Four ownership corrections and five
regression methods were separately approved; all six expected baseline
assertion failures reproduced. Three accepted source blobs and normalized
executable ASTs match the reconstructed corrected baseline. Final actual
lint for all three modules 10.00/10 (Ok); launcher 9.97/10 solely C0302
after commentary improved to 10.00/10 after its documented waiver. The
maintainer supplied the final three per-file checks on 2026-12-03.
Final focused 55/55, 1,144 Python and 180 JS, development update/restart/check
passed. See [VNC acceptance evidence](step1.9-vnc-readability-ownership-evidence-2026-12-03.md). No new native VNC launch or packaged-path
acceptance is inferred. No repeat audit required.

## SFTP acceptance #20–#22

The maintainer approved 33 pylint dispositions (29 corrections,
four localized suppressions), retained the existing mmap ownership protection,
and approved explicit tool-path argument passing. Three contract-preservation
regression methods passed on original and remediated code; no comparable
ownership defect was reproduced. Signed/pushed remediation `b2950df` and
readability acceptance `9542769` (2026-12-03). Final pylint for all three modules:
**10.00/10 (Ok)**, complete executable AST parity excluding genuine docstrings,
28/28 focused tests in readability preflight, **1,147 Python / 180 JS** in
final development regression. The installer update, service restart and final
reported checks succeeded; no fresh native SFTP or packaged-path QA is inferred.
See [SFTP acceptance evidence](step1.9-sftp-readability-remediation-evidence-2026-12-03.md).

## Resident JavaScript acceptance #23

The maintainer accepted #23 on 2026-12-03 after personal review and final
verification of signed/pushed `c144cfd`, following ESLint remediation `5cfd04c`.
All 93 findings were dispositioned (79 corrections/naming changes, 14
justified findings retained under 13 localized directives). Final executable
tokens and AST match the lint-remediated baseline exactly; suppression
rationales and targets are unchanged. Node syntax, ESLint 10.16.0 (zero
unsuppressed warnings/errors), zero lines over 100 columns, 180/180 JS tests
and committed whitespace checks passed. No new live native or packaged QA
is inferred. See [resident JavaScript acceptance evidence](step1.9-resident-js-readability-evidence-2026-12-03.md).

## Native C++ remediation, commentary and final acceptance, #24–#26

Native C++ remediation and separate F1 alignment accepted at signed/pushed
`c5388fc` (2026-12-03), following packaging/strategy `ad76ab0`. Both
KWin 6.7.6 variants build; exhaustive Cppcheck controls detect four
approved suppressed findings, zero unexplained project diagnostics,
31/11 retained SDK findings and 172/186 active checkers. Both independent
65-test regression runs passed without skips. See [native C++ remediation evidence](step1.9-native-cpp-remediation-evidence-2026-12-03.md).
This is remediation acceptance, not commentary or live/packaged QA.

The maintainer-operated Cppcheck workflow and commentary checks passed on
2026-12-03: all original C++ lines preserved, 279 comment lines added;
eight normalized compiler-preprocessed translation units identical;
both variants built and the same four approved findings were detected
without suppressions, zero unexplained project findings with them,
31/11 external SDK findings unchanged, and 65 focused tests passed.
The related CMake comment-only patch also passed both builds, pinned
report comparison, 65 regressions and source checksum verification.
The workflow and initial commentary were committed at signed `3d6106a`.

The maintainer completed personal review of #24–#26, signed/pushed
`6b972b9` (2026-12-03), and supplied final SHA-256 values and a clean diff
check. Both native variants configured/built; moc revision 69; four expected
raw project diagnostics, zero after approved suppressions, zero helper
findings, unchanged 31/11 external SDK findings and 65/65 focused regressions
(`cppcheck-ha_noiw9`). Initial metadata/native README review was accepted
at `49fe2f6`. See [native readability acceptance evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) for the
chronology, exact source identities, suppression correction and review limits.
No new live or packaged-path QA is claimed.

## Separate functional issue / policy notes

- SFTP architecture documentation incorrectly groups capability preflight
  with the nonvetoing advisory; correct separately. POC installation includes
  SFTP target only, not advisory/capability; reconcile CLI/package closure.
  See [SFTP acceptance evidence](step1.9-sftp-readability-remediation-evidence-2026-12-03.md).

- `tools/joetoo-kwind-install-poc` currently installs a CLI but
  not `joetoo_kwin_readonly.py`; the CLI resolves that helper
  from a source-tree sibling or `/usr/libexec/joetoo-kwin/`,
  not the POC Python-module directory. Other CLI helper lookups
  also need a complete source/installed inventory audit. The
  16-file POC `--check` is not installed CLI command-closure QA.
  See [#11 evidence](step1.9-readonly-readability-evidence-2026-11-29.md);
  this is Step 1.9 integration work, not an audit #11 blocker.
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

## R6 supplemental source acceptance (2026-12-04)

The original 27/27 audit remains closed. R6A at `b4aeeda` passed actual lint,
1,349 regressions and native recipe displays; retention remained blocked by
mixed desktop ceilings. See [R6A historical evidence](step1.9-R6A-acceptance-evidence-2026-12-04.md).
R6B resolved the blocked tests without reopening the original audit.

| R6B changed source/configuration file | Actual static result | Maintainer personal review |
| --- | --- | --- |
| `joetoo-kwin` | ShellCheck Ok | ACCEPTED (including usage presentation) |
| `libexec/joetoo_kwin_readonly.py` | Pylint 10.00/10, Ok | ACCEPTED |
| `libexec/joetoo_kwin_persistence.py` | Pylint 10.00/10, Ok | ACCEPTED |
| `libexec/joetoo-kwind` | Pylint 10.00/10, Ok | ACCEPTED |
| `libexec/joetoo-kwin-plan-functions` | ShellCheck Ok | ACCEPTED |
| `joetoo-kwin-template.conf` | Complete candidate syntax check passed | ACCEPTED |

Full preflight 1,175 Python + 180 JS passed, exact real-checkout file parity,
25/25 installed POC components, all native R6B objectives passed. Signed/pushed
`2e269e5df39705358fd4332a4aa8396c475f5830`; [R6B final evidence](step1.9-R6B-acceptance-evidence-2026-12-04.md).
No repeat R6 source audit is required. The separate build-info helper
commentary review was subsequently closed by BI.

## BI supplemental source acceptance (2026-12-04)

| BI changed production source | Actual static result | Maintainer personal review |
| --- | --- | --- |
| `libexec/joetoo_kwin_build_info.py` | Pylint 10.00/10, Ok | ACCEPTED |
| `user-init.d/joetoo-kwind` | ShellCheck Ok | ACCEPTED |
| `joetoo-kwin` | ShellCheck Ok | ACCEPTED |

Complete-source preflight 1,184 Python + 180 JS, applied byte/mode parity,
25/25 POC components and all bounded native-X11 reporting/enforcement checks
passed. Explicit maintainer acceptance and signed/pushed `942e3c9`; see
[BI final evidence](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md).
The previously outstanding helper commentary item is closed. No remaining
bounded production source-review item is recorded.

## P6 supplemental corrective-review checkpoint (2026-12-07)

The original 27/27 audit and merged follow-ups remain closed. The later
0.1.1 A/B source increment passed its recorded lint/regressions, but native
qualification identified B2/C/D/E. The maintainer explicitly rejected the
new one-line compound verbosity guard in `joetoo-kwin` (line 1324 at the
current baseline). B2 must use the original zap design, normal CLI case
routing, header confirmation and readable control flow. Perform a focused
maintainability audit of every changed production function, including the
service and RDP worker/frontend lifecycle where changed; verify actual lint
checks and direct regressions, and require maintainer personal review.
This is new bounded corrective review, not reopening the historical audit.
See [0.1.1 native evidence and QA requirements](step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).

## P6 supplemental corrective source acceptance (2026-12-08 EST)

**ACCEPTED by the maintainer; signed and pushed.** B2 at `cac08d4`, combined
B2/C/D/E at `ed02a51`. The CLI/readability review and Bash reset supersede the
rejected B implementation; ten Python fixture consumers and the shared test
header were reconciled without weakening assertions. The accepted C/D/E
production changes cover the CLI, plan/launch libraries, RDP Python module and
OpenRC user service. Actual CLI/service/shell-library contextual lint passed;
RDP Pylint was remediated from 9.89 to 10.00 (6 corrections, 7 function-local
complexity suppressions across four functions), with complete AST comparison
allowing precisely three dictionary-literal conversions. Actual 1,248 Python
and 180 JavaScript tests passed. The maintainer explicitly accepted the
combined source changes. See [0.1.2 corrective source acceptance evidence](step1.9-P6-0.1.2-corrective-source-acceptance-evidence-2026-12-08.md) for exact evidence and limitations.
The original 27/27 ledger remains closed; no repeat audit is required.

## P6 final installed acceptance (2026-12-09 EST)

0.1.2 release integration and the planned two-host installed functional
qualification are complete. The original 27/27 source audit and supplemental
corrective review remain accepted. The maintainer dispositioned the intermittent
fractional geometry timeout for targeted follow-up; no additional V1 source
or lint remediation is authorized by this record. See [0.1.2 final release and native acceptance evidence](step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md).

## Administrative closure (2026-12-09 EST)

Final P6 evidence was signed/pushed at `124b0c4`. The accepted 27/27 original
production audit and supplemental corrective review remain closed. The task
is archived by `6f38420` and merged through [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41) at `f1b9d17`
on December 9, 2026 (EST). See [historical HANDOFF](HANDOFF.md). No repeat
audit or additional source/lint work is authorized by this record.
