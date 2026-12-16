# V1 0.1.4 maintenance — active handoff

**Task/authority:** bounded corrective maintenance opened December 14, 2026
(EST); M05 and maintenance runtime re-tooling approved December 15. The
maintainer approved replacement tools and review of old tool dispositions.
On December 16 the maintainer approved archival of all eleven experimental
RDP/SDL tools and obsolete tests, retaining current production coverage.
See [scope](SCOPE.md); Step 1.9 and 0.1.3 are archived; V2/M04 is deferred.

**Baseline and branch:** accepted production 0.1.3, packaging 0.1.3-r1.
`task/joetoo-kwin-v1-0.1.4-maintenance`; published signed corrective
acceptance `dcefbab02711eef32a1d1dd9f92a16b75388833f`. gmki91 M01–M03/M05
accepted, 1310 Python/180 JS PASS, 57 present managed windows and 67
successful requests. See [task status](README.md), [native evidence](native-corrective-acceptance-evidence-2026-12-15.md)
and [M05 evidence](m05-resource-advisory-evidence-2026-12-15.md).

**Current candidate/next actor:** maintainer preflights and reviews the
tool/test retirement delivery against signed source checkpoint
`9bf5c70386ae5cdbb64eba91a4c490866afce73d` (T01). Native maintenance
migration and production switch passed on gmki91; installed 0.1.3-r1
broker serves all 57 previously managed windows. No live operation is
needed for archival. See [evidence and disposition](maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md)
and [current tools](../tools/README.md). Verify full isolated candidate,
review patch, apply and verify before maintainer acceptance/publication.

**Remaining gates:** accept retirement and revised regression baseline;
stabilize retained OpenRC setup tool and consider the general archive
inventory helper; consolidate evidence and deferred skill guidance; conduct
integer-scale Wayland/XWayland and native X11 checks. Prepare final
source-transfer inventory before official source/ebuild integration, including
optional `debug-tools` packaging decision, both installed variants and
installed native acceptance. No 0.1.4 release or fleet rollout claimed.
Maintainer alone signs/pushes, performs protected repository changes,
operational transition, publication and final acceptance.
