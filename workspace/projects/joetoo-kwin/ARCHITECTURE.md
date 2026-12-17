# joetoo-kwin — Version 1 architecture

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

This document defines the architecture, design requirements, component
responsibilities, interfaces, operational contracts and safety invariants
of joetoo-kwin Version 1. It describes the system independently of its
incremental development sequence. Section 12 records Version 2 considerations,
not an approved implementation plan. The accepted current V1 release is
0.1.4; V1 maintenance is closed and V2 remains unopened. Administrative
closure is designated for approval and merge into `main` via [PR #45](https://github.com/JosephBrendler/joetoo-ai/pull/45).
See the development
repository [production acceptance record](archive/task_v1_0.1.4/production-release-acceptance-evidence-2026-12-16.md).

The [source distribution README](README.md), [user manual](docs/joetoo-kwin_user_manual.md)
and [configuration reference](docs/configuration-reference.md) describe usage
and configuration. The Version 1 development plan, historical acceptance
records and active assignments are maintained separately in the
[joetoo-ai development repository](https://github.com/JosephBrendler/joetoo-ai/tree/main/workspace/projects/joetoo-kwin).

## 1. Purpose and release boundary

Replace the legacy X11 `xdotool_open_windows`, `xdotool_close_windows`, and
`xdotool_sizemove_this_window` workflows with `joetoo-kwin` on KDE Plasma/KWin
under **X11 and Wayland**. Support interactive local shells, declarative
multi-desktop launches, independently manageable SSH and graphical windows,
and conservative managed closure.

Version 1 requires an OpenRC-supervised `joetoo-kwind` management daemon and
reliable activation/reconnection of resident KWin JavaScript.

## 2. Supported operating environments

The target is Gentoo Linux with KDE Plasma/KWin and an OpenRC user session.
Wayland and XWayland are core; legacy native X11 is supported when the separate
native-X11 effect is built and installed. See §3 for SDK compatibility and §13
for distribution requirements.


## 3. Components and ownership

| Component | Intended name | Owns | Must not do |
| --- | --- | --- | --- |
| Public Bash CLI | `joetoo-kwin` | Options, configuration selection and orchestration through private planning/launch helpers, reporting | Infer ownership from class; kill unrelated processes; duplicate broker authorization |
| Broker daemon | `joetoo-kwind` | Session D-Bus API, authenticated transactions, managed registry, result history, checkpoint and reconciliation coordination | Parent or supervise SSH/Konsole sessions; independently calculate layout geometry |
| OpenRC user service | `joetoo-kwind` | Broker process supervision and user-session lifecycle | Terminate managed applications on service stop |
| KWin resident JavaScript | `joetoo-kwin-resident.js` | KWin observations, exact UUID resolution, window placement, one-shot stacking/focus and observed state | Own launch configuration; grant native close authority; infer transport connection from window presence |
| Configuration/profile | `joetoo-kwin.conf` | Desired layout and configurable operational parameters, user override plus system fallback | Persist transient PID/UUID identity or credentials |
| Native C++ KWin effect, separately built per compositor | `joetoo_managed_close.so` | Authenticated actual-window inspection, exact UUID identity and graceful managed close of Wayland/XWayland; optional legacy native X11 | Own launch configuration, supervise clients, or force-kill windows |
| X11 protocol helper executable | `joetoo-kwin-close-x11` | Bounded XCB lifetime fence and graceful `WM_DELETE_WINDOW` for XWayland/native X11 | Act as a KWin plugin, adopt an unverified window, or kill applications |

### Bash CLI, planner and launch helpers

The public command is an orchestrator, not a second implementation of geometry,
identity or transport policy. Its trusted private Bash components separate plan
calculation from launch dispatch:

| Source | Architectural responsibility |
| --- | --- |
| `joetoo-kwin` | Parse options, choose configuration, coordinate confirmation and report outcomes. |
| `libexec/joetoo-kwin-plan-functions` | Validate launch plans and calculate shared desktop/slot geometry and layout policy. Interactive movement and planned placement must not acquire divergent calculations. |
| `libexec/joetoo-kwin-launch-functions` | Dispatch validated, authorized launches and coordinate broker registration, placement and bounded results. |
| `libexec/joetoo-kwin-session.bashrc` | Preserve the interactive Bash and SSH-session handoff contract in managed Konsole windows. |

These helpers do not grant ownership of an existing window merely from a
class, caption or PID. The broker and KWin-side verification retain their
separate authority. Source-checkout and installed private-helper lookup must
both work; see §13 for installed-system isolation requirements.

### Python runtime modules and their boundaries

`libexec/joetoo-kwind` is the non-root Python broker. Its sibling modules
implement bounded parsing, state models, transactions and resource-specific
operations; they are **not** independent sources of authority over unmanaged
windows. Grouping below describes responsibility rather than declaring each
file an independently started daemon.

| Subsystem and source files (`libexec/`) | Responsibility and limit |
| --- | --- |
| `joetoo_kwin_registry.py` | Managed window/request state model and validated transitions. It does not observe KWin or grant adoption/close authority. |
| `joetoo_kwin_build_info.py` | Compare active compositor SDK record, host CPV and running KWin; shared startup/mutation guard and independent service/CLI status report, not loaded-effect ABI proof. |
| `joetoo_kwin_readonly.py` | Validate/render `-s`/`-i`/`-l` replies and select an unused logical slot for `-L`; provide shared safe original-recipe projection for broker and informational `-l`; no D-Bus calls, config sourcing or registry/window mutation. |
| `joetoo_kwin_managed_close.py` | Broker-owned authenticated close transactions and outcome handling; native effect confirms actual-window identity; no broad process killing. |
| `joetoo_python.py` | Application-independent shared Python primitives; initially private to joetoo-kwin, with stable public imports and no consumer dependencies. |
| `joetoo_kwin_recovery.py`, `joetoo_kwin_persistence.py` | Authenticate and reconcile same-session checkpoint candidates; validate, privately persist and restore last-good recipes. Disk records alone do not reestablish current-window authority. |
| `joetoo_kwin_launch_resources.py`, `joetoo-kwin-exposure.py` | Validate local paths and provision desktops within the launch contract; predict rectangle exposure, not actual compositor hit testing. |
| `joetoo_kwin_rdp_target.py`, `joetoo_kwin_rdp_launch.py` | Offline RDP endpoint/sizing/security validation; client-specific SDL FreeRDP launch, readiness and correlation. Placement does not prove remote login. |
| `joetoo_kwin_vnc_target.py`, `joetoo_kwin_vnc_launch.py`, `joetoo_kwin_vnc_identity.py` | Offline VNC-over-SSH validation; owned tunnel/viewer supervision and positive X11/XWayland viewer-role observation. Neither an authentication popup nor class matching alone proves identity. |
| `joetoo_kwin_sftp_target.py`, `joetoo_kwin_sftp_advisory.py`, `joetoo_kwin_sftp_capability.py` | Offline SFTP URL normalization; optional post-confirmation endpoint advisories; local KIO worker capability discovery. Advisory findings do not veto a launch; missing or uncertain local SFTP capability stops preflight. Neither proves authenticated SFTP usability. |

The broker owns D-Bus transaction authority, registration and the distinction
between **observed**, **positively managed**, and **currently verified** windows.
Resource helpers may gather evidence or supervise their own short-lived client
processes, but they cannot promote ambiguous observations into authorization.
OpenRC supervises the broker, **not** managed SSH, Konsole, VNC or RDP clients;
a broker restart must not close those clients. Offline validators must not
initiate network or graphical side effects. The source selection is maintained
in the [single curated `MANIFEST`](MANIFEST); the installed-file mapping and
required sibling-module completeness are separate requirements (see §13).

### Incubating shared Joetoo Python infrastructure

`libexec/joetoo_python.py` is the initial general-purpose Python counterpart
in purpose (not a direct translation) to `script_header_joetoo`. Its first
public function, `is_exact_int(value)`, accepts exactly the built-in `int`
type, not bool, IntEnum or other subclasses. Callers retain their own range,
protocol, authority and error policies. The library must not import KWin,
D-Bus, consumer modules or perform application initialization on import.

During Version 1, source-tree and installed Python consumers use the same
`from joetoo_python import is_exact_int` sibling import; ship the library in
the same private libexec directory. Do not add consumer-specific sys.path
modifications for this library. The existing broker test-loader bootstrap
remains unchanged. Eventually a separately maintained and packaged Joetoo
Python library may supply the same module through Python's site-packages;
remove the private copy and declare the appropriate package dependency at
that transition, validating module origin and supported Python versions.
Do not create an independent package or extract further utility functions
until justified by actual consumers and explicit maintainer authorization.

### Configuration and selection ownership

CLI launch configuration (including per-run `-f`, selected profiles, system
fallback and additive defaults) is distinct from the OpenRC user-service
configuration and its administrator/account overrides. `eselect` selects a
user launch profile; it does not start the broker or authorize changing a live
window. No package installation may create/overwrite HOME configuration,
select a profile automatically or start/enable a user service. The effective
layering, inactive examples and configuration interfaces are defined by the
[configuration reference](docs/configuration-reference.md) and §13.

### Principal control and evidence paths

1. The CLI and trusted Bash helpers validate intent and, where necessary,
   obtain explicit confirmation before dispatching a managed launch/operation.
2. The broker authenticates requests, maintains the managed registry and
   coordinates KWin-resident observations and exact-UUID placement outcomes.
3. Client-specific Python helpers validate targets or manage the bounded
   application-side lifecycle; transport/authentication results remain
   independent from local window placement and ownership.
4. For managed close or authenticated same-session identity, the broker uses
   the loaded native effect, which checks actual compositor-window identity.
   The XCB helper is used only for the appropriate X11/XWayland close path.
5. Read-only queries report validated broker state; snapshots and historical
   records do not silently adopt a new KWin session or authorize destruction.

### Native compiled components: two plugin variants, one protocol helper

**The C++ component is not solely for legacy native X11.** It provides the
compositor-authenticated identity checks used by managed close and same-session
recovery, for native Wayland and XWayland windows. The same plugin source can
also be built separately for a legacy native-X11 KWin session.

| Build source | Installed artifact | Role |
| --- | --- | --- |
| `native/managed-close/adapter.cpp`, built with `KWin::kwin` | **Wayland** `joetoo_managed_close.so` | KWin effect plugin loaded *inside `kwin_wayland`*. Inspects and gracefully closes both native Wayland and XWayland windows. |
| **Same** `adapter.cpp`, built separately with `KWinX11::kwin` | **Legacy native-X11** `joetoo_managed_close.so` | A *different compiled variant* loaded inside `kwin_x11`. Installed in the separate `kwin-x11` plugin directory. |
| `native/managed-close/x11.cpp`, built with `libxcb` | `joetoo-kwin-close-x11` | A standalone **executable protocol helper**, launched by either plugin for X11-protocol close; also needed on Wayland for **XWayland** windows. |
| `native/managed-close/CMakeLists.txt` | Build definitions | Selects the SDK, linked compositor target, installed plugin namespace and helper path. |

The temporary compiler outputs `adapter.o` and `x11.o` are **not** the
installed plugin or helper. The two plugin variants share a basename but are
separate, SDK-specific `.so` binaries and **not interchangeable**. The helper
is an ordinary executable, **not a plugin**, and does not depend on `KWinX11`.

**Compiling does not require running graphics.** An `emerge` can build from SSH
or a text console. CMake finds the installed KWin SDK's headers, libraries and
CMake package metadata; the build does not inspect the caller's `DISPLAY` or
require a session bus. Only *loading and using* the finished effect requires a
compatible running KWin compositor. The effect is not loaded automatically by
compilation or package installation. At explicit OpenRC user-service startup,
after the build-info guard, the service pins the unique KWin D-Bus owner,
checks support and loaded state, loads `joetoo_managed_close` only if needed,
and boundedly verifies loaded state and matching ownership of
`org.joetoo.KWinCloseNative`. Failure blocks broker startup. A lost load reply
is not proof of failure; readback determines readiness. Ordinary broker stop
and restart do not unload the effect. This is not an ebuild hook or an
implicit graphical login configuration change.

**Control and identity boundaries:**

1. `joetoo-kwin -d MANAGED_ID` or `-x` requests a preview; the non-root Python
   broker authenticates the caller and only proceeds after explicit confirmation.
2. The broker calls the **loaded C++ effect** through the private D-Bus service
   `org.joetoo.KWinCloseNative` at `/org/joetoo/KWinCloseNative`. The effect
   rechecks the compositor's original UUID, PID, class, backend and closeability.
3. For **native Wayland** windows the effect calls `EffectWindow::closeWindow()`.
   No standalone helper runs.
4. For **XWayland** windows inside Wayland, and for X11 windows under the
   optional legacy native-X11 plugin, the effect starts `joetoo-kwin-close-x11`.
   This helper establishes a short, authenticated XCB lifetime fence and sends
   only `WM_DELETE_WINDOW`, not a force-kill or process signal.
5. Native status/disappearance evidence returns to the broker, which owns the
   transaction and registry. A refused or uncertain close is not success.

The effect's four private methods are `Inspect(uuid)` (positive original-window
identity/closeability), `Terminal(pid)` (unique terminal hint), `Close(...)`
(authenticated single-window graceful dispatch) and `Status(token)` (native
outcome). **Same-session recovery also calls `Inspect()`**; losing
this plugin affects authenticated recovery verification as well as managed
close, *including native Wayland windows*. The KWin resident JavaScript is a
separate component responsible for observation, placement and focus.

**Three distinct APIs:** KWin's **C++ effects API** (`KWin::Effect`,
`EffectWindow`, `closeWindow()`) is linked into code running *inside* KWin.
The public D-Bus `org.kde.KWin` `/Effects` service requests loading installed
effects; it does not itself expose those C++ functions. The private
`org.joetoo.KWinCloseNative` D-Bus interface is implemented by our loaded
C++ effect and accepts authenticated broker requests.

**SDK ABI and transition:** KWin effect factories carry version-specific
loader identity, so a plugin built against one KWin release may be rejected
by another. Select the installed SDK automatically, with an optional exact
version override for controlled tests. Persist each effect's SDK version and
Gentoo package revision as package-owned build data. Check installed and running
KWin at service start and CLI graphical mutations; revision drift warns,
incompatible or stale runtime versions require remediation. Rebuild from source
following KWin upgrades. The qualified development baseline is 6.7.6, not a
permanent exact-version build dependency; newer SDKs require qualification.
Plasma 6.8 qualification is not a prerequisite for the initial Version 1 release.
When the pinned same-user Wayland compositor denies `/proc/PID/exe`
access, corroborate its D-Bus operation mode/version with readable
procfs process identity. Installed executable metadata demonstrably
newer than the estimated process start requires a graphical restart.
The timestamp check is conservative, not inode proof, and wall-clock
changes limit it. Matching required build/installed/running versions
with protected executable freshness report WARN, not MATCH; known
mismatch, missing records or failed identity checks still block.
Restart the graphical session after KWin package changes, including
same-version replacements. No elevated privileges are required.
Unavailable native identity and close functionality must fail closed; ordinary
KWin title-bar close buttons are unaffected. Native Wayland managed close and
recovery identity depend on the effect as well as XWayland close.

**Wayland, XWayland and legacy native X11:** retirement of the standalone
`kwin_x11` desktop does not retire XWayland. The Wayland effect and the common
XCB helper are mandatory. The separate legacy native-X11 effect is controlled
by the default-on Version 1 `x11` USE flag. CMake builds the helper unconditionally
in the Wayland configuration; `JOETOO_KWIN_X11_BUILD_HELPER` permits explicit
inclusion in a native-X11 development build and defaults to OFF. Production
installs one helper, not one copy per compositor. No extra plugin is needed
for XWayland. See [native managed-close](native/managed-close/README.md).

**D-Bus compatibility:** The service `org.joetoo.KWinBridge`, object
`/org/joetoo/KWinBridge`, and established method signatures are compatibility
contracts. Additive, specifically approved methods may extend this interface.

**Service lifecycle:** Broker restart must not kill Konsole, SSH or graphical
clients, close their windows, or relaunch them as a side effect. The resident
and broker shall synchronize a complete observed-window inventory on startup
and reconnection without adopting observations as managed windows. The manual
`joetoo_bridge_observe` shortcut remains diagnostic. Private same-session
checkpoint/reconciliation does not authorize adoption of stale identities
after a new KWin session.
The CLI must not invoke root-level SSH or require root for GUI management.

**Configuration discovery (accepted and implemented):** Explicit `-f FILE`
wins. Without `-f`, use
`${XDG_CONFIG_HOME:-$HOME/.config}/joetoo-kwin/joetoo-kwin.conf` when present;
otherwise fall back to `/etc/joetoo-kwin/joetoo-kwin.conf`. A present but
unreadable/invalid user file must not silently fall back. `XDG_CONFIG_HOME`
need not be set; its standard default is `$HOME/.config`.

**Control surface versus managed windows:** joetoo-kwin's control surface is not inherently a managed window, and it is not inherently singular. The OpenRC service and its broker must be initialized by an entity the broker does not manage, but afterward, any terminal or command line interface with access to the user's login shell can be used to control additional joetoo-kwin actions. "Managed" is an attribute assigned to positively identified application windows through authorized launch transactions. An existing Konsole, KDE application launcher, panel shortcut, or future graphical control interface may initiate those transactions without becoming managed itself. Explicit enrollment of preexisting windows, if implemented later, requires a separately approved identity and ownership contract. Graphical launch entry points must preserve the established confirmation and reporting safeguards.

**Packaging obligation:** Distribute documented configuration templates and
provide ebuild post-install guidance for optional per-user configuration.
Do not populate HOME, overwrite user configurations, or modify shell login
files during package installation. See §13 for the package boundary.

## 4. Identity, ownership, launch configuration, and transactions

### Runtime identity

| Identifier | Assigned by | Meaning | Lifetime |
| --- | --- | --- | --- |
| `run_id` | joetoo | Optional coordinated-run identifier | Execution/reporting |
| `request_id` | joetoo | One operation or transaction | Operation and bounded result history |
| `managed_id` | joetoo | Human-readable registered-window alias, e.g. `win-004` | Registered instance |
| `window_uuid` | KWin | Identity of a real compositor window | Window/compositor lifetime |

Each active managed registration uniquely associates one `managed_id` with
one `window_uuid`. Neither a window title nor a bare managed alias proves
ownership for destructive operations. Linux PIDs and observation-source
identities are independent metadata. Runs need not be retained after completion,
and not every CLI operation needs a broker-visible `run_id`.

### Project-wide glossary and terminology

Use this glossary consistently in source comments, documentation, diagnostics,
tests and interface descriptions throughout the project. It defines concepts,
not a requirement to rename existing identifiers or protocol fields. In
particular, `slot` is derived by the planner and is *not* a positional field
in a `desktop_session_list` entry.

| Term | Meaning |
| --- | --- |
| `desktop` | Intended numbered KWin virtual desktop; actual membership is independently observed and may be changed by the user |
| `slot` | One-based position of an entry among **all entries for its intended desktop**, in configuration order; persistent logical launch association, not geometry or a terminal position |
| `program` | Supported local application/executable selected for launch |
| `mode` | Explicitly defined program-specific behavior or transport, e.g. `local`, `ssh`, or a later approved remote mode; acceptance of a descriptive label alone does not grant executable support |
| `target` | Program/mode-specific command, directory, hostname or endpoint; interpretation must be defined per supported combination |
| `layer` | Optional initial stacking/layout classification: `under`, `panel`, or `over`, independent of program and not a persistent keep-above/below rule |
| request | An instruction to perform an operation; distinguish a launch request, placement/move request and managed-close request by their purpose. |
| transaction | The lifecycle of executing a request, including authentication, preparation, execution, verification and terminal outcome. |
| job | An implementation object holding working transaction state, e.g. `CloseRuntime.job`; not a synonym for a reservation. |
| registration | A broker-owned association of a positively identified managed window, its managed ID, original request reference and logical desktop/slot. |
| reservation | A claim preventing conflicting use of a resource, especially a logical desktop/slot; a provisional launch may also reserve a slot. |
| observation | A report of window facts (identity, presence, geometry, etc.); historical or diagnostic observation alone grants no management authority. |
| inventory | A collection of window records; distinguish the resident's complete observed inventory from the broker's managed registry. |
| registry | The broker's managed registrations and associated request records/indexes; not every observed window is managed. |
| correlation | The matching of launch evidence to a specific newly observed UUID; a successful verified match can establish registration. |
| presence | Current knowledge of window existence: present, missing (observational absence) or uncertain; not the same as placement or transport state. |
| placement | A window's initial or requested positioning/desktop operation and its verified outcome, independent of logical slot association. |
| status | The reported state or outcome of a specific object or operation; qualify which dimension is meant. |
| retirement | Removal of a registration and release of its logical slot after authoritative absence; does not itself close or launch anything. |
| recovery / reconciliation | Reestablishing current trustworthy knowledge of historical registrations against the same authenticated KWin session. |
| checkpoint | Private, atomically persisted same-session runtime registration evidence; not a durable launch plan. |
| recipe / launch intent | Validated configuration describing how to create a new window, not its live identity or connection. |
| snapshot | Durable last-good collection of recipes and effective policy, independent of the runtime checkpoint. |
| restore | Explicit creation of new windows from saved recipes (`-r`), not replay of old live identity. |
| application session / connection | Application or transport lifecycle inside a managed window, independent of window ownership and placement. |

**Terminology debt:** existing source and documents sometimes use reservation
for close-transaction exclusivity, request/job/transaction interchangeably,
and profile for the selected user configuration. Distinguish observed
inventory from managed registry, and missing observation from verified
absence. Existing names (including `self.job`, `registration_retained`,
`reservations_retained`, and legacy compatibility identifiers) remain
unchanged unless a separate compatibility review warrants changes. Resolve
project-wide inconsistent usage in Version 2; do not turn this glossary
into a Version 1 identifier-renaming exercise.

### `desktop_session_list` grammar

A trusted Bash configuration defines an indexed array of pipe-delimited
strings. Each entry has four mandatory positional fields and one optional
fifth field:

`DESKTOP|PROGRAM|MODE|TARGET[|LAYER]`

`TARGET` can be the empty string only for approved program/mode combinations.
The fifth `LAYER` is optional: omitted means `panel`, retaining compatibility
with legacy four-field entries. Supported values are `under`, `panel`, `over`.
An explicit `panel` entry is different from an implicit panel for ordinary
layout-budget accounting where the current policy distinguishes them.

**The following recipe combinations include accepted configured RDP support.**

```bash
desktop_session_list=(
    "2|konsole|ssh|nuthuvia"
    "2|dolphin|local||under"
    "2|konsole|local|btop|over"
    "4|dolphin|local|Documents|panel"
    "4|dolphin|sftp|sftp://joe@nuthuvia.brendler/etc|panel"
    "4|vncviewer|ssh|ssh://joe@yorsqui/display/2|panel"
    "5|sdl-freerdp|rdp|rdp://joe@opi6plus01:3389|under"
)
# End of configuration
```

Here desktop 2 derives slots 1, 2 and 3; desktop 4 derives slot 1.
**There is no `slot` configuration field or sixth pipe-separated field.**
Desktop and slot together identify intended launch association, not an actual
compositor window. A caption such as `joetoo_konsole_3.1` may hint at desktop
3/slot 1 but is not a unique identity or ownership proof.

Entries may interleave desktops. Execution groups entries by desktop in the
order of each desktop's first appearance, retaining configuration order
within each group. Each desktop group finalizes its initial-layout transaction
before the next group begins. The planner assigns slot numbers before any
layer-based stacking reordering; moving a window never changes its slot.

### `TARGET` grammar

`TARGET` is interpreted together with the exact `PROGRAM|MODE` pair. It is **not** a generic executable argument string. Square brackets below indicate optional syntax, except brackets around an IPv6 literal (`[IPv6]`) are literal URI syntax. `[:PORT]` is a per-recipe decimal TCP port (1..65535), not a new pipe-delimited field. Ports not explicitly provided follow the selected application's documented default or its permitted transport configuration.

| `PROGRAM\|MODE` | `TARGET` syntax | Port and interpretation |
| --- | --- | --- |
| `konsole\|local` | `EXECUTABLE` | Executable **basename** on `PATH`, for example `btop`; no command arguments or port. |
| `konsole\|ssh` | `[USER@]HOST` | Hostname, SSH alias or user-qualified host. **No explicit `[:PORT]` syntax is currently supported.** Existing precheck probes TCP 22, even where SSH configuration could choose a different port; fix that mismatch separately. |
| `dolphin\|local` | `[DIRECTORY]` | Empty means home; absolute directories are literal; relative directories resolve against home. No port. |
| `dolphin\|sftp` | `sftp://[USER@]HOST[:PORT][/ABSOLUTE/PATH]` | Optional SFTP endpoint port; omitted uses Dolphin/KIO/SSH configuration (ordinarily SSH port 22). Missing path requests login directory; `/` requests remote root. |
| `vncviewer\|ssh` | `ssh://[USER@]HOST[:SSH_PORT]/display/N` or `ssh://[USER@]HOST[:SSH_PORT]/port/P` | `[:SSH_PORT]` selects the **SSH** port, not VNC. `/display/N` reaches remote VNC TCP `5900+N`; `/port/P` names remote VNC TCP `P`. The worker allocates the local loopback forwarding port, never the recipe. |
| `sdl-freerdp\|rdp` | `rdp://USER@HOST[:PORT]` | Explicit username required; omitted port means RDP TCP 3389. No password, query, fragment, path or arbitrary client switches. This pair is accepted and implemented in configured `-o` and single-recipe `-L`. |

URI parsers validate hosts (including bracketed IPv6 literals where supported), port ranges, user information and path rules **before** launch. They must reject embedded passwords and avoid reflecting untrusted targets or credentials in error messages. SFTP path encoding and VNC forwarding behavior remain client-specific. A `TARGET` URI does not supply the desktop, derived slot, layer or final geometry; those remain common planner responsibilities.


### Layer, focus and one-shot layout semantics

Initial bottom-to-top stacking is **`under → panel → over`**, with
configuration order preserved within each layer. The preferred focus target
is the last successfully registered `over`, otherwise the last successful
`panel`; an `under` entry is never selected as the automatic preferred focus
target. Focus is requested only if the target desktop is currently displayed.
KWin receives at most one focus activation request and its asynchronous
completion is observed for a bounded interval. Placement, stack verification
and focus outcomes are separately reported. No automatic desktop switch is
performed to realize focus. After initialization, KWin and the user control
raising, movement, resizing, focus and desktop assignment without continuous
layout restoration.

**Version 1 mission-completion control focus:** The preferred `panel`/`over`
focus chosen for configured
initial layout is a temporary, verified layout outcome, not the operator's
final focus destination. Launch operations are serialized; blocking
VNC/RDP authentication occurs on the launch desktop. At normal CLI
mission completion, an eligible original control Konsole is restored
to usable keyboard focus, including following configured `-o`, with
no automatic move to a target layout desktop. The request
is best-effort and must not change the original mission return code
or select a new arbitrary window. The current implementation has
no independent veto for user activation of another window during
a pending mission; such activation may be superseded. Do not
claim that case is protected or tested. More complex cross-desktop
navigation/parallel-launch focus policy belongs to future Version 2
design, not the Version 1 acceptance contract.

### Logical association, duplicate protection and actual state

Positive registration preserves original intended `(desktop, slot)` in the
broker. KWin independently reports actual desktop membership (possibly
multiple desktops), geometry, window presence, stacking and focus. A present
managed window blocks a second launch for its original `(desktop, slot)` even
when moved or resized. Repeated SSH destinations in *different* slots are
valid. Uncertain ownership/presence must not be assumed released. The launcher
checks conflicts during preflight and the broker checks them atomically at
submission; unmanaged visual overlap is a warning, not a managed-slot conflict.
Broker-side logic must not calculate planned geometry. Window presence is not
SSH/RDP/VNC connection state.

Interactive `-m` on a preexisting unmanaged window does not register it,
assign an intended slot or make it eligible for `-x`/`-d`.

### Launch, correlate and complete

1. Validate configuration, effective bounds, whole plan and unsupported
   program/mode combinations before any application/network side effects.
2. Acquire the invocation-wide coordination lock, inspect KWin inventory,
   reserve the exact request and launch the chosen local application without
   joining the broker's process group.
3. Correlate uniquely via new KWin UUID, trustworthy PID, class/desktop file
   and optional diagnostic hints; never adopt an arbitrary matching class.
4. Positively register the UUID, apply requested desktop/geometry, verify
   readback, then finalize each group with a bounded UUID-owned one-shot
   stacking/focus transaction.
5. Distinguish unmatched/ambiguous, application launch, geometry/stack/focus,
   and transport/authentication outcomes. Report partial completion accurately.
   Isolated known failures may permit subsequent entries; uncertain Busy or
   ownership/transaction state must stop further submissions.

### Configuration and operational bounds

User-adjustable operational parameters govern planning, capacity, geometry,
timing and transactions. `desktop_limit`, `dt_win_limit`, percentages/gutters,
`min_window_exposure_px`, and initial-focus observation timing are examples.
Each configurable value needs a documented default in
`joetoo-kwin-template.conf`, units and safe validation bounds. New remote
launch timeouts, retries and leases must follow the same principle.

The CLI passes effective parameters explicitly across the broker/resident
boundary rather than relying on shared Bash globals. New parameters must be
bounded and cannot compromise ownership or coordination. Preexisting hardcoded
timing should be inventoried and migrated in focused, compatible increments.
Configuration values do not confer managed ownership or make unsupported
program/mode combinations executable.

The V1 0.1.3 generic correlation settle policy is supplied through OpenRC
service configuration (`JOETOO_KWIND_CORRELATION_SETTLE_MS`, default 500 ms,
range 100..2000 ms). CLI placement and managed-registration polling use
`placement_poll_interval_ms` and `managed_registration_poll_interval_ms`
(default 100 ms; exact divisors of the respective 15 s and 5 s sleep budgets
in 10..250 ms). Reduced settle time is an explicit operator trade-off, not
permission to weaken identity checks or change broker deadlines. Remote-viewer
identity settlement remains separately bounded.

## 5. Working registry and operation outcomes

The broker logically maintains `observed_windows` (all KWin observations),
`managed_windows` (positively identified instances), bounded `requests`,
transient `runs`, future application-specific `application_sessions`, and
`graphical_context` (KWin/broker observation source). Exact Python data
structures are implementation choices. The broker observes changes and
processes explicit operations; it does not automatically restore planned
geometry after a manual change.

### Registry invariants

1. Registration requires a synchronized prelaunch inventory, unambiguous
   correlation with a new UUID, no material observation gap and confirmation
   the UUID is still present.
2. Only a broker-associated successful correlation grants managed registration;
   diagnostic observation, manual movement, and class/title similarity do not.
3. UUID and managed ID are unique and bidirectionally associated in the live
   registry; conflicting registration leaves prior records unchanged.
4. Window existence, initial placement, operation result and application
   session state are independent. A failed connection does not erase a
   successfully placed window, nor create a connected session.
5. Updates and removal use exact UUID observations. Missing/uncertain windows
   are not silently adopted under another UUID.
6. Managed status alone is not sufficient authorization for future destructive
   operations. Confirm current ownership/source before closure.
7. Multiple records and completed requests coexist; bounded serialization
   is allowed but no arbitrary fixed total window count is required.
8. Read-only `ListManaged`, `GetManaged` and `RegistryStatus` contracts remain
   available without granting new destructive access. `ListManaged` and
   `GetManaged` may add `launch_recipe` with the original desktop, slot,
   program, mode, target, layer and optional explicit frame. The broker projects
   display-safe fields from retained restore intent only, and the CLI validates
   them again; settings, raw recipe dictionaries and connection details are
   not exposed. Missing/invalid optional metadata does not invalidate the
   identity/reservation summary. The projection does not authorize export,
   restore, placement or closure.

### Independent state dimensions

| Dimension | Representative states |
| --- | --- |
| Request | `pending`, `running`, `succeeded`, `failed`, `timeout`, `ambiguous` |
| Window observation | `present`, `missing`, `uncertain` |
| Placement | `not_requested`, `pending`, `succeeded`, `failed` |
| Application connection | `not_attempted`, `connecting`, `connected`, `unavailable`, `exited`, `unknown` |

Actual API representations and transitions follow the implemented registry;
these are architectural dimensions, not a requirement for a new general
state-machine framework. Broker-lifetime IDs and same-session checkpoint/recovery
remain distinct from fresh-instance restore. A window may support multiple
application sessions over its life; generalized transport telemetry is not
part of Version 1.

## 6. Shared geometry, layers and visibility

`-c`, `-o` and interactive `-m l|r` share planner geometry calculations. The
broker must not independently generate placement coordinates.

### 6.1 Panel allocation and budget

The panel allocator supports one through four panel entries in ordinary
one/two/three-region layouts and the four-region two-by-two arrangement.
The terminal/panel region has a configurable total width, height, position and
gutters. `plan_defaults()` in `libexec/joetoo-kwin-plan-functions` is the
single authority for built-in values; the configuration reference and template
document those values, and trusted configuration layers can override them.
**Panel allocation is application-independent**: Dolphin can occupy a panel,
and Konsole can appear in an explicit `under` or `over` layer. The panel limit
applies to panel positions, not the number of accessible SSH connections.

An ordinary `dt_win_limit=4` implicit-entry budget is enforced; explicit
layers may increase the total window count with a warning without bypassing
the four-panel allocator or other safety limits. All configured windows
receive logical slot numbers, regardless of the physical allocator position.

### 6.2 Graphical regions and stacking

`under` and `over` share the configurable graphical region dimensions
(`graphical_left_percent`, `graphical_top_percent`,
`graphical_width_percent`, `graphical_height_percent`) and cascade offsets.
They are stacking classifications, not independent geometry regions. Their
percentages are of the full configured display, not the compositor work area;
no automatic panel/work-area deduction is implied. Configured graphical
cascades clamp to display edges rather than to a separate widget-safe region.
A graphical `under` viewer can sit behind four `panel` windows without
occupying a fifth panel position.
After positive registration, one bounded cohort transaction establishes and
verifies bottom-to-top `under → panel → over`, preserving entry order within
each layer. The last successful `over` or, absent that, last `panel` is
preferred focus when the group desktop is displayed. No permanent keep-above,
keep-below or continuous repair behavior is imposed.

### 6.3 Exposure and its limits

`min_window_exposure_px` is a configurable desired minimum exposed *logical
pixel* rectangle for graphical windows. Planner frame-rectangle predictions
warn about insufficient exposure and possible unmanaged obstructions; these
warnings are not proof of compositor-visible clickable regions and are not
ordinary launch failures. Decorations, scaling, reserved work areas, other
windows and real KWin stacking may affect actual usability. An ergonomically
unhelpful layout can still be technically valid. The obsolete proposed
`underlay_protrusion_percent` is **not** the accepted exposure contract.

### 6.4 Interactive movement and display limitations

The six accepted `-m` forms are `l|r`, `DESKTOP`, `DESKTOP l|r`,
`DESKTOP X Y`, `X Y WIDTH HEIGHT`, and `DESKTOP X Y WIDTH HEIGHT`.
Omitted desktop/position/size fields are preserved independently; the KWin
resident reads actual `frameGeometry`. These moves do not assign managed
slots. Default `screen_width`/`screen_height` remain explicitly configured,
**not autodetected**; multi-monitor output selection, work area deductions,
reserved panels and scale-aware clickable exposure need future specification.

## 7. Unavailable SSH is a valid placeholder

A configured unreachable SSH endpoint may still yield a correctly placed
managed Konsole with the **original local interactive Bash** and a manual
retry instruction. Use `ssh_wrapper` in the original `bash --rcfile` context;
`swr` has different wait/retry semantics and is not an automatic replacement.
Do not use `exec`, a replacement shell, mandatory tmux, root SSH or a new
always-enabled Konsole-sensitive D-Bus interface to simplify lifecycle.
A short bounded network probe must not suppress a usable placeholder.

Known isolated launch failures permit safe continuation; unresolved Busy,
ownership or transaction ambiguity stops further submissions. Preserve
already created windows and report partial success; do not automatically roll
back. Layout completeness means positively registered and placed requested
windows regardless of SSH connection availability. An unregistered or unplaced
required window makes the layout incomplete. `-r` creates new
connections/windows; it cannot revive old SSH processes. Application
connection and window management remain independent.

## 8. Recovery and restorable layout

Same-session reconciliation and fresh-instance restoration retain distinct
data representations, trust and verification contracts.

### 8.1 Private same-session checkpoint and reconciliation

Broker memory remains authoritative while the broker runs. The private,
atomically replaced runtime checkpoint at
`$XDG_RUNTIME_DIR/joetoo-kwin/managed-windows.json` stores validated
managed identities, desktop/slot reservations and bounded last-known metadata
for same-session reconciliation. It excludes credentials; historical PIDs,
UUIDs and observations never become standalone destructive authority.

On broker restart **within the same still-running KWin session**, reconcile
against the current authenticated compositor/source and exact live UUIDs.
Reconcile each historical registration according to the strength of current
evidence; verified-absent registrations do not retain slots indefinitely:

| Evidence | Outcome | Slot |
| --- | --- | --- |
| Verified present: prior positive registration and matching authenticated UUID/PID/class and native backend | Recover the registration and the minimal completed request reference needed by existing interfaces; historical presence flags and complete launch history are not prerequisites | Retain |
| Verified absent: current authenticated inventory/contiguous removal evidence and matching native Inspect absence | Retire the inactive registration; persist removal, without recycling managed IDs | Release |
| Evidence uncertain: incomplete, mismatched, unauthenticated or unavailable evidence | Preserve the candidate without granting destructive authority; reconcile again when possible | Protect |

The same verified-absence retirement rule applies during ordinary operation.
The resident's KWin windowRemoved event triggers ordered broker observation
and an exact-UUID native inspection, not continuous inventory polling.
Defer retirement while conflicting launch, placement or close work remains
active; a bounded deferred check may retry after normal work settles.
Unresolved native cleanup must not be bypassed. Both confirmed `-d` and
`-x` retire verified targets. Failed or unverified entries remain visible;
a missing observation alone is not permission to release a slot.

Neither broker stop nor checkpoint replay closes or relaunches applications.
A reboot/new KWin session is not an old-UUID recovery target; any later
restore uses fresh instances through the explicitly requested `-r`.
The durable last-good snapshot remains independent and unchanged by retirement.

The confirmed ordinary-user `-z` operation is an administrative recovery
operation based on the maintainer's original zap workflow: stop the broker,
validate and archive its obsolete runtime checkpoint, restart the broker and
wait for readiness. An obsolete checkpoint may contain retained registrations;
its historical compositor must be independently established as no longer live.
Reject current-process, live-historical, invalid or unproved checkpoints.
The broken broker's pre-reset availability, inventory and recovery
classification are not authorization prerequisites. Obtain normal operator
confirmation with `confirm_continue_or_exit()` before mutation; revalidate
checkpoint identity/bytes and verify the service and broker are stopped
before archival. Publish a private, uniquely named exact-byte archive under
XDG state `joetoo-kwin/checkpoint-archive/` before removing the active file.
Restart and boundedly poll for an empty, synchronized, recovery-ready broker.
Do not perform concurrent service administration. A failed archive preserves
the active checkpoint; a failed restart retains the verified archive.
Reset never closes windows, changes focus or modifies snapshots,
configuration or history. It is not a general force-clear operation.
The revised Bash reset is accepted in 0.1.2; installed P6 functional
qualification is complete on the tested KWin 6.7.6 hosts. A historical runtime checkpoint is not a durable restore
recipe.

### 8.2 Durable last-good launch plan and fresh-instance restore

The separate durable last-good store uses
`${XDG_STATE_HOME:-$HOME/.local/state}/joetoo-kwin/last-session.conf` as a
relative pointer to immutable timestamped snapshot files. Protocol 2 saves
normalized *launch intent*: verified managed recipes and shared effective
settings, **not** old UUIDs, PIDs, active connections, credentials or
operator-adjusted window geometry. Private modes, atomic publication and
configurable history retention protect the store. Legacy protocol-1 snapshots
remain readable/migratable. Partial, failed or empty arrangements cannot
silently replace last-good; `-d` and `-x` do not save or erase it.

`-S` explicitly exports a complete, authenticated, positively registered and
placed managed arrangement, refusing incomplete/missing entries; it does not
copy arbitrary unmanaged windows. `-S [HISTORY_DEPTH]` accepts a canonical
1..1000 retention override, otherwise using configured defaults; `-f` is not
accepted with `-S`. History depth is not per-launch policy. For protocol 2,
validate each original `desktop_limit` (including its own recipe desktop),
then reconcile only this setting to the maximum recorded ceiling. All other
effective settings must agree (no further normalization in Version 1); never change retained registry metadata. The
operator-defined ceiling is not KWin capacity or a provisioning count; the
resource helper provisions the highest required desktop. A rejected broker
export exposes only a fixed reason category, not arbitrary exception text.
`-r` validates the saved plan through the
normal preflight, confirmation and launch path, creating **new** windows,
identifiers and remote connections. A correctly placed unreachable-SSH
placeholder may be an eligible recipe; transport success remains independent
of layout validity. Restore never revives an old remote process.

### Recovery and restore boundary

The contract uses authenticated KWin source/UUID reconciliation for an unchanged
session and complete managed launch recipes for new-instance restore. It refuses
incomplete snapshots and occupied desktop/slot restores; manual frame adjustments
are not promised by `-r`. A fresh KWin session must never inherit destructive
authority over old UUIDs.

## 9. CLI contract

| Invocation | Intended action |
| --- | --- |
| `-c [-f CONFIG]` | Validate config and display a colorized dry-run plan without launching |
| `-f FILE` | Explicit configuration precedence, no implicit symlink edits |
| `-o [-f CONFIG]` | Confirm then launch and positively register/position managed windows |
| `-L DESKTOP PROGRAM MODE TARGET [LAYER]` | omitted/explicit `over` and verified one-shot `under`; `panel` unsupported, no live-desktop reflow |
| `-m l`, `-m r` | Two-panel active-window geometry on current desktop |
| `-m DESKTOP` | Change active window's desktop, preserve geometry |
| `-m DESKTOP l (or r)` | Two-panel placement on specified desktop |
| `-m DESKTOP X Y` | Change desktop/position and preserve size |
| `-m X Y WIDTH HEIGHT` | Change position/size and preserve desktop |
| `-m DESKTOP X Y WIDTH HEIGHT` | Specify desktop, position and size |
| `-x` | confirmed fixed-set progressive retirement of authenticated absences and verified graceful closes; retain failed/unresolved entries |
| `-z` | confirmed archival of obsolete different-compositor checkpoint and verified broker reinitialization; no window closure |
| `-d MANAGED_ID` | confirmed graceful close or verified absence of one authenticated managed registration; retire verified record/slot; retain failures/unresolved entries |
| `-l` | Read-only fixed-width managed inventory; indented original recipe at info verbosity |
| `-i MANAGED_ID` | Read-only detail for one validated managed ID; always displays original recipe or unavailable |
| `-s` | read-only broker/registry status |
| `-V` | Display package version and recorded KWin build provenance at notice verbosity; no broker, live compatibility check, plan or focus operation; no operands or `-f` |
| `-S [HISTORY_DEPTH]` | Complete verified private last-good launch intent and timestamped history; optional retention override; rejects `-f`; refuse incomplete saves |
| `-r` | preflight and confirm restore of saved recipes as **new** managed instances, never adopting old UUIDs or PIDs |
| `-v`, `-q` | Adjust verbosity using established joetoo CLI conventions |

`-L` uses the same logical fields as one `-o` recipe, supplied as **separate
positional arguments**: `DESKTOP PROGRAM MODE TARGET [LAYER]`. An omitted layer
defaults to `over`; explicit `over` and one-shot `under` are supported. Only
`panel` remains unsupported for `-L`, with refusal before launch. Configured
`-o` retains its `under`/`panel`/`over` classifications and implicit `panel`
default.

`-L` launches **one** new window, using the existing program/mode/target
validators, graphical-region geometry, confirmation, broker reservation,
positive exact-UUID registration, placement and cleanup machinery. It chooses
an unused logical slot without modifying any existing or retained reservation;
there is no sixth SLOT operand. It places the new window on its requested
desktop with **one-shot verified stacking**: `over` raises only the new exact
UUID; `under` lowers it beneath participating normal-layer peers, or raises
eligible peers in preserved order when the target desktop is inactive.
Neither creates persistent KeepAbove/KeepBelow. Protected/hidden/non-normal
peers do not define the `under` participation order. Existing peer geometry,
ownership and UUID identity are preserved; no live panel reflow or recascading
is permitted. Validate the operation before application/network side effects,
redact sensitive input, and fail closed if identity, source, placement or
stacking readback cannot be verified. Do not silently substitute `over` for
an unsupported `under` attempt.

Live reflow (needed to `panel` an additional window) beyond the `-L` contract
is deferred; see [Version 2 Considerations](#12-version-2-considerations).

The `-l` command displays the broker's **managed** inventory read-only as
aligned, fixed-width columns, **one row per managed record**. At minimum
include `MANAGED_ID`, `DESKTOP`, `SLOT`, `PRESENCE`, `PLACEMENT` and the
full `WINDOW_UUID`, clearly showing unresolved retained records and their
desktop/slot reservations. Verified-absent retired records no longer occupy
rows or slots. Human operators need the stable ID to refer to
other managed windows in future `-d`/close commands; listing must not
silently select, activate, or change any window. Preserve authoritative
broker status without inventing remote connection or authentication state;
distinguish an empty registry from unavailable or inconsistent broker state.
At `verbosity >= info`, show a second indented original recipe line per
record, or an explicit unavailable indication. `-i` always shows the validated
recipe fields and optional original explicit frame when available. These
presentations never expose arbitrary settings or infer current remote health.
Keep internal `-L` free-slot selection independent of display detail.

Retain `j_msg`, announce/act/report, `separator`, color styling, effective
`varlist`/`show_config`, and the script-header joetoo CLI conventions. A
configured launch presents its effective configuration/plan and seeks
confirmation **before** any application/network side effects. Preserve `mw`
and legacy convenience shorthands without introducing a second geometry
implementation.

## 10. Supervision, safety and identity invariants

1. A managed UUID must be correlated to a specific launch and validated against
   current authenticated native UUID/source before it is eligible for `-d` or `-x`.
2. A raw UUID or readable alias is not a standalone destructive capability.
3. Broker restart must not relaunch clients; application close must not imply
   broker shutdown.
4. Destructive operations, when authorized, must be graceful with confirmed
   removal, never arbitrary class matching or process-group killing.
5. The broker runs with ordinary graphical user privileges on the correct
   session bus, without privileged root SSH or system-wide OpenRC shortcuts.
6. Window, launch transaction and remote-session state remain independent.
7. Do not leak private credentials, host secrets or bearer tokens in public
   sources, arguments, D-Bus diagnostics or logs.
8. New remote viewers and tunnels must fail conservatively on uncertain
   ownership or authentication and clean up only processes they own.

## 11. Remote-resource integration contracts

Every supported `program|mode|target` recipe retains exact input validation,
separately bounded launch/placement/transport outcomes, positive managed
PID/UUID/source ownership, and safe owned-process teardown. Unsupported
recipes fail before confirmation and network/application side effects.

- **Dolphin SFTP:** validate `sftp://[USER@]HOST[:PORT][/ABSOLUTE/PATH]`,
  safely encode/redact URL components, and launch *local*
  `dolphin --new-window -- URL`. Preserve KIO/libssh authentication and host
  trust, not a second root-level SSH path. Post-confirmation reachability
  advisories separately test bounded DNS and TCP only when the *effective*
  endpoint can be established. Never run advisories in `-c`, before `-o`
  confirmation or during offline validation. Explicitly distinguish success,
  failure and indeterminate/not-attempted for each advisory; direct DNS/TCP
  may be misleading with SSH aliases, proxies or nonstandard transports.
  Failure/uncertainty **cannot block** a valid Dolphin/SFTP launch or turn a
  successful local placement into a claim of authenticated SFTP usability.
  No silent fallback to a local path is authorized.
- **TigerVNC-over-SSH:** validate
  `ssh://[USER@]HOST[:SSH_PORT]/display/N` (or `/port/P`) and use one owned,
  loopback-only SSH forward; no direct/raw VNC or competing TigerVNC `-via`
  tunnel. Positive persistent viewer-role evidence, original PID/UUID,
  compositor source and launch transaction are required; an authentication
  popup sharing a process/class is never silently adopted as the desktop
  viewer. Own and clean up only the forward/viewer processes of this launch,
  without broad PID/class killing. Viewer presence, network/authentication,
  and actual remote usability remain independent outcomes.
- **SDL FreeRDP:** first supported RDP peer, not a preferred/default over
  TigerVNC. X11 and Wayland have positive, client-specific viewer-role and
  exact-UUID selectors; configured serial launches require independently
  bounded readiness/placement/cleanup and verified safe continuation. Accepted
  built-in `rdp_security_protocol=nla` and `rdp_certificate_policy=strict`
  map to `/sec:nla` and `/cert:deny`; alternate supported `negotiate`/`prompt`
  are explicit configuration choices and do not turn permissive TLS into a
  default. Registration and local geometry never prove remote login or trust.
  For the qualified SDL3 3.32.1 client, smart sizing maps the initial local
  dimensions to `/size:` and remote dimensions to `/smart-sizing:`; when
  disabled, `/size:` specifies the remote dimensions and `/smart-sizing:off`
  disables scaling. The planner still owns the final decorated outer frame.
  Preserve configuration names and snapshot settings; do not automatically
  invert legacy values. See [configuration reference](docs/configuration-reference.md).

### Serial readiness, ownership and failure boundaries

The configurable defaults `rdp_registration_timeout_ms` and
`vnc_viewer_ready_timeout_ms` are both 300000 ms (five minutes). They bound
positive viewer identification, not a demonstrated password-entry state.
D-Bus, placement/readback and cleanup have separate finite bounds. Known-clean
failure permits continuation; Busy, unproved identity or unresolved cleanup
stops further submissions. Initial cohort stacking/focus includes successful
registrations only. Overall reporting distinguishes completed, failed and
skipped recipes; partial completion is not full success.

SDL registration uses one persistent authenticated launcher connection, the
original direct child and transferred private evidence descriptor. Numeric PID
reuse is not proof of identity. The stock native-X11 viewer-role selector is
best effort: a temporary marked viewer can survive the eligibility interval.
A subsequent replacement UUID must never be silently adopted. Renderer handover,
local registration and authenticated remote usability are distinct outcomes.

**Local RDP mission-directory lifecycle:** configured frontend/worker files
under `$XDG_RUNTIME_DIR/joetoo-rdp-*` are private temporary coordination and
diagnostic data, not registry or durable restore state. Retain active
missions. The worker may publish final `mission_resolved` evidence only
when its owned child has been reaped (or was never created) and resources
released; the frontend's matching `frontend_done` record establishes that
it no longer needs the files and whether handoff completed. A normal resolved
and consumed mission is removed by the worker; a bounded wait accommodates
fast exit before frontend receipt consumption. Subsequent actual launches
sweep positively resolved completed missions and bound resolved unsuccessful
diagnostics by `rdp_mission_retention_seconds=86400` and
`rdp_mission_retention_limit=20` (either zero retains none). These defaults
are temporarily parked in `plan_defaults()` and passed as scoped policy,
not as saved launch-recipe or registration-bound fields. Preflight is not
housekeeping; no scheduled service is required. Positive PID absence,
start-time mismatch or pidfd exit is distinct from failed inspection.
Missing final release evidence, unsafe contents or failed inspection do not
authorize deletion; report unresolved cases rather than prune by age alone.
Directory cleanup checks private identity and expected entries, does not
signal viewers, modify reservations or grant continuation authority. A
failed broker outcome does not by itself preclude resolved local cleanup.
Legacy directories without proof are not age-pruned. The retention threshold
is opportunistic, not a guaranteed time of deletion in an idle session.

RDP `negotiate` omits `/sec:` and `prompt` omits `/cert:`; neither weakens the
strict built-in defaults unless explicitly chosen. There is no forced TLS 1.3
default. See the [configuration reference](docs/configuration-reference.md).

### Managed close and retirement

A confirmed `-d MANAGED_ID` gracefully closes one exact managed window or
verifies its absence, then retires its record and slot. A confirmed `-x` uses
a fixed set and retires verified targets progressively. Both retain failed or
uncertain targets without force kill or false rollback. See §8.1 and
[native managed-close](native/managed-close/README.md).
The V1 0.1.3 CLI permits up to 1,048,576 characters at the three aggregate
managed-close response decode sites; other decode and native authorization
bounds remain unchanged. This is a report capacity correction, not broader
close authority.

### CLI and application diagnostics (V1 0.1.4)

The ordinary-user CLI uses the existing `script_header_joetoo` `j_msg`
logging policy; `LOGGING`, `logFile`, `loglevel` and `verbosity` are operator
settings, not new broker state. The default CLI log and separate shared
Konsole/Dolphin/VNC application log are user-private, append-only files
beneath the absolute XDG state base (otherwise `$HOME/.local/state`). The
existing configuration order selects overrides; `-v`/`-q` still adjust
terminal verbosity independently of loglevel. Help/version and early
configuration/argument diagnostics do not initialize logging. No sudo,
interactive repair or automatic rotation is introduced.

Only the launched graphical application's inherited stdout/stderr are
redirected. Konsole's interactive shell retains its own PTY; the actual
child PID, launch lock FD 9 closure, and broker correlation are unchanged.
The VNC frontend opens the application log and passes standard output/error
to the existing worker and viewer; its JSON stdout and transient status,
SSH tunnel and cleanup ownership remain separate. Existing RDP per-mission
logs are unchanged. If a log cannot be prepared/opened, report the problem
and preserve ordinary operation (generic terminal output or VNC DEVNULL).
File permissions and handling limits are in the
[configuration reference](docs/configuration-reference.md#cli-and-application-logging).
No display-event correction or Qt message filtering is implied.

### Structured responses and placement verification (V1 0.1.4)

For structured optional-move request IDs and managed snapshot export, keep
qdbus6 stdout separate from stderr and retain command status. Validate the
request ID before dispatch/polling; never retry or dispatch on an invalid
submission. Nonfatal move diagnostics remain distinct from response data.
Successful snapshot export with diagnostics produces a sanitized warning via
`j_msg`; private diagnostic text is not published. Preserve existing refusal,
last-good snapshot, identity and authorization contracts.

Requested floating frame confirmation accepts an inclusive absolute
one-logical-pixel difference for each requested x, y, width or height.
Require finite valid frame values and preserve the actual observed fractions;
no rounding or extra retry/deadline extension. Identity, observation source,
desktop/sticky state, managed ownership and omitted-field preservation remain
exact under their existing contracts. This tolerance is not general geometry
normalization or multi-output support. Report successful placement identity
and available before/after detail separately at result severity; unfamiliar
broker response formats retain their text. AAR completion precedes result
detail. Local viewer outcome is not remote authentication/usability.
See [corrective native evidence](archive/task_v1_0.1.4/native-corrective-acceptance-evidence-2026-12-15.md).

### Inotify launch-resource advisory (V1 0.1.4)

Before launch confirmation and each individual launch attempt, the
ordinary-user resource helper attempts an empty inotify instance with
close-on-exec, closes the descriptor immediately and adds no watches.
Healthy results are silent; the launch orchestrator deduplicates identical
warnings per invocation using existing `j_msg` severity and log settings.
The probe is point-in-time evidence, not a reservation, and never vetoes
launch. EMFILE requires distinguishing probable user instance exhaustion
from process FD exhaustion or ambiguous allocation failure. Other resource
errors and unavailable probes do not imply an inotify limit increase.
When appropriate, report the validated current kernel instance limit and a
bounded doubled suggestion with administrator-only temporary/persistent
configuration advice. No automatic sysctl change, privileges, monitoring,
new state in recipes or broker, or dry-run/snapshot probe is introduced.
See [configuration reference](docs/configuration-reference.md#inotify-launch-resource-advisory)
and [M05 evidence](archive/task_v1_0.1.4/m05-resource-advisory-evidence-2026-12-15.md).

## 12. Version 2 Considerations

These explicitly deferred or exploratory changes are not Version 1 requirements,
release blockers or an approved Version 2 implementation plan. Current Version 1
contracts remain authoritative; demonstrated correctness defects are not deferred
merely because related maintainability improvements are listed here.

### Settled deferrals and design principles

1. **Individual close-and-retire `-D MANAGED_ID`:** unnecessary because `-d`
   retires a verified closed/absent registration. `-L` already supplies
   one-window launch; a separate `-a` is unnecessary.
2. **Concurrent interactive remote launches (historical Option D):** consider
   independently keyed pending VNC/RDP viewer registrations so human
   authentication can finish in an order different from recipe order. Any
   consolidation of RDP and TigerVNC viewer-readiness/placement must preserve
   each client's distinct role-identity and SSH/TLS/transport policies and
   avoid a speculative generic plugin framework. Keep version 1's accepted
   serial behavior unless a measured need warrants change.
3. **Managed live-layout reflow:** `-L` intentionally supports only `over` and `under`;
   panel live placement and rebalancing/reordering existing managed
   *and unmanaged* windows are deferred. Do not equate an initial configured
   `-o` layer with authority to rearrange windows later. A future explicit
   reset-to-intended-layout action requires separate user intent and rules for
   changed geometry/slots.
4. **Broader managed applications:** assess QTerminal, Krusader, FileZilla,
   Nautilus, Nemo, Remmina, KRDC and other clients individually, not from
   installed status alone. Require real launch/window role/transport trust
   proofs. `mc` is text-mode and would run inside a managed terminal, not own
   a KWin window by itself.
5. **Optional broader session status/reconnect:** distinguish one window
   across multiple remote/application sessions and fresh reconnects from the
   live KWin window. Never claim remote usability merely from local placement;
   no general transport telemetry framework is required for version 1.
6. **Performance refinement:** measure startup, D-Bus, launch/placement,
   polling, CPU/memory and human-visible latency; pursue bounded changes
   only on real measurements, preserving X11/Wayland safety and regression
   behavior. Version 2 optimization does not postpone version 1 correctness.
7. **Non-KWin backends:** possible separate evaluation of shared Bash
   planning for LXQt/GNOME, without promising KWin-specific identity/movement
   support or version 1 portability.
8. **User focus changes during a mission (accepted Version 1 limitation):**
   An operator may activate another window while a launch is in progress.
   Managed launch/stacking actions normally use verified window UUIDs and
   guard focus-sensitive stages; active-window commands such as `-m` instead
   select whichever window is active when captured. An intervening click may
   change such a command's target, interrupt a guarded layout step, or be
   overridden by final restoration of the originating Konsole's focus.
    This is an accepted Version 1 limitation.
   Consider stronger activity-aware coordination in Version 2 if needed.

9. **Managed-close implementation boundaries:**
   Version 1 intentionally keeps `CloseRuntime`'s authenticated preparation,
   exact identity matching, native dispatch and uncertain-cleanup rules in one
   auditable broker-owned state machine. Extensive documentation and multiline
   guards make this module exceed 1,000 lines; line count alone is not a
   Version 1 correctness defect. Consider, in Version 2, extracting smaller
   phase-specific callback and deadline helpers, and narrowing exception
   handlers where verified D-Bus/GLib/process error contracts permit it.
   Evaluate a minimal, explicit broker-to-close internal interface for
   conflict admission, authenticated session-bus access, transferred ProcessFD
   disposal and bounded history policy, rather than publicly renaming current
   underscore-prefixed implementation members. Prove that any decomposition
   preserves pinned unique KWin ownership, complete per-target identity
   revalidation, non-overlap with launch/placement, no-force close semantics,
   and `cleanup_uncertain` reservation retention; establish focused negative
   regression and native X11/Wayland evidence before adoption. This is a
   maintainer decision for Version 2, not an approved Version 1 refactor.

10. **Centralized configuration defaults and validation bounds:**
   - Version 1 duplicates the six `managed_close_*` built-in
   defaults in Bash `plan_defaults()` and Python `DEFAULTS`, and their
   permitted numeric ranges in Bash `validate_close_settings()` and Python
   `BOUNDS`. The managed-close CLI currently obtains its initial values
   from Python `--defaults`, applies trusted configuration overrides, and
   validates the effective settings through Python `--settings`; ordinary
   launch-plan validation also uses the Bash definitions. Configuration
   templates and reference documentation repeat these values for users.
   Although the current values agree, independent definitions create a
   maintenance risk when defaults or bounds change.
   - For Version 2, evaluate a single authoritative, language-independent
   specification for configurable policy defaults and validation bounds
   across Bash, Python, JavaScript and C++ where applicable. Consider
   generated language-specific constants, shared declarative data, or
   automated consistency checks; select an approach only after examining
   packaging, startup dependencies and maintenance costs. Preserve
   independent validation at security and IPC trust boundaries, existing
   configuration override precedence, and the distinction between
   user-configurable policy and internal protocol or safety constants.
   - Version 1 should maintain consistency between existing definitions,
   templates and documentation, with explicit parity checks where useful.
    Centralization is a Version 2 design consideration.
   - Resolve the temporary pending-configuration-disposition settings in
     `joetoo-kwin`, `plan_defaults()` and the OpenRC service: reset/service/
     D-Bus/readiness budgets, ordinary placement and registration polling,
     detail reply size and maximum history depth, RDP diagnostic age/count,
     and native effect startup bounds. Decide which are configurable policy
     versus internal safety constants; reconcile duplicate defaults, bounds,
     validation, templates and documentation. Do not add housekeeping policy
     to durable launch recipes or require launch config for administrative reset.

11. **Recovery and snapshot implementation boundaries:**
    Version 1 keeps checkpoint durability, authenticated compositor identity,
    revision/generation fencing, native inspection and recipe-only export in
    the broker-owned `Recovery` adapter. For Version 2, evaluate smaller
    phase-specific reconciliation/authentication components and clearer
    broker-private registry interfaces, rather than decomposing a transaction
    solely to satisfy pylint complexity thresholds. Consider consolidated
    bounded, duplicate-key-rejecting native JSON reply decoding and stronger
    saved-session field-type validation after checking actual trust boundaries,
    compatibility and regression evidence. Preserve exact ProcessFD identity,
    fail-closed checkpoint writes, native KWin owner pinning, historical-only
    reservations and the distinction between `ready` and verified presence.
     These are future maintainability/design evaluations. Any demonstrated
     `inventory().received()` partial-update inconsistency or loss of a
     `cleanup_uncertain` close reservation is a Version 1 correctness issue,
     not a Version 2 deferral.

12. **Persistence validation and publication cohesion:**

    - Evaluate decomposition of `joetoo_kwin_persistence.intent()` into
      smaller helpers for recipe schema and logical reservation validation,
      program/mode-specific target validation, optional frame policy and
      effective configuration settings. Preserve validation order where
      significant, exact data contracts, credential redaction and rejection
      of incomplete or unsafe restore metadata.
    - Evaluate decomposition of `publish_snapshot()` into smaller units for
      history naming, private history-file creation and post-publication
      pruning, retaining explicit transaction ownership. Preserve private
      directory and writer-lock lifetime, monotonic history naming, atomic
      last-good selection replacement, legacy migration, and the distinction
      between pre-publication cleanup and post-publication warnings.
    - Require negative regression and failure-injection tests before either
      decomposition. Complexity thresholds alone do not justify restructuring.
    - Demonstrated descriptor leaks or incorrect failure handling are Version 1
      correctness issues, not Version 2 deferrals.

### Additional P6 maintainability considerations (Version 2)

- Evaluate common CLI operand validation/normalization for `-m` and `-L`
  (including `validate_move_operands` / `validate_launch_operands` concepts)
  and a clearer `getopts` grammar for required `-d`/`-i` operands and optional
  `-S` history depth. Preserve signed coordinates, existing argument forms,
  confirmation and exit statuses; no Version 1 grammar change is implied.
- Consider a shared Joetoo announce-act-report helper rather than duplicating
  action/reporting status handling; preserve AAR bitmask semantics and
  distinguish action failure from reporting failure. Evaluate better move
  refusal diagnostics where recovery/placement Busy is currently generic.
- Consider targeted decomposition of RDP `_prune_resolved_missions()`
  (24 branches, 20 locals, 68 statements before local lint suppressions),
  `_finish_worker_mission()`, `configured_worker()` and
  `configured_frontend()`. Preserve positive exit/resource proof, frontend
  receipt consumption, identity and locking, diagnostic classification,
  bounds and no destructive authority over active viewers. Evaluate RDP/VNC
  cleanup asymmetry only with concrete lifecycle evidence; no speculative
  common supervisor or permanent archive. Verified Version 1 cleanup defects
  still require correction before acceptance.
- Legacy POC path retirement is an optional future evaluation, not an
  approved removal or a Version 1 release prerequisite.

### Accepted 0.1.2 residual findings (targeted follow-up, not V1 release blockers)

The maintainer accepted the tested KWin 6.7.6 production baseline on
2026-12-09 with the following bounded limitations. These dispositions do
not authorize V2 implementation or relax the existing safety contracts.

- **Fractional geometry verification:** one native Wayland optional move
  timed out with height `992.9999999999999` rather than the intended 993;
  seven following moves and the integrated layouts passed. Exact geometry
  equality in `_advance_placement()` is a plausible false-negative mechanism,
  not a reproduced root-cause proof. Retain for targeted remediation; inspect
  affected comparisons and establish tightly bounded numeric-precision handling
  with positive and negative tests. Preserve exact UUID/desktop/identity and
  genuine mismatch rejection; do not merely lengthen the timeout or accept
  broad pixel rounding/tolerance. The later V1 0.1.4 M03 correction
  establishes the bounded requested-frame contract above; see
  [gmki91 native acceptance](archive/task_v1_0.1.4/native-corrective-acceptance-evidence-2026-12-15.md).
- **OpenRC/broker startup readiness:** immediate `RegistryStatus` can fail
  after OpenRC reports started, while subsequent operations succeed. Separate
  service-started and broker-ready semantics; evaluate bounded readiness
  reporting/waiting without weakening owner or recovery checks. The 0.1.3
  installed evidence below includes a measured polling observation; the
  underlying cause and exact elapsed readiness latency remain unproved.
- **SDL registration diagnostic lifecycle:** `/tmp/joetoo-sdl-registration-*`
  holds registration/backend diagnostic evidence separate from the XDG-runtime
  RDP mission directories. Correction E does not prune these directories.
  Evaluate useful retention, bounded ownership-aware cleanup and evidence
  custody; never delete active or unproved resources indiscriminately.

The observed KIO diagnostics are nonblocking notes with unconfirmed cause,
not an established product defect. The protected `/proc/PID/exe` compatibility
WARN remains accepted when the other version evidence agrees; executable
freshness is not independently proved and kernel protections remain intact.

### Accepted 0.1.3 residual findings (targeted follow-up, not V1 release blockers)

The maintainer accepted 0.1.3 and ended installed native qualification on
2026-12-12. See [installed production acceptance](archive/task_v1_0.1.3/installed-production-acceptance-evidence-2026-12-12.md).
The following observations inform possible V2 work; they do not authorize
implementation, change the existing safety contracts, or require another
V1 testing round.

- **Readiness:** native X11 recovery on slim2 was ready on the seventh 50 ms
  RegistryStatus probe (300 ms accumulated polling sleep; query time is
  additional). Require recovery ready and synchronized inventory in native
  test procedures, rather than fixed delays. Evaluate production readiness
  reporting separately if warranted.
- **Active-window sequencing:** individual native-X11 optional moves passed
  with verified geometry. An immediate chain following a cross-desktop move
  reported missing/stale active targets while controller focus was off-desktop.
  `-m` is an active-window operation, not a persistent handle to the invoking
  terminal. Select the intended active window on its destination desktop
  before a dependent command. Consider clearer diagnostics and explicit
  target-selection semantics for V2; no root-cause proof of a regression.
- **Native-X11 managed-close dispatch:** one of 15 targets reported
  `native_dispatch_failed` (helper exit 4, no valid receipt). The remaining
  14 were verified and retired; the failed target remained present and
  reserved. Restore refused the slot conflict, a targeted subsequent sweep
  verified removal, and a later complete 15-target sweep succeeded.
  Record the transient as a residual observation, not a proven cause or a
  change to the requirement for authenticated, verified retirement. Preserve
  conservative retention and never replace it with forced cleanup.
- **Geometry and performance:** preserve per-account geometry on the
  1920x1080 and 1366x768 tested displays. Percentages alone do not guarantee
  identical decoration, work-area, or minimum pixel exposure behavior.
  Evaluate real visibility/hit targets, geometry policy and intrinsically
  more efficient identity correlation and serialized placement from measured
  evidence. No V1 default geometry or polling policy change is implied.
- **Diagnostics:** preserve the protected executable-freshness WARN and the
  distinction between verified local placement and remote usability.
  The observed KIO owner diagnostic did not prevent the restored placement;
  no cause is established.

### Project-wide terminology consistency (Version 2)

Apply the glossary in §4 across implementation comments, user and developer
documentation, diagnostics, tests and protocol descriptions. Identify
conflicting uses of request, job, transaction, registration, reservation,
inventory, recovery, restore and configuration/profile. Separate editorial
corrections from public API, configuration and internal identifier changes;
preserve compatibility and historical evidence. No blanket rename or new
interface is required for Version 1.

### Unified logging and diagnostic retention (Version 2)

Evaluate centralized logging across the CLI, broker, launch workers and
managed applications, including `logger` with the host syslog service (no
systemd dependency). Preserve `j_msg` severity, verbosity and loglevel
semantics; keep application diagnostics separate from machine-readable IPC
responses and interactive terminal contents. Consider timestamps, component
and request/mission correlation, private storage, rotation, bounded retention
and sensitive connection-data handling. Assess the existing per-mission and
shared V1 logs before adopting a common mechanism. Do not make log delivery
a prerequisite for child lifetime, registration, placement or cleanup.
This is a deferred design question, not authority for a V1 redesign.

### Open Version 2 decisions (maintainer)

13. **Other Version 2 considerations**
- Which live reflow operations, monitor/work-area/scaling policies, and
  clickable-exposure guarantees would actually provide value beyond the
  accepted one-shot layout?
- What additional client support (if any) should be added to rdp (e.g. krdc, remmina)
  and vnc (e.g. remmina, ...)
- What new authorization and selection rules would allow reset-to-intended
  layout or per-window retirement without disturbing unrelated windows?
- Is it feasible and desirable to implement a click-to-identify window?
  (and maybe add this newly discovered unmanaged window to managed?)
- Is out-of-order human authentication materially limiting current RDP/VNC
  usage, and what evidence justifies adding concurrency or common lifecycle
  abstractions?
- Which additional graphical applications are worth first-class managed
  launch support, and what exact positive identity and credential policy can
  each demonstrate on both KWin backends?
- Is non-KWin shell planning (e.g. Gnome, LXQt) valuable enough to justify a separately scoped
  effort, or should version 2 stay focused on KWin?

Version 2 decisions should be taken from concrete usage and evidence,
not from previously explored but superseded design alternatives.

## 13. Distribution and installed-system architecture

The curated source distribution and the installed Gentoo package are distinct
artifacts. The [MANIFEST](MANIFEST) is the source-to-source allowlist; it is
not the installed-file inventory. Development plans, task evidence, fixtures,
POCs and development tools are not production runtime dependencies.
The 0.1.4 maintenance workflow selects explicit checkout or installed paths
through the packaged OpenRC user service and account override; it does not
deploy another POC copy. Resident-generation preservation is required for
a live managed registry. A changed or unproved resident is not silently
reloaded over existing managed records.

The optional D-Bus command-reference source `tools/joetoo-kwin-dbus-tools`
is an accepted optional diagnostic delivery, not a runtime dependency. The
default-off local USE flag `debug-tools` installs the prefixed command in
`/usr/bin`; source and installed mapping remain separate. It prints
read-only examples, not automatic D-Bus mutations or service operations.

The Gentoo ebuild owns source-to-installed-file mapping, dependencies, native
plugin variants, system configuration protection, OpenRC lifecycle and licensing.
The initial package is source-only; precompiled joetoo-kwin binary packages
are not an accepted distribution path; the ebuild must enforce this policy.
Native effects are built from source
against the selected on-disk SDKs; the
mandatory Wayland effect and common XCB helper are separate from the optional
native-X11 effect. SDK selection is independent of a running display (see §3).
The package-owned build records live in `/usr/share/joetoo-kwin/build-info/`
as `kwin-wayland.json` and, when installed, `kwin-x11.json`; the full Gentoo
CPV must describe the selected build dependency, not an unrelated host root.
The records are compatibility evidence, not proof of the loaded effect ABI.
The CLI separately sources package-owned `/usr/share/joetoo-kwin/BUILD`
(with `0.0.0` when absent); the ebuild must generate this file from `${PVR}`
including the package revision and install it as data, not configuration.
The BUILD file is not curated source or KWin SDK provenance. Installed
0.1.2 BUILD and banner verification passed on both qualification hosts.

All required Python siblings must reside together in the private runtime helper
directory; CLI Bash/Python helper lookup and restore resource validation must
work without a development checkout or developer `PYTHONPATH`. In particular,
SFTP restore requires its target validator. Package installation must not write
user HOME, select profiles, or automatically enable/start services or effects.
System configuration and user configuration remain separate; inactive examples
and templates do not overwrite active user settings.

Inactive Plasma autostart and shutdown examples allow the graphical account
to start and stop the OpenRC user broker on Plasma's own session bus. Do not
start a competing user bus or relax Polkit policy to implement this lifecycle.
Installation does not activate these examples; the maintainer or graphical
account chooses to copy them. See [Plasma lifecycle examples](config-examples/plasma/README_plasma_lifecycle.md).

Source archives include the applicable license texts, source documentation and
curated sources, not compiled native artifacts. Installed-image completeness,
correct native plugin/helper paths and modes, license payload and isolation are
required independently of source-tree tests. Native packaged-path verification
must establish actual effect/helper compatibility, service lifecycle and
conservative identity handling; successful compilation alone is insufficient.
