# Joetoo AAR integration

The active Step 9 source is the [integrated candidate](integration/README.md).
The [final 9C.4 evidence](evidence/step9c4-focused.md#final-native-run-on-gmki91)
records native lint, 88 focused passes and the ksh warning review.
The [9D native record](evidence/step9d-native-2026-12-22.md) reports
122 PASS, nine explained REVIEW records and zero failures at `062e72c`.
Metadata parity and terminal qualification passed; that checkpoint is closed.
The supplemental [9E.5 native record](evidence/step9e5-native-2026-12-23.md)
qualifies the corrected integrated header at `d9c7fe5`: 643 records met
expectations (522 PASS, 121 explained REVIEW, zero FAIL), 104 metadata
pages, 88 focused gates, native lint and terminal appearance passed.
The evidence checkpoint precedes curated upstream transfer, not release
or installation acceptance. See [qualification](QUALIFICATION.md#9e-emit-correction)
and [next steps](HANDOFF.md).

## Where to start

- **Writing a script?** Follow the [access check](docs/reporting-policy.md#start-with-one-access-check)
  and look up [published results](docs/reporting-policy.md#published-results-by-function).
- **Changing the header?** Review [result ownership](ARCHITECTURE.md#how-a-call-publishes-results)
  and the [interface contract](CONTRACT.md#results-and-ownership).
- **Preparing a release?** Review the [proposed documentation layout](evidence/step9c4-focused.md#publication-review)
  before selecting files for the shared header.

## Standalone reference

Independent POSIX-shell candidate for eventual `script_header_joetoo`
integration. PR #44 merged at `1c35539`. The standalone follow-up adds
`-h` and `--help` to all four public AAR functions and optional decoder
detail. See [safe techniques](docs/safe-techniques.md) for guarded loops
and saved results. Native checks passed on gmki91. See the
[transition evidence](evidence/step8-9-transition-2026-12-20.md).
Nothing here is installed or accepted as a shared-header API.

Start with [SCOPE](SCOPE.md), [the accepted candidate contract](CONTRACT.md), and
[the reference comparison](REFERENCES.md). The standalone reference is [aar.sh](aar.sh), with
an optional [message configuration template](aar.conf.example).
[Qualification](QUALIFICATION.md) separates candidate results from inherited
header defects. [HANDOFF](HANDOFF.md) identifies the next actor.

Run the standalone suite from this project directory:

```sh
sh tests/run.sh
# End of commands

```

The runner retains a new `evidence/run.*` directory containing raw logs and
disposable integration fixtures. It installs nothing. ShellCheck uses its
POSIX (`sh`) mode with the tracked filtered stub when available.
See [qualification](QUALIFICATION.md) for the static analysis setup and
[contracts](CONTRACT.md) for d_do_argv and the upstream CUF dependency.
Only source aar.sh in a disposable test shell after header 1.0.17
initialization. It overrides the reporting functions, not CUF. The default integration directory is
`/usr/sbin`. Select an alternative only from a trusted, complete header
tree. The runner sources shell code from that directory in child shells.

[Step 7C](QUALIFICATION.md#step-7c) passed against upstream
`script_header_joetoo` 1.0.15 on gmki91. The sh, Bash POSIX and BusyBox
ash runs passed integration and both nounset probes. The [native 7D record](QUALIFICATION.md#7d1-native-execution-complete)
confirms the expected legacy behavior changes under injected faults.
[Step 7E evidence](evidence/step7e-native-2026-12-19.md) records the
terminal checks, maintainer review and corrected regression suite.
The Step 7E native run on gmki91 passed sh, Bash POSIX, BusyBox ash,
ShellCheck and focused consumer checks with zero qualification failures.
See [qualification](QUALIFICATION.md#step-7f-baseline) for the subsequent
1.0.16 dependency migration and the [nine-case example](examples/visual.bash).

## Active direction

[Step 7 closure](evidence/step7-closure-2026-12-19.md) records the earlier
1.0.16 baseline. [PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44)
merged at `1c35539`. The standalone follow-up passed all eight shell runs,
39 focused consumer cases and all 4,096 mask/detail combinations per shell
against the reviewed inputs. [HANDOFF](HANDOFF.md) covers the signed
checkpoint and Step 9 integration. The [execution-flow diagram](docs/j_aar-execution-flow.png)
remains a draft for the future manual.

## Repeating the standalone checks

Run from the project root. The runner defaults to `C.UTF-8` even when the
caller uses `LC_ALL=C`. Use `TEST_LOCALE` for a deliberate override and
`TEST_HEADER_DIR` for a trusted alternate header directory. Verify that the
expected interpreters and both nounset probes appear in the output.

```bash
(
    set -eo pipefail
    sha256sum --quiet -c evidence/SHA256SUMS
    sha256sum --quiet -c evidence/upstream-SHA256SUMS
    python3 -B tests/consumers.py "$HOME/joetoo-upstream"
    ./examples/visual.bash
)

# End of commands

```

The visual launcher expects the gmki91 checkout layout and a real terminal.
After reviewing intentional edits, `./tools/update-checksums --project`
refreshes the project inventory. The separate `--upstream` option records
absolute paths under the current home directory. Review those changes
before accepting a new baseline. The consumer pins remain independent.

## Development history

The maintainer published the original candidate at `a0a914b` and the
[pre-acceptance correction](evidence/pre-acceptance-correction-2026-12-17.md)
at `6c3996e`. The [native run](evidence/native-pre-acceptance-qualification-2026-12-17.md)
qualified that checkpoint with documented dependency limitations.

The [architecture review](evidence/reporting-family-architecture-review-2026-12-17.md)
and [consumer audit](evidence/upstream-consumer-compatibility-audit-2026-12-17.md)
led to the [expanded design](ARCHITECTURE.md). The maintainer assembled the
reporting primitives at `dd56baf`. The [development candidate](evidence/family-candidate-2026-12-17.md)
replaces the two previous wrapper entry points. Source the candidate only
in a disposable test shell after header initialization. This replaces
right_status, handle_result and decode_right_status for that shell.

```sh
if j_aar --diagnose --no-after "$notice" "Check input" test -r ./MANIFEST; then
    result=0
else
    result=$?
fi
printf 'aggregate=%s action=%s report=%s\n' "$result" "$aar_action_rc" "$aar_report_ret"

# End of commands

```

Use `handle_result "$saved_rc"` for an already completed action. Guard
nonzero returns and save the original code separately. A successful
action with a failed report must not be repeated automatically.
