# 0.1.4 source release preparation — December 16, 2026 (EST)

## Accepted development and scope

The maintainer applied and independently verified the native compatibility
evidence delivery, signed and published
`dd6648d85084c6c9965dfa38ebc6df1424b1fe5b` on
`task/joetoo-kwin-v1-0.1.4-maintenance`. Development qualification is accepted;
the last official package remains 0.1.3-r1. See
[native-platform evidence](native-platform-compatibility-evidence-2026-12-16.md)
and [task status](README.md). No development regression/native test is
repeated for the release documentation increment.

## Curated inventory decision

Compare the 0.1.3 production acceptance baseline `74f4d4e` and `dd6648d`.
The curated MANIFEST grows from 56 to 57 entries by one diagnostic mapping:
`diagnostic|tools/dbus_tools|tools/joetoo-kwin-dbus-tools`. No previous entry
is removed. All changed corrective runtime files and configuration/documentation
inputs are selected. No new production module is omitted. Tests, archived
experiments, task evidence, development maintenance/staging tools, and agent
skills remain outside the curated source distribution.

The maintainer approved retaining all 57 mappings and default-off local USE
flag `debug-tools`. Include the utility source unconditionally; install
`/usr/bin/joetoo-kwin-dbus-tools` only with that flag. It prints example
commands, not D-Bus operations. The release README and user manual explain
the optional reference and the unchanged standalone query mechanism.

## Actual preliminary transfer plan (maintainer report)

On December 16 the maintainer ran the existing staging tool in `--plan` mode
from the clean development checkout at `dd6648d`. The upstream checkout
was at `f6d01ace` (master/origin/master); unrelated modified and untracked
files outside the joetoo-kwin destination were reported. Preserve them.
The tool reported build 1.0.28, successful repository and MANIFEST validation,
95 ingested manifest lines, 57 validated entries, 116 operations, 0 failures.
No actual transfer occurred.

| Result | Count |
| --- | ---: |
| WOULD UPDATE | 13 |
| WOULD CREATE | 1 |
| UNCHANGED | 43 |
| Total | 57 |

Updates: MANIFEST, ARCHITECTURE.md, joetoo-kwin, libexec/joetoo-kwind,
libexec/joetoo-kwin-plan-functions, libexec/joetoo-kwin-launch-functions,
libexec/joetoo_kwin_launch_resources.py, libexec/joetoo_kwin_vnc_launch.py,
conf.d/README_global_joetoo_kwind_conf.md, both launch templates,
docs/configuration-reference.md and docs/joetoo-kwin_user_manual.md.
Creation: tools/joetoo-kwin-dbus-tools.
The release README and LICENSES.package were unchanged in this preliminary
plan, but this documentation increment changes them; expect 15 updates,
one creation and 41 unchanged on an otherwise identical upstream checkout.
Re-run and inspect actual results rather than treating this forecast as proof.

## Incremental attribution and release documentation

The cloud review fetched the complete 57 selected source files pinned at
`dd6648d` and computed Git blob identities independently against the returned
committed blob identifiers. All have Joseph Brendler copyright and
GPL-3.0-or-later markers, apart from the two existing release metadata format
exceptions and native JSON metadata (whose KPlugin copyright/license fields
were inspected). The diagnostic utility carries 2025–2026 attribution. No
new exception or license identifier is indicated. Preserve the historical
53-file provenance finding in LICENSES.package; this is a scoped incremental
attribution review, not a renewed external provenance audit.

The release README identifies 0.1.4 and summarizes corrective maintenance,
qualification boundaries and intended optional packaging. The manual adds
a debugging reference: printed shell abbreviations, expanded equivalent
queries, result interpretation, authorization and private-output precautions.

### Diagnostic reference path discrepancy

Source inspection found the utility printing `kpath=/org/kde/KWin`, whereas
the existing manual documents `/KWin` and object discovery. The new manual
explicitly explains the distinction; the utility itself has not been edited
in this documentation candidate. Review/correct the printed example before
release if authorized; this is not a broker or compositor protocol defect.

## Remaining maintainer release gates

1. Review and publish this documentation candidate. Re-run the read-only
   staging plan from the accepted source checkpoint.
2. Run the staging tool's explicit apply, independent verify and release-check;
   resolve any unlisted upstream input without touching unrelated work.
3. Review actual curated source, tarup archive, licenses and package metadata.
   Publish the source and integrate the 0.1.4 ebuild with default-off local
   debug-tools flag; qualify both package image variants.
4. Verify installed BUILD/-V, native build records and runtime paths; complete
   installed native acceptance, then document final scope closure and archive.
   Fleet deployment, administrative closure and PR/merge remain maintainer
   decisions. No source transfer, archive publication, installation or
   installed 0.1.4 qualification is claimed here.

## Subsequent disposition

This preparation record preserves the earlier checkpoint and its then-open
gates. The maintainer corrected `/KWin`, signed/pushed `75ba2d1`, published
the source and ebuild, and accepted installed 0.1.4 on both backends.
See [final production release and installed acceptance](production-release-acceptance-evidence-2026-12-16.md).
