# V1 0.1.4 maintenance — closed archival handoff

**Task/authority:** bounded corrective maintenance opened December 14, 2026
(EST); M05 and maintenance runtime re-tooling approved December 15. On
December 16 the maintainer accepted runtime switching, tool/test retirement,
source-readability work, the OpenRC helper retirement and skill consolidation,
development native compatibility and final release/installed acceptance.
The maintainer explicitly requested archival and closure of V1/0.1.4.
See [scope](SCOPE.md), [task status](README.md) and
[architecture](../../ARCHITECTURE.md). No active engineering dispatch remains.

**Baseline and branch:** `task/joetoo-kwin-v1-0.1.4-maintenance`, signed/published
development release input `75ba2d19de063c0926b1b01cb247bd3b5d260417`.
Official source `b8b077fb4fdfafb45fa6193932a417c065f27cf0`, overlay
`3cc1736c051b1ee5157004d70d03feb60ef2bbb1`; 0.1.4 is the current accepted
deployed version. Original Step 1.9 and 0.1.3 remain archived.

**Final result:** M01–M03/M05 accepted; final active regression 1174 Python/
134 JS PASS. Curated 57 inputs plus two license files verified in archive.
Installed Wayland gmki91 preserved all 57 managed windows, verified fractional
moves and temporary launch/close; installed native X11 nuthuvia verified exact
moves and Konsole/SDL RDP launch/close with no retained reservations.
Both flag variants passed; recovery ready and observations synchronized.
See [production release and installed acceptance](production-release-acceptance-evidence-2026-12-16.md).

**Next actor/action:** maintainer reviews the closure-only patch, runs the
four delivery phases, signs and pushes the closure commit, then reviews and
approves [PR #45](https://github.com/JosephBrendler/joetoo-ai/pull/45) for merge of
`task/joetoo-kwin-v1-0.1.4-maintenance` into `main`. PR #45 is the
maintainer-designated administrative closure PR; open or update it as needed.
No completed approval, merge or closure commit is claimed by this record.
No native restart, rebuild, source/overlay republish, or additional
functional qualification is required for this documentation archival.
The published archive/ebuild remain unchanged.

**Stop boundary:** V1 is closed; V2/M04 is not opened. Fleet rollout, any
new corrective task, Python 3.15 support and future diagnostic presentation
changes require separate maintainer disposition. The independent joetoo-aar
project remains outside scope.
