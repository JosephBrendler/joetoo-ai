# Maintenance tooling and skill consolidation — December 16, 2026 (EST)

## Scope and provenance

This record consolidates maintainer-reported terminal output, source review
and accepted decisions following the native maintenance migration. Earlier
[native corrective evidence](native-corrective-acceptance-evidence-2026-12-15.md),
[M05 evidence](m05-resource-advisory-evidence-2026-12-15.md) and
[runtime/retirement evidence](maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md)
remain authoritative for their respective runs. Logs and user-account
configuration remain private; this is normalized evidence, not a new native
run. The last installed package verified was 0.1.3-r1.

## Runtime-tool qualification preceding retirement

The maintenance runtime supplement corrected F01 (descriptor ownership in
selector `atomic_write()` on file-object construction failure) and separated
underlying action status from `handle_result` reporting status. Failure
injection established the leaked descriptor on the old implementation and
verified explicit descriptor closure, temporary pathname cleanup and
unchanged original bytes on the correction. Eleven stubbed wrapper cases
covered successful actions, action failures, reporting-only failures,
combined failure and independent JS failure. The focused maintenance suite
passed 20/20; subsequent complete regressions included 1330 Python/180 JS.
The accepted readability checkpoint was
`9ba8c8556e324ba3124f7ce696839d3d099556bd`. F02 and T01 then established
private account publication and umask-independent negative test fixtures;
see the runtime/retirement record for their exact commits and native results.

Both native transitions on gmki91 preserved the 57 managed associations,
100 ms correlation policy and resident generation. Native qualification
used the installed service/global loader and selected checkout or package
runtime. The first migration saved 25 verified legacy inputs; only the CLI
and init-script shadows were retired. The other 22 legacy private files were
retained, along with the archived prior account override. Ordinary return to
production saved one input (the prior account override). A later inventory
listing inspected these manifests; it did not independently rehash every
archived payload or certify the completeness of a transition. The native
result remains bounded by the KWin loaded-script-byte and protected executable
freshness limitations documented in the earlier evidence.

## Archive inventory and readability acceptance

After the experimental tool retirement at `486f4a0`, the maintainer's original
`readable_archive_inventory.py` was preserved and generalized. The new tool
reads the newest transition's `inputs.json` by default or an explicit archive
or manifest path. It validates the complete manifest before emitting rows,
reports the selected pathname to stderr and prints backup name, original
mode in zero-padded octal, and original pathname to stdout. A malformed or
incomplete newest archive fails rather than silently selecting an older one.
It is not an integrity checker or a recovery/publication operation.

Delivery `joetoo-kwin-v1-0.1.4-tools-stabilization-v1.zip`, SHA256:
`ac36562a3e6902d71d663b1b55386ccd9e3662f4a9d66b63b667b393b6cfdb07`.
The recipient preflight established seven input identities/modes, four
complete outputs, OpenRC executable AST equivalence after excluding genuine
docstrings and the empty exception-class pass, unchanged helper help output,
6 OpenRC tests (0.005 s), 10 inventory tests (0.649 s), and actual Pylint
10.00/10 on both Python tools. All four candidate paths applied and verified.
Native inventory use produced the expected one-input ordinary transition
listing and 25-input legacy migration listing. The complete active regression
passed 1179 Python in 187.167 s and 134 JS in 133.040118 ms.

The maintainer then personally refined the inventory and selector commentary,
including the distinction between operator-facing help and source-maintainer
explanations. These intentional refinements are the accepted source, not a
retroactive modification of the original delivery manifest. `validate_scripts -lC ./tools/` (1.0.28) ingested 19 files and actually checked eight: four Python
tools at Pylint 10.00/10 and four shell tools PASS (10.100 s total).
The final personal-review regression passed 1179 Python (188.304 s) and
134 JS (124.826196 ms), no JS failures, skips, cancellations or todos.
Signed/published checkpoint `6d903dd1b869f49e3291f6d65e191ca11491a404`
records five changed files (+564/-24), including the selector refinements
and the new inventory utility/test. The helper was subsequently reviewed
separately; do not infer that the earlier personal review covered that helper.

## OpenRC setup helper: correction and retirement

Review identified a comparable exceptional-path descriptor-ownership concern
in `tools/joetoo-kwind-configure-openrc-user`: if `os.fdopen()` fails before
accepting ownership of an already acquired descriptor, unlinking the temporary
pathname does not close it. This short-lived CLI concern was low operational
severity, not a demonstrated persistent broker leak. The maintainer retained
ownership with `closefd=False` and explicit `os.close(fd)` in an inner finally,
leaving the outer temporary-path cleanup unchanged. A cloud isolated failure
probe of the corrected block confirmed descriptor closure, pathname cleanup
and unchanged original configuration. The maintainer's actual validator
reported 10.00/10 (0.874 s total) and all six OpenRC tests passed (0.005 s).
Signed/published correction: `078288a7796970098b678dc48acc6b7aa00403c6`.
The proposed second readability patch for this helper was not applied and
was withdrawn when the maintainer chose archival instead.

Architectural review checked the 0.1.3-r1 ebuild and its installed
`/usr/share/joetoo-kwin/README_user_configuration`. They provide documented
manual literal `rc_env_allow` setup and merging of existing allowlist names;
no ebuild writes to HOME. Both selected runtimes share this configured
account and the installed service. Neither selector nor restart wrapper
invokes the helper. Native integrated development therefore starts from a
compatible installed and configured package, not an independent POC installer.
Offline source editing and unit tests need not use a live broker. The helper's
remaining parser and obsolete Step 1.2a migration conveniences do not justify
ongoing active maintenance. Historical literal identifiers were not renamed.

Delivery `joetoo-kwin-v1-0.1.4-openrc-helper-retirement-v1.zip`, SHA256:
`5579c0b096136bfb049b31dd7038672bd66fb03fb916f6302668c4e9754a001c`.
The recipient preflight verified 583 tracked inputs, input blobs/modes,
reference scan, six pathname changes, exact archive parity, unchanged support
files and complete retained `TemplateTests` class AST. The independent test
passed (0.003 s); complete regression passed 1174 Python (187.272 s) and
134 JS (132.975614 ms), no JS failures/skips/cancellations/todos. Preflight
confirmed the real checkout unchanged. Actual application/verification
established the same output identities and modes. The corrected helper was
recognized as a 100% identical rename into `archive/maintenance-pre-0.1.4/tools/`.
The full six-test source is preserved as
`archive/maintenance-pre-0.1.4/tests/test_openrc_user_setup_pre_retirement.py`,
without replacing the older archived installer suite. Five helper tests were
retired; the independent packaged service/configuration test remains active.
Signed/published retirement: `70f02f0a09576ba9409a271bab552a5541475b05`.

## Regression baseline progression

| Qualification stage | Python | JS | Total |
| --- | ---: | ---: | ---: |
| M01–M03/M05 corrective acceptance before maintenance tools | 1310 | 180 | 1490 |
| Integrated runtime transitions before retirement (T01) | 1332 | 180 | 1512 |
| Experimental tool retirement (486f4a0) | 1169 | 134 | 1303 |
| Inventory utility and personal readability acceptance (6d903dd) | 1179 | 134 | 1313 |
| OpenRC helper retirement (70f02f0) | 1174 | 134 | 1308 |

These are measured active suite counts at successive source states, not
requirements to retain historical experiment tests. The net decrease of 204
from the pre-retirement peak reflects the net reduction of 209 tests during experimental/POC retirement,
addition of ten inventory tests and retirement of five helper tests.
The later skill-only commit does not modify executable product or test source.

## SK01–SK14 reusable skill acceptance

The maintainer approved consolidating source-maintainability and retrospective
stabilization guidance into the canonical `joetoo-source-maintainability`
skill, retaining the old audit entry point and historical provenance.
The six affected skill files include patch delivery, Pylint, ShellCheck,
Cppcheck, canonical maintainability and the compatibility audit entry point.

| IDs | Accepted guidance |
| --- | --- |
| SK01–SK02 | Separate Git blob, Git executable mode and actual filesystem permissions; preserve observed mode during content edits |
| SK03 | One validator target; syntax versus lint, contextual ShellCheck/stubs; explicit shebang-less and separate C++/JS qualification |
| SK04 | Exact affected working-file bytes as prerequisite; historical delivery receipts unchanged; reconcile maintainer refinements separately |
| SK05–SK07 | Adjacent Python import comments, narrow constant alignment, justified smallest-scope suppressions |
| SK08–SK09 | Explicit test fixture modes; integrated parent environment/umask qualification |
| SK10 | Stream progress with complete logs; consider header `progress_inline` where appropriate |
| SK11 | Four separate preflight/preview/apply/verify blocks in one response and bundle; full diff only in preview; receipt-bound application |
| SK12 | Early bounded investigation of previously demonstrated resource/permission defect patterns |
| SK13 | Architectural relevance before polishing development tools; production retirement only with appropriate scope and approval |
| SK14 | Concise operator-facing module help versus extensive maintainer commentary; verify observable help changes |

Delivery `joetoo-skill-consolidation-sk01-sk14-v1.zip`, SHA256:
`0d4a1feec3b6757af159bb4082fbbc068a45689fe67a5ede432c927b4fec82c5`.
The producer used synthetic fixtures (including umask 0022/0077 and receipt
rejection controls); the recipient established complete-source qualification.
Actual preflight verified six exact committed inputs, index and filesystem
modes, generated the patch in one fixture and independently applied it in
another, and created a PASS receipt. Actual application verified the receipt,
all six applied-path messages and preserved modes; independent verification
confirmed output identities and unchanged index. The maintainer subsequently
opened the canonical maintainability skill for personal review/editing before
signing the final six-file commit (+389/-361). The committed skill version,
not the historical delivery output, governs subsequent work.
Signed/published checkpoint: `4e3d1cbcae988c7ddbd8d6aa5141d08d492beca7`.
No runtime tests were needed for the Markdown-only change.

## Disposition and remaining gates

Maintenance-tool retirement and stabilization, F01/F02/T01, personal
readability review and SK01–SK14 consolidation are accepted. Do not reopen
retired tools or rerun accepted regressions solely for this evidence update.
The remaining qualification is integer-scale Wayland/XWayland and native X11
using a verified selected runtime and the existing readiness/identity guards.
Then complete final development acceptance, curated source transfer, official
0.1.4 tarball and ebuild integration, optional debug-tools packaging checks,
installed native qualification and administrative closure. No installed 0.1.4
acceptance, fleet rollout, M04/V2 opening or joetoo-aar integration is claimed.
See [HANDOFF](HANDOFF.md), [scope](SCOPE.md) and [task status](README.md).
