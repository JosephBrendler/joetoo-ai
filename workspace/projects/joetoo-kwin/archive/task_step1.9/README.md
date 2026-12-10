# Step 1.9 — Version 1 packaging and integration

**Status (2026-12-09 EST): ACCEPTED, CLOSED, ARCHIVED AND MERGED — Step 1.9 and Version 1 development closed; Version 2 pending, not opened. 0.1.2 is the accepted V1 production baseline within the recorded qualification limits.** PR #40 merged R1–R6/BI closure; PR #39 merged
B1–B4 and the supplemental wrapper review at `fd6b0e0`; original 27/27
production source audits remain closed. See [runtime inventory evidence](step1.9-R1-R2-runtime-inventory-evidence-2026-12-04.md) and
[native build evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md).
R1–R5 validated at `0b6209e`; R6A signed at `b4aeeda`; all R6A deferred native tests and R6B functional/personal source acceptance are complete at signed `2e269e5`. See [R6B acceptance evidence](step1.9-R6B-acceptance-evidence-2026-12-04.md).
Step 1.8 was accepted/merged through
[PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36) at `67c054c`,
then the archive/Step 1.9 transition through PR #37 at `b61655a`.
[PR #38](https://github.com/JosephBrendler/joetoo-ai/pull/38) merged the audit
and its administrative closure into `main` at
`abcbbc606de83236b508162b8eaf1c84ece8e480` on December 3 (EST).
PR #40 merged at `53671af1675e723115a87cb6270589e05001df1f`; the
former closure branch was `task/joetoo-kwin-step1.9-source-release`
(merged and deleted). Historical R6 uses
signed R1–R5 checkpoint `0b6209e2cf7200fd544677d08233b70171100d25`.
The maintainer accepted all 27 production files, most recently
native C++ #24–#26 (`6b972b9`, 2026-12-03). Shared Python #27 and persistence
#14 remain accepted (`1349e43`, `0225234`, `865751c`).
The prior broker pylint remediation was accepted and pushed
in `e44ec95` (2026-11-29). The earlier
resource-helper acceptance was `fbce73f`; the `eselect` `configs/` update
was committed in `0dd2ba3`; selector and user-service comment
audits were accepted in `fe35801` and `875d8ca`, respectively.
The 0.1.0 source archive and ebuild were published; both build configurations,
installed-image QA and two source merges passed in the initial round. 0.1.1
native qualification identified corrective work, now superseded by accepted
0.1.2 installed functional qualification. See [0.1.2 final release and native acceptance evidence](step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md) and
[0.1.1 native evidence and corrective scope](step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).
[HANDOFF.md](HANDOFF.md) is the historical closure record; see the
[ordered audit ledger](step1.9-comment-readability-audit-ledger.md).

## Objective and release boundary

Package a **maintainable, tested KWin 6.7.6 Version 1** installation for
Gentoo/OpenRC, preserving the accepted application/broker/KWin identity and
remote-resource contracts. Initial qualification was on 0.1.0 and continued
on 0.1.1; the accepted production baseline is `dev-util/joetoo-kwin-0.1.2`,
with curated sources in `joetoo-upstream`,
`tarup` archive, and an EAPI-8 ebuild in `joetoo`. `joetoo-upstream` and
`joetoo` remain maintainer-integrated; the development checkout is not a
production install image. KWin 6.8 support is subsequent compatibility work,
not a prerequisite for delivering the accepted 6.7.6 implementation.

The previously missing Version 1 CLI commands are now accepted:
read-only `-s`, read-only `-i MANAGED_ID`, and verified one-shot
`-L ... under`. The `-L panel`/live-reflow feature remains deferred to
Version 2. See the [Step 1.8 acceptance archive](../task_step1.8/README.md),
[PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36) and
[ARCHITECTURE §9/§11/§12](../../ARCHITECTURE.md) for the accepted scope.
Production packaging and installation of these helpers were separate Step 1.9
obligations. The final 0.1.2 evidence records installed functional acceptance,
not an inference from source-tree validation.

## Completed source-preparation and source-release acceptance

- Project-root [`MANIFEST`](../../MANIFEST) is now the **single** explicit curated
  source-to-source allowlist, with reporting group, source-relative path and
  optional upstream-relative destination. Source `release/README.md` is mapped
  to upstream root `README.md`; `ARCHITECTURE.md` and license metadata are
  included. Transfer order can group each README after its corresponding file.
- [`tools/joetoo-kwin-stage-upstream`](../../tools/joetoo-kwin-stage-upstream)
  has default read-only `--plan`, opt-in `--apply`, byte/mode `--verify`, and
  pre-tarup `--release-check`, all with Joetoo announce–act–report. Initial
  native transfer: plan 108/108, apply 268/268, verify 108/108; release-check
  111/112. The December 5 direct-AAR refactoring removed transcript capture
  and retained explicit operation/failure accounting. Native lint passed twice;
  plan and verify passed 108/108 (53 unchanged/matching files); release-check
  initially remained 111/112 with the CMake copyright-heading blocker.
  The maintainer accepted the AAR update and evidence at signed `0445fa7`.
  Subsequent transfer of three header corrections passed all four modes
  (108/268/108/112 operations, zero failures). See
  [staging/AAR evidence](step1.9-source-staging-aar-evidence-2026-12-05.md).
  Final transfer and replacement archive verification subsequently passed;
  see [source-release acceptance evidence](step1.9-source-release-acceptance-evidence-2026-12-06.md).
- Eight short configuration READMEs are **colocated with their respective
  configuration/example/module** under `conf.d/`, `user-conf.d/`,
  `account-conf.d/`, `config-examples/system/`, `config-examples/user/`,
  `eselect/` and the project root. Three non-active `.conf` examples and
  `release/README.md` have been added. `docs/configuration-reference.md`
  remains the full setting reference; `docs/joetoo-kwin_user_manual.md` the
  operational manual.
- The [provenance review ledger](step1.9-source-provenance-audit-ledger.md)
  records all 53 curated files, 50 conventional copyright/SPDX declarations
  and three justified metadata exceptions, maintainer-confirmed project
  origin, targeted comparisons and limitations. Reconciled licensing metadata
  were accepted at signed `8d3a2fa`. The Wayland effect and XCB helper
  remain core, separate from optional native X11.

## Source readability audit acceptance — 2026-12-03

The maintainability skill requires a per-file ledger. The
[ordered source audit ledger](step1.9-comment-readability-audit-ledger.md)
was created from `MANIFEST`: **27 production files**, including shell,
OpenRC, eselect, Python, KWin JavaScript, and three C++ files; review CMake
build commentary with the C++ files. **All 27 production files are ACCEPTED:**
the original four (`f4e9ba92`, `98ce0d4`), then
`eselect/joetoo-kwin.eselect` (`fe35801`),
`user-init.d/joetoo-kwind` (`875d8ca`),
`libexec/joetoo-kwin-exposure.py` (`a8bb924`),
`libexec/joetoo-kwind` (`6847113`),
`libexec/joetoo_kwin_launch_resources.py` (`fbce73f`), and
`libexec/joetoo_kwin_registry.py` (`872c59d`),
`libexec/joetoo_kwin_readonly.py` (`3cef660`), and
`libexec/joetoo_kwin_managed_close.py` (`701421c`),
`libexec/joetoo_kwin_recovery.py` (`797f908`),
`libexec/joetoo_kwin_persistence.py` (`0225234`, `865751c`),
`libexec/joetoo_kwin_rdp_launch.py` and `libexec/joetoo_kwin_rdp_target.py`
(`07c59de`), `libexec/joetoo_kwin_vnc_launch.py`,
`libexec/joetoo_kwin_vnc_target.py` and `libexec/joetoo_kwin_vnc_identity.py`
(`6ed577d`), `libexec/joetoo_kwin_sftp_target.py`,
`libexec/joetoo_kwin_sftp_advisory.py`, `libexec/joetoo_kwin_sftp_capability.py`
(`9542769`), `joetoo-kwin-resident.js` (`5cfd04c`, `c144cfd`),
`libexec/joetoo_python.py` (`1349e43`); and `native/managed-close/adapter.cpp`,
`x11.cpp`, `channel.h` (`6b972b9`). **No production readability review remains.**
The accepted development/reference `tools/joetoo-kwin-stage-upstream` is not a
curated production file. Do not repeat any accepted audit.

The maintainer accepted/pushed `libexec/joetoo-kwind` in `6847113` and
reported passing source-tree regressions (1,117 Python; 180 JavaScript)
with successful broker and native-close D-Bus introspection. This does not
constitute package-installed QA. The maintainer accepted the
`libexec/joetoo_kwin_launch_resources.py` comment audit in `fbce73f`,
including the [resource audit evidence](step1.9-launch-resources-readability-evidence-2026-11-28.md).
File #10 `libexec/joetoo_kwin_registry.py` was partially accepted in
`461c33a`, then accepted and pushed in `872c59d` after focused pylint
refactoring and documented local suppressions; see
[registry audit evidence](step1.9-registry-readability-evidence-2026-11-29.md).
The maintainer's `validate_scripts-1.0.22 -l` run on `gmki91` completed
with pylint **10.00/10** and `Ok`. This is source lint evidence, not
installed-package or full regression-test evidence.

**Broker pylint remediation completion (`e44ec95`, 2026-11-29):**
After the previously accepted comment audit (`6847113`), the
maintainer accepted and pushed the final broker lint work.
`validate_scripts-1.0.22 -l` on `gmki91` reported **10.00/10**,
**no unsuppressed findings**, and **Ok**. The development
`restart_joetoo-kwind test` run passed **1,117/1,117 Python**
and **180/180 JavaScript** tests, the installed development-file
check, and broker/native-close D-Bus introspection. All of this is
**source/development validation, not packaged-path acceptance**.
The independent suppression inventory reported **113 lines with
`pylint: disable`**, **189 actually suppressed messages**, and
**zero useless suppressions**. The **142** in the commit message
refers to findings attributed to suppressions during the later
292-warning remediation baseline; it is not the present total.
The deliberate complexity and safety-related suppressions remain
visible to maintainers and are not equivalent to eliminated
underlying complexity. No additional broker pylint phase is open.

**Readonly-helper audit #11 (`3cef660`, 2026-11-29):** The
maintainer accepted the complete read-only `-s`/`-i` helper
comment/docstring review, then the narrow pylint cleanup.
`validate_scripts-1.0.22 -l` improved from **9.55/10** (seven
findings) to **10.00/10**, **Ok**; the focused CLI/response
regression `test_step1_8_readonly_cli.py` passed **9/9** after
the lint patch. The earlier 1,117 Python / 180 JavaScript full
development run preceded that final cleanup. See
[the readonly acceptance evidence](step1.9-readonly-readability-evidence-2026-11-29.md)
for detailed scope, limitations and separate installation findings.

**Managed-close audit #12 (`701421c`, 2026-11-30):** The maintainer
accepted and pushed the comment/docstring review. After local editing,
`restart_joetoo-kwind test` on `gmki91` reinstalled the development
modules, restarted the broker, passed **1,117/1,117 Python** and
**180/180 JavaScript** tests, passed installer `--check` and confirmed
both KWinBridge and KWinCloseNative D-Bus interfaces. A standalone
`validate_scripts` invocation was shown, but its brief log does not
report a pylint score. Source audit acceptance does not establish
installed-package closure or packaged-path native acceptance.

**Recovery acceptance #13 / F1–F3 (2026-12-01):** The integrated
functional revision was pushed at `319cc46`, following `72f9c1c`.
Both preflight and applied-source focused regression passed 100/100.
Native X11 and Wayland retirement/recovery passed, including absence
while the broker was stopped, survivor identity, reusable slots and
both targets of a Wayland `-x`. The initial full Wayland run passed
180/180 JavaScript but had two obsolete historical-observation test
expectations. After the test-only correction, the maintainer reported
21/21 focused and **1,125/1,125 full Python** tests passing. Plain and
context-aware CLI ShellCheck both reported Ok. The maintainer completed
personal block-level recovery review and final pylint **10.00/10, Ok**
with the documented `too-many-lines` waiver, signed and pushed
`797f908`. Regression results precede the final documentation edits;
see [December 1 recovery evidence](step1.9-recovery-pylint-f1-f3-evidence-2026-12-01.md) for the validation boundary and review findings.
Audit #13 is **ACCEPTED**. No installed-package acceptance is implied.

**Joetoo Python audit #27 (`1349e43`, 2026-12-02):** the maintainer
accepted the reusable exact-integer helper and its bounded 51-predicate
migration across 12 consumers. The incubation preflight passed all four
helper tests, 1,129 full Python tests, 28-path application and byte checks;
final helper lint and the five previously accepted consumers remained at
10.00/10. The development installer includes the shared helper (16 files).
See [Joetoo Python incubation evidence](step1.9-joetoo-python-incubation-evidence-2026-12-01.md).

**Persistence audit #14 (`0225234`, `865751c`, 2026-12-02):** the
maintainer completed and signed the readability review, including the
justified module-line-limit waiver; complete executable AST parity against
the pylint-remediated candidate and 65/65 focused tests passed. Six added
failure-injection tests reproduced descriptor/temporary-entry/cleanup
failures and passed after a bounded correctness patch to three functions.
The cleanup preflight passed 71/71 focused tests and exact patch-output
parity; applied-source pylint was 10.00/10. The maintainer signed/pushed
`865751c`, completing the cleanup task. On gmki91 the post-application
pre-commit development restart passed **1,135/1,135 Python (163.422s)**,
**180/180 JavaScript**, the 16-file installer update/check, broker restart
and both D-Bus readiness/introspection checks. See [persistence acceptance evidence](step1.9-persistence-readability-cleanup-evidence-2026-12-02.md)
for the full scope, timing, hashes and limits. No repeat of recovery F1–F3
or new persistence refactoring is required for audit progression; the
Version 2 decompositions in ARCHITECTURE §12 remain deferred.

**RDP audits #15/#16 (`07c59de`, 2026-12-02):** the maintainer
completed and explicitly accepted both block-level comment/docstring audits
and separately validated the bounded pylint and descriptor corrections.
The original 219 focused tests became 222 after three regression methods;
complete pre-commentary AST parity (excluding docstrings) was established
for both fully commented modules by reconstructing the exact patch baseline.
A fourth descriptor test reproduced the pre-existing CLI job-wrapper leak
and passed after the separately authorized `main()` correction. Final
pylint **10.00/10 (Ok)** for both; **223/223** focused RDP tests and
**1,139/1,139 Python (163.904s), 180/180 JavaScript** after the final fix.
The native configured four-SSH-panel/under-layer SDL RDP launch completed
5/5 before that final correction; six registered windows survived the
subsequent 16-file development update and broker restart, with synchronized
observation, recovery ready, no pending/uncertain requests and no uncertain
viewer cleanup. See [RDP acceptance evidence](step1.9-rdp-readability-descriptor-evidence-2026-12-02.md) for hashes, failure injection,
chronology, validation boundaries and deferred integration issues.
The RDP audits are closed; these are not packaged-path or remote-auth tests.

**VNC audits #17–#19 (`6ed577d`, 2026-12-03):** the maintainer
completed personal review and signed/pushed all three modules. The 230
original pylint findings were resolved in the isolated A/B preflight;
four authorized ownership corrections added five regression methods,
with six expected baseline assertion failures (two F2 subtests) and
55/55 corrected focused passes. Hash-verified pre-commentary sources
were retained; all three accepted sources match reconstructed committed
blobs and executable ASTs excluding docstrings. Final actual lint for all
three modules is **10.00/10 (Ok)** on gmki91; the launcher improved from
9.97/10 after its documented C0302 waiver. The final per-file follow-up
was supplied on 2026-12-03. Final focused 55/55 and
**1,144/1,144 Python (163.063s), 180/180 JS (225.404639ms)** passed, as did
the development installer update/check and broker restart on gmki91.
See [VNC acceptance evidence](step1.9-vnc-readability-ownership-evidence-2026-12-03.md) for chronology, hashes, parser-gate correction,
validation boundaries and deferred observations. Source acceptance is
closed; no fresh native VNC launch/recovery or packaged-path QA is claimed.

**SFTP acceptance #20–#22 (2026-12-03):**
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
The architecture description of capability versus advisory gating and the
POC installer omission of advisory/capability remain separate integration
follow-ups, not source acceptance blockers.

**Resident JavaScript acceptance #23 (2026-12-03):**
The maintainer accepted #23 on 2026-12-03 after personal review and final
verification of signed/pushed `c144cfd`, following ESLint remediation `5cfd04c`.
All 93 findings were dispositioned (79 corrections/naming changes, 14
justified findings retained under 13 localized directives). Final executable
tokens and AST match the lint-remediated baseline exactly; suppression
rationales and targets are unchanged. Node syntax, ESLint 10.16.0 (zero
unsuppressed warnings/errors), zero lines over 100 columns, 180/180 JS tests
and committed whitespace checks passed. No new live native or packaged QA
is inferred. See [resident JavaScript acceptance evidence](step1.9-resident-js-readability-evidence-2026-12-03.md).

**Native remediation (2026-12-03):**
Native C++ remediation and separate F1 alignment accepted at signed/pushed
`c5388fc` (2026-12-03), following packaging/strategy `ad76ab0`. Both
KWin 6.7.6 variants build; exhaustive Cppcheck controls detect four
approved suppressed findings, zero unexplained project diagnostics,
31/11 retained SDK findings and 172/186 active checkers. Both independent
65-test regression runs passed without skips. See [native C++ remediation evidence](step1.9-native-cpp-remediation-evidence-2026-12-03.md).
This is remediation acceptance, not commentary or live/packaged QA.

**Native commentary/workflow verification (2026-12-03):**
The maintainer-operated Cppcheck workflow and commentary checks passed on
2026-12-03: all original C++ lines preserved, 279 comment lines added;
eight normalized compiler-preprocessed translation units identical;
both variants built and the same four approved findings were detected
without suppressions, zero unexplained project findings with them,
31/11 external SDK findings unchanged, and 65 focused tests passed.
The related CMake comment-only patch also passed both builds, pinned
report comparison, 65 regressions and source checksum verification.
The workflow and initial commentary were committed at signed `3d6106a`.

**Final native source acceptance #24–#26 (2026-12-03):**
The maintainer completed personal review of #24–#26, signed/pushed
`6b972b9` (2026-12-03), and supplied final SHA-256 values and a clean diff
check. Both native variants configured/built; moc revision 69; four expected
raw project diagnostics, zero after approved suppressions, zero helper
findings, unchanged 31/11 external SDK findings and 65/65 focused regressions
(`cppcheck-ha_noiw9`). Initial metadata/native README review was accepted
at `49fe2f6`. See [native readability acceptance evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md) for the
chronology, exact source identities, suppression correction and review limits.
No new live or packaged-path QA is claimed.

The user-only `eselect joetoo-kwin` selection convention is now
`~/.config/joetoo-kwin/configs/*.conf` with
`~/.config/joetoo-kwin/joetoo-kwin.conf -> configs/NAME.conf` (subject to
`XDG_CONFIG_HOME`). The corrected patch was applied to the maintainer's
working tree, passed ShellCheck and **18/18** focused selector tests,
and was committed/pushed in `0dd2ba3`; details are in
[selector evidence](step1.9-eselect-configs-evidence-2026-11-27.md).
Its separate source-comment audit was accepted in `fe35801`.
`tools/joetoo-kwind-install-poc` does not manage those per-run files.
The revised packaging contract was synchronized to `configs/` in
`4d7220f`; older evidence may still describe the original migration.

Exposure-helper readability was accepted in `a8bb924`, together with a
separate functional change that now checks panel-window exposure.
The maintainer's `gmki91` `-o -f` test predicted insufficient exposure
for two panels fully covered by an `over` RDP window; after a managed
clean sweep, the plan completed **3/3**. The warnings were produced
before confirmation and did not block launch. See
[exposure evidence](step1.9-exposure-readability-panel-warning-evidence-2026-11-28.md).
This is development/native evidence, not packaged-path acceptance.

## Step 1.9 source-release and packaging work — completed

1. **Native build integration (completed engineering increment).** B1–B4
   passed actual builds/staging and both mandatory development variants at
   KWin/KWinX11 6.7.6. Live native-X11 provenance matched; the source-only
   rebuild and Version 1 `+x11` policy are settled. The native README was
   reconciled with CMake. See [native build integration evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md).
   PR #39 merged. Do not reopen the merged 27-file audit or wrapper review.
2. **Use the accepted Step 1.8 CLI baseline.** Preserve its
   `-s`, `-i` and `-L under` behavior and include `joetoo_kwin_readonly.py`
   in both the curated transfer and the installed libexec inventory.
   `-L panel` remains unsupported; preserve the Step 1.7 snapshot and serial
   `-o` contracts, with the bounded F1–F3 recovery/retirement revision. Run
   focused regression when implementation changes warrant it, including the
   separate panel exposure-check behavior if changed further.
3. **Reconcile packaged paths and the POC installer inventory.** R1/R2 found
   169 tracked files, 53 curated sources and 116 deliberate exclusions; local
   census found only ignored Python caches. [runtime inventory evidence](step1.9-R1-R2-runtime-inventory-evidence-2026-12-04.md).
   Accepted R1–R5 adds eight omitted private files (25 POC components), unifies
   source/POC/production paths and both OpenRC defaults, and corrects docs.
   Installed-layout tests, POC lifecycle, lint and full regressions passed;
   retain no automatic HOME initialization or service start by Portage.
4. **Source release review (P1–P5 accepted).** Provenance, documentation
   separation, final transfer, archive verification and signed upstream
   publication completed. See [source-release acceptance evidence](step1.9-source-release-acceptance-evidence-2026-12-06.md).
5. **Package/installation QA (P6 accepted and archived).**
   0.1.0 and 0.1.1 were released, source-merged and tested; A passed.
   B2/C/D/E source development is accepted at `ed02a51` (1,248 Python and
   180 JS passes, actual contextual lint clean). 0.1.2 curated transfer,
   archive, ebuild BUILD installation and two-host native functional
   qualification passed. See [0.1.2 final release and native acceptance evidence](step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md).
   Only the maintainer runs protected-repository and native install/smoke tests.

The authoritative [Step 1.9 revised inventory/contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md)
contains the source/install inventory, complete two-tree configuration
precedence and stage gates. The `MANIFEST` supplies exact curated source paths;
**neither document should become a competing second file-selection list**.

## Packaging acceptance criteria and exclusions

- Reproducible installed CLI, broker/private modules, system-wide resident JS,
  KWin effects, XCB close helper and per-variant build records; explicit OpenRC
  user-service lifecycle. Version 1 default-on `+x11` is settled.
- Correct protected global configuration and inert override examples;
  selector module installed but never run automatically; user configs,
  snapshots, and HOME configuration never rewritten by Portage.
- Human-reviewed script comments, final source provenance, tarball file listing,
  package/ebuild QA, and native **packaged-path** acceptance against the chosen
  KWin 6.7.6 compatibility boundary. No required KWin 6.8 upgrade test.
- No new viewer protocols, panel insertion/reflow, permanent stacking rules,
  generic plugin framework, forced application shutdown or redundant wholesale
  historical RDP/VNC test matrix.

## R1–R6 runtime integration acceptance (2026-12-04)

Signed checkpoint `0b6209e2cf7200fd544677d08233b70171100d25` preserves the
validated R1–R5 installed runtime work. See [runtime acceptance evidence](step1.9-R1-R5-runtime-acceptance-evidence-2026-12-04.md).
The signed R6A checkpoint `b4aeeda` passed actual lint and 1,349 regressions;
native original recipe displays passed. Retention acceptance was blocked by
mixed `desktop_limit` values (24 and 20), independently reproduced offline.
See [R6A acceptance evidence](step1.9-R6A-acceptance-evidence-2026-12-04.md).
R6B resolves that restriction on the same original registrations, retains
strict rejection of other incompatible settings, and reports a sanitized
refusal without publishing or pruning. The full positive–negative–positive
native cycle passed, as did all deferred retention tests and retired CLI
operation checks. Complete-source preflight: five actual static checks,
1,175 Python and 180 JavaScript regressions; applied bytes/modes match.
Maintainer explicitly accepted the five modified scripts and template,
including the redesigned help. Signed/pushed `2e269e5df39705358fd4332a4aa8396c475f5830`.
See [R6B acceptance evidence](step1.9-R6B-acceptance-evidence-2026-12-04.md). No new runtime files or
MANIFEST entries. Packaged-path QA remains open.

## Supplemental BI build-info acceptance (2026-12-04)

R1–R6 administrative closure is signed/pushed at `195cd2d`. The maintainer
approved both status interfaces reporting built, installed and running KWin
identities. The BI baseline passed original checker lint, 8 focused tests,
installed parity and actual native-X11 match/mismatch controls. The revised
checker, CLI and OpenRC wrapper passed actual static checks, complete-source
preflight (1,184 Python + 180 JavaScript), 25-component POC verification and
all bounded native checks. UNVERIFIED without records is the expected POC
result; with staged records, both reports display MATCH or ERROR without
changing service/registry return codes. Incompatible startup and mutation
remain blocked. The maintainer explicitly accepted all three files and
signed/pushed `942e3c983894913a618aa4d70b6ff4614a7288c5`. See
[BI final evidence](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md) and
[BI baseline evidence](step1.9-BI-build-info-baseline-evidence-2026-12-04.md).
All source-readability reviews are complete; the final regression baseline
is 1,364 tests. No changes to runtime inventory or MANIFEST selection.
At that checkpoint, packaged records, actual loaded-effect verification and
native Wayland/X11 installed-image QA remained Phase 2 gates. See the final
0.1.2 evidence for their later disposition.

## Historical release transition

Step 1.8 remains accepted and archived. PR #38 closed the original 27/27
source-readability reviews; PR #39 merged B1–B4. PR #40 merged the R1–R6/BI
runtime-integration closure at `53671af1675e723115a87cb6270589e05001df1f`.
Closure branch: `task/joetoo-kwin-step1.9-source-release`.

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
See [P6 qualification evidence](step1.9-P6-production-qualification-evidence-2026-12-06.md).
See [consolidated source-release acceptance evidence](step1.9-source-release-acceptance-evidence-2026-12-06.md).
See [HANDOFF](HANDOFF.md) for historical closure and the
[development plan](../../DEVELOPMENT_PLAN_V1.md) for historical gates.

## P6 production qualification and corrective release (2026-12-06)

0.1.0 both native USE variants built; image inventory, private runtime and
license parity, isolated broker imports/SFTP restore intent, four-host POC
quarantine, installed CLI planning and two source merges demonstrated.
gmki91 native-X11 broker starts with matching SDKs, but stale prior-session
checkpoint fences recovery. q552u01 Wayland startup fails on protected
`/proc/PID/exe`: the new build-info checker repeats a known access
restriction addressed in the earlier D-Bus identity implementation.
0.1.0 is not accepted for fleet deployment. These findings led to the two
approved corrective objectives; 0.1.1 installed qualification remains open.

Correction A is accepted at signed/published `c5ae9f7`: Pylint 10.00,
1,204 Python and 180 JS passes, actual strict production-record checker
X11 MATCH/Wayland WARN (exit 0), successful manual stale checkpoint reset
and account re-sanitization. See [Correction A evidence](step1.9-P6-build-info-correction-evidence-2026-12-07.md).
Correction B (`-z`) and combined source acceptance are complete at
signed/published `7fb1257`: all 24 reset tests and full 1,228 Python +
180 JS regressions passed, modified CLI/recovery lint passed, and
validate_scripts 1.0.26 contextual libexec lint passed. The separate
toolkit checker-argument fix is not part of the curated package. See
[Correction B and combined source acceptance evidence](step1.9-P6-corrective-source-acceptance-evidence-2026-12-07.md).
This source acceptance was followed by 0.1.1 transfer, archive, ebuild and
installed native qualification under maintainer control. Positive native
`-z` failed; no final production acceptance is claimed.
See [P6 evidence and bounded 0.1.1 scope](step1.9-P6-production-qualification-evidence-2026-12-06.md)
for observed outputs, archive custody, detailed acceptance criteria and
release sequence. The [HANDOFF](HANDOFF.md) dispatches the current work.

## P6 — 0.1.1 native qualification and second corrective round (2026-12-07)

The 0.1.1 transfer checks passed (596 operations, zero failures), upstream
release `faf8e4f1`, overlay `bf7037fc` and source merges on both native hosts
completed; the previous tarball was restored at `9c9d1032`. Extensive
native X11 and Wayland operations passed after manually loading the native
effect. A passed; B positive reset failed safely, so B2 is a simplified redo
using the maintainer's original zap script. C automatic effect loading and
D package BUILD still require correction. E addresses intentional but
unbounded RDP mission retention. The former failed-reset and accepted
functional results, constraints, source references and QA matrix are recorded
in [0.1.1 native qualification evidence](step1.9-P6-0.1.1-native-qualification-evidence-2026-12-07.md).

At that checkpoint, signed/published `542100f353d33ad8c3b89de1fe028c9bccaf4787`
contained only follow-up development-tool changes after `a38cb0c`. The
December 7 HANDOFF dispatched B2/C/D/E; those results are superseded for
current source status by the following acceptance checkpoint.

## P6 — 0.1.2 corrective source acceptance (2026-12-08 EST)

The maintainer accepted B2 at `cac08d4`, following the Bash reset rewrite,
AAR/readability review and fixture repair. B2's 1,232 Python + 180 JS
regressions passed. The subsequent combined C/D/E candidate added automatic
verified OpenRC effect activation, package-specific CLI BUILD lookup and
bounded RDP mission housekeeping. One old OpenRC test fixture required
updating; the v2 candidate passed 1,248 Python + 180 JS tests. The final
one-file Pylint correction fixed six findings and locally suppressed seven
complexity findings with adjacent explanations. Actual Pylint 10.00/10 and
full regressions passed again. The maintainer accepted and signed/pushed
`ed02a51549b60b71dbf37bfabd17348a1fbc7f09` (nine files, +775/-29).

See [0.1.2 corrective source acceptance evidence](step1.9-P6-0.1.2-corrective-source-acceptance-evidence-2026-12-08.md) for chronology, selected output, hashes, disposition of
failures, and the release/native qualification checklist. No new production
source path or MANIFEST entry is required. D's ebuild BUILD installation,
0.1.2 curated transfer/archive/image QA, and installed native B2/C/D/E tests
were still open at that checkpoint. Neither fleet deployment nor Step 1.9
archival had occurred.

## P6 — 0.1.2 final release and installed native acceptance (2026-12-09 EST)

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
See [0.1.2 final release and native acceptance evidence](step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md) for release hashes, exact native outcomes,
known findings, accepted scope and evidence limits. The maintainer reviewed,
signed and pushed that evidence at `124b0c4`. Administrative closure
`6f38420` relocated all 44 task files and repaired 72 links; isolated and
actual candidate verification passed. The maintainer merged [PR #41](https://github.com/JosephBrendler/joetoo-ai/pull/41) at `f1b9d17779efb2466ebf85154eff7ddce158c2bc`
on December 9, 2026 (EST). Step 1.9 and V1 development are closed; V2 is
pending, not opened. See [historical HANDOFF](HANDOFF.md) and the
[future maintenance policy](../../README.md#future-development-and-maintenance).
