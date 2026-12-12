# AI collaborator instructions — joetoo-kwin project

Applies within `workspace/projects/joetoo-kwin/` in `joetoo-ai`.

## Read the architecture first

**At the beginning of a new engineering assignment or milestone**, inspect the current active project-root implementation and applicable architecture. Consult material under archive/ when relevant to the work being performed, such as for the adoption or adaptation of prior proof-of-concept work in the current design effort. Archived implementations and documentation are historical references, not the authoritative current implementation.

Read the current repository root `AGENTS.md`, `workspace/AGENTS.md`, and
`workspace/README.md`. Follow their scope, authorization and branch-and-review
workflow. If any governing document is unavailable, state the limitation
rather than silently substituting remembered content. Project instructions
cannot override higher-priority policy or the protected repositories' own
AI policies.

## Inspect the current baseline and reuse established work

- Fetch the current `joetoo-ai` accepted baseline and inspect relevant files
  under `archive/` **as relevant**, along with any subsequent maintainer feedback.
  Do not treat an older POC as the authoritative latest implementation, but rather as available resource or reference for related current or future capability development/integration.
- Consult applicable installed skills under `.agents/skills/`, especially
  `script_header_joetoo`, `script_header_joetoo-CLI`,
  `script_header_joetoo_ssh`, and `pseudo-boolean_framework`. Discover the
  actual skill names/paths instead of presuming they remain unchanged.
- For related joetoo source or packaging, inspect `joetoo-upstream` and
  `joetoo` **read-only**, including their specific AI policies; do not modify
  or execute their development workflows. Official integration is reserved
  for the human maintainer.
- Prefer existing `script_header_joetoo` functions, SSH wrappers, KWin bridge,
  joetoo colors/messages and configuration conventions. Do not introduce
  undefined helpers, undocumented assumptions, or a replacement framework
  without first checking what already exists.

## Project invariants and deliberate safety boundaries

- Preserve X11 and Wayland support; do not regress proven Step 0 SSH lifecycle
  and window-placement behavior. Use the tested single interactive Bash
  `--rcfile` design, `ssh_wrapper`, and ordinary non-root SSH. No always-enabled
  security-sensitive Konsole D-Bus API and no mandatory `tmux`.
- Preserve a configurable **total** terminal/panel-width budget, adjustable
  gutters, and room at the right for desktop widgets and for selecting windows
  behind Konsole. The authoritative built-in geometry values are assigned by
  `plan_defaults()` in `libexec/joetoo-kwin-plan-functions`; system, user and
  per-run configuration may override them. Interactive `-m l|r` and configured
  multiwindow placement must use shared geometry calculations, not divergent
  duplicate formulas.
- Distinguish logical desktop/slot and readable titles such as
  `joetoo_konsole_3.1` from per-run request IDs, managed IDs and KWin UUIDs.
  No class-only or title-only adoption/closing of unrelated windows.
- An unreachable SSH destination can still yield a **successful managed
  placeholder terminal**. Window/placement status and SSH transport status
  must not be conflated.
- `joetoo-kwind` OpenRC stop/restart must not close running Konsole, SSH, or
  other managed application windows. Keep daemon supervision independent of
  application process ownership; test this critical-path requirement early.
- Following broker start or restart, native verification must establish
  operational readiness before inspecting recovered state or invoking managed
  operations. OpenRC reporting started is insufficient. Use `bounded polling`
  of the broker's RegistryStatus D-Bus method and require both recovery
  readiness and synchronized KWin observation. Use the established
  milli_sleep helper with a configurable polling interval and attempt limit.
  This is expemplified in joetoo-kwin's -z option implementation.
  Do not substitute an arbitrary fixed delay. See the native testing procedure
  in the project README.
- When proposing native tests involving broker restart, use this block after
  the service is restarted,

```bash
(
    bus=org.joetoo.KWinBridge
    path=/org/joetoo/KWinBridge

    sleep_wait=50
    max_attempts=300

    READY=$FALSE

    query=( jq -e )
    query+=( '.recovery == "ready" and .observation.synchronized == true' )

    for (( attempt=1; attempt<=max_attempts; attempt++ )); do
        if status=$(qdbus6 "$bus" "$path" "${bus}.RegistryStatus" 2>/dev/null) &&
           "${query[@]}" <<< "$status" >/dev/null 2>&1; then

            READY=$TRUE
            break
        fi

        if (( attempt < max_attempts )); then
            milli_sleep "$sleep_wait"
        fi
    done

    if [[ $READY ]]; then
        printf 'Broker ready on check [%d/%d]\n' \
            "$attempt" "$max_attempts"

        printf 'Accumulated polling sleep: %d ms\n' \
            "$(( sleep_wait * (attempt - 1) ))"

        /usr/bin/joetoo-kwin -s
    else
        printf 'ERROR: Broker not ready after %d probes\n' \
            "$max_attempts" >&2

        /usr/bin/joetoo-kwin -s
        exit 1
    fi
)

# End of commands

```

- Runtime registry/checkpoint (current session) and restorable `.conf`
  snapshot (reboot) have different purposes. `-r` launches **new** windows;
  `-x` must not erase the last-good snapshot. Persist only appropriate data,
  privately and atomically, with explicit reconciliation when needed.
- Unknown or mismatched UUIDs are **not** grounds for destructive fallback.
  Keep `-d` and `-x` scoped to positively registered, verified windows.

## Milestone workflow and review handoff

Use the numbered gates from `DEVELOPMENT_PLAN_V1.md` (e.g. 1.1, 1.2a, 1.3b)
and corresponding named task branches such as
`task/joetoo-kwin-step1.2a-openrc`. Start each branch from the latest
accepted baseline after maintainer feedback. Preserve POCs and human
integration changes. Work incrementally with non-destructive tests/mocks
before proposed native runs. Distinguish test evidence from estimates.

When a milestone is ready, provide a **complete diff**, validation results,
risks and remaining native tests. Then **explicitly request** the next required
authorization to commit, push and create/update the draft PR; do not merely
say nothing was committed and wait. No merge, deployment, protected-repository
write, or host administration is authorized by drafting in this workspace.

If a discovered fact changes the architecture, propose a focused update to
`ARCHITECTURE.md`, mark the decision as proposed until the maintainer agrees,
and include its effect on tests and later milestones in the review.

## Documentation scope and update policy

- `ARCHITECTURE.md` describes the intended product: accepted requirements,
  design contracts, invariants, acceptance criteria, and unresolved design
  questions. It is not a running development log. When appropriate/needed, present agent recommendations for changes (in the text of agent responses) to maintainer who will normally make those changes personlly.
- `DEVELOPMENT_PLAN_V1.md` preserves Version 1 development gates and history;
  it is not a distributed source file or an active task dispatcher.
- Project `README.md` records current project status, significant milestone
  outcomes, native validation summaries, and references to accepted decisions.
  Prefer links to PRs and detailed validation records over duplicated history.
- Parent `AGENTS.md` and `workspace/README.md` govern general collaboration
  and publication procedures. Do not restate them in project design documents.
- Discuss proposed architectural decisions with the maintainer before treating
  them as accepted or modifying architectural requirements. When useful,
  recommend exact replacement text and its location in the conversation.
- Documentation changes should be proportional to the substantive work.
  Do not update documentation routinely on each conversational turn. Prefer
  milestone handoffs, approved decisions, and material changes in verified
  behavior. Bundle relevant documentation edits with implementation changes
  when practical. Present these to maintainer either as text in agent responses or in draft diff/commit form, in accordance with "best efficient process" for disposition.
- Distinguish proposed decisions, accepted requirements, and observed test
  results. Historical notes and AI-generated commentary do not create new
  development instructions or authorize additional work.
- Do not turn a limited engineering task into a broad documentation cleanup
  unless the maintainer requests one.

