# V1 0.1.3 maintenance — active handoff (draft for maintainer review)

**Authorization:** Maintainer approved the bounded maintenance workflow on
2026-12-10, after V1 closure. This task is separate from archived Step 1.9;
Version 2 development is not opened. No release, merge, commit, push, host
administration or protected-repository write is authorized by this document.

**Baseline:** accepted 0.1.2 V1; published joetoo-ai main
`86d46d82a93bd19f9e7a3573ffd21dd3403e29da`. Proposed working branch
`task/joetoo-kwin-v1-0.1.3-maintenance` (maintainer creates it). See [scope,
checks and progression](README.md) and [native baseline evidence](production-scale-evidence-2026-12-10.md).

**Current result:** candidate patch generation, review and local headless
qualification are the next operator actions. The candidate preserves the
500 ms correlation default, original polling sleep budgets and existing
layout defaults. No new D-Bus methods, native protocol or ABI changes.

**Next actor:** maintainer, to run the complete-source preflight and inspect
all candidate edits. Then run project regressions and lint, qualify default
and explicit timing overrides and Plasma logout/shutdown/restart, and return
results for review. Follow the separate maintainer-operated PR/merge and
source/ebuild release gates. No V2 performance or geometry redesign.
