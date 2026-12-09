# Step 1.9 — final source-provenance review, 2026-12-05

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

## Scope, status and conclusion

**Bounded review and licensing-reconciliation candidate for maintainer
acceptance (P2A–P2E).** No identified third-party implementation material
requires a further attribution or license change on the evidence examined.
This is a source-release decision supported by the maintainer's authorship
statement, a full curated-file attribution/marker inventory, existing
engineering records and targeted comparisons. It is not a forensic
line-by-line match of every source against every external repository, an
exhaustive independent history audit, or a legal assurance about AI output.
P2F (maintainer acceptance), P3 (release-relative link review), final transfer,
archive inspection and production packaging remain distinct gates.

Baseline: [`f5f043d7245a6d143a2b192ec02dad960fed19e6`](https://github.com/JosephBrendler/joetoo-ai/commit/f5f043d7245a6d143a2b192ec02dad960fed19e6),
branch `task/joetoo-kwin-step1.9-source-release`. The earlier signed
[`0445fa731cf471c150c93e945399f86ef791ebca`](https://github.com/JosephBrendler/joetoo-ai/commit/0445fa731cf471c150c93e945399f86ef791ebca)
accepted staging-tool AAR maintenance and evidence and corrected the architecture,
resident JS and CMake copyright/SPDX headers. `f5f043d` adds the fourth missing
heading to `native/managed-close/README.md` and a development-only skill
copyright heading. Neither checkpoint changes executable code for this audit.
No protected repository was modified by the reviewer.

## P2A/P2B — inventory and attribution

All 53 MANIFEST source files were retrieved at the exact pinned checkpoint.
For each file, the reviewer independently recomputed its Git SHA-1 blob ID
from complete retrieved text (including the Git blob header and UTF-8 bytes)
and matched the connector-reported ID. All 53 matched. The first 12 lines of
each file were checked for actual copyright/SPDX declarations; complete text
was searched for copyright, other license/attribution markers and phrases
indicating adaptation, copying, borrowing, porting or derivation. The few
ordinary matches in design text, metadata and comments were inspected in
context. This is a marker-based content review, not an independent manual
reading of every line of every implementation. No additional copyright holder
or conflicting license declaration was identified by that screen.

50 entries have conventional source copyright and SPDX declarations; all name
Joseph Brendler and GPL-3.0-or-later. The remaining three are documented
format exceptions: two copyright-bearing release-control files and JSON plugin
metadata, which carries `KPlugin.Copyright` and `KPlugin.License` instead of
comments. All four previously missing headings are now present. No exception
is added to evade a missing attribution. The years already declared by the
maintainer (2025–2026 or 2026) are retained.

The authoritative selection remains `../MANIFEST`. The table below is a
snapshot of the reviewed bytes, not a second input manifest. Source and
upstream paths are identical except `release/README.md` → `README.md`.
All rows share the maintainer-confirmed project-origin disposition and the
GPL-3.0-or-later release license; the table identifies the attribution format
and component context, not an unsupported per-file determination of the
extent of AI assistance.

## P2C — origin and development history

On 2026-12-05 the maintainer stated after reviewing MANIFEST that all listed
files originated in joetoo-kwin, none existed before this project, and the
eselect module is a new implementation, not a copied or directly derived work
of another copyright holder. This supersedes the earlier tentative assumption
that curated files might have originated in earlier joetoo projects. Ordinary
use of external libraries, documented interfaces, protocols and idioms is
not equivalent to incorporation of their implementations. AI assistance was
used in the project; the selector explicitly discloses it. There is no
claim that every other file separately discloses AI assistance, or that
human/AI contribution percentages can be reconstructed.

Supporting project records: [closed source-readability ledger](step1.9-comment-readability-audit-ledger.md),
[native build acceptance](step1.9-native-build-acceptance-evidence-2026-12-04.md),
[R1–R5 runtime acceptance](step1.9-R1-R5-runtime-acceptance-evidence-2026-12-04.md),
and [BI final acceptance](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md).
These establish the documented progression of the project components; their
engineering acceptance is not itself a license-provenance audit. The current
`joetoo_python.py` docstring explicitly identifies its origin within
joetoo-kwin. The maintainer supplied the complete CMake `git log --follow -p`
transcript: initial 33-line file `49dae01728d0534d49ce000e347ffa6ecaff8239`
(2026-11-16), explanatory-comment expansion `3d6106a8b751617bb8a1c88ab43e149a64ddbec7`
(2026-12-03), and native build policy integration
`34f353ee891f7e14330fee1245ba0f93bd03911b` (2026-12-04). Those diffs are
consistent with the project-specific build and SDK identity design; no
separate copied build implementation was identified. Its heading matches the
associated native C++ files. The remote connector does not expose a pathwise
Git history walk; a complete independent historical diff review for all 53
files was not performed. The maintainer's origin statement is the primary
history evidence; no contrary evidence was identified in the records examined.
The supplied local preflight also prints each file's first visible introduction
and observed commit-author names from the pinned local Git history for review.
Those names are not proof of underlying authorship or AI training provenance.

## P2D — targeted external comparison

The reviewer examined complete-file attribution and source-origin markers for
all entries, selected implementation passages and representative references
below. The earlier 2026-11-20 provisional review recorded a comparison of the
selector with published Gentoo examples and the earlier joetoolkit selector;
no substantial copied implementation was found. That earlier finding is
retained as historical evidence, not represented as a new exhaustive search.

- **eselect:** inspected the complete project selector. The
  [Gentoo eselect developer guide](https://emirror.d0a.io/wiki/wiki.gentoo.org/wiki/Project_Eselect/Developer_guide.html)
  describes the standard action/description names, numbered-list output and
  highlighted-selection loop. The short indexed loop applying `highlight_marker`
  in `do_list` closely follows the documented interface idiom. This ordinary
  framework-use pattern is acknowledged, not hidden. The module's project
  directory validation, owner/mode rules, locking, safe symlink exchange,
  verification and preservation policy are distinct from the guide's simple
  kernel-symlink example. No substantial external implementation sequence
  requiring an additional notice was identified in the comparison. The
  existing selector header acknowledges Gentoo's interface and AI assistance.
- **Resident JS:** inspected the bridge header, result/geometry/placement
  routines and function inventory. The [KWin scripting API](https://develop.kde.org/docs/plasma/kwin/api/)
  and [tutorial](https://develop.kde.org/docs/plasma/kwin/) explain the workspace
  object, signals, D-Bus calls and shortcut registration. The
  [kdotool project description](https://github.com/jinliu/kdotool) describes
  generated per-invocation scripts and KWin UUID use. In contrast, the project
  resident uses its own broker service, bounded callbacks, exact registered
  identities and placement verification. Shared API names and UUID concepts
  are not evidence of copied implementation. This was an architecture/API
  comparison with selected passages, not a complete kdotool code diff.
- **Native effect, build and JSON:** inspected the CMake history and current
  file, effect includes and constructor passages, metadata and channel helper.
  [KWin effect developer documentation](https://api.kde.org/kwin-effects.html)
  describes deriving an effect class, registering a plugin factory, use of
  plugin metadata and window interfaces. The project's broker-owned close
  transaction, service-owner tracking, native helper and per-variant SDK/CPV
  records are project-specific. Shared factory/metadata structures are normal
  interface requirements; the CMake implementation differs from the guide's
  example plugin-install macro. No substantial copied sequence was identified
  in the inspected passages.
- **XCB close helper:** inspected the actual post-authentication close path
  and compared with [ICCCM](https://xorg.freedesktop.org/releases/current/doc/xorg-docs/icccm/icccm.html)
  and [i3 4.22 x_window_kill](https://sources.debian.org/src/i3-wm/4.22-2/src/x.c/)
  (function around lines 1875–1905). Both populate the prescribed X11
  ClientMessage fields for WM_DELETE_WINDOW. These few protocol fields and
  the event-send call are ordinary protocol implementation patterns. i3's
  hard-kill fallback and allocation/send flow differ from joetoo-kwin's
  authenticated fence, exact-window check, deadline, graceful-only dispatch
  and cleanup. The observed similarity does not establish substantial copied
  implementation. The external code was not incorporated into this patch.
- **Credentialed channel:** inspected the complete `receiveOwnedPacket`
  implementation. The [Linux unix(7) reference](https://man7.org/linux/man-pages/man7/unix.7.html)
  documents SO_PASSCRED, SCM_CREDENTIALS and the ucred structure. Use of these
  names, ancillary-message macros and the prescribed payload structure is
  ordinary use of a system API. The project's exact-length/nontruncation and
  expected PID/UID check belongs to its own packet contract.
- **Other Python/Bash/config/docs:** inspected attribution markers throughout
  the full files, selected broker/RDP/VNC function inventories, the complete
  exact-integer utility and prior engineering records. The files and their
  component roles are listed below. The maintained project-specific names,
  protocol and configuration align with the declared origin. External libraries
  and tools are dependencies, not thereby vendored code. No further attribution
  trigger was found by the screen. Independent side-by-side comparisons for
  every module or prose passage were not performed.
- Targeted quoted web searches included `Registered SDL viewer identity
  unavailable`, `RDP watchdog must be shorter than registration timeout`,
  and `Existing configuration is not a valid selector-managed config symlink`.
  Returned results did not surface matching external implementations for
  those distinctive phrases. This is a limited search-engine observation;
  indexed results do not exhaust public or private source code.

**Finding:** no evidence of substantial externally copied implementation
material requiring additional attribution or licensing was identified within
this scope. The identified common patterns are transparently documented
above. The review cannot reconstruct the training ancestry or all historical
outputs of ChatGPT/Codex CLI, does not independently certify every AI
contribution, and provides no legal warranty of non-infringement. No specific
infringement has been identified. The maintainer's own project-origin
statement is not in dispute. A new concrete finding would warrant a targeted
reassessment; absence of an absolute guarantee is not a known defect.

## Per-file record (P2A–P2D)

| # | Reviewed source | Baseline Git blob SHA-1 | Attribution | Context/disposition |
| ---: | --- | --- | --- | --- |
| 1 | `MANIFEST` | `5b33d935830519892e31cd39ef64f3310269bec1` | Copyright + SPDX | Curated selection metadata |
| 2 | `ARCHITECTURE.md` | `d8c42dc5b7175a8fb5e5c9b14d71397654b7a554` | Copyright + SPDX | Project design; heading corrected at 0445fa7 |
| 3 | `COPYRIGHT.exceptions` | `3ef3b8803101acdc3ae068942fae1d80d32f1368` | Control exception | Release-control metadata; exception retained |
| 4 | `LICENSES.package` | `5840aa936d6587fbe715c43d7bbf86be4b718104` | Control exception | Release-control metadata; final declaration replaces provisional text |
| 5 | `joetoo-kwin` | `7dcd9e2a95e3f0a7fccce87047b06642a26fd8da` | Copyright + SPDX | Project CLI; joetoo header and broker interfaces |
| 6 | `joetoo-kwin-resident.js` | `e2c4c08d14d9f59955d5ac71629fa6f0f8633cfa` | Copyright + SPDX | Resident bridge; KWin API comparison; heading corrected at 0445fa7 |
| 7 | `libexec/joetoo-kwin-plan-functions` | `64b12226641fba8a575608bca1b5edf24b9831e6` | Copyright + SPDX | Project planner and geometry |
| 8 | `libexec/joetoo-kwin-launch-functions` | `cbe96bec16e1b4629e2110c447e57103ea3bab91` | Copyright + SPDX | Project launch orchestration |
| 9 | `libexec/joetoo-kwin-session.bashrc` | `d184a2638e8ac71798f6fe3060c73fc74868252e` | Copyright + SPDX | Project interactive session lifecycle |
| 10 | `libexec/joetoo-kwin-exposure.py` | `30e7868357c33fa7a69d189d4c66f8f7e82491a0` | Copyright + SPDX | Project exposure calculations |
| 11 | `libexec/joetoo-kwind` | `cbe7406c15d7e431efa10fad3981f4b5cf3c901d` | Copyright + SPDX | Project D-Bus broker; registration/identity protocol |
| 12 | `libexec/joetoo_kwin_launch_resources.py` | `e3ba8a9cc97266e6291def5fe03967570929a4e8` | Copyright + SPDX | Project launch-resource and desktop policy |
| 13 | `libexec/joetoo_python.py` | `cd193347fbd5ce8fee11fe1ecf5af973e637335f` | Copyright + SPDX | Project-origin utility; exact integer predicate |
| 14 | `libexec/joetoo_kwin_registry.py` | `ed92d7c897e1f3fcb24c5fd8241d9e72ff23bf30` | Copyright + SPDX | Project managed registry |
| 15 | `libexec/joetoo_kwin_readonly.py` | `7d7df9755457c19e4e593adaa19e2cb9dd71a740` | Copyright + SPDX | Project read-only query validation |
| 16 | `libexec/joetoo_kwin_managed_close.py` | `22174c3d89adddfc99b02bede52e43ee65b8bde2` | Copyright + SPDX | Project close transaction and broker policy |
| 17 | `libexec/joetoo_kwin_build_info.py` | `c8cb0f3a74f596dc39d33e3f5e0f82037929f242` | Copyright + SPDX | Project SDK/package provenance checker |
| 18 | `libexec/joetoo_kwin_recovery.py` | `b2dcab07d291f6a1b29090670aff976442a58ca4` | Copyright + SPDX | Project recovery state |
| 19 | `libexec/joetoo_kwin_persistence.py` | `d9565a2071f92bc9e589939f18b5c302a9d3e4ab` | Copyright + SPDX | Project private persistence and snapshots |
| 20 | `libexec/joetoo_kwin_rdp_launch.py` | `cecc6dbfbda3f065d6d676c1edf63b748309fdac` | Copyright + SPDX | Project RDP process/registration/identity supervision |
| 21 | `libexec/joetoo_kwin_rdp_target.py` | `2104d671bbf2c1814a381a662fd0249b4551698a` | Copyright + SPDX | Project RDP target validation |
| 22 | `libexec/joetoo_kwin_vnc_launch.py` | `7621d3a1393f8dc1a7ec8a01f691b18bc2f98d37` | Copyright + SPDX | Project managed VNC/SSH lifecycle |
| 23 | `libexec/joetoo_kwin_vnc_target.py` | `18a06418ac902f8ef3bb3cf1fd533fda6c54bb66` | Copyright + SPDX | Project VNC target validation |
| 24 | `libexec/joetoo_kwin_vnc_identity.py` | `f6975749839bc0e2a2fdac267c6b3ff3d7ad8f02` | Copyright + SPDX | Project native observer; external XCB interfaces |
| 25 | `libexec/joetoo_kwin_sftp_target.py` | `cacf840d9d990fb2006a7955cf8756f89ad2a0f6` | Copyright + SPDX | Project SFTP target validation |
| 26 | `libexec/joetoo_kwin_sftp_advisory.py` | `cd66dbe01c255c166e8adb47792b25a7f071fdcf` | Copyright + SPDX | Project SFTP advisory checks |
| 27 | `libexec/joetoo_kwin_sftp_capability.py` | `fb05b6cf73b76102da5231df3951877f3901f7e6` | Copyright + SPDX | Project KIO capability checks |
| 28 | `conf.d/joetoo-kwind` | `1b9a37b22a95bf426dac510c981233e35177a862` | Copyright + SPDX | Project global service configuration |
| 29 | `conf.d/README_global_joetoo_kwind_conf.md` | `051a65f24234fa4d1ddb694f1934236d05d1ffee` | Copyright + SPDX | Project configuration guide |
| 30 | `user-conf.d/joetoo-kwind` | `5190a0a17c4e5ff66701e5d8997336911f85dbee` | Copyright + SPDX | Project administrator service override |
| 31 | `user-conf.d/README_system_user_joetoo_kwind_conf.md` | `ac8aa03060be8d36943cc8b793da3a040a817efb` | Copyright + SPDX | Project configuration guide |
| 32 | `account-conf.d/joetoo-kwind` | `e5663ad96073a204fb66733d458ddf22f8d34a13` | Copyright + SPDX | Project account service override example |
| 33 | `account-conf.d/README_account_joetoo_kwind_conf.md` | `b252ca448248a8e3557791f7e7bd62c7583f9417` | Copyright + SPDX | Project configuration guide |
| 34 | `user-init.d/joetoo-kwind` | `556cde394546b6263281d0819d9820a6c9c63ec9` | Copyright + SPDX | Project service wrapper; OpenRC interface |
| 35 | `config-examples/system/defaults.conf` | `88f9a0900cba83fb7a27ba9703d7298553383e67` | Copyright + SPDX | Project system defaults example |
| 36 | `config-examples/system/README_system_defaults_conf.md` | `e103615a6eb1a302ae9d6061e980d79235b4fb76` | Copyright + SPDX | Project configuration guide |
| 37 | `config-examples/user/defaults.conf` | `efd8578c92865fc9190349a78b298d04b7ed64a5` | Copyright + SPDX | Project user defaults example |
| 38 | `config-examples/user/README_user_defaults_conf.md` | `34e0f3031d6944fad24d62182ed64497d774bd97` | Copyright + SPDX | Project configuration guide |
| 39 | `joetoo-kwin-per-run-template.conf` | `56ff068ecae08d1a9658647cbcb6a2cc85a0aa31` | Copyright + SPDX | Project short launch recipe template |
| 40 | `joetoo-kwin-template.conf` | `1e50d50339eff803078cc1b50b3afbbc44dde6fa` | Copyright + SPDX | Project annotated launch recipe template |
| 41 | `README_joetoo_kwin_launch_conf.md` | `72f10e18fa8ad2b3f6e203dd5bd1d7eefaae4d29` | Copyright + SPDX | Project configuration guide |
| 42 | `README_joetoo_kwin_templates_conf.md` | `c74220ba24ecc83c0e02ec66608e8306a0fc91dd` | Copyright + SPDX | Project configuration guide |
| 43 | `eselect/joetoo-kwin.eselect` | `d1d79a05d4f8c075f26a1025bf78c876d66a35c9` | Copyright + SPDX | New selector; Gentoo interface; explicit AI disclosure; targeted comparison |
| 44 | `eselect/README_eselect_configs_conf.md` | `f7e842256c2e4d572f90490ec054b48c570aedae` | Copyright + SPDX | Project selector guide |
| 45 | `docs/configuration-reference.md` | `651d47cade1cc3d2148f4280cbb509335ab7fccf` | Copyright + SPDX | Project configuration reference |
| 46 | `docs/joetoo-kwin_user_manual.md` | `27284d5e3874c355eaa21152a1dbffd69da79116` | Copyright + SPDX | Project operator manual |
| 47 | `native/managed-close/CMakeLists.txt` | `7c6c5e2a52d3845f0ea12e4accf24586e0bba30b` | Copyright + SPDX | Project build rules; introduction/diffs reviewed; heading corrected at 0445fa7 |
| 48 | `native/managed-close/README.md` | `95a5164efe7dba5c16a3851610b6f2c0fc8ffd62` | Copyright + SPDX | Project native documentation; heading corrected at f5f043d |
| 49 | `native/managed-close/adapter.cpp` | `ea86fdddad1a501e0bb2095ff8fecf94e424b6dd` | Copyright + SPDX | Project native effect; KWin/Qt APIs; targeted comparison |
| 50 | `native/managed-close/x11.cpp` | `8810d5cc0b8da415bfa2f5858c5a8953c78a1b08` | Copyright + SPDX | Project helper; ICCCM/XCB protocol comparison |
| 51 | `native/managed-close/channel.h` | `48cc52a48c7234706e4a1884784abc0635fbcd43` | Copyright + SPDX | Project authenticated packet helper; Linux ancillary API comparison |
| 52 | `native/managed-close/metadata.json` | `ada3a5a36ddc9110e1275e33c0d3cf3c930fa802` | JSON exception | Project plugin metadata; KPlugin Copyright and License fields |
| 53 | `release/README.md` | `d3572999f382dc7c236c63818b7b5d4755884413` | Copyright + SPDX | Project source-release README; maps to archive root README.md |

## P2E — licensing reconciliation and release boundary

Replace the November 20 provisional statement in `LICENSES.package` with
final, bounded review language dated December 5, retaining the single
uncommented identifier `GPL-3.0-or-later`. The old statement's substantive
selector finding is preserved above. Keep exactly the three existing
`COPYRIGHT.exceptions` entries with clarified reasons. No additional license
identifier or exception is justified by the findings. The public upstream
repository's `LICENSE` and `LICENSES/GPL-3.0-or-later.txt` were inspected
read-only and the required GPL text exists there; the actual local upstream
license files and archive inclusion still require the normal maintainer
release inspection. Dependency license and installed-image packaging review
remain ebuild work. The source release README points to the recorded finding.

The patch changes only the two license-control files, the source-release
README, project/task status documentation and this new evidence record.
MANIFEST, executable code, CMake, already-corrected source headings, prior
acceptance evidence and all 50 conventional copyright/SPDX declarations
remain unchanged. No new production input is added; the evidence ledger is
outside MANIFEST. No runtime regression test is needed solely for these prose
and metadata edits. The final archive and licensing contents are not yet
validated. The maintainer accepts the scope and limitation of this review,
reviews and signs the closure, completes P3, and then stages the exact final
sources and performs the remaining release checks and tarup personally.

## Native staging chronology (maintainer-reported evidence)

The [previous staging/AAR evidence](step1.9-source-staging-aar-evidence-2026-12-05.md)
records the initial 53-entry staging and native lint/verify results, including
the former 111/112 preliminary release check with only CMake heading failure.
The subsequent 2026-12-05 terminal transcript supplied by the maintainer
records plan 108/108, apply 268/268, verify 108/108 and preliminary release-check
112/112 after the three heading corrections. The subsequent native README
heading and this reconciliation have not yet been staged/verified. The
maintainer signed and pushed `0445fa7` and `f5f043d` as recorded above.
No source archive, production ebuild or installed-package acceptance is claimed.
