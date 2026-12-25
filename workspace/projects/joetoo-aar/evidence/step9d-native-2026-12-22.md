# Step 9D integrated native qualification — 2026-12-22

## Disposition

The maintainer's gmki91 run at
`062e72c21d4877ea8f9adb9f4972ed8b1b3516fe` satisfies the integrated
development qualification gate. All 131 records met their expected
exit and marker criteria. The nine stderr reviews are explained below.
The maintainer confirmed terminal appearance. Recommend closing 9D
with this documentation checkpoint and proceeding to 9E.

This is a curated record from the maintainer's transcript and terminal
observations. It does not claim installed-package acceptance, QEMU
execution, comprehensive Unicode-width conformance or release approval.

## Source and tool identity

Branch `task/joetoo-aar-upstream-integration` at the clean signed checkpoint
above. The project and upstream inventories passed before and after
qualification. The final status was clean and git diff --check passed.

The six integration sources and two focused inputs were identified in
the native run.

| File under project | SHA-256 |
| --- | --- |
| `integration/script_header_joetoo` | `a451bc444f8a1e1b6a3a895a092d63f6cef3049d6e7c6daee9af1540ae263061` |
| `integration/script_header_joetoo_compat` | `a54244b40304532be6af3990f9af68a22e2d8b3112f891a68ab9343dc0e0ea7f` |
| `integration/script_header_joetoo_registries` | `28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b` |
| `integration/script_header_joetoo_uiassets` | `705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15` |
| `integration/script_header_joetoo_unicode` | `8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600` |
| `integration/joetoo_cli_example` | `b94caba2c29089d4b28790123c553d75710d9f1df1882de4e65cab9e9338b1b8` |
| `tests/integration-candidate.py` | `7c2182388282f1599923b476d2953ba2c690c7e29083c719e99581f68ee2bd55` |
| `tests/focused.sh` | `b59820fa51c28bc8e3b5bbf596abd2a56f8294aab076cefedb6c0f3a9bc04dcf` |

The native run used locale C.UTF-8 and Python 3.14.10. Shell binaries
were identified by path and digest in the summary log.

| Invocation | Gentoo installed package |
| --- | --- |
| sh (resolves to bash) | bash-5.3_p20-r1 |
| bash --posix | bash-5.3_p20-r1 |
| busybox ash | busybox-1.36.1-r5 |
| dash | dash-0.5.13.6-r1 |
| ksh | ksh-1.0.10 |
| mksh | mksh-59c |
| yash | yash-2.61 |
| zsh sh emulation | zsh-5.9.2 |

All eight invocations were exercised. sh and bash use the same binary,
so this is not eight distinct shell implementations.

The external kit `joetoo-aar-9d-runner-v2.zip` passed its ZIP integrity
and member-checksum checks. Its SHA-256 is
`80210edf040c5453861803b140ca478f190f2e5d1e60094cbdc6de3cf122c7a4`.
The qualification runner digest is
`1cfac693835992601b199785ee9a00f6aeb3eea665ff7da0fe26bd55b289802d`.
The decoder probe digest is
`60628f5e744df44945ff58063a5ff662d7fdd2b7f2c7577538c594a86f173f9d`.
The pre-documentation project inventory digest is
`6dd091ebff64f56a9958d21102b17144fc494dd3ab3c8f4a872839541cae8100`.

The private header was
`/tmp/aar-9d-xym5bbtf/integration/script_header_joetoo` and matched
the integrated header digest above. The generated definitions file
matched the pre-correction extraction
(`5bbfc35a7dda40f66abcf63f6123cf65563f676ead96b8adfd643bc60c4d673c`).
The direct probe used the actual full header. The suite and decoder used
definitions extracted from that same pinned source with controlled
reporting sinks. Neither used the standalone aar.sh overlay.

## Native checks

- Contextual ShellCheck passed on tests/focused.sh against integration.
- validate_scripts 1.0.28 invoked Pylint on tests/integration-candidate.py
  and reported 10.00/10.
- The wrap-v2 native preflight before checkpoint 062e72c passed metadata
  and long-word checks under every invocation. Its independently verified
  five-file application incorporated only the three smart_wrap_n precision
  changes and their comments in executable source.

| Automated group | PASS | REVIEW | FAIL |
| --- | ---: | ---: | ---: |
| Focused group (88 internal checks) | 1 | 0 | 0 |
| Direct integrated cases (8 per invocation) | 63 | 1 | 0 |
| Extracted suite and errexit cases (7 per invocation) | 48 | 8 | 0 |
| Decoder sweep (4,096 combinations per invocation) | 8 | 0 | 0 |
| Default Bash log fault | 1 | 0 | 0 |
| Consumer group | 1 | 0 | 0 |
| Total | 122 | 9 | 0 |

All eight extracted suites met the 12,116-check completion marker.
All eight decoder runs met their 4,096-mask marker. The consumer group
matched the ten reviewed upstream source pins and passed its 39 fragment
cases. These counts describe nested coverage within the 131 top-level
records and are not additional top-level passes.

All 104 pages (13 per invocation) matched the original Bash reference
hashes. In particular yash now passes metadata extraction, with no
missing j_aar text or later pages. This closes the initial 9D failure
recorded in [qualification](../QUALIFICATION.md#9d-native-diagnostics).

## Diagnostic disposition

The review script recorded exactly the anticipated nine REVIEW rows.
All exited zero and satisfied their markers. Preserve the classifications
and raw stderr. The eight suites each emitted 18 usage pairs from
negative argument tests and one literal missing-command diagnostic
from the deliberate command-token test. In aggregate there were 144
copies of each usage line and eight missing-command messages. zsh also
reported the deliberately absent log directory twice (one direct log
fault and one extracted suite). All other records had empty stderr.
These match the intended fault cases. No unexpected runtime diagnostic
remained in the reported review.

The focused log retained 291 ksh arithmetic optimization advisories
and one warning at line 2812 concerning an unescaped dollar sign.
The latter is the intentional grep end-of-line anchor in the existing
filter construction, unchanged by this candidate. The earlier
[warning review](step9c4-focused.md#ksh-warning-disposition) applies.
Keep POSIX arithmetic and the anchor. No additional source edit is
indicated by these warnings.

## Terminal qualification

The maintainer ran the pinned kit with --visual attached to the real
terminal. TERM=xterm-256color, 62 rows by 117 columns, UTF-8, Unicode
capability yes. The visual header path was
`/tmp/aar-9d-xmkfts3w/integration/script_header_joetoo` with matching
SHA-256. All nine numeric cases matched expected action, aggregate,
report mask and detail. In particular:

- Successful and deliberately failed actions displayed appropriate
  statuses with action/aggregate 0 or 1 and matching result masks.
- Payload on its own line and retrospective report placement matched
  the expected ordering.
- Icon-only and direct-indicator cases succeeded.
- Forced ASCII fallback displayed Ok and !! with the same alignment.
- The filtered debug case produced only the numeric summary.
- The final count was Unexpected case results = 0.

The maintainer confirmed appearance and red/green colors. This is
human-observed terminal evidence at the reported geometry. No second
width or different terminal was reported. The recommendation to try
approximately 80 columns is optional additional coverage.

## Local evidence and repeatability

Retained on gmki91 relative to the project root:

- `evidence/run.9d-repeat.N4yNMT/qualification.log`
- `evidence/run.9d.ciyx2sta/results.json`
- `evidence/run.9d.ciyx2sta/diagnostic-review.log`
- the corresponding per-record .out/.err, focused output, metadata
  pages and consumer output under that raw evidence directory.

The native runner and review were executed from the project root
using the verified Downloads kit and the clean checkpoint. Its
qualify.py ran the complete matrix and, separately, --visual. The
review.py invocation used the raw evidence directory. The original
runner pins the old checkout, so repeat it from the named revision
or deliberately update the pins and verify extraction ranges for a
new candidate. Do not bypass the source checks. Raw logs remain local
under the existing ignore rules.

## Remaining boundaries

The wider ten-site printf experiment is historical. Keep box formatting,
Unicode width investigation (including the unresolved yash timeout)
and the proposed structural metadata section tags outside this release
scope unless a concrete integration defect requires a decision.
Record the follow-up in the header package tracker under maintainer
control. The current three-site correction preserves the existing
metadata byte output.

Next is 9E reconciliation with the authoritative upstream source,
including any changes since the 1.0.17 baseline. Review the curated
source and publication-document sets separately. After transfer,
verify source parity, consumers and terminal behavior before source
publication. Review the draft execution-flow graphic before publishing
it. Packaging and installed-package checks are Step 10. The QEMU
initramfs boot gate remains mandatory before affected production
distribution and has not been executed. There is no upstream edit,
tarup, ebup or release approval in this checkpoint.
