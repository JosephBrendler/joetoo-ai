# joetoo-build-tools step 1.1 — handoff

| Item | Value |
| --- | --- |
| Task | 1.1, import and repair |
| Approval | Opened by the maintainer, 2026-12-25 |
| Scope | [Development plan, step 1.1](../DEVELOPMENT_PLAN_V1.md) |
| Branch | `task/joetoo-build-tools-step1.1` |
| Base | `main`, containing step 1.0 commit `6c15964` |
| Allowed paths | `workspace/projects/joetoo-build-tools/` |

## Parts

| Part | Work | State |
| --- | --- | --- |
| 1.1a | [Import the baseline](IMPORT.md) | Awaiting maintainer commit |
| 1.1b | Repair `jb-mksys` | Next |
| 1.1c | Repair the `cb-` workflows | After 1.1b |
| 1.1d | Qualify and release | After 1.1c |

## Authorized actions

AI collaborators may read the imported source and the read-only upstream
repositories, run static checks and stubbed tests, and propose patches for
1.1b and 1.1c. The maintainer applies, commits, runs native tests, transfers
to upstream and releases.

## Stop and ask when

- A repair needs a change to `script_header_joetoo` or another package
- A repair would change a command name, documented option, installed path or
  board value
- The upstream package has changed since the import commit
- A test would need a real device, image, chroot or livecd

## Next actor

Maintainer: commit the import. Then an AI collaborator prepares the 1.1b
patch.
