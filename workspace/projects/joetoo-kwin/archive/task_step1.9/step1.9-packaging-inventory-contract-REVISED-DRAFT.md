# Step 1.9 — joetoo-kwin 0.1.0 source-release and Gentoo packaging contract

**Historical revised draft — 0.1.2 release and installed functional acceptance recorded 2026-12-09.**
The filename and historical inventory/design chronology are preserved. The
final acceptance record, not every provisional statement below, establishes
observed production QA and its limits: see [0.1.2 final release and native acceptance evidence](step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md).
PR #38 merged the original 27/27 production-source audit at `abcbbc6`.
Native build integration B1–B4 is validated and signed/pushed at `34f353e`;
see [native build integration evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md) and [HANDOFF.md](HANDOFF.md) for PR #39 merged acceptance and runtime integration next actions.
The original draft recorded approved policy and development/staging results,
not installed-image acceptance. The linked final evidence supersedes its
open acceptance gates.
**Intended first Portage package:** `dev-util/joetoo-kwin-0.1.0`.

This contract retains the maintainer's earlier Step 1.9 release decisions
and supplements them with the accepted Step 1.8 CLI implementation.
The former Step 1.8 pause is over; its
[archived evidence](../task_step1.8/README.md) and
[merge closure](../task_step1.8/step1.8-pr36-merge-closure-2026-11-23.md)
are references, not new implementation gates. "Settled" or "approved"
designates a maintainer decision, not evidence of successful installed-tree,
provenance, tarball or package QA. The human maintainer retains integration,
`tarup`, ebuild and publication authority.

## 1. Release model — two phases, not direct joetoo-ai-to-host deployment

```text
joetoo-ai (accepted development baseline + Step 1.9 candidate corrections)
        |
        | Human review and integration, after config/source cleanup
        v
joetoo-upstream/dev-util/joetoo-kwin/
   complete sources, CMake/native sources, README/config documentation,
   COPYRIGHT.exceptions, LICENSES.package, attribution and release metadata
        |
        | Human runs tarup from joetoo-upstream/dev-util
        v
joetoo-upstream/dev-util/joetoo-kwin-0.1.0.tbz2
   internal root: joetoo-kwin/
   includes copied root LICENSE and LICENSES/<SPDX-ID>.txt texts
        |
        | Human builds/validates Portage metadata and install-image
        v
joetoo/dev-util/joetoo-kwin/joetoo-kwin-0.1.0.ebuild
   EAPI=8, inherit joetoo_license, joetoo_license_src_install
        |
        | Human review, merge/emerge and native install smoke tests
        v
production Gentoo systems (files owned by Portage, no HOME mutations)
```

### Phase 1 — source stabilization, human upstream integration and `tarup`

1. **Within `joetoo-ai` (reviewable candidate):** preserve the accepted 1.7 behavior; keep the committed project-root `MANIFEST`, `tools/joetoo-kwin-stage-upstream`, per-role colocated READMEs, config examples and `release/README.md` current. Resolve installed runtime helper paths without breaking development operation. **New source-stabilization requirement:** a maintainer/human must review the maintainability comments for *every shipped script* (Bash CLI and sourced helpers, OpenRC/eselect, Python helpers and resident JavaScript), whether marked executable or loaded as a module; exclude test fixtures and discarded development tools. Correct outdated/opaque comments without unrelated logic rewrites; run appropriate static and focused regression checks. Complete final copyright/provenance audit separately. **Step 1.8 is accepted/merged**; include and package `-s`, `-i` and `-L under` from the accepted baseline.
2. **Human integrates approved source into `joetoo-upstream/dev-util/joetoo-kwin/`**, retaining source permissions and references; do not copy the entire development/archive workspace blindly. Include native sources and build files, runtime helpers, templates, documentation and attributable licensing metadata. Decide whether tests are shipped as release sources (recommended: focused tests, not historical console transcripts).
3. Add **`COPYRIGHT.exceptions`** and **`LICENSES.package`** to the source directory. Audit all shipped source files' copyright headers and provenance; do not put a source file on the exception list merely to suppress an inconvenient error. Source files from Gentoo or other third parties require correct separate attribution/license handling.
4. Run `tarup` as the ordinary human user **from `~/joetoo-upstream/dev-util`**. Actual tool: [`dev-util/joetoolkit/devtools/tarup`](https://github.com/JosephBrendler/joetoo-upstream/blob/master/dev-util/joetoolkit/devtools/tarup). Its first-release version is 0.0.0 when no matching archive exists; thus `tarup joetoo-kwin -minor` creates **`joetoo-kwin-0.1.0.tbz2`**. This depends on *no preexisting matching release archive*; inspect the category directory first. `tarup` requires the current SPDX list over the network, performs copyright checks, stages licensing, and prompts before creating the archive. Do **not** execute it from `joetoo-ai` or run it as root.
5. Verify archive contents with `tar -tjf joetoo-kwin-0.1.0.tbz2`: all paths rooted at `joetoo-kwin/`; `LICENSE`, `LICENSES.package`, `COPYRIGHT.exceptions`, `LICENSES/*.txt` and every required source/document present. Verify `tarup` success and provenance/metadata before starting Phase 2. Keep the tarball in `joetoo-upstream/dev-util/`, not inside the ebuild directory.

**Project-root release metadata created for review:** `COPYRIGHT.exceptions` and `LICENSES.package` belong in the *curated* `joetoo-upstream/dev-util/joetoo-kwin/` source root, and are drafted in the `joetoo-ai` project root by this change. They remain **provisional** until the full curated-source audit: the former exempts its own metadata files and a comment-incompatible JSON plugin metadata file, and the latter currently lists `GPL-3.0-or-later`. Ordinary CMake/source/docs files without a valid copyright header require correction before `tarup`, not blanket exclusions. The `eselect` module's licensing is based on an actual source comparison, which found framework conventions but no substantial matching Gentoo-authored implementation sequence. Its GPL-3.0-or-later header is retained with a Gentoo API acknowledgment and AI-assistance disclosure.

**License mechanics verified in current source:** `tarup` reads **nonblank/non-comment SPDX IDs** from `LICENSES.package`, validates each identifier against the current SPDX list, copies the `joetoo-upstream/LICENSE` into the staged root, and copies `joetoo-upstream/LICENSES/<ID>.txt` into staged `joetoo-kwin/LICENSES/`. `COPYRIGHT.exceptions` contains **package-relative `./path` names** exempting valid non-copyright-bearing inputs from the script's per-file copyright check. `tarup` checks current ending copyright years and may prompt for a human correction/skip. The installed eclass does **not** read `LICENSES.package` itself: it copies the staged root `LICENSE` and all staged `LICENSES/` files into `/usr/share/licenses/${PN}/` and `/usr/share/licenses/${PN}/LICENSES/`. These licensing texts are selected from the **full distributed source**, not conditioned on USE flags.

**Example `LICENSES.package` content (provisional, not a completed provenance audit):**

```text
# SPDX texts required for the complete joetoo-kwin source archive.
# Replace the list only after reviewing every included source and any derivations.
GPL-3.0-or-later
# add GPL-2.0-or-later or other SPDX IDs only when source provenance requires them
```

Do not infer a final ebuild `LICENSE` field from this example. The maintained `joetoolkit` source's licensing metadata includes an additional `GPL-2.0-or-later` attribution for an adapted `eselect` component; **audit the joetoo-kwin selector's actual provenance** before choosing its final identifiers and Portage `LICENSE` expression. The `COPYRIGHT.exceptions` list must cover its own metadata files and any justified noncopyright material; normal source, code, `.md` manuals and `.conf` examples should have appropriate headers/comments.

**Specific `tarup` considerations:** it has a current hardcoded SPDX-list count ceiling and needs working network access to `spdx.org`; if those checks fail, address the actual tool/release blocker by the human maintainer rather than silently bypassing validation. The archive created by tarup has the *unversioned* internal top-level `joetoo-kwin/`, matching the package convention `S="${WORKDIR}/${PN}"`.

### Phase 2 — `joetoo` Portage package and production integration

- Human creates/maintains `joetoo/dev-util/joetoo-kwin/joetoo-kwin-0.1.0.ebuild` plus `Manifest`, `metadata.xml`, and any required `files/` assets. No production ebuild is claimed to exist yet.
- Follow the established source URI pattern: `https://raw.githubusercontent.com/JosephBrendler/joetoo-upstream/master/${CATEGORY}/${PN}-${PV}.tbz2` (after the archive is published). Set `S="${WORKDIR}/${PN}"`, `EAPI=8`, `inherit joetoo_license` (and applicable KDE/CMake/Python eclasses subject to final ebuild review).
- Include **`joetoo_license_src_install`** in the ebuild's real `src_install()` **after source unpack** so the image includes root `LICENSE` and every staged SPDX text. The two metadata files are release inputs, not substitutes for installed texts.
- Build/install the matching native KWin plugin(s) and common XCB helper from the source archive using the CMake build contract in Section 3, stage all runtime files, global/user service files and docs; preserve Portage config protection for installed `/etc` files.
- Keep `DEPEND`, `BDEPEND`, `RDEPEND`, `REQUIRED_USE`, `IUSE`, version/ABI relationships and keywording explicit and accurate. Do not copy `joetoolkit`'s blanket `BDEPEND="${RDEPEND}"` without assessing build-vs-runtime needs for native components.
- Validate metadata, manifest, `${D}`/`${ED}` installed-file tree, executable modes, native plugin paths, license payload and no HOME writes before maintainer-run `emerge` and native smoke tests. No service, KWin effect, profile or viewer is auto-enabled or started by a package hook.

**Mandatory Step 1.9 release gate: installed-image completeness and isolation.** Before accepting the first ebuild, compare its actual `${ED}` file tree against the source-to-destination contract in Section 2, including every required private runtime helper (for enabled features), its location, ownership, file type and mode. Reject missing or unexpected dependency files, not merely absent main executables. Validate broker sibling imports and CLI Bash/Python helper resolution with an isolated installed-tree fixture that excludes the `joetoo-ai` checkout and developer `PYTHONPATH`; explicitly exercise a `dolphin/sftp` restore intent so omission of `joetoo_kwin_sftp_target.py` is caught. Verify the selected KWin native effect(s), X11 protocol helper, service and config paths, docs/licensing and absence of installer writes into HOME. Only after installed-image checks pass should the maintainer run native X11/Wayland smoke tests from installed entry points. Neither the POC installer's `--check` nor source-tree unit tests satisfy this production gate.

Illustrative **structural** fragment (not a complete, ready-to-merge ebuild):

```bash
EAPI=8
inherit joetoo_license  # plus build eclass(es) chosen for the native KWin effect
S="${WORKDIR}/${PN}"
SRC_URI="https://raw.githubusercontent.com/JosephBrendler/joetoo-upstream/master/${CATEGORY}/${PN}-${PV}.tbz2"

src_install() {
    # Install CLI, private libexec, user OpenRC unit, docs and selected KWin effects.
    # The native build must use the appropriate compositor/plugin paths.
    joetoo_license_src_install
}
```

This fragment intentionally omits unresolved license/ABI/dependency details and is not a substitute for the final ebuild.

## R6 interface refinement (accepted development runtime)

R1–R5 at `0b6209e` and final R6 at `2e269e5` passed installed POC lifecycle
and parity. See [R1–R5 evidence](step1.9-R1-R5-runtime-acceptance-evidence-2026-12-04.md)
and [R6B final evidence](step1.9-R6B-acceptance-evidence-2026-12-04.md). R6 adds optional `-S HISTORY_DEPTH`
(no `-f`), unconditional `-i` recipes and informational `-l` recipe lines;
consolidates inventory/slot selection in the existing private read-only helper,
removes development-only CLI probes and revises help. Protocol-2 export
reconciles only valid original desktop ceilings and refuses other incompatible
settings with sanitized diagnostics; original registry metadata is unchanged.
All deferred R6A retention checks passed natively. 25 POC components, 21
private libexec files and the 53-entry MANIFEST remain unchanged in selection.
Supplemental BI at signed `942e3c9` adds independent built/installed/running
identity reports to OpenRC status and CLI `-s`; no additional source or
installed file is required. Full preflight 1,364 regressions, three actual
static checks, native-X11 positive/negative reporting and enforcement and
three-file maintainer review accepted. See
[BI final acceptance evidence](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md).
The proposed production destinations, source-only ebuild and installed-image
and packaged-path QA remain unaccepted; this contract remains a revised draft.

## 2. Current curated source inventory and proposed installed ownership

**Two different manifests must not be conflated.** The authoritative **source-to-source** selection is the versioned project-root [`MANIFEST`](../../MANIFEST), processed by [`tools/joetoo-kwin-stage-upstream`](../../tools/joetoo-kwin-stage-upstream); it includes an optional third field to rename `release/README.md` to upstream root `README.md`. The ebuild's **source-to-installed-file** inventory below is a separate install policy. Presence in the source tarball never implies automatic activation under `/etc`, HOME, or a graphical session.

**Runtime path contract:** `L=/usr/libexec/joetoo-kwin` is the application-private directory. Root-owned package files only; user-owned launch configs, snapshots and other account state are never written by Portage. The table records intended destinations, **not completed ebuild QA**.

| Current curated source path(s) | Function | Proposed installed destination / treatment |
| --- | --- | --- |
| `joetoo-kwin` | Bash CLI | `/usr/bin/joetoo-kwin`, 0755 |
| `libexec/joetoo-kwin-plan-functions`, `joetoo-kwin-launch-functions`, `joetoo-kwin-session.bashrc` | Trusted plan geometry, launch and original interactive Bash | `L/`, readable 0644 |
| `libexec/joetoo-kwind` | User-session D-Bus broker | `L/joetoo-kwind`, 0755 |
| `libexec/joetoo_python.py` | Incubating shared Python primitives; mandatory sibling dependency of exact-integer validators | `L/joetoo_python.py`, 0644 |
| `libexec/joetoo_kwin_build_info.py` | Shared build/runtime provenance comparison; CLI mutations and OpenRC start; independent CLI and OpenRC status reports | `L/joetoo_kwin_build_info.py`, 0644 |
| `libexec/joetoo_kwin_registry.py`, `joetoo_kwin_managed_close.py`, `joetoo_kwin_recovery.py`, `joetoo_kwin_persistence.py`, `joetoo_kwin_readonly.py` | Managed registry, authenticated close, recovery, last-good history and Step 1.8 read-only broker/status formatting | `L/`, 0644 |
| `libexec/joetoo_kwin_rdp_{launch,target}.py`, `joetoo_kwin_vnc_{launch,target,identity}.py` | RDP/VNC validation, launch and identity correlation | `L/`, 0644 |
| `libexec/joetoo_kwin_sftp_{target,advisory,capability}.py`, `joetoo_kwin_launch_resources.py`, `joetoo-kwin-exposure.py` | SFTP preflight, desktop resources and visibility | `L/`, 0644 |
| `joetoo-kwin-resident.js` | KWin resident placement/observation | `/usr/share/joetoo-kwin/`, 0644 |
| `native/managed-close/` sources | Build Wayland KWin effect plus XWayland XCB close helper, optional separate native-X11 effect | Compiled plugin(s) under respective KWin effect directories; helper under KDE libexec; no load at package install; explicit user-service startup loads/verifies; see §3 |
| Generated per-variant JSON | Actual SDK/version, compositor and full CPV; not curated source or configuration | `/usr/share/joetoo-kwin/build-info/kwin-wayland.json` and optional `kwin-x11.json`, 0644 |
| Generated package BUILD | Package version/revision `${PVR}`; not curated source or config | `/usr/share/joetoo-kwin/BUILD`, 0644 |
| `user-init.d/joetoo-kwind` | OpenRC **user** service | `/etc/user/init.d/joetoo-kwind`, 0755 |
| `conf.d/joetoo-kwind` | Global OpenRC service config | `/etc/conf.d/joetoo-kwind`, 0644, config protected |
| `user-conf.d/joetoo-kwind`, `account-conf.d/joetoo-kwind` | Optional administrator and account service overrides | Install as *inactive examples only*; never create `/etc/user/conf.d/` or account active file automatically |
| `config-examples/system/defaults.conf`, `config-examples/user/defaults.conf` | Sparse additive CLI defaults | Inactive read-only package examples; user/administrator explicitly elects to copy |
| `joetoo-kwin-per-run-template.conf`, `joetoo-kwin-template.conf` | Short launch starter and long annotated reference | Starter `/usr/share/joetoo-kwin/`, reference docs/examples; never populate HOME |
| `eselect/joetoo-kwin.eselect` | Optional-to-use profile selector | Always install `/usr/share/eselect/modules/`, 0644 |
| `ARCHITECTURE.md`, `docs/{configuration-reference,joetoo-kwin_user_manual}.md`, eight colocated `README_*_conf.md` companions, `release/README.md` → `README.md` | Design, user guide, role-specific setup guidance, top-level source-release entrypoint | Read-only documentation, preserving useful companion hierarchy; do not install prose into active `/etc` configuration |
| `MANIFEST`, `COPYRIGHT.exceptions`, `LICENSES.package` | Curated source provenance / tarup metadata | Source archive only; license texts staged and installed through `joetoo_license` eclass |

**Not in the current curated release:** `tools/joetoo-kwind-install-poc`, `tools/joetoo-kwind-configure-openrc-user`, `poc-user-conf.d/`, historical task archives, test fixtures and the staging utility itself. The first two may help a maintainer's *development* workflow; do not list either as an installed helper unless intentionally added to `MANIFEST` and separately reviewed. The runtime integration candidate adds all eight omitted private files; its 25-component POC inventory is not production-package QA. Python broker imports require all sibling modules to remain together under `L`. The incubating `joetoo_python.py` is required by broker and standalone Python helpers; verify its origin and exact-int behavior in the isolated installed tree. Future independent distribution must replace, not coexist with, the private packaged copy. The development installer retains separate user-local paths; [runtime inventory evidence](step1.9-R1-R2-runtime-inventory-evidence-2026-12-04.md).

**Runtime path integration candidate:** one CLI resolver selects the source,
POC or production private directory from the actual executable location;
missing files cannot fall back into another installation. Both OpenRC
executable defaults point to `L/joetoo-kwind`. Preserve the actual CLI path
for snapshot validation. Validate in isolated installed-layout fixtures; the
production ebuild image remains a separate gate.

Phase 2 must establish equivalent OpenRC environment forwarding. Prefer a
verified system-wide configuration mechanism if supported by the target
OpenRC version; otherwise supply explicit account setup and pkg_postinst
guidance. Do not silently edit existing user rc.conf files or activate
services. The POC configuration utility remains development-only pending
that decision.

## 3. Native C++ output, plugin compatibility and X11/XWayland distinctions

This contract relies on the authoritative, illustrated explanation in
[ARCHITECTURE §3](../../ARCHITECTURE.md#3-components-and-ownership): there are
**two potential C++ plugin variants, and one separate protocol helper executable**.
Neither plugin is identical to the helper, nor is an object file (`adapter.o`
or `x11.o`) an installable effect.

| Source and SDK | Produced artifact | Required capability |
| --- | --- | --- |
| `adapter.cpp` built with KWin (`KWin::kwin`) | **Wayland** `joetoo_managed_close.so` | Required on `kwin_wayland` for authenticated `Inspect()`, same-session recovery identity, and managed close of **native Wayland and XWayland** clients |
| Same `adapter.cpp` separately built with KWinX11 (`KWinX11::kwin`) | **Legacy native-X11** `joetoo_managed_close.so` | Only useful to the old `kwin_x11` compositor, installed to a *different* plugin namespace |
| `x11.cpp` built against libxcb | Executable `joetoo-kwin-close-x11` | Used by either plugin for graceful X11-protocol `WM_DELETE_WINDOW`, **including XWayland** inside a Wayland desktop; does **not** require the KWinX11 SDK |

The Wayland plugin and X11 protocol helper are **always part of a complete
Wayland/XWayland-capable installation**. A legacy-X11 USE choice, if offered,
controls **only** the separately built native-X11 plugin. It must never remove
the XWayland helper, even on systems using `USE=vnc` and `USE=-x11`.

**Build is headless.** `emerge` compiles from on-disk KWin headers/CMake SDKs
and may run from SSH or a console, without an active graphics session. Loading
an effect later requires a running compatible KWin compositor and explicit
activation; packaging must never auto-load a plugin or start a compositor.

**Source-based native build contract.** The curated source archive must
provide the complete portable CMake specification and native source files.
Use applicable CMake/KDE eclass facilities to configure, compile, link and
stage native components against the selected KWin, Qt and XCB SDKs. Respect
Portage's compiler, CFLAGS/CXXFLAGS, LDFLAGS, architecture, parallel-build
settings and install-directory policy; do not hard-code a compiler, distcc
configuration or development build directory.

Use separate out-of-source build directories for Wayland and optional native
X11. Require C++20 and generate Qt meta-object code during the build. Build
and install the common XCB helper once for production, irrespective of the
optional legacy variant; coordinate the install rules rather than overwrite
one independently built helper with another. Verify the KDEInstallDirs
configuration and the actual staged install destinations, including the
compiled JOETOO_CLOSE_HELPER path. A staged install must use the final target
prefix plus DESTDIR (the package image), not embed the temporary image path.

Generated Makefiles/Ninja files, CMake caches, compilation databases, Qt moc
output, objects, binaries and analysis reports are build products, not curated
upstream sources. Cppcheck and other development analyzers are not production
runtime dependencies. See the task-local
[Cppcheck strategy](step1.9-native-cpp-lint-strategy-DRAFT.md) for development
validation, not an alternative production build contract.

**Approved native build policy (validated development/staged image at `34f353e`):**
See [native build integration evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md). Both actual SDK builds and staged image passed; the native helper
resolved to `/usr/lib64/libexec/joetoo-kwin-close-x11` on gmki91, with both
plugin namespaces under `/usr/lib64/qt6/plugins/`. The helper path comes from
KDE install policy, not the private Python `L/` directory. Live native-X11
provenance matched; Wayland runtime and Portage image QA remain open.
The accepted development baseline is 6.7.6. Default to automatic installed SDK
selection, with one exact-version override for reproducible tests. Record
actual SDK version and full Gentoo CPV per plugin, from the build dependency
root; never use the running session to select the SDK. Fresh build directories
are required after KWin upgrades.

KWin effect factory identity and native C++ interfaces are version-sensitive.
Recompilation against a new SDK addresses binary compatibility only if the
source still compiles against its API. Establish source/API, binary/ABI and
native behavioral compatibility when qualifying a new SDK version. Select
the installed SDK via dependencies and build configuration, not the current
terminal's `DISPLAY` or session type. Actual 6.8 compatibility validation is
subsequent work, not a new prerequisite for the 6.7.6 release.

**Runtime mismatch diagnosis:** record a plugin's built-against SDK/version,
compare it with the *running* KWin (e.g. D-Bus
`org.kde.KWin /KWin org.kde.KWin.supportInformation`), and warn when native
capability may be unavailable. KWin's loader plus the broker's authenticated
identity checks remain authoritative; unverifiable `Inspect()`/close actions
must fail closed. Say that **native Wayland/XWayland managed close and recovery
identity verification** may be affected, rather than implying only XWayland
close is lost. This does not impair KDE's ordinary window close buttons.
Check only the active compositor's build identity; an absent active variant is
an error in a packaged installation. The generated records belong under
`/usr/share/joetoo-kwin/build-info/`, alongside the system-wide resident tree,
not in CONFIG_PROTECT or per-user config. The shared checker runs at OpenRC
start and before graphical CLI mutations; it warns on revision drift and
rejects upstream mismatch or stale running KWin. Existing loader and broker
identity checks remain authoritative. Add app-portage/portage-utils to the
runtime dependency inventory for qlist. Both status interfaces report the
comparison without replacing the service/registry return code; missing POC
records are UNVERIFIED, not MATCH. Only the explicit development mode permits
a record-directory override. Verify installed records and loaded native
effect separately in Phase 2; a provenance match is not ABI proof.

**Automatic rebuild is a separate constraint:** compiling from source against
the installed SDK does not guarantee Portage will rebuild joetoo-kwin on every
later KWin upgrade. An effect ABI change may occur without a slot/subslot
change; a slot-operator dependency alone is not sufficient in that case.
Prefer minimum-version dependencies for 0.1.0; determine exact dependency
atoms in Phase 2. The maintainer requires source-built delivery, not reuse
of precompiled joetoo-kwin binpkgs. Verify the applicable Portage restriction
(including behavior of binpkg selection and generation options) in Phase 2;
re-emerge from source after KWin upgrades. Build records must travel with the
compiled plugin, not be regenerated at installation/startup. More automated
rebuild policy is subsequent work; same-CPV changes are not fully detectable.

**Legacy native X11 status:** Plasma 6.8 retires `kwin_x11`, **not XWayland**.
The maintainer approved default-on `+x11` for Version 1, with optional native-X11
production delivery and mandatory development build/test coverage. Build it
using its installed KWinX11 SDK and
install it under `${KDE_INSTALL_PLUGINDIR}/kwin-x11/effects/plugins/`;
Wayland uses `${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins/`. The helper
installs once at `${KDE_INSTALL_LIBEXECDIR}/joetoo-kwin-close-x11`.
The code's compositor-binary check must remain intact.

## 4. Configuration architecture — current layered roles and colocated companions

**As of `24cd67f`, the eight role-specific companion READMEs and three inert configuration examples are authored in `joetoo-ai`, committed in `7ae5325`.** Their paths are recorded in the project-root `MANIFEST`; they are not a pending future `docs/README_*` glob. The active loader and its two distinct configuration trees have **not** changed. The development POC override remains a *separate development file* demonstrating the third service tier, not a fourth tier. `XDG_CONFIG_HOME` fallback selects one user directory; it is not another precedence layer. Installed-path changes and full package smoke checks remain pending.

### A. OpenRC **service** configuration (three effective tiers)

```text
/etc/conf.d/joetoo-kwind                            (1) global defaults / loader
   sources, when present:
/etc/user/conf.d/joetoo-kwind                       (2) root-managed optional override
   then sources, when present:
${XDG_CONFIG_HOME:-$HOME/.config}/rc/conf.d/joetoo-kwind
                                                   (3) account-owned optional override
```

The actual user service `user-init.d/joetoo-kwind` re-sources `/etc/conf.d/joetoo-kwind` to impose the intended order, with a default executable fallback. The global file sets `JOETOO_KWIND_EXEC=/usr/libexec/joetoo-kwin/joetoo-kwind` and `JOETOO_KWIND_RESIDENT_JS=/usr/share/joetoo-kwin/joetoo-kwin-resident.js`, and the later service overrides can replace these. It does **not** set planner recipes, layout geometry or default launch settings.

`poc-user-conf.d/joetoo-kwind` is still used **only by the development installer** and points to HOME-local development executables. The separate source-release `account-conf.d/joetoo-kwind` is an **inactive example of the same tier (3)** with its own colocated README; it must not overwrite the POC fixture or become an active HOME file during package install. The development-only `tools/joetoo-kwind-configure-openrc-user` concerns OpenRC environment forwarding (`rc_env_allow`), not another configuration tier.

**Current production proposal:** config-protect the active `/etc/conf.d/joetoo-kwind`; ship the two override examples as read-only data, with READMEs beside their source examples. Do not install optional overrides as active configuration. The global command path still needs its source/installed layout correction and subsequent QA.

### B. `joetoo-kwin` **launch** configuration (built-ins + two additive defaults + exactly one selected plan)

```text
built-in plan_defaults()                         lowest precedence
    |
/etc/joetoo-kwin/defaults.conf                  optional additive system defaults
    |
${XDG_CONFIG_HOME:-$HOME/.config}/joetoo-kwin/defaults.conf
                                               optional additive user defaults
    |
ONE selected *per-run launch plan*:
    a) explicit -f FILE, otherwise
    b) ${XDG_CONFIG_HOME:-$HOME/.config}/joetoo-kwin/joetoo-kwin.conf,
       otherwise (only when absent)
    c) /etc/joetoo-kwin/joetoo-kwin.conf       system PLAN fallback
    |
supported CLI overrides, e.g. -v / -q           highest precedence
```

**Important corrections to the question:** `/etc/joetoo-kwin/joetoo-kwin.conf` is a **fallback plan**, not the global `defaults.conf` file. The XDG and `$HOME/.config` paths are **one user directory choice**, not two independently loaded layers; a relative `XDG_CONFIG_HOME` also falls back to `$HOME/.config`. Both defaults files are optional and additive (system then user), even with an explicit `-f` selected plan. Missing optional defaults are fine; existing unreadable, invalid or unsafe layers fail rather than being silently ignored. Plan and defaults files are **trusted Bash**, not sanitized key-value data. The app does not auto-detect screen dimensions; usable examples must specify them and recipes.

### C. What `eselect joetoo-kwin` actually does

`eselect/joetoo-kwin.eselect` is optional, per-user, and **does not introduce an additional launch-config layer**. The user manually creates valid files under:

```text
${XDG_CONFIG_HOME:-$HOME/.config}/joetoo-kwin/configs/<name>.conf
```

`eselect joetoo-kwin set work.conf` creates (on first selection) or switches (only an existing **valid selector-managed symlink**) the selected plan:

```text
${XDG_CONFIG_HOME:-$HOME/.config}/joetoo-kwin/joetoo-kwin.conf
    -> configs/work.conf
```

Then the ordinary CLI's user plan selection reads that link. `-f FILE` overrides only which plan is selected, not the additive defaults. The selector never creates configs, copies templates, executes a config, overwrites a regular user plan or touches service settings. It validates user ownership/modes, config syntax and symlink identity; switching an existing link requires GNU `mv --exchange --no-copy` and supported filesystem behavior.

**Why the current manual snippet fails as a development-install recipe:** the line `cp -n /usr/share/joetoo-kwin/joetoo-kwin-per-run-template.conf ...` is explicitly a **future packaged-resource path**. This path will not exist in an uninstalled `joetoo-ai` source checkout, and the POC installer does not install it. Also, if there is already a *regular* `~/.config/joetoo-kwin/joetoo-kwin.conf`, `eselect ... set` deliberately refuses to overwrite it. A third failure mode is absent/wrongly installed `joetoo-kwin.eselect` module or incompatible GNU `mv`. **Do not call the snippet universally broken** without the actual CLI error; change documentation to distinguish source-tree use and installed-package use, and document these preconditions.

Corrected **illustrative** source-tree path (execute only by the maintainer/user after examining and editing the plan):

```bash
project=~/joetoo-ai/workspace/projects/joetoo-kwin
config_root=${XDG_CONFIG_HOME:-$HOME/.config}
case $config_root in /*) ;; *) config_root=$HOME/.config ;; esac
config_dir=$config_root/joetoo-kwin
install -d -m 0700 -- "$config_dir/configs"
cp -n -- "$project/joetoo-kwin-per-run-template.conf" "$config_dir/configs/work.conf"
# Inspect/edit the *copy* and ensure your development eselect module is installed.
# If $config_dir/joetoo-kwin.conf is a regular file, preserve/migrate it first.
# Validate explicitly without switching the selection:
"$project/joetoo-kwin" -c -f "$config_dir/configs/work.conf"
# After confirming the module and absence of a conflicting regular user plan:
eselect joetoo-kwin list
eselect joetoo-kwin set work.conf
eselect joetoo-kwin show
```

For **packaged** installation replace the `cp` source with `/usr/share/joetoo-kwin/joetoo-kwin-per-run-template.conf`, and use installed `joetoo-kwin -c`; no automatic HOME changes. Distinguish the following two existing source files correctly:

| Source | **Verified** current content | Recommended installed use |
| --- | --- | --- |
| `joetoo-kwin-per-run-template.conf` | **Short** practical example: display dimensions, an editable two-window desktop-3 plan and minimal RDP policy; optional SSH, SFTP, VNC, RDP recipe comments | Ship as primary user-copyable starter plan at `/usr/share/joetoo-kwin/` |
| `joetoo-kwin-template.conf` | **Long** annotated config: extensive timing, geometry, RDP/VNC/SFTP and close settings, plus plan examples | Ship as an annotated reference example in the versioned documentation/examples area (not auto-sourced) |

Proposed naming clarification: keep compatibility filenames for 0.1.0, but add explicit README labels **SHORT STARTER** versus **FULL ANNOTATED REFERENCE**. If the maintainer prefers renaming them later, preserve old names as references/aliases and update the guide in the same source transition; do not silently swap their content or make the full file active global defaults.

### D. Configuration examples and companion READMEs — authored and colocated

The source organization is now intentionally **colocated**. A companion is immediately beside the configuration, example or selector it describes, rather than collected into `docs/` (which already holds the consolidated configuration reference). Each row is a literal `MANIFEST` entry (group label is display-only, not a directory selector):

| Source configuration / example | Adjacent source README |
| --- | --- |
| `conf.d/joetoo-kwind` (active packaged global service config) | `conf.d/README_global_joetoo_kwind_conf.md` |
| `user-conf.d/joetoo-kwind` (inactive admin example) | `user-conf.d/README_system_user_joetoo_kwind_conf.md` |
| `account-conf.d/joetoo-kwind` (inactive account override example) | `account-conf.d/README_account_joetoo_kwind_conf.md` |
| `config-examples/system/defaults.conf` (inactive system CLI example) | `config-examples/system/README_system_defaults_conf.md` |
| `config-examples/user/defaults.conf` (inactive user CLI example) | `config-examples/user/README_user_defaults_conf.md` |
| `joetoo-kwin-per-run-template.conf`, `joetoo-kwin-template.conf` | `README_joetoo_kwin_launch_conf.md` and `README_joetoo_kwin_templates_conf.md` in source root |
| `eselect/joetoo-kwin.eselect` | `eselect/README_eselect_configs_conf.md` |

`docs/configuration-reference.md` is the detailed source of truth for settings and precedence; `docs/joetoo-kwin_user_manual.md` is the operational guide. `release/README.md` (added at `24cd67f`) is intentionally remapped by `MANIFEST` to the **upstream tarball root** `README.md`, not the development project root README. `ARCHITECTURE.md` and the source transfer metadata are also curated.

**Status:** all eight companions and the three release-only examples exist in the development checkout, but their presence does **not** establish parity with `joetoo-upstream`, installation locations, or tarup acceptance. Re-run the human-operated staging script after accepted new Step 1.8 changes. The ebuild must retain the source organization as useful documentation while not installing samples into active per-account or administrator paths. Review relative links in archived docs so omitted `archive/`/`task_1.9/` destinations are not presented as local files.

**Step 1.9 source-maintainability gate (human):** follow the ordered `step1.9-comment-readability-audit-ledger.md` for every curated Bash/OpenRC/eselect/Python/JavaScript and native C++ source/header file; review the related CMake build commentary. Exclude tests, archived POCs and unshipped tools. Require accurate contracts, inline explanations of nontrivial implementation blocks, and explicit maintainer acceptance for each file. Run syntax, static analysis, and focused regression checks as appropriate; keep functional changes separate from documentation-only audits.

## 5. Approved USE policy and subordinate client dependencies

**Confirmed choices:** the package installs its `eselect` module
unconditionally, though using `eselect joetoo-kwin` remains optional for each
user. `rdp`, `vnc` and `sftp` default ON; SDL FreeRDP and TigerVNC are the
only implemented RDP/VNC clients at this release. Provide subordinate client
flags `sdl-freerdp` and `tigervnc` and the requested nested `REQUIRED_USE`
constraints so additional clients may be added *after they are implemented*.
Do **not** mandate FreeRDP's `openh264`: the individual user can elect that
flag using their own `/etc/portage/package.use/` configuration.

Illustrative feature-policy fragment (not a complete executable ebuild):

```bash
IUSE="+rdp +sdl-freerdp +vnc +tigervnc +sftp x11"
REQUIRED_USE="
    rdp? ( || ( sdl-freerdp ) )
    vnc? ( || ( tigervnc ) )
"
RDEPEND="
    app-admin/eselect
    rdp? ( sdl-freerdp? ( >=net-misc/freerdp-3.32.1[client,sdl] ) )
    vnc? ( tigervnc? ( net-misc/tigervnc[viewer] ) )
    sftp? ( kde-apps/kio-extras[sftp] )
    x11? ( kde-plasma/kwin-x11 )
"
# Complete base and build dependencies intentionally omitted.
# End of commands

```

`REQUIRED_USE` constrains **USE flags**, not individual dependency atoms:
`||` is *at least one*, not exactly one. With one implemented client per
protocol it is structurally redundant, but explicitly anticipates a later
choice without pretending KRDC or Remmina are supported today. With
`USE=-rdp`, the `sdl-freerdp` flag has no dependency effect, avoiding needless
reverse-implication constraints. The core nonoptional viewer-independent
Python validators may remain installed; capability preflight must fail safely
when the requested viewer dependency is absent.

**The `x11` line above is conditional on a still-open decision.** If native
`kwin_x11` support is omitted from 0.1.0, remove `x11` from IUSE/RDEPEND and
the legacy plugin build while **retaining the Wayland plugin and compiled X11
protocol helper for XWayland**. Do not interpret `USE=-x11` as disabling
TigerVNC viewers running as XWayland clients. Default-off `x11` was an earlier
maintainer preference, not final approval to keep it after the Plasma 6.8
retirement discussion.

A real ebuild must separately specify complete core `DEPEND`, `BDEPEND`,
`RDEPEND` (Bash, joetoo header, Python/GLib/D-Bus, qdbus6, jq, KWin native
SDK, ECM/CMake/Qt6/XCB, OpenRC, Konsole, SSH and verified utilities). Dolphin
local recipes must remain supported when `USE=-sftp`; `sftp` adds the KIO
SFTP worker, not Dolphin's underlying local-file capability.

## 6. Installation, upgrade, removal and package QA

- **No implicit user-state mutation:** install into `/usr` and selected root-owned `/etc` paths only; never create/edit user active plans, candidate configs, `~/.local`, the user's OpenRC `rc.conf`, `XDG_STATE_HOME` history, or runtime checkpoint. Never run `eselect`, development HOME installer, viewer or `rc-service -U ... start` in ebuild hooks.
- **Service separation:** `/etc/user/init.d/joetoo-kwind` is a non-root `rc-service -U` OpenRC unit, **not** `/etc/init.d/joetoo-kwind` and not a root service. Preserve current `rc_cgroup_cleanup=NO`; service stop/restart must not terminate Konsole/SSH/RDP/VNC children. No implicit start/stop/restart on merge/unmerge.
- **Migrations:** existing `~/.local/bin/joetoo-kwin` may shadow `/usr/bin`; existing account override from the POC may direct OpenRC to user `~/.local/libexec`; user active `joetoo-kwin.conf` may be a regular file and selector refuses to overwrite it. Provide explicit read-only diagnosis and opt-in instructions; never change a user config automatically.
- **Private state:** preserve existing mode-700 runtime directories, mode-600 snapshots and history across package operations; do not adopt stale UUIDs after a new compositor session.
- **`eselect` and documentation:** ship complete functional *examples*, short per-role README files, configuration-reference.md and user manual, and the always-installed (user-optional) selector; show exact source vs installed paths. If docs compressed by Portage, avoid broken paths and explain where to read them; optional explicit no-compress policy is a maintainer choice.
- **Native effect:** install matching binary plugin(s), never load during
  package installation. Explicit OpenRC user-service startup now loads the
  supported effect if needed and verifies actual loaded state and pinned KWin
  owner after the build-info check. Ordinary service stop does not unload it. Confirm exact SDK build, compositor version and namespace, configured versus staged installation destinations (Section 3), compiled helper path versus actual installed location, and lack of duplicate install conflicts. If incompatible, close commands must fail non-destructively and show an actionable warning when reliable evidence exists.
- **Package BUILD (0.1.2):** generate `BUILD="${PVR}"` in the ebuild's
  temporary build area and `doins` into `/usr/share/${PN}` in `src_install`;
  verify the package-owned mode, bytes and installed CLI banner. The CLI
  fallback `0.0.0` is tested; do not ship a manually maintained BUILD in the
  source archive or use the toolkit BUILD file.
- **QA before any native run:** `tar -tjf`; licensing manifest; ebuild/pkgcheck/Manifest; `${D}`/`${ED}` staged file/mode/path audit; imports plus Bash/Python tests; CMake build for Wayland and (when x11 enabled) X11; inspect `IUSE` permutations and legacy POC interactions.
- **Native acceptance later, human-run:** minimal Wayland and X11 packaged-path smoke checks: CLI help and safe `-c` with reviewed config; broker `rc-service -U` start/status/stop; KWin resident inventory; disposable managed launch/close and one bounded `-S`/`-r` path, where appropriate. Preserve the existing accepted Step 1.7 evidence; do not rerun the entire historical RDP/VNC suite for packaging-only edits.

## 7. Settled decisions and remaining verification

| Area | Current contract and disposition |
| --- | --- |
| Release flow | **Settled:** human-curated `joetoo-ai` → `joetoo-upstream/dev-util/joetoo-kwin/` → `tarup` source tarball → `joetoo` EAPI-8 ebuild; `inherit joetoo_license` plus `joetoo_license_src_install` |
| Release name | **Settled:** `dev-util/joetoo-kwin-0.1.0`; first archive `joetoo-kwin-0.1.0.tbz2` via `tarup joetoo-kwin -minor` only if no earlier tarball exists |
| Paths | **Settled:** `/usr/bin/joetoo-kwin`, private `/usr/libexec/joetoo-kwin`, global OpenRC conf.d and user OpenRC unit; minimal path changes before transfer |
| `eselect` | **Settled:** always installed, never auto-run; keep GPL-3.0-or-later heading with Gentoo API acknowledgment and AI-assistance statement; no copied-Gentoo-code finding in the source comparison performed |
| Config and docs | **Development source authored:** colocated eight READMEs, inactive account/system/user examples, both templates, source release README and architecture in `MANIFEST`; source-to-installed paths and tarball link QA pending. Global OpenRC file active, overrides example-only; never modify HOME. |
| Runtime clients | **Settled:** default-on `rdp`, `vnc`, `sftp`; subordinate `sdl-freerdp` and `tigervnc` groups; no required OpenH264; optional flags install dependencies but do not remove core validators |
| Native core | **Settled:** Wayland plugin **and** `joetoo-kwin-close-x11` helper always built for Wayland/XWayland support; never select compiler SDK from a running display |
| Native legacy X11 | **Settled:** Version 1 default-on `+x11`; optional production effect, required development coverage. XWayland support is unconditional. |
| Native build | **Validated development/staged image:** source-based CMake, ECM 6, mandatory C++20, moc, single helper ownership and two provenance records; Portage eclass/dependency/installed-image QA pending (Section 3). |
| KWin upgrade | **0.1.0:** AUTO installed SDK, exact test override, build/runtime checks and source rebuilds. Prefer minimum-version dependencies; 6.8 qualification and automated rebuild policy are subsequent work. |
| Licensing | **Source audit needed:** provisional project-root `LICENSES.package`/`COPYRIGHT.exceptions` included in curated transfer, license texts furnished by `tarup` and installed through eclass; review all shipped headers and third-party attributions |
| Test/source contents | **Settled:** no historical archives/POC installers or test fixtures in the current curated source tarball; none installed in production. New **human maintainability-comment review** covers every shipped executable/interpreted script, even modules installed as data, excluding tests/fixtures. |
| Version 1 CLI completion | **Accepted and merged 2026-11-23, PR #36 (`67c054c`):** `-s` via broker status, `-i MANAGED_ID` via managed detail, verified one-shot `-L under`; `-L panel` remains Version 2. Include the read-only helper and run real installed-tree QA in Step 1.9. |

### Historical Step 1.9 choices and sequence

The following records the preceding release plan, now executed for 0.1.2.
The historical closure record is [HANDOFF](HANDOFF.md); see [0.1.2 final release and native acceptance evidence](step1.9-P6-0.1.2-release-native-acceptance-evidence-2026-12-09.md).

1. **Accepted Step 1.8 baseline:** do not redo the Step 1.8 CLI implementation or native acceptance. Include its read-only helper and one-shot lower behavior in source release and installed QA; preserve accepted Step 1.7, `-o` and Version 2 boundaries.
2. **Continue Step 1.9:** original 27/27 audits and runtime integration are
   accepted/merged. P1–P5 accepted; B2/C/D/E source work accepted at `ed02a51`.
   See [0.1.2 corrective source acceptance evidence](step1.9-P6-0.1.2-corrective-source-acceptance-evidence-2026-12-08.md). No new source path is required. Tests/fixtures remain excluded
   from the production source inventory.
3. Maintainer runs the curated 0.1.2 stage plan/apply/verify/release-check,
   verifies archive contents, preserves 0.1.1 and publishes the new tarball.
4. Integrate the 0.1.2 ebuild, generate/install BUILD, validate both existing
   native USE variants (default-on `+x11`, common Wayland/XWayland helper),
   Manifest/cache, source-only policy and installed image. Correct duplicate
   binpkg guidance if still present; retain explicit user activation.
5. Source merge and native B2/C/D/E qualification on gmki91 and q552u01;
   final closure only on installed acceptance. See [HANDOFF](HANDOFF.md).
   KWin 6.8 qualification remains subsequent work, not a Step 1.9 gate.

Publishing into `joetoo-upstream`, running `tarup`, modifying `joetoo` ebuilds, installing or testing native binaries remain the maintainer's explicit operations, never an agent side effect.

## 8. Curated joetoo-upstream source-transfer manifest — now external and authoritative

**Source-of-truth:** `joetoo-ai/workspace/projects/joetoo-kwin/MANIFEST` (present at `24cd67f`). It is a `GROUP|SOURCE[|DESTINATION]` ordered allowlist, *not* the ebuild install manifest. `GROUP` controls only reporting labels. Source and optional target paths control their respective locations; `release/README.md|README.md` intentionally renames the curated source README for the tarball root. `tools/joetoo-kwin-stage-upstream` validates/uses this manifest, preserving newer human edits and verifying byte/mode parity. Human invokes the transfer—nothing in this document authorizes an agent to write to upstream.

| Curated component group | Source-tree status / destination |
| --- | --- |
| `metadata`, `license`, `architecture` | `MANIFEST`, `COPYRIGHT.exceptions`, `LICENSES.package`, `ARCHITECTURE.md` in the curated root |
| `cli`, `resident`, `libexec` | `joetoo-kwin`, `joetoo-kwin-resident.js`, explicit complete list of required `libexec/` helpers |
| `native` | `native/managed-close/{adapter.cpp,x11.cpp,channel.h,CMakeLists.txt,metadata.json,README.md}` |
| `openrc`, `config`, `config-example` | `conf.d/`, `user-conf.d/`, `account-conf.d/`, `user-init.d/`; two `config-examples/{system,user}/defaults.conf` samples |
| `config-template`, `config-readme`, `selector` | Short and annotated templates, **eight colocated** `README_*_conf.md` companions and `eselect/joetoo-kwin.eselect` |
| `docs`, `documentation` | `docs/configuration-reference.md`, `docs/joetoo-kwin_user_manual.md`; source `release/README.md` becomes curated root `README.md` |
| Deliberately uncurated | `archive/`, all `task_*/`, `tests/`/fixtures, `tools/`, `poc-user-conf.d/`, local workspace README/history, scratch artifacts and old transcripts; generated Makefiles/Ninja files, CMake caches, `compile_commands.json`, Qt moc output, objects, compiled native artifacts and analyzer reports (Section 3) |

A prior `--plan` reported all present except the release README; `release/README.md` was subsequently committed in `24cd67f`. This is **not** evidence of a successful post-commit `--apply`, verified upstream parity, or `tarup` pass. With Step 1.8 accepted and merged, human-run full transfer and `--release-check`, and inspect the entire upstream tree for stale/unlisted files (there is deliberately no `rsync --delete`). Review *all* copyright headers/third-party provenance and the staged `LICENSE`/`LICENSES/*.txt`; `native/managed-close/metadata.json` is an intended header exception, ordinary CMake/scripts/docs are not. `tarup` consumes the whole curated upstream directory, not only whichever files the last staging invocation copied.

## 9. Historical source references reviewed (2026-11-20)

- [joetoo-ai Step 1.9 HANDOFF](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/task_1.9/HANDOFF.md), [task README](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/task_1.9/README.md), [architecture](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/ARCHITECTURE.md).
- [CLI source: select_config/prepare_config_sources and source lookup](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/joetoo-kwin), [OpenRC user service](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/user-init.d/joetoo-kwind), [global service config](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/conf.d/joetoo-kwind), [POC override](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/poc-user-conf.d/joetoo-kwind).
- [Short per-run template](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/joetoo-kwin-per-run-template.conf), [long annotated template](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/joetoo-kwin-template.conf), [eselect module](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/eselect/joetoo-kwin.eselect), [configuration guide](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/docs/configuration-reference.md).
- [Native KWin CMake](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/native/managed-close/CMakeLists.txt) and [native README](https://github.com/JosephBrendler/joetoo-ai/blob/0ec0234e589ce2b42bbfcfb6ebcec0207b627d60/workspace/projects/joetoo-kwin/native/managed-close/README.md).
- [Actual tarup source](https://github.com/JosephBrendler/joetoo-upstream/blob/master/dev-util/joetoolkit/devtools/tarup), [LICENSES.package example](https://github.com/JosephBrendler/joetoo-upstream/blob/master/dev-util/joetoolkit/LICENSES.package), [COPYRIGHT.exceptions example](https://github.com/JosephBrendler/joetoo-upstream/blob/master/dev-util/joetoolkit/COPYRIGHT.exceptions), [joetoo_license.eclass](https://github.com/JosephBrendler/joetoo/blob/master/eclass/joetoo_license.eclass), [joetoolkit ebuild precedent](https://github.com/JosephBrendler/joetoo/blob/master/dev-util/joetoolkit/joetoolkit-1.0.18.ebuild).
- [Gentoo ebuild/REQUIRED_USE reference](https://devmanual.gentoo.org/eclass-reference/ebuild/index.html); [FreeRDP flags](https://packages.gentoo.org/packages/net-misc/freerdp), [KIO extras flags](https://packages.gentoo.org/packages/kde-apps/kio-extras), [QtTools qdbus](https://packages.gentoo.org/packages/dev-qt/qttools).
