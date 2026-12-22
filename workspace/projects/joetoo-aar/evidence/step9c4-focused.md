# Step 9C.3 reconciliation and 9C.4 focused checks

2026-12-22. Branch `task/joetoo-aar-upstream-integration`.
Read the [import record](step9c-integration-baseline.md) for the earlier
disposable configurations. The active source is [integration](../integration/README.md).

## Source custody and evidence chronology

- 9C.1 and 9C.2 introduced the tracked six-file source at b94da41.
- f9a0c80 combined the baseline documentation and manual edits. A misplaced
  heredoc guard caused a parse failure. It belongs on the opening command.
- The maintainer's first corrected run parsed the main header under all eight
  invocations. The smoke driver stopped at ksh's successful syntax check of
  the example because optimization advice appeared on stderr.
- The driver now preserves stderr from successful ksh syntax checks in its
  output. Runtime stderr remains a failure. Review the complete warnings
  before disposition, including those unrelated to arithmetic.
- On gmki91 the maintainer reported all eight smoke passes and a verified
  project inventory in `evidence/run.9c3.aOWm05/smoke.log` with header
  `db8acf50e16a85f87d6d9f4237120e30fded8a6bbd0e86a130744ecbcc4f8214`.
  This refers to the pre-commit run. The log stays local.
- The maintainer signed and pushed 37f7ef2bf442ba8e03a183b837d33cb3713983cd.
  The two key-device return-code comments were revised. The committed
  header has Git blob `56cc3791a33df16b7a70d48c5121ed88d7164bb8` and SHA-256
  `88cbb5c2871be8dc95cf5d2bc8bb983a037a1c032242890de87b242a96101389`.
  The inventory still recorded the previous digest. This patch corrects
  that entry and covers the new tests and documents. The six integrated
  sources stay byte-identical to 37f7ef2. No upstream pin changes.

## What the new checks establish

The [driver](../tests/integration-candidate.py) runs smoke first and adds
ten separate shell processes per interpreter when requested. Each process
gets a new private home and a trusted copy of the six source files.

| Finding | Probe and expected observation |
| --- | --- |
| F01 | Smoke retains failed-step masks 2 and 6 across later successes and ignores reporting-only errors for sequence decisions |
| F02 | 26 compatibility wrappers forward arguments, options and returns 0, 37 and 129. d_right_status also preserves a sentinel drs_ret |
| F03 | Guarded action succeeds or returns 37 exactly once per call. Text sink success or exit 42 gives masks 0, 1, 128 or 129. Text detail is 256. Losing the diagnostic raises detail to 2304 without changing mask 128 |
| F03 | Bare j_aar in a dedicated set -e process exits 37. The guarded matrix reaches completion. A successful action with failed text returns aggregate 1 |
| F03 | Configuration retains the override, accepts ASCII fallback and restores disabled logging. Simultaneous config and sequence failures yield bits 16 and 23 (8454144), shell status 1 |
| F03 | Rotation stops at the failing move, touch or ownership operation. Creation and rotation failures set distinct bits. Validator probes exercise existing and missing paths, mock root and nonroot branches, and logging restoration |
| F03 | Simulated discovery exercises returns 0 through 4 with a nondefault filename. Selection checks fallback, cleanup, later success, aggregate failure and cleared synthetic prompt state |
| F04 | Smoke protects the decoy. Missing and directory checkpoints prevent execution. A simulated write failure after the first step stops further actions |
| F05 | Resume at the final step runs it once and writes 1 |
| F06 | Refusal and invalid input block continuation. No destructive operation is reachable from the probe |

## Evidence boundary

Producer fixture runs passed sh, Bash POSIX, dash and zsh sh emulation.
These invocation names can share implementations. The native eight-shell results follow below. No installed CLI, filesystem ownership, real storage,
credential, boot, or release claim follows from a mocked test.

The config case extracts app_configure from the reviewed header and redirects
its /etc paths into a private tree. It replaces supporting validators.
Rotation runs the inner sh script with fake operations. The progress case
expects a redirected write error inside the fixture. The other cases reject
unexpected stderr. The bare case expects exit 37 and an armed marker.

## Native run on gmki91

On 2026-12-22 the maintainer verified the focused-v1 ZIP, passed isolated
preflight, applied all ten paths and independently verified output parity,
inventory, index, syntax, whitespace and project checksums. HEAD was
37f7ef2bf442ba8e03a183b837d33cb3713983cd with seven tracked modifications
and three new untracked files. The test changes were still unstaged.

The run used C.UTF-8 and `python3 -B tests/integration-candidate.py --focused`.
The local log is `evidence/run.9c4.ytnCvD/focused.log`. The maintainer's
transcript gives the following SHA-256 identities.

| Input | SHA-256 |
| --- | --- |
| `integration/script_header_joetoo` | `88cbb5c2871be8dc95cf5d2bc8bb983a037a1c032242890de87b242a96101389` |
| `integration/script_header_joetoo_compat` | `a54244b40304532be6af3990f9af68a22e2d8b3112f891a68ab9343dc0e0ea7f` |
| `integration/script_header_joetoo_registries` | `28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b` |
| `integration/script_header_joetoo_uiassets` | `705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15` |
| `integration/script_header_joetoo_unicode` | `8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600` |
| `integration/joetoo_cli_example` | `b94caba2c29089d4b28790123c553d75710d9f1df1882de4e65cab9e9338b1b8` |
| `tests/integration-candidate.py` | `f07fc43345422f428857006fe29ae2b17b76496eda6d0bd8ff601bc519d7cf32` |
| `tests/focused.sh` | `cf263538b51d3080faff18a99b5b896040413009a40690a83aa87e4191b123a1` |

All eight invocations passed syntax and smoke, bare, guarded, progress,
confirmation, discovery, selection, rotation, validators, config and wrappers.
The invocations were sh, Bash POSIX, BusyBox ash, dash, ksh, mksh, yash and
zsh in sh emulation. Each bare child exited 37 as intended. All other focused
cases exited zero. The count was 8 smoke plus 80 focused passes. Project
checksums passed again at completion.

The console filter removed lines containing "is slower than" after tee saved
the raw log. For ksh the multiline arithmetic warning at 3842 can leave
fragments on screen. At 2812 the dollar sign in the blank-line filter is
the grep end anchor. These are syntax-check warnings. No runtime stderr
failure was reported. The complete unfiltered log stays with the maintainer.

The [caller guide](../docs/reporting-policy.md) now explains the published
results before proposing recovery policy. This documentation follow-up
changes no executable inputs. Native lint, full [9D](../QUALIFICATION.md)
and QEMU qualification remain separate. Keep the step-mask limit, wrapper
consumers, real permissions and initramfs caller decisions under review.

## Guide verification on gmki91

The maintainer supplied terminal output on 2026-12-22 for the guide update
after the focused run. The base remained `37f7ef2bf442ba8e03a183b837d33cb3713983cd`
with focused-v1 applied. The two deliveries have separate purposes.

| Archive in application order | SHA-256 verified on gmki91 |
| --- | --- |
| `joetoo-aar-9c4-focused-v1.zip` | `e1bbd8fa421e2757865943ec46bbb5987fd42879aa5b7adddbcf279d1b3535fe` |
| `joetoo-aar-9c4-guide-v1.zip` | `0a296e2378a3cabba3293f66f9e9729c428f803a635fc738a3109d8268c69423` |

| Guide check | Maintainer observation |
| --- | --- |
| Archive | ZIP digest matched, ten members passed integrity testing and the extracted inventory verified |
| Preflight | Six paths applied in a temporary fixture, 197 insertions and 47 deletions. Byte and mode parity, inventory, links and syntax passed. The checkout was unchanged and a receipt was saved |
| Application | All six paths applied cleanly and output matched the preview identities |
| Independent verification | Output, inventory, index and syntax passed without reapplication. Git whitespace and project checksums passed |
| Executable scope | Integrated files, tests, tools, standalone reference, frozen archive and draft graphic were unchanged |

Each of preflight, application and verification reported the same six
source hashes shown above. On each pass sh and Bash each passed syntax
and smoke plus ten cases. Each bare child exited 37 as intended. The nine
remaining child cases per invocation exited zero. These repetitions verify
the guide delivery. Count the earlier **88 native passes once**.

The final tracked diff at guide verification showed eight files with 107
insertions and 23 deletions relative to HEAD. The three untracked files
were `docs/reporting-policy.md`, `evidence/step9c4-focused.md` and
`tests/focused.sh`. Git's tracked diff excludes them. The six-path guide
patch used the already modified focused tree as its input. These two sets
of statistics therefore measure different changes. The transcript ends
before staging, native lint or a signed 9C.4 commit.

## Publication review

The maintainer found the expanded guide useful and asked whether the same
material belongs in the architecture and how to identify it when publishing
the shared header. The [architecture](../ARCHITECTURE.md#how-a-call-publishes-results)
now maps each result to its owner. The [guide](../docs/reporting-policy.md)
shows how to interpret one call, save results before another and choose a
response. The [contract](../CONTRACT.md#results-and-ownership) defines the
interface. Keep the field explanations and worked examples together so
callers have one place to look.

Recommendation for 9E, pending maintainer selection:

- Publish the caller material as `j_aar-guide.md` with the header if a
  single user-facing document is desired. Include the result tables,
  examples and mask meanings. Identify reviewed policy separately from
  proposed recovery choices.
- If maintainers also need a design reference, prepare
  `j_aar-architecture.md` using the ownership, nesting and diagnostic
  sections. Keep PR history, exploratory alternatives, local evidence and
  workflow instructions in joetoo-ai.
- Check links from the proposed installed directory. Remove or replace
  references to repository-only files and verify examples against the
  selected release. Neither filename implies an upstream change today.

No files were moved or published. Native lint and review precede signing.
See the [next qualification record](../QUALIFICATION.md#9d-acceptance-record)
for the broader matrix. No release acceptance follows from these results.

## Final native run on gmki91

2026-12-22, working tree based on `37f7ef2`. The maintainer verified
the evidence supplement after the focused and guide patches. The final
lint corrections changed both tests. All six integrated inputs retained
their earlier identities. Use these SHA-256 values for the final rerun.

```text
7c2182388282f1599923b476d2953ba2c690c7e29083c719e99581f68ee2bd55  tests/integration-candidate.py
b59820fa51c28bc8e3b5bbf596abd2a56f8294aab076cefedb6c0f3a9bc04dcf  tests/focused.sh
```

The two filtered stubs lacked the AAR result assignments. The maintainer
preserved the regenerated copies outside the project and restored the
tracked root stub. Contextual analysis used the integrated header.
The remaining findings involved indirect test doubles and direct
root-branch calls. The validator fixture checks the order of mkdir and
touch and rejects unexpected sudo in that branch.

The maintainer retained these logs in `evidence/run.9c4-final.OmK1fP/`.

| Local log | Result |
| --- | --- |
| `shellcheck.log` | Contextual ShellCheck passed for tests/focused.sh |
| `pylint.log` | validate_scripts 1.0.28 passed for the Python driver, 10.00/10 |
| `focused.log` | Eight syntax and smoke passes plus 80 focused case passes |
| `ksh-review.log` | 292 syntax warnings classified, none left over |

Both inventories passed before the run. The project inventory and Git
whitespace check passed afterward. The eight invocations were sh, Bash
POSIX, BusyBox ash, dash, ksh, mksh, yash and zsh in sh emulation.
Each bare case returned the expected 37. The other nine cases per shell
returned zero. This rerun supersedes the earlier 88 for checkpoint use.

### ksh warning disposition

| File | Arithmetic advice | Other |
| --- | ---: | ---: |
| joetoo_cli_example | 1 | 0 |
| script_header_joetoo | 289 | 1 |
| script_header_joetoo_compat | 1 | 0 |
| Total | 291 | 1 |

Retain POSIX arithmetic expansion. The apparent fragment at line 3842 in
`j_msg` belongs to a multiline optimization diagnostic. Filtering individual
lines before classification obscures that relationship.

At line 2812 in `alphasort_usefile`, the final dollar sign in
`^${W0}$` anchors the grep pattern to the end of the line. With W0 set
to `[[:space:]]*`, this matches blank or whitespace-only lines. Retain
the expression. This is a source review of the warning, not a functional
test of the sorter. Runtime stderr remains subject to the driver checks.

These results cover focused qualification. Signed checkpoint publication,
9D and boot qualification remain outstanding.
