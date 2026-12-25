# AI collaborator instructions — joetoo-build-tools project

Applies within `workspace/projects/joetoo-build-tools/` in `joetoo-ai`.
Repository-root and workspace `AGENTS.md` files govern first, along with the
role supplement that matches your environment
([cloud](../../CLOUD_AGENTS.md) or [local](../../LOCAL_AGENTS.md)).
This file adds only what is specific to this project.

## Read first

1. [README.md](README.md) for current status and the next actor.
2. [ARCHITECTURE.md](ARCHITECTURE.md) for the design. Check whether each item
   is marked **accepted**, **proposed** or **open**.
3. [DEVELOPMENT_PLAN_V1.md](DEVELOPMENT_PLAN_V1.md) for the scope, exclusions
   and acceptance criteria of the current step.
4. [STAKEHOLDERS.md](STAKEHOLDERS.md) before changing a board name, board
   file field, installed path, command name or eclass interface.

## Boundaries

- `joetoo-upstream` and `joetoo` are read-only references. Both allow advisory
  AI assistance only. The maintainer performs every transfer, release and
  ebuild change there.
- No upstream source is in this directory until step 1.1 imports it. Before
  then, read it in `joetoo-upstream` and name the commit you read.
- Do not run any `cb-*`, `jb-*`, `finalize-chroot-*` or `qemu-image-*` script.
  They partition devices, mount images, run Portage and enter chroots. Static
  checks and tests against stubs or disposable directories are allowed.
  Native runs belong to the maintainer.
- Custom content collected from live systems can hold SSH keys, VPN keys,
  certificates and Wi-Fi credentials. Never import it, quote it or add it to
  a test fixture. This repository is public.

## Project invariants

- Keep the `jb-` and `cb-` command names and their documented options unless
  the maintainer approves a change.
- Shared code must work in all three places it runs: development workstation,
  livecd and target chroot. A change tested in only one is not finished.
- A livecd has no joetoo packages. Nothing the `jb-` tools need at startup may
  depend on Portage having installed it.
- Keep joetoo's announce-act-report style, pseudo-booleans and naming rules.
  Use existing `script_header_joetoo` functions before adding new ones, and
  report a missing one instead of copying header code into this project.
- Keep message conversion separate from behavior changes. Do not mix both in
  one patch unless the function is being replaced.
- Board facts have one source, the `.bsp` file, from step 1.4 onward. Do not
  add another board table.

## Workflow

Use the step numbers in the development plan and a matching branch, such as
`task/joetoo-build-tools-step1.1`. Deliver changes with the
`joetoo-patch-delivery` skill. If a finding changes the design, propose exact
replacement text for `ARCHITECTURE.md` and wait for the maintainer to accept
it. Finishing one step does not authorize the next.
