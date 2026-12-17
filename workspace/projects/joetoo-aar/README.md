# Joetoo AAR candidate

Independent POSIX-shell candidate for eventual `script_header_joetoo`
integration. Nothing here is installed or accepted as a shared-header API.

Start with [SCOPE](SCOPE.md), [the proposed contract](CONTRACT.md), and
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
POSIX (`sh`) mode and the existing installed header variable-analysis stub.
Missing optional shells/checks are reported. Real-header probes are conditional
on its availability; this host's full-header ash defect is identified explicitly.

## Active direction

[PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44) remains draft.
The maintainer published the original candidate at `a0a914b` and the
[pre-acceptance correction](evidence/pre-acceptance-correction-2026-12-17.md)
at `6c3996e`. The [native run](evidence/native-pre-acceptance-qualification-2026-12-17.md)
qualified that checkpoint with documented dependency limitations.

The [architecture review](evidence/reporting-family-architecture-review-2026-12-17.md)
and [consumer audit](evidence/upstream-consumer-compatibility-audit-2026-12-17.md)
led to the [expanded design](ARCHITECTURE.md). The current source still
defines `report_action` and `announce_act_report`. The planned shared entry
point is `j_aar`. The reporting primitives will evolve in this project before
maintainer-controlled header integration. The [inventory](MANIFEST) excludes
generated run directories. No redesign implementation or release is claimed.
