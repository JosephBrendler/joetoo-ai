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

Recommend eventual migration of **both public functions and their four private
helpers**, after maintainer acceptance and independent cloud review. Separate
statuses are already available through their result bindings; a third public
workflow interface is unnecessary. Keep direct AAR for recovery and accounting.
The lower-level header contracts remain unchanged.

The candidate review branch is `task/joetoo-aar-development`, based on
`74f4d4e8a4b544d24c7fc619acf1d99022c148d4`. The pinned KWin reference is on
another branch and was read using `git show`, without switching that branch.
The [publication inventory](MANIFEST) retains source, tests and the focused
qualification records. Generated run/delivery directories and the redundant local
`evidence/candidate.patch` snapshot are ignored and excluded from publication.
The original qualification snapshot is retained as historical evidence.
The approved pre-acceptance naming and message-policy correction is described
in [correction evidence](evidence/pre-acceptance-correction-2026-12-17.md).
Default descriptions and suppression remain owned by `handle_result`.
The [published branch](https://github.com/JosephBrendler/joetoo-ai/tree/task/joetoo-aar-development/workspace/projects/joetoo-aar)
and its PR diff are the review source after publication. Acceptance and integration
remain pending.
