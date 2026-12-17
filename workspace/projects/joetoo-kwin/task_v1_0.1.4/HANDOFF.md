# V1 0.1.4 maintenance — active handoff

**Task/authority:** bounded corrective maintenance opened December 14, 2026
(EST); M05 and maintenance runtime re-tooling approved December 15. On
December 16 the maintainer accepted runtime switching, tool/test retirement,
source-readability work, the OpenRC helper retirement and skill consolidation.
See [scope](SCOPE.md); Step 1.9 and 0.1.3 are archived; V2/M04 is deferred.

**Baseline and branch:** accepted release 0.1.3, packaging 0.1.3-r1.
`task/joetoo-kwin-v1-0.1.4-maintenance`; signed/published source retirement
`70f02f0a09576ba9409a271bab552a5541475b05`, followed by skill checkpoint
`4e3d1cbcae988c7ddbd8d6aa5141d08d492beca7` and evidence checkpoint
`11faea404e7205fbe527ac17d7134d16ad9a35d8`. M01–M03/M05 accepted on gmki91;
final active source regression 1174 Python/134 JS PASS. Native development
migration and return to production preserved all 57 managed associations.
See [task status](README.md) and [runtime evidence](maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md).

**Current candidate/next actor:** bounded 100%-scale Wayland/XWayland
(gmki91) and native X11 (nuthuvia) development checks passed at `11faea4`;
[native platform compatibility evidence](native-platform-compatibility-evidence-2026-12-16.md) records outcomes and limits.
Maintainer reviews and accepts this documentation and final development
source qualification; then cloud collaborator and maintainer review the
curated MANIFEST and source-transfer plan. No additional development platform
testing is indicated. The last observed runtimes on both hosts were checkout
development over installed 0.1.3-r1; restore production when appropriate using
[the accepted maintenance tools](../tools/README.md), preserving managed
clients. No restart is needed for this documentation-only change.

**Remaining gates:** final development source acceptance; curated MANIFEST review,
source transfer, tarball and ebuild integration; optional `debug-tools`
packaging disposition and enabled/disabled image checks; installed 0.1.4
native acceptance; administrative closure/archive and PR/merge. No 0.1.4
release or fleet rollout claimed. Maintainer alone signs/pushes, operates
native transitions, integrates protected repositories and accepts publication.
The independent joetoo-aar project is not part of this maintenance task.
