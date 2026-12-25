# joetoo-build-tools

Development workspace for repairing, then merging, two joetoo packages:

| Current package | Runs on | Purpose |
| --- | --- | --- |
| `dev-build/joetoobuild-tools` (`jb-*`) | A machine booted from a Gentoo livecd or liveusb | Install a customized joetoo system on that same machine |
| `dev-sbc/crossbuild-tools` (`cb-*`) | A Gentoo development workstation | Create, update and deploy image files for another machine, usually of a different architecture |

The merged package keeps both sets of commands and gives them one shared
function library. The project also moves board facts into one `.bsp` file per
board and moves repeated ebuild code into eclasses.

## Status

| Item | State |
| --- | --- |
| Direction: repair first, then merge | Accepted by the maintainer, 2026-12-24 |
| Current step | 1.1a, import the upstream baseline |
| Next step | 1.1b, repair `jb-mksys` |
| Next actor | See the [step 1.1 handoff](task_step1.1/HANDOFF.md) |
| Upstream source in this directory | `joetoobuild-tools/` and `crossbuild-tools/`, imported from `a17b932`. See the [import record](task_step1.1/IMPORT.md). |

Upstream was reviewed at `joetoo-upstream` `a17b932` and `joetoo` `184f987`.
The review read source only. Nothing was run.

## Documents

| File | Contents |
| --- | --- |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Draft design, with each decision marked accepted, proposed or open |
| [DEVELOPMENT_PLAN_V1.md](DEVELOPMENT_PLAN_V1.md) | Ordered steps, with scope and acceptance criteria for each |
| [STAKEHOLDERS.md](STAKEHOLDERS.md) | Other joetoo packages affected, and what each would need to change |
| [AGENTS.md](AGENTS.md) | Rules for AI collaborators in this project |
| [Source review](evidence/source-review-2026-12-24.md) | Findings that the plan is based on, with file locations |

## Related packages that stay separate

- `dev-sbc/qemu-tools` uses finished images. It adopts board files in step 1.7.
- `dev-sbc/collect-system-files` and `dev-sbc/collect-layout-data` run on
  existing machines and gather content or layout data for the build tools.
