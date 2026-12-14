# V1 0.1.4 maintenance — initial handoff

**Task ID / maintainer approval:** `task_v1_0.1.4`, opened by the maintainer
on 2026-12-14 (EST). Bounded V1 corrective maintenance; see [scope](SCOPE.md).
Step 1.9 and the 0.1.3 task remain archived. V2 is not opened.

**Baseline and branch:** accepted upstream 0.1.3; released Gentoo packaging
0.1.3-r1 (overlay `390fff43`). Opening patch targets joetoo-ai `main` at
`74f4d4e8a4b544d24c7fc619acf1d99022c148d4`, on proposed branch
`task/joetoo-kwin-v1-0.1.4-maintenance`. Verify actual local HEAD and branch
before work; no task commit or branch creation is claimed by this draft.
See [previous archived task](../archive/task_v1_0.1.3/README.md).

**Objective and boundaries:** correct M01 structured IPC capture and M03
fractional placement confirmation; investigate M02 diagnostics without
assuming a software defect. M04 multi-output architecture is deferred.
See [scope and acceptance](SCOPE.md), [architecture](../ARCHITECTURE.md),
[task status](README.md), [opening evidence](opening-evidence-2026-12-14.md)
and [V2 notes](version-2-multi-output-notes.md).

**Current authorized action:** prepare and review this documentation-only
opening patch, confined to this task directory. Candidate implementation
scope is described in SCOPE.md; exact code/test paths and any configuration
contract changes are to be identified from current source before edits.
No protected-repository writes, native session operations, publication,
merge or fleet rollout are authorized by this draft. Do not introduce V2
features or weaken identity, ownership, persistence or close safeguards.

**Latest result:** cloud collaborator inspected the committed baseline and
prior task records; maintainer reports production stability and reproducible
false-negative placement. No 0.1.4 code, tests, native qualification or
release exists yet. The opening patch is supplied for maintainer review.

**Next actor:** maintainer verifies and applies the opening patch on the
new task branch, reviews the full diff, and returns actual branch/commit
and any local feedback. Resume in a new cloud conversation using this
handoff; inspect focused source and prepare bounded corrective changes.
No local coding-agent dispatch is required merely to open the task.
