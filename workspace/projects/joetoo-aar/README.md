# Joetoo AAR candidate

Independent POSIX-shell candidate for eventual `script_header_joetoo`
integration. PR #44 merged at `1c35539`. The standalone follow-up adds
`-h` and `--help` to all four public AAR functions and optional decoder
detail. See [safe techniques](docs/safe-techniques.md) for guarded loops
and saved results. Native acceptance of these additions is pending.
Nothing here is installed or accepted as a shared-header API.

Start with [SCOPE](SCOPE.md), [the accepted candidate contract](CONTRACT.md), and
[the reference comparison](REFERENCES.md). Source is [aar.sh](aar.sh), with
an optional [message configuration template](aar.conf.example).
[Qualification](QUALIFICATION.md) separates candidate results from inherited
header defects. [HANDOFF](HANDOFF.md) identifies the next actor.

Run the focused suite from this project directory:

```sh
sh tests/run.sh
# End of commands

```

The runner retains a new `evidence/run.*` directory containing raw logs and
disposable integration fixtures. It installs nothing. ShellCheck uses its
POSIX (`sh`) mode with the tracked filtered stub when available.
See [qualification](QUALIFICATION.md) for the static analysis setup and
[contracts](CONTRACT.md) for d_do_argv and the upstream CUF dependency.
Only source aar.sh in a disposable test shell after header 1.0.16
initialization. It overrides the reporting functions, not CUF. The default integration directory is
`/usr/sbin`. Select an alternative only from a trusted, complete header
tree. The runner sources shell code from that directory in child shells.

[Step 7C](QUALIFICATION.md#step-7c) passed against upstream
`script_header_joetoo` 1.0.15 on gmki91. The sh, Bash POSIX and BusyBox
ash runs passed integration and both nounset probes. The [native 7D record](QUALIFICATION.md#7d1-native-execution-complete)
confirms the expected legacy behavior changes under injected faults.
[Step 7E evidence](evidence/step7e-native-2026-12-19.md) records the
terminal checks, maintainer review and corrected regression suite.
The final native run on gmki91 passed sh, Bash POSIX, BusyBox ash,
ShellCheck and focused consumer checks with zero qualification failures.
See [qualification](QUALIFICATION.md#step-7f-baseline) for the subsequent
1.0.16 dependency migration and the [nine-case example](examples/visual.bash).

## Active direction

[PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44) remains draft.
**Step 7 is accepted.** [Final evidence](evidence/step7-closure-2026-12-19.md)
records the complete revised-interface native run against header 1.0.16,
the nine-case visual acceptance, comment-only equivalence, final lint,
and agreed residual risks. The signed `1531f72` implementation checkpoint
is preserved unchanged. [HANDOFF](HANDOFF.md) directs administrative
closure and Step 8 PR review/approval/merge; upstream integration and
installed qualification remain reserved. The
[execution-flow diagram](docs/j_aar-execution-flow.png) is a draft reference,
not yet an authoritative user-manual illustration.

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
