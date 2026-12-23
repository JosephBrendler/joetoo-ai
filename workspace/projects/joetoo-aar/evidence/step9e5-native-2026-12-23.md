# Step 9E.5 — native acceptance of corrected integrated candidate (2026-12-23)

## Scope and disposition

Native 9E.3 direct emission and 9E.4 real AAR propagation, full integrated
regression, contextual lint and terminal qualification passed on gmki91.
This evidence is for the development candidate, not an upstream package,
installation, operational workflow or boot qualification.

The maintainer signed and pushed the preliminary emit checkpoint
`e35ae6942ecce8efb0d6731467453ac2b237ecd9`, then the supplemental
screen-pipeline correction `f17e9d7` and inventory checkpoint
`d9c7fe5049746aecf42ccc475b5a5c1180c839d2` on
`task/joetoo-aar-upstream-integration`. The native v2 kit reports the
last revision as clean. The [9E.2 record](step9e2-emit-correction.md)
remains historical; this record supersedes its pending runtime gate.
The evidence-only checkpoint must preserve the exact executable
inputs. The maintainer owns source acceptance and subsequent transfer.

## Correction and intermediate investigation

The original 9E.2 engine correction explicitly returns the independent
reporting-health mask, respects authorized logging, uses a here-document
for classification, preserves pipeline failures, and removes embedded
LF correctly in partial log lines. The initial v1 direct matrix had
320 records: 250 PASS, 67 REVIEW and three FAIL. Two ksh screen
fault cases returned the correct mask but contaminated the otherwise
healthy log (33 rather than 11 bytes); mksh's external printf could
not accept the 160,000-byte argument and correctly returned mask 8.
The v1 propagation, integrated regression and native visual checks
passed, but did not override those three direct failures.

Independent ksh probes reproduced contamination with builtin printf
following a /dev/full write failure even with individually parenthesized
calls. External printf, background child plus wait, and printf piped
through cat avoided it in the tested isolation cases. This was not a
long-message-only problem: the input was the short string alpha beta.
The second probe passed all 12 Bash/ksh comparisons. The subsequent
screen-pipeline experiment passed 144 cases (120 PASS and 24 REVIEW).
The chosen universal correction moves pipefail before the screen
streams and pipes their printf producers through cat. It preserves
the destination checks and masks, avoids shell-specific dispatch,
and keeps shell options confined to the emit subshell.

The native benchmark of 300 stdout-only emit calls to /dev/null
(alternating three trials per implementation) yielded these medians:

| Shell | Direct | Pipeline | Added time per call |
| --- | ---: | ---: | ---: |
| Bash POSIX | 0.237 s | 0.483 s | 0.820 ms |
| ksh | 0.052 s | 0.226 s | 0.580 ms |

These are approximate whole-invocation averages including amortized
startup, not isolated write latencies. The maintainer chose the
consistent implementation given the small absolute overhead.
The independent empty-message log probe passed 24 cases (18 PASS,
six REVIEW), including newline failure 8 and successful subsequent
output. The existing guarded `cat && printf '\n'` was retained.

## Exact qualification inputs

The native v2 kit was extracted separately; outer archive SHA-256
`03b0dcbd0129b3aecad33d7fff8d97582de0c17b38735a71da8b455be895b380`.
Internal checksums and the runner's source, commit, inventory and
definition pins guard the tested input. The project inventory at the
runtime checkpoint was
`cd70d74b3f07735e01ce8341df41ab9da3b438787f83838ce4bbfc1559ac7e88`;
documentary closure intentionally changes that inventory, not the
candidate sources.

| Qualified integrated file | SHA-256 |
| --- | --- |
| script_header_joetoo | `381479d6c70f310d8ff275a058244e11996e1773e21e6876a41edb529e352d39` |
| script_header_joetoo_compat | `a54244b40304532be6af3990f9af68a22e2d8b3112f891a68ab9343dc0e0ea7f` |
| script_header_joetoo_registries | `28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b` |
| script_header_joetoo_uiassets | `705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15` |
| script_header_joetoo_unicode | `8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600` |
| joetoo_cli_example | `b94caba2c29089d4b28790123c553d75710d9f1df1882de4e65cab9e9338b1b8` |

Probe native.sh SHA-256:
`9195e199b2bd17f2d2f56a228cb681af58cc2908f6766be98f62055e29fc73f0`.
Driver qualify.py:
`fbb34102d6111a1ac06d8d88c96626422da224c74035bfbaaa079850fdf118f5`.
The shifted extraction ranges retained the identical definition bytes
`5bbfc35a7dda40f66abcf63f6123cf65563f676ead96b8adfd643bc60c4d673c`.
The runner uses the actual private integrated header for direct and
propagation tests; the extracted/stubbed suites are distinct tests.
No standalone aar.sh overlay was sourced.

Native environment: Python 3.14.10, LC_ALL=C.UTF-8, Gentoo package
database versions below. sh resolves to the same Bash executable.
The full executable hashes are retained in the native summaries.

| Invocation | Native package |
| --- | --- |
| sh and Bash POSIX | bash-5.3_p20-r1 |
| BusyBox ash | busybox-1.36.1-r5 |
| dash | dash-0.5.13.6-r1 |
| ksh | ksh-1.0.10 |
| mksh | mksh-59c |
| yash | yash-2.61 |
| zsh sh emulation | zsh-5.9.2 |

## Final native results and diagnostic disposition

| Matrix | PASS | REVIEW | FAIL | Total |
| --- | ---: | ---: | ---: | ---: |
| 9E.3 direct emit | 289 | 79 | 0 | 368 |
| 9E.4 real propagation | 111 | 33 | 0 | 144 |
| 9E.4 integrated regression | 122 | 9 | 0 | 131 |
| Total top-level records | 522 | 121 | 0 | 643 |

The cloud reviewer independently counted the case labels in the
maintainer's three supplied summaries, matched all expected case
labels without duplicates and verified the reported probe and driver
identities against v2. REVIEW means the assertions passed, with
diagnostics or an inherited behavior requiring disposition:

- Direct: 46 cases for each invocation. Healthy and suppressed output,
  exact bytes, combined masks, classifier and independent screen/log
  pipeline faults, bare exits, and caller state passed. ksh stdout
  and both-screen faults now retain exactly the expected healthy log
  bytes. The newline-only /dev/full cases return 8 and recover; six
  report a printf I/O diagnostic (zsh also reports an ioctl diagnostic);
  BusyBox and ksh are silent. Intended cat ENOSPC, invalid sed, and
  healthy stderr payloads explain the other write diagnostics.
- All eight 100,000-byte log cases passed; the seven other invocations
  also accepted the 160,000-byte case. mksh returned 8 with the expected
  external printf argument-limit diagnostic and the asserted sole LF in
  the partial log. This is honest failure reporting, not successful
  oversized emission or a transactional log guarantee. The eight
  single-line emoji cases preserve the inherited literal bytes and are
  REVIEW; broader filter/Unicode work remains deferred.
- Propagation: 18 cases per invocation. The real emit/handle_result/j_aar
  paths passed raw text and indicator status, primary and detail masks,
  action status and return checks, omission/suppression, announcements,
  diagnostic and failure-to-success reset. The 33 REVIEW records are
  intentional tr/cat ENOSPC, the expected result/descriptive diagnostic
  mask pair (128 and 256), and zsh's absent log redirection diagnostic.
  No general j_msg propagation guarantee is established.
- Regression: 131 records, 88 focused passes, 104/104 metadata pages,
  eight extracted suites of 12,116 checks, eight decoder sweeps of 4096
  combinations, 39 reviewed consumer fragment cases and ten pinned
  consumer sources. Nested counts are not additional top-level records.
  The nine REVIEW records again contain expected usage (144 two-line
  instances), eight literal missing-command diagnostics and two zsh
  absent-log diagnostics. Contextual ShellCheck for tests/focused.sh
  passed; validate_scripts 1.0.28 actually linted
  tests/integration-candidate.py at 10.00/10. This is not whole-header lint.
  ksh emitted 298 arithmetic optimization advisories and the previously
  reviewed line-2812 dollar-anchor warning; no new non-arithmetic
  warning appears in the reported review.

The maintainer ran the terminal demo with xterm-256color, 71 rows and
133 columns, UTF-8 Unicode enabled. The pinned corrected header gave
zero unexpected numeric results, including success, expected action
failure, payload, icon-only, direct indicator, retrospective output,
ASCII fallback and filtered output. The maintainer confirmed correct
colors, right_status alignment, Unicode/ASCII behavior and handle_result
descriptive messages. Both inventories, diff whitespace and clean
checkout checks completed after the qualification.

## Evidence custody

Commands (from the project root, dest = extracted v2 kit):

- python3 -B "$dest/qualify.py" --preflight
- python3 -B "$dest/native.py" --direct
- python3 -B "$dest/native.py" --propagation
- shellcheck -x -P "$PWD/integration" -s sh tests/focused.sh
- validate_scripts -l tests/integration-candidate.py
- python3 -B "$dest/qualify.py"
- python3 -B "$dest/review.py" "$(cat "$dest/latest-evidence")"
- python3 -B "$dest/qualify.py" --visual

Keep the raw local run directories and summaries, not transient
operational logs, in the ignored evidence area:

| Native run | Raw directory | Summary directory |
| --- | --- | --- |
| Direct | evidence/run.9e3.bzue9u_m | evidence/run.9e3-summary.FDHUIq |
| Propagation | evidence/run.9e4-propagation.7dy_sul5 | evidence/run.9e4-propagation-summary.rymvmr |
| Regression | evidence/run.9e4-regression.u69xhmgk | evidence/run.9e4-regression-summary.NZYy4b |

The regression directory also contains diagnostic-review.log. Earlier
isolated evidence: run.9e3-ksh-isolation.Mg4POt,
run.9e3-ksh-isolation2.J7DBcb, run.9e3-newline.asxf8U and
run.9e3-screen-pipeline.iCaM1H. The cloud reviewer read the supplied
summary output, not all individual raw artifacts on gmki91; the
native runner enforced the case assertions and reported its findings.

## Release boundary

SHJ-001's suspected loss of descriptive failure status has been
demonstrated and corrected in the qualified integrated candidate.
Record the disposition in the upstream tracker during the human
curated transfer, after checking the corresponding upstream bytes.
The narrow smart_wrap_n portability correction is already qualified;
defer wider SHJ-002 Unicode work, SHJ-003 structural summary tags,
mksh oversized arguments and general j_msg error aggregation.
Do not infer release acceptance or boot safety.

Next: sign and push the evidence-only checkpoint. At 9E.6 reconcile
the six source files and reviewed publication documents against the
actual upstream package and intervening maintainer edits, preserving
the upstream config correction and legacy interfaces. Verify transfer
parity and consumers before tarup. Step 10 owns packaging, installation
and the QEMU initramfs gate. See [handoff](../HANDOFF.md) and
[qualification](../QUALIFICATION.md#9e-emit-correction).
