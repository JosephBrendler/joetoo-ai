# Step 1.9 — source release acceptance evidence (2026-12-06)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition: P1–P5 accepted; source release published; P6 production
Portage packaging remains open.** The maintainer performed all real repository
changes, transfers, signing, archive generation and verification. This record
consolidates the maintainer's reported results of December 5–6, 2026 (EST)
and the subsequent read-only GitHub ancestry check; it does not certify a
production installation or supersede the active [HANDOFF](HANDOFF.md).

## Accepted identities

| Item | Identity |
| --- | --- |
| Phase 1 runtime-integration merge | [PR #40](https://github.com/JosephBrendler/joetoo-ai/pull/40), `53671af1675e723115a87cb6270589e05001df1f` |
| Staging/AAR maintenance | `0445fa731cf471c150c93e945399f86ef791ebca` |
| Source provenance and licensing | `8d3a2fa81ba3c3f8d1b1d803092535f23eeddfc5` |
| Final development source checkpoint | [c718af5](https://github.com/JosephBrendler/joetoo-ai/commit/c718af5d5530167e389604cb527ec68dd5d514d2) |
| Published source and archive | [344fbe7d](https://github.com/JosephBrendler/joetoo-upstream/commit/344fbe7d0a721c6a651a98a1632d1769cd1ad9bf) |
| Release filename | `dev-util/joetoo-kwin-0.1.0.tbz2` |
| Final archive SHA-256 | `a2638067d3244da24709377ede6c4798fb69b78fde9d442d21a56556bf12dc87` |
| Prior unpublished fallback SHA-256 | `a6aa78ac3a14686089c9c71e3fcadccbba72408efeb155a5cfa6391a67ab36ea` |

The previous archive remains outside the upstream repository as a premature
fallback, not a second published release. The replacement retains version
0.1.0. The final source commit is the source identity, not the identity of a
subsequent documentation-only administrative commit.

## P1–P3B — provenance and documentation

- P1: source header corrections and direct announce–act–report staging
  maintenance accepted; see [staging evidence](step1.9-source-staging-aar-evidence-2026-12-05.md).
- P2: all 53 curated source files reviewed (50 conventional copyright/SPDX
  headings, three justified metadata exceptions). Maintainer-confirmed origin,
  bounded historical comparisons, and one applicable SPDX identifier,
  `GPL-3.0-or-later`, accepted at `8d3a2fa`. See the
  [provenance ledger](step1.9-source-provenance-audit-ledger.md) for scope and
  limits. No exhaustive proof of third-party/AI provenance is claimed.
- P3: relative source-release file destinations and numbered broker source
  references reviewed; external historical URLs were not individually tested.
- P3B: approved separation of distributed [architecture](../../ARCHITECTURE.md)
  and development-only [plan](../../DEVELOPMENT_PLAN_V1.md). Complete-source
  isolated preflight verified six baseline identities and modes, generated
  the patch, and applied it in a disposable nested fixture. The maintainer's
  actual nested application reported all six intended paths applied cleanly;
  candidate byte/mode verification passed, including 10 architecture relative
  link destinations and 53 unchanged curated destinations. Signed commit
  `c718af5` was pushed, with 447 insertions, 341 deletions, six files changed.
  No production code or configuration was changed by this documentation patch.

## P4 — final curated transfer

Maintainer-run `joetoo-kwin-stage-upstream-1.0.22`, after signed `c718af5`:

| Mode | Operations | Failed | Result |
| --- | ---: | ---: | --- |
| `--plan` | 108 | 0 | PASS; only `ARCHITECTURE.md` would update |
| `--apply` | 268 | 0 | PASS; architecture transferred and verified |
| `--verify` | 108 | 0 | PASS; bytes and modes match |
| `--release-check` | 112 | 0 | PASS; no unlisted files |
| Total | 596 | 0 | PASS |

The previous architecture was retained under the off-repository staging
backup `20261205-214143-gg9DRDWn`. The other 52 curated files were unchanged.
The development plan, task evidence, tools and tests are not curated sources.

## P5a–P5b — final archive generation and inspection

The maintainer moved the initial unpublished archive outside the repository
and invoked `tarup joetoo-kwin -mi` (tarup 1.0.22). With no existing matching
archive in `dev-util`, tarup derived version 0.1.0, staged the sources, added
root `LICENSE` and the single `LICENSES/GPL-3.0-or-later.txt` text, and created
`joetoo-kwin-0.1.0.tbz2` successfully. SPDX cache list version 3.29.0 was used;
GPL-3.0-or-later was validated. The staged listing reported 15 directories and
55 regular files: 53 curated files and two added license files. The archive
root is `joetoo-kwin/`, not `joetoo-kwin-0.1.0/`.

Final maintainer verification (December 5, 21:45 EST archive timestamp):

| Check | Observed result |
| --- | --- |
| Archive display size | 344K (`ls -lh`, rounded) |
| SHA-256 final and previous | Matched identities recorded above |
| `bzip2 -t` | PASS |
| `tar -djf` against source, excluding added license files/directories | PASS |
| Extracted root `LICENSE` compared to upstream root license | PASS |
| Extracted GPL-3.0-or-later text compared to upstream license text | PASS |
| Extract both archives and `diff -qr` | Only `joetoo-kwin/ARCHITECTURE.md` differs |

The maintainer explicitly accepted the replacement archive as ready for the
initial ebuild. Source-release acceptance does not imply installation or
runtime acceptance. No rebuild or source archive version bump is required
for this documentation-only administrative closure.

## P5c — signed upstream publication

The maintainer staged only joetoo-kwin source/release changes and created
`344fbe7d0a721c6a651a98a1632d1769cd1ad9bf` at 22:13 EST on December 5,
2026, message `joetoo-kwin-0.1.0.tbz2 - first published sources for joetoo-kwin`.
Git reported 52 changed files, 22,389 insertions and 3,057 deletions, including
the new tarball. `git log -1 --show-signature` and `git verify-commit HEAD`
reported a good EdDSA signature from the maintainer's dedicated Git signing
key; the sign-off trailer was present. Two unrelated issue trackers remained
untracked. The temporary signing-helper issue did not affect source contents.

Read-only GitHub comparison of the published commit to upstream `master`
subsequently returned `ahead=3`, `behind=0`, merge base equal to `344fbe7d`;
the three later commits changed only joetoolkit paths. This establishes
remote publication and no subsequent joetoo-kwin changes at the observed
remote head. The remote comparison is ancestry evidence, not an independent
re-download and hash of the archive. The checksum and local signature results
are from the maintainer's terminal transcript.

## P6 — remaining production acceptance

Use the accepted [packaging inventory/contract](step1.9-packaging-inventory-contract-REVISED-DRAFT.md)
(with the settled choices in §7 overriding historical illustrative drafts).
The maintainer creates `dev-util/joetoo-kwin/joetoo-kwin-0.1.0.ebuild`,
`metadata.xml` and the Portage-generated `Manifest` in `joetoo`. The published
archive is the source input; reuse `joetoo_license.eclass` and the existing
license-install helper. Separate native Wayland and optional default-on X11
builds, one common XCB helper, actual SDK and dependency-root CPV records,
source-only policy, dependency resolution, complete private runtime inventory,
configuration ownership and installed-image isolation still require Portage QA.
Then run maintainer-operated native installed-path Wayland/X11 smoke tests,
including SFTP restore intent, service lifecycle and upgrade/rebuild behavior.
No successful emerge, package image or production smoke result is claimed.
