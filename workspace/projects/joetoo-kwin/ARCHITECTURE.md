# joetoo-kwin — architecture and version 1 requirements

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

This is the project-specific design record for `joetoo-ai/workspace/projects/joetoo-kwin/`.
It distinguishes accepted requirements, implemented and accepted contracts, proposed
future capabilities, and open design questions. The [project README](README.md)
records current implementation status. The [accepted Step 1.6 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.6/README.md)
and [Step 1.7 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md), plus the
[Step 1.8 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.8/README.md), preserve their merged
results and evidence. The [active Step 1.9 HANDOFF](https://github.com/JosephBrendler/joetoo-ai/blob/main/workspace/projects/joetoo-kwin/task_1.9/HANDOFF.md)
tracks version 1 packaging/integration; [Step 1.5c.4 native closure](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c4-native-acceptance.md)
and other task evidence retain the earlier acceptance history.

Repository-root, workspace and project `AGENTS.md` instructions govern AI collaboration.
Official sources and Gentoo packaging belong in `joetoo-upstream` and `joetoo`,
respectively. Their repository-specific AI restrictions take precedence; no new
write authorization is granted by this architecture.

## 1. Purpose and release boundary

Replace the legacy X11 `xdotool_open_windows`, `xdotool_close_windows`, and
`xdotool_sizemove_this_window` workflows with `joetoo-kwin` on KDE Plasma/KWin
under **X11 and Wayland**. Support interactive local shells, declarative
multi-desktop launches, independently manageable SSH and graphical windows,
and conservative managed closure.

Version 1 requires an OpenRC-supervised `joetoo-kwind` management daemon and
reliable activation/reconnection of resident KWin JavaScript. Intermediate
prototypes are permitted; these are not deferred beyond version 1.

## 2. Supported development environment

Development and acceptance address Gentoo Linux, KDE Plasma/KWin on X11 and
Wayland, and an OpenRC user session. Native host and version information is
reported in the README and task evidence, not imposed as permanent product
requirements.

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
both work; the required install destinations and installed-image checks are
specified in the [active Step 1.9 packaging contract](https://github.com/JosephBrendler/joetoo-ai/blob/main/workspace/projects/joetoo-kwin/task_1.9/step1.9-packaging-inventory-contract-REVISED-DRAFT.md).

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
in the [single curated `MANIFEST`](MANIFEST); the separate install inventory
and required sibling-module completeness checks belong to Step 1.9, not to
this architecture table.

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
layering, inactive examples and installation locations are defined by the
[Step 1.9 configuration and packaging contract](https://github.com/JosephBrendler/joetoo-ai/blob/main/workspace/projects/joetoo-kwin/task_1.9/step1.9-packaging-inventory-contract-REVISED-DRAFT.md)
and the [configuration reference](docs/configuration-reference.md).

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
compilation or package installation.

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
outcome). **Step 1.7 same-session recovery also calls `Inspect()`**; losing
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
by another. The accepted development baseline is 6.7.6; select the installed
SDK automatically, with one optional exact-version override for controlled
tests. Persist each effect's SDK version and Gentoo package revision as
package-owned build data. Check installed and running KWin at service start
and CLI graphical mutations; revision drift warns, incompatible or stale
runtime versions require remediation. Rebuild from source following KWin
upgrades. Native qualification of 6.8 is deferred beyond Version 1.
Unavailable native identity
and close functionality must fail closed; ordinary KWin title-bar close buttons
are unaffected. A warning limited to XWayland would be misleading because
native Wayland managed close and recovery identity also depend on the effect.

**Plasma 6.8 and XWayland:** retiring the standalone `kwin_x11` desktop
session does *not* retire XWayland. The **Wayland plugin plus the standalone
X11 protocol helper remain required** for managed XWayland close. If retained,
a temporary `USE=x11` would govern **only** the *separate legacy native-X11
plugin variant*, never the Wayland plugin or the helper. Whether to ship that
legacy variant at all in `0.1.0` remains a packaging choice; no extra plugin
is needed for XWayland. The accepted protocol and safety requirements remain
in [native/managed-close/README.md](native/managed-close/README.md).

**D-Bus compatibility:** The service `org.joetoo.KWinBridge`, object
`/org/joetoo/KWinBridge`, and established method signatures are compatibility
contracts. Additive, specifically approved methods may extend this interface.

**Service lifecycle:** Broker restart must not kill Konsole, SSH or graphical
clients, close their windows, or relaunch them as a side effect. The resident
and broker shall synchronize a complete observed-window inventory on startup
and reconnection without adopting observations as managed windows. The manual
`joetoo_bridge_observe` shortcut remains diagnostic. Private same-session
checkpoint/reconciliation is implemented and accepted in Step 1.7; this does
not authorize adoption of stale identities after a new KWin session.
The CLI must not invoke root-level SSH or require root for GUI management.

**Configuration discovery (accepted and implemented):** Explicit `-f FILE`
wins. Without `-f`, use
`${XDG_CONFIG_HOME:-$HOME/.config}/joetoo-kwin/joetoo-kwin.conf` when present;
otherwise fall back to `/etc/joetoo-kwin/joetoo-kwin.conf`. A present but
unreadable/invalid user file must not silently fall back. `XDG_CONFIG_HOME`
need not be set; its standard default is `$HOME/.config`.

**Control surface versus managed windows:** joetoo-kwin's control surface is not inherently a managed window, and it is not inherently singular. The OpenRC service and its broker must be initialized by an entity the broker does not manage, but afterward, any terminal or command line interface with access to the user's login shell can be used to control additional joetoo-kwin actions. "Managed" is an attribute assigned to positively identified application windows through authorized launch transactions. An existing Konsole, KDE application launcher, panel shortcut, or future graphical control interface may initiate those transactions without becoming managed itself. Explicit enrollment of preexisting windows, if implemented later, requires a separately approved identity and ownership contract. Graphical launch entry points must preserve the established confirmation and reporting safeguards.

**Packaging obligation (Step 1.9):** Distribute a documented configuration
template and provide ebuild post-install guidance for optional per-user
configuration. Do not populate HOME, overwrite user configurations, or modify
shell login files during package installation. Final template installation
paths and Gentoo dependency arrangements remain packaging decisions.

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

**Version 1 mission-completion control focus (maintainer decision,
2026-11-23):** The preferred `panel`/`over` focus chosen for configured
initial layout is a temporary, verified layout outcome, not the operator's
final focus destination. Launch operations are serialized; blocking
VNC/RDP authentication occurs on the launch desktop. At normal CLI
mission completion, an eligible original control Konsole is restored
to usable keyboard focus, including following configured `-o`, with
no automatic move to a target layout desktop. This supersedes the
earlier proposed preference-preservation requirement. The request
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

## 5. Working registry and operation outcomes

The broker logically maintains `observed_windows` (all KWin observations),
`managed_windows` (positively identified instances), bounded `requests`,
transient `runs`, future application-specific `application_sessions`, and
`graphical_context` (KWin/broker observation source). Exact Python data
structures are implementation choices. The broker observes changes and
processes explicit operations; it does not automatically restore planned
geometry after a manual change.

### Registry invariants (established in Step 1.4)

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
state-machine framework. Broker-lifetime IDs and the accepted Step 1.7
same-session checkpoint/recovery remain distinct from fresh-instance restore.
A window may support multiple application sessions over its life; generalized
transport telemetry was not implemented by Step 1.5c.4.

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
required window makes the layout incomplete. Step 1.7 `-r` creates new
connections/windows; it cannot revive old SSH processes. Application
connection and window management remain independent.

## 8. Recovery and restorable layout (combined version 1 Step 1.7)

**ACCEPTED AND MERGED (2026-11-19, [PR #33](https://github.com/JosephBrendler/joetoo-ai/pull/33),
`df118da`).** The maintainer combined the formerly separate Steps 1.7 and 1.8
into one delivered recovery/snapshot milestone. The two responsibilities retain
**distinct data representations, trust and verification contracts**. See the
[Step 1.7 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md),
[formal acceptance](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/step1.7-maintainer-acceptance-2026-11-19.md)
and [PR #33 merge closure](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/step1.7-pr33-merge-closure-2026-11-19.md).

### 8.1 Private same-session checkpoint and reconciliation

Broker memory remains authoritative while the broker runs. The private,
atomically replaced runtime checkpoint at
`$XDG_RUNTIME_DIR/joetoo-kwin/managed-windows.json` stores validated
managed identities, desktop/slot reservations and bounded last-known metadata
for same-session reconciliation. It excludes credentials; historical PIDs,
UUIDs and observations never become standalone destructive authority.

On broker restart **within the same still-running KWin session**, reconcile
against the current authenticated compositor/source and exact live UUIDs.
**Step 1.9 maintainer decision (2026-12-01):** supersede indefinite
retention of verified-absent registrations. Reconcile each historical
registration according to the strength of current evidence:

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

### Accepted Step 1.7 boundary and evidence

The delivered contract uses authenticated KWin source/UUID reconciliation for
an unchanged session and complete managed launch recipes for new-instance
restore. It refuses incomplete snapshots and occupied desktop/slot restores;
manual frame adjustments are not promised by `-r`. The accepted native X11 and
Wayland tests, including failed-save preservation and retained missing-record
history, are documented in the [Step 1.7 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md).
A fresh KWin session must never inherit destructive authority over old UUIDs.

Step 1.9 packaging is the next distinct version 1 workstream; these accepted
Step 1.7 decisions are not Version 2 deferrals.

## 9. CLI contract (accepted Version 1 behavior)

| Invocation | Acceptance status and Intended action |
| --- | --- |
| `-c [-f CONFIG]` | **Accepted 1.5a:** Validate config and display a colorized dry-run plan without launching |
| `-f FILE` | **Accepted 1.5a:** Explicit configuration precedence, no implicit symlink edits |
| `-o [-f CONFIG]` | **Accepted 1.5c:** Confirm then launch and positively register/position managed windows |
| `-L DESKTOP PROGRAM MODE TARGET [LAYER]` | **Accepted 1.5d/1.8:** omitted/explicit `over` and verified one-shot `under`; `panel` unsupported, no live-desktop reflow |
| `-m l`, `-m r` | **Accepted 1.5b:** Two-panel active-window geometry on current desktop |
| `-m DESKTOP` | **Accepted 1.5b:** Change active window's desktop, preserve geometry |
| `-m DESKTOP l (or r)` | **Accepted 1.5b:** Two-panel placement on specified desktop |
| `-m DESKTOP X Y` | **Accepted 1.5b:** Change desktop/position and preserve size |
| `-m X Y WIDTH HEIGHT` | **Accepted 1.5b:** Change position/size and preserve desktop |
| `-m DESKTOP X Y WIDTH HEIGHT` | **Accepted 1.5b:** Specify desktop, position and size |
| `-x` | **Accepted 1.6:** confirmed fixed-set progressive retirement of authenticated absences and verified graceful closes; retain failed/unresolved entries |
| `-d MANAGED_ID` | **Revised in Step 1.9:** confirmed graceful close or verified absence of one authenticated managed registration; retire verified record/slot; retain failures/unresolved entries |
| `-l` | Read-only fixed-width managed inventory; indented original recipe at info verbosity |
| `-i MANAGED_ID` | Read-only detail for one validated managed ID; always displays original recipe or unavailable |
| `-s` | **Accepted Step 1.8:** read-only broker/registry status |
| `-S [HISTORY_DEPTH]` | Complete verified private last-good launch intent and timestamped history; optional retention override; rejects `-f`; refuse incomplete saves |
| `-r` | **Accepted Step 1.7:** preflight and confirm restore of saved recipes as **new** managed instances, never adopting old UUIDs or PIDs |
| `-v`, `-q` | **Accepted 1.5a:** Adjust verbosity using established joetoo CLI conventions |

**Step 1.5d CLI decisions, refined in Step 1.8.** `-L` uses the same
logical fields as one `-o` recipe, supplied as **separate positional
arguments**: `DESKTOP PROGRAM MODE TARGET [LAYER]`. An omitted layer
still defaults to `over`; both explicit `over` and the Step 1.8 one-shot
`under` are implemented and native-validated on X11/Wayland. Only `panel`
remains unsupported for `-L`, with refusal before launch. Configured `-o`
retains its `under`/`panel`/`over` classifications and implicit `panel`
default. Step 1.8 was merged through [PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36);
see its [archived acceptance record](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.8/README.md).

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

Live reflow (needed to `panel` an additional window) beyond accepted `-L` behavior is deferred; see
[Version 2 Considerations](#12-version-2-considerations) and the archived
Step 1.5 task evidence for the earlier investigation.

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
confirmation **before** any application/network side effects. The table
contains targets for later milestones as well as accepted features; see README
for the implemented subset. Preserve `mw` and legacy convenience shorthands
without introducing a second geometry implementation.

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
8. Preserve established POCs as historical references; don't rewrite them
   without separate authorization.
9. New remote viewers and tunnels must fail conservatively on uncertain
   ownership or authentication and clean up only processes they own.

## 11. Numbered implementation and review gates

Completion history is maintained in README and task evidence. Each gate
identifies a product objective; it is **not** independent permission for an
AI agent to edit code, deploy, connect to remote hosts, or merge. Later
accepted decisions refine older scope outlines without rewriting history.

| Gate | Deliverable | Acceptance / status |
| --- | --- | --- |
| **1.1–1.4d** | Architecture, OpenRC user service, resident KWin observation, UUID correlation, managed registry/queries, multiwindow placement | **ACCEPTED, CLOSED AND MERGED (through 2026-10-28, PRs [#19](https://github.com/JosephBrendler/joetoo-ai/pull/19)–[#22](https://github.com/JosephBrendler/joetoo-ai/pull/22))**; native X11/Wayland validation and [Step 1.4 closure](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/step1.4/HANDOFF.md). Earlier Steps 1.1–1.3 are included in the accepted baseline. |
| **1.5a** | Configuration precedence, shared planner, colorized `-c`, initial `-f`, `-v` and `-q` | **ACCEPTED, CLOSED AND MERGED (2026-10-29, [PR #23](https://github.com/JosephBrendler/joetoo-ai/pull/23))**; grouped/repeated verbosity modifiers and CLI parsing foundation established. |
| **1.5b** | All six interactive `-m` forms, independent preservation of omitted desktop/position/size values, shared left/right geometry | **ACCEPTED, CLOSED AND MERGED (2026-10-29, [PR #24](https://github.com/JosephBrendler/joetoo-ai/pull/24))**; all six forms verified on native X11 and Wayland, including preservation of the legacy five-integer form and native `-v`/`-q` behavior; [acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5b-native-validation.md). |
| **1.5c.1** | Configured `-o` preflight, validated launch plan, confirmation and invalid-plan refusal | **ACCEPTED, CLOSED AND MERGED (2026-10-31, [PR #25](https://github.com/JosephBrendler/joetoo-ai/pull/25))**; first configured-launch increment. |
| **1.5c.2** | Sequential managed launches, positive UUID registration, geometry and duplicate-slot safety | **ACCEPTED, CLOSED AND MERGED (2026-10-31, [PR #25](https://github.com/JosephBrendler/joetoo-ai/pull/25))**; confirmed registration and placement with retained identity safeguards. |
| **1.5c.3** | Original local Bash, `ssh_wrapper` and unavailable-SSH placeholders | **ACCEPTED, CLOSED AND MERGED (2026-10-31, [PR #25](https://github.com/JosephBrendler/joetoo-ai/pull/25))**; original interactive-shell behavior and transport/placement separation preserved. |
| **1.5c.4** | Desktop capacity, Dolphin local launches, XDG discovery, application-independent `under/panel/over`, grouped launches, bounded initial stack/focus | **ACCEPTED, CLOSED AND MERGED (2026-11-01, [PR #26](https://github.com/JosephBrendler/joetoo-ai/pull/26))**; native X11/Wayland closure; [acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c4-native-acceptance.md). |
| **1.5c.5a** | Dolphin SFTP integration | **ACCEPTED, CLOSED AND MERGED (2026-11-02 merge, [PR #27](https://github.com/JosephBrendler/joetoo-ai/pull/27))**; managed X11/Wayland SFTP launches and remote browsing demonstrated; optional NSS/TCP advisories remain non-enforcing diagnostics. |
| **1.5c.5b** | TigerVNC viewer over authenticated SSH | **ACCEPTED, CLOSED AND MERGED (2026-11-02 merge, [PR #27](https://github.com/JosephBrendler/joetoo-ai/pull/27))**; native X11 and Wayland/XWayland viewer identity, placement, owned SSH tunnel and teardown verified. |
| **1.5c.5c** | Comparative RDP feasibility and implementation decision | **ACCEPTED, CLOSED AND MERGED (2026-11-05, [PR #28](https://github.com/JosephBrendler/joetoo-ai/pull/28))**; affirmative feasibility; SDL3 FreeRDP selected as the first RDP implementation, not as the preferred/default client. |
| **1.5c.5d** | Managed SDL FreeRDP under configured `-o`; layered configuration and profile selection | **ACCEPTED, CLOSED AND MERGED (2026-11-11, [PR #29](https://github.com/JosephBrendler/joetoo-ai/pull/29))**; exact UUID/placement/lifecycle on native X11/Wayland, layered configuration, bounded clean-failure continuation, strict `/sec:nla /cert:deny` defaults, successful trusted GDM connection and invalid-certificate refusal with verified cleanup; [final acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c5d-increment5-final-native-acceptance-2026-11-11.md). |
| **1.5d** | Single-recipe `-L` launch (`over` only, no reflow), read-only `-l` inventory and integrated native regression | **ACCEPTED, CLOSED AND MERGED (2026-11-12, [PR #30](https://github.com/JosephBrendler/joetoo-ai/pull/30))**; safe unused-slot reservation, exact-UUID placement, verified one-shot raise, existing-window preservation and accepted `-o` semantics; [native acceptance evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5d-native-acceptance-2026-11-12.md). |
| **1.6** | Managed `-d MANAGED_ID` and `-x` graceful close/retirement | **ACCEPTED, CLOSED AND MERGED (2026-11-18, [PR #32](https://github.com/JosephBrendler/joetoo-ai/pull/32), `a6999e2`)**; authenticated close, progressive retirement, retained failed/unresolved records and no force killing; [archived X11/Wayland evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.6/README.md). |
| **1.7 (includes former 1.8)** | Private same-session checkpoint/reconciliation plus durable `.conf` last-good snapshot, `-S` and `-r` | **ACCEPTED, CLOSED AND MERGED (2026-11-19, [PR #33](https://github.com/JosephBrendler/joetoo-ai/pull/33), `df118da`)**; verified recovery, private snapshot/history and fresh-instance restore; [archived X11/Wayland evidence](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.7/README.md). |
| **1.8 (new CLI completion)** | Read-only `-s` broker status, `-i MANAGED_ID` detail and verified one-shot `-L ... under`; `-L ... panel` remains Version 2 | **ACCEPTED, CLOSED AND MERGED (2026-11-23, [PR #36](https://github.com/JosephBrendler/joetoo-ai/pull/36), `67c054c`)**; native X11/Wayland and regression evidence, accepted Version 1 controller-return focus policy and deferred competing-activation limitation; [archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.8/README.md). |
| **1.9** | Source stabilization, human maintainability-comment review, curated source transfer, `tarup`, Gentoo ebuild and installation/upgrade QA | **ACTIVE — Phase 1 source-release preparation (2026-12-04)**; production-source review and native build integration merged in PRs #38/#39; R1–R6 installed runtime integration and supplemental BI reporting accepted at signed `942e3c9` (final evidence closure and runtime-integration PR/merge pending). Final provenance, source transfer/archive and Phase 2 ebuild/installed-image QA remain; [Step 1.9 HANDOFF](https://github.com/JosephBrendler/joetoo-ai/blob/main/workspace/projects/joetoo-kwin/task_1.9/HANDOFF.md). |

### Accepted remote-resource contract (Step 1.5; historical detail archived)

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

The accepted detailed requirements and their chronological decisions are
preserved in [Step 1.5 archive](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/README.md),
[final managed RDP acceptance](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.5/step1.5c5d-increment5-final-native-acceptance-2026-11-11.md),
and the current [configuration reference](docs/configuration-reference.md).
No superseded Option C/diagnostic-gate text is an active requirement.

**Step 1.6 accepted contract, revised in Step 1.9:** A confirmed
`-d MANAGED_ID` gracefully closes one exact managed window or verifies its
absence, then retires its record and slot. A confirmed `-x` uses a fixed
set and retires verified targets progressively. Both retain failed or
uncertain targets without force kill or false rollback. The original
Step 1.6 evidence documents its historical retention behavior. The native
adapter and X11 fence are
specified in [native managed-close](native/managed-close/README.md); evidence
and qualifications are in [the archived Step 1.6 task](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/archive/task_step1.6/README.md).

## 12. Version 2 Considerations

This section is the **single current holding place** for explicitly deferred
or exploratory changes. These are **not** version 1 requirements, release
blockers, or implicitly authorized development tasks. The accepted original
decisions remain traceable in archived Step 1.5/1.6/1.7 evidence; historical
files should not be rewritten to imply different past outcomes. Accepted
Step 1.7 recovery and snapshot work is complete; Step 1.9 packaging remains
version 1 work, **not** deferred to Version 2.

### Settled deferrals and design principles

1. **Individual close-and-retire `-D MANAGED_ID`:** unnecessary following
   the Step 1.9 decision that `-d` retires a verified closed/absent
   registration. `-L` already supplies one-window launch; the earlier
   proposed `-a` is also unnecessary.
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
4. **Broader managed applications:** assess additional GUI/terminal clients
   individually, not from installed status alone. Reported on `gmki91` in
   November 2026: QTerminal 2.4.0; Krusader 2.9.0; FileZilla 3.70.6;
   Nautilus 49.6-r1; Nemo 6.6.4; KRDC 26.04.3; and `mc` 4.8.33 (reported
   without SFTP). Evaluate Remmina, KRDC and other RDP/VNC clients as
   independent peers, with real launch/window role/transport trust proofs.
   `mc` is text-mode and would run *inside* a managed terminal, not own a
   KWin window by itself. Versions are historical observations, not current
   platform requirements.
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
   The maintainer accepts this limitation for Version 1 (2026-11-23).
   Consider stronger activity-aware coordination in Version 2 if needed.

9. **Managed-close implementation boundaries (Step 1.9 audit #12):**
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

10. **Centralized configuration defaults and validation bounds (Step 1.9 audit #12):**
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
   Centralization is a Version 2 design consideration, not authorization
   to change current configuration behavior during Step 1.9.

11. **Recovery and snapshot implementation boundaries (Step 1.9 audit #13):**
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
    These are future maintainability/design evaluations, not authorization to
    alter Version 1 behavior during the Step 1.9 source audit. Any demonstrated
    `inventory().received()` partial-update inconsistency or loss of a
    `cleanup_uncertain` close reservation is a **Version 1 correctness issue**
    to investigate and, if confirmed, address before release—not a Version 2
    deferral.

12. **Persistence validation and publication cohesion (Step 1.9 audit #14):**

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

### Project-wide terminology consistency (Version 2)

Apply the glossary in §4 across implementation comments, user and developer
documentation, diagnostics, tests and protocol descriptions. Identify
conflicting uses of request, job, transaction, registration, reservation,
inventory, recovery, restore and configuration/profile. Separate editorial
corrections from public API, configuration and internal identifier changes;
preserve compatibility and historical evidence. No blanket rename or new
interface is required for Version 1.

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

## 13. Development, verification and release tooling architecture

The development checkout contains runtime source, tests, diagnostic helpers,
legacy proofs of concept and release-preparation tools. They serve different
purposes and are not interchangeable with an installed Gentoo package.
The [project README](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/README.md#development-files-and-checks) lists practical
checks and current validation platforms; task archives preserve dated results.
This section records durable verification **boundaries**, not test counts,
host-specific commands or an additional curated-file inventory.

### Headless checks and isolation

- `tests/` contains Python `unittest` and Node.js tests for state,
  configuration, parsing, launch/recovery contracts, and KWin/broker protocol
  behavior with controlled fixtures or mocks where appropriate. The Bash CLI,
  helper scripts, and native sources also require suitable syntax/static/build
  checks. A headless PASS establishes only the behavior exercised by that test.
- Negative and uncertain outcomes are first-class cases: malformed targets,
  mismatched identities, changed session owners, missing installed helpers,
  timeouts, cleanup uncertainty, and refusal without unsafe fallback.
- Tests must not rely accidentally on a developer checkout, user's HOME,
  ambient `PYTHONPATH`, running compositor, or reachable remote endpoint when
  they purport to verify an isolated production installation. A mock cannot
  establish real KWin identity, client readiness or network authentication.

### Native session verification

Real KDE/KWin X11 and Wayland/XWayland sessions are needed to validate observed
window identity, broker/resident reconnection, focus/stacking/geometry,
managed close and resource-specific viewer behavior. Verify the actual loaded
native effect and helper variant for the compositor/SDK rather than inferring
compatibility from successful compilation. Distinguish local registration and
placement from remote connection, authentication and usability. Service stop
or restart must leave managed applications running; unresolved identities
must fail conservatively. These are maintainer-operated or expressly
separately authorized tests, not automatic headless checks.

`tools/joetoo-kwind-install-poc` is a **development-only user-local** installer
and checker, not the production source archive or an ebuild installed-image
completeness test. Session restart/diagnostic tools likewise are not proof of
safe package installation and can affect a real graphical session. The
[project README](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/README.md#development-files-and-checks) is the appropriate
place for runnable commands and current harness entry points.

### Source transfer, archive and package acceptance

1. The project-root [`MANIFEST`](MANIFEST) is the sole explicit curated
   **source-to-source** allowlist. Human-operated
   [`tools/joetoo-kwin-stage-upstream`](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/tools/joetoo-kwin-stage-upstream)
   separates default planning from deliberate transfer, byte/mode verification
   and release checks. It does not create the tarball or certify installation.
2. The maintainer audits curated source, links, modes, comments, copyright,
   SPDX/provenance and unexpected files before `tarup` creates a source archive
   under `joetoo-upstream`. The archive is not a development-directory copy.
3. A separate `joetoo` ebuild owns **source-to-installed-file** mapping,
   dependencies, KWin plugin variants, system configuration protection,
   OpenRC lifecycle and licensing. The actual installed image must include
   every required private helper and resolve imports/paths without the source
   checkout, including restore resource dependencies; no installer may mutate
   user HOME or auto-enable an effect/service.
4. Only after installed-image isolation and package checks pass can native
   **packaged-path** X11/Wayland smoke tests establish release acceptance.
   POC checks, headless tests and native *development-tree* results cannot
   substitute for this final gate.

The detailed current install inventory, stage gates and remaining Step 1.9
obligations are in the [revised packaging contract](https://github.com/JosephBrendler/joetoo-ai/blob/main/workspace/projects/joetoo-kwin/task_1.9/step1.9-packaging-inventory-contract-REVISED-DRAFT.md)
and [active HANDOFF](https://github.com/JosephBrendler/joetoo-ai/blob/main/workspace/projects/joetoo-kwin/task_1.9/HANDOFF.md). `joetoo-upstream` and `joetoo`
retain their separate repository policies and human-maintainer integration
boundaries. Development tools and test fixtures are not included in the
release merely because they exist in `joetoo-ai`.
