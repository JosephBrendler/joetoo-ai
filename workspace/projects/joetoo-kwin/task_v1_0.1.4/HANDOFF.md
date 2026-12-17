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

**Current candidate/next actor:** native-platform compatibility acceptance
signed/published at `dd6648d`; final corrective development accepted. Curated
MANIFEST (57 entries) and default-off `debug-tools` disposition approved.
Read-only transfer plan passed at that source checkpoint; see
[release preparation evidence](source-release-preparation-evidence-2026-12-16.md).
Maintainer reviews, accepts and publishes the release documentation candidate
then dispositions the diagnostic example path discrepancy recorded in evidence,
repeats the plan, performs curated transfer and verifies parity and
pre-tarup checks. Preserve unrelated upstream changes; no additional
development platform testing is indicated. Last observed runtimes were
checkout development over installed 0.1.3-r1; restore/select production when
appropriate using [the accepted maintenance tools](../tools/README.md),
preserving managed clients. No restart required for documentation.

**Remaining gates:** maintainer acceptance/publication of release preparation,
updated plan, source transfer/parity/release checks, tarball and ebuild
integration, `debug-tools` enabled/disabled image checks, installed 0.1.4
native acceptance, administrative closure/archive and PR/merge. No 0.1.4
release or fleet rollout claimed. Maintainer alone signs/pushes, operates
native transitions, integrates protected repositories and accepts publication.
The independent joetoo-aar project is not part of this maintenance task.
