# V1 0.1.3 maintenance — archived pre-merge handoff

**Status:** Development qualification and administrative evidence review complete;
archived at the maintainer's request before PR/merge. This is a historical
handoff and release checklist reference, not an active development dispatcher.
Merge, official source/ebuild release and installed 0.1.3 acceptance remain pending.

**Authorization:** Maintainer approved the bounded maintenance workflow on
2026-12-10, after V1 closure. This task is separate from archived Step 1.9;
Version 2 development is not opened. No release, merge, commit, push, host
administration or protected-repository write is authorized by this document.

**Baseline and branch:** accepted 0.1.2 V1; published joetoo-ai main at task
start `86d46d82a93bd19f9e7a3573ffd21dd3403e29da`. Maintenance branch
`task/joetoo-kwin-v1-0.1.3-maintenance`; qualified executable source and tests
at `15f63cfcc717a3bc36f1c6ca7c677af338cdd5e4` (signed, pushed). The administrative
closure was signed and pushed at `98ae2fd782e2d6708ffc1f7cf6429a02afd2794c`;
its complete-source preflight and post-application checks passed, with
587 exact paths, executable source unchanged, and all 12 focused tests passing. See [scope, status and release checklist](README.md),
[architecture](../../ARCHITECTURE.md) and [development plan](../../DEVELOPMENT_PLAN_V1.md).

**Current result:** implementation and development qualification complete:
1270 Python and 180 JS tests, production-scale Wayland, native X11, corrected
SDL sizing and cross-version recovery. See [source evidence](implementation-acceptance-evidence-2026-12-11.md)
and [native evidence](native-qualification-evidence-2026-12-11.md) for exact
results and limitations. No further executable changes or pre-merge native
experiments indicated. 0.1.2 remains the accepted installed release.

**Next actor:** maintainer, to review, verify, sign/commit/push the archive
transition, then process PR/merge. Record actual
merge identity when known. Thereafter perform human-operated official source
transfer/parity/release checks and tarup, ebuild integration and installed
0.1.3 acceptance per the [release checklist](README.md#remaining-release-gates).
Return actual source/ebuild commits and installed test evidence before release
acceptance or fleet rollout. No new scope, V2 work or protected-repository
agent writes authorized. Do not mark merge or production release complete
until the maintainer supplies the corresponding evidence.
