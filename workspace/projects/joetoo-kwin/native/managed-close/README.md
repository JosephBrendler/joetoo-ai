# joetoo-kwin native managed-close components

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

## Purpose and architectural responsibilities

The native managed-close components provide the window-identity and graceful-close
operations required by joetoo-kwin that cannot be implemented safely through KWin
scripting alone. The Python broker retains transaction authority, managed-window
registration, confirmation and result handling. The native KWin effect supplies
authenticated window inspection and exact-target close dispatch; a disposable XCB
helper supplies bounded X11/XWayland close operations.

These components do not perform window placement, rendering, recipe selection,
application supervision or generic process-tree termination. See the project
[architecture](../../ARCHITECTURE.md) for component ownership and the
[user manual](../../docs/joetoo-kwin_user_manual.md) for CLI use. These links are
relative to the source tree.

## Component inventory

| Maintained input | Responsibility |
| --- | --- |
| `adapter.cpp` | KWin effect, D-Bus slots, exact identity and close transaction boundary |
| `x11.cpp` | Disposable XCB helper and bounded graceful-close protocol |
| `channel.h` | Shared authenticated Unix socket packet reception |
| `CMakeLists.txt` | Native build dependencies, targets and installation rules |
| `metadata.json` | Effect plugin metadata |

### Native effect plugin metadata

`metadata.json` is a maintained build-time input, not a generated file or
an administrator/user runtime configuration file.

The `KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED` declaration in `adapter.cpp`
references this file. The KWin SDK macro uses Qt's `Q_PLUGIN_METADATA`
mechanism; CMake AUTOMOC invokes the Qt meta-object compiler to incorporate
the metadata into the compiled effect module. KWin subsequently reads the
embedded metadata through the Qt/KDE plugin infrastructure.

The `KPlugin` object contains the following standard metadata fields:

| Field | Purpose |
| --- | --- |
| `Name` | Human-readable effect name |
| `Description` | Summary of the effect's responsibilities |
| `Copyright` | Copyright attribution and applicable year |
| `License` | Declared software license, consistent with the source SPDX headers |
| `EnabledByDefault` | Default plugin enablement policy |

The top-level `X-Joetoo-Purpose` property is a Joetoo-specific explanatory
extension, represented as an ordered array of strings for source readability.
It documents the purpose and consumer of this file without introducing
nonstandard JSON syntax. It is descriptive metadata, not an operational
configuration setting.

`EnabledByDefault` remains false, consistent with the factory's
`enabledByDefault()` implementation. Default enablement is distinct from
compositor compatibility, explicit effect loading and D-Bus authorization.

Preserve `metadata.json` in the curated source distribution. Its metadata
is embedded in `joetoo_managed_close.so`; no separate runtime installation
of the JSON file is required by the current build specification. Changes
to the metadata require rebuilding the effect.

Standard JSON does not support comments. Use supported metadata fields
for copyright and licensing information, and namespaced descriptive
properties where permitted by the consumer. Maintain more extensive
explanatory documentation here.

Generated CMake files, Qt moc output, object files and compiled artifacts are
build outputs, not maintained release inputs.
## Build dependencies and SDK compatibility

**Verified development and staged-install baseline (2026-12-04).** The
native build policy is validated on Gentoo with both 6.7.6 SDKs; ebuild
integration and live packaged-path acceptance remain separate work.

The native source has been built against KWin **6.7.6**, kwin-x11 **6.7.6**,
Qt **6.11.3** and libxcb **1.17.0**. These are verified versions, not a claim
of compatibility with later SDKs. The `CMakeLists.txt` requires C++20,
CMake 3.25 or newer and ECM 6 (select Qt6 before KDE install-directory
initialization); uses Qt6 Core/DBus/Widgets, and discovers
XCB through pkg-config. Qt AUTOMOC generates the required meta-object code.
The build uses the configured C++ compiler and linker; no KWin patch is needed.

The installed SDK is selected automatically (`JOETOO_KWIN_SDK_VERSION=AUTO`).
An explicit numeric version retains exact-version selection for reproducing
6.7.6 or other controlled tests. The KWin effect factory IID remains
version-specific; the factory still rejects mismatched compositor executables.
Rebuild from source after a KWin upgrade and restart the graphical session;
a newer SDK may require source changes if its API changes. 6.8 qualification
is not a prerequisite for Version 1. The native Gentoo build queries `qlist`
for the full CPV; an ebuild can pass `JOETOO_KWIN_PACKAGE` from the correct
dependency root. Its upstream version must agree with the actual SDK.

## Building the compositor variants

From the source tree root, use separate out-of-source directories for the two
variants. The Wayland variant includes the XWayland close path; native X11 is a
separate optional build against the separate KWinX11 SDK. These commands build
only, and assume the respective matching SDKs are installed:

```bash
cmake -S native/managed-close -B /tmp/joetoo-close-wayland \
    -DJOETOO_KWIN_X11=OFF
cmake --build /tmp/joetoo-close-wayland --parallel 2
cmake -S native/managed-close -B /tmp/joetoo-close-x11 \
    -DJOETOO_KWIN_X11=ON -DJOETOO_KWIN_X11_BUILD_HELPER=ON
cmake --build /tmp/joetoo-close-x11 --parallel 2
# End of commands

```

Use fresh build directories after SDK/package upgrades. Both development
variants must be built and tested; [the development Cppcheck wrapper](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/tools/joetoo-kwin-cppcheck) explicitly
includes the helper in both configurations. For production, leave
`JOETOO_KWIN_X11_BUILD_HELPER=OFF`: the mandatory Wayland configuration owns
the common helper and the optional X11 configuration supplies only its effect
and build record. Version 1 intends default-on `USE=x11` in the future ebuild.

## Installation and runtime activation

CMake declares install rules under the configured Qt/KDE plugin and libexec
directories. Relative to the plugin directory, the effect belongs in
`kwin/effects/plugins/` for KWin, or `kwin-x11/effects/plugins/` for the separate
kwin-x11 compositor. Do not mix variants or namespaces. The helper's absolute
runtime path is compiled into the effect from KDE's full libexec directory;
package staging must preserve the final runtime path rather than embedding a
temporary staging root. The final ebuild determines the installed file layout.
On the verified amd64 Gentoo host, with `/usr` prefix, the staged native
helper is `/usr/lib64/libexec/joetoo-kwin-close-x11` and both effect modules
are under `/usr/lib64/qt6/plugins/` in their respective namespaces. The two
compiled helper paths agree with the one staged helper; native-X11 adds only
its effect and provenance record. These are observed destinations, not
hard-coded requirements for other architectures or eclass overrides.

Each configuration generates a JSON record with the selected SDK, version,
compositor and full Gentoo CPV. CMake installs it under
`${KDE_INSTALL_DATADIR}/joetoo-kwin/build-info/` as `kwin-wayland.json` or
`kwin-x11.json`. With the production `/usr` prefix these are package-owned
files under `/usr/share/joetoo-kwin/build-info/`, not editable config. The
resident likewise belongs in `/usr/share/joetoo-kwin/` for all users.
The shared `joetoo_kwin_build_info.py` checker is called at OpenRC start and
before CLI graphical mutations. It compares the active compositor's record,
installed CPV and running KWin version; revision-only drift warns, upstream
mismatch or stale running executable errors. Read-only/dry-run/help operations
remain available. KWin's loader and broker identity gates remain authoritative.
For the pinned same-user Wayland owner, an EACCES/EPERM executable-link
failure permits a bounded fallback: corroborate D-Bus operation mode
and version with readable process identity and compare installed
executable ctime with estimated process start. Newer metadata requires
a graphical restart; otherwise matching required versions may proceed
with WARN (executable freshness unverified). This is not inode or ABI
proof; clock changes limit timestamp evidence. Restart after every
KWin package change, including same-version replacement. Other lookup
failures, inconsistent identity and missing production records remain
errors; do not change kernel or compositor privileges.
A source/POC invocation may set `JOETOO_KWIN_BUILD_INFO_DIR` to an absolute
staged build-info directory (for OpenRC, export it in the POC user override);
without an override or system build records it warns and permits development.
A match is not a proof of ABI, e.g. same-version rebuilds may be invisible.
No generated record belongs in the source tarball. The packaged CLI expects the
checker under `/usr/libexec/joetoo-kwin/`; installed-package validation remains
part of Step 1.9.

The effect is disabled by default. Installation and normal explicit KWin effect
loading (`org.kde.kwin.Effects.loadEffect("joetoo_managed_close")`) are separate
operations from compilation. Verify the compositor/SDK version, plugin metadata
and path, helper executable, and native service ownership before use. Compiling
does not install, load, initialize user configuration or restart any service.

## Broker and native D-Bus interfaces

The public broker interface `org.joetoo.KWinBridge` exposes these managed-close methods:

- `PrepareManagedClose(s JSON) -> s JSON` (asynchronous): exact keys
  `protocol:1`, `scope:"one"|"all"`, `managed_id:"win-NNN"|""`, `settings:{...}`;
  optional `terminal:{service,session,window}` contains Konsole hints only.
  Actual caller credentials must include same-user D-Bus `ProcessFD`, matching
  PID, start time and liveness. Broker Busy/source checks run before preparation.
  The response contains `request_id`, `state`, redacted fixed `targets`,
  `excluded`, retention flags and `self_terminal`. No application is closed.
- `CommitManagedClose(s request_id) -> s JSON`: only the original authenticated
  D-Bus owner can confirm a still-live prepared request. Replays/expired previews
  fail. After acceptance, caller/terminal loss does **not** cancel the broker job.
- `ManagedCloseStatus(s request_id) -> s JSON`: retained redacted per-target
  results, inspectable from another console. Unknown/evicted results are explicit;
  this is bounded in-memory history, not durable broker-restart recovery.

The private native service/path/interface is `org.joetoo.KWinCloseNative`,
`/org/joetoo/KWinCloseNative`, `org.joetoo.KWinCloseNative`. The broker requires
its unique owner to equal `org.kde.KWin` and authenticates that process with
D-Bus `ProcessFD`. Calls address that pinned unique name. The effect accepts
calls only from the watched unique owner of `org.joetoo.KWinBridge` on the
session bus; owner replacement invalidates pending work.

Private native methods are `Inspect(uuid)`, `Terminal(pid)` (optional warning
proof only), `Close(token,uuid,pid,class,grab_ms,absolute_monotonic_expiry_ms)`
and `Status(token)`, returning bounded application-authored JSON. The effect
re-resolves the original UUID, checks its live native object, normal-window
status, PID/class/backend and closeability. No caller-selected UUID is admitted
through the public close API. The native token identifies one target dispatch;
replies for another target/job cannot advance the broker transaction.

Konsole warning proof uses its read-only `Session.processId()` and
`Window.sessionList()` with authenticated Konsole process credentials and
invoker ancestry/start times, then an unambiguous native window for that PID.
Multiple native windows, unavailable APIs or inconsistent evidence yield
`unknown`, never a class/title/PID-only warning or a blanket assertion.
These hints do not grant close authority. No sensitive Konsole API is enabled.

## X11 lifetime fence and graceful-only dispatch

A UUID lookup alone does not protect a stale native XID. The helper uses a
separate authorized XCB connection and a **short server grab**, default 100 ms,
validated 10..500 ms. It sends a random 128-bit marker to an unmapped InputOnly
mailbox created by the effect on **KWin's own XCB connection**. The challenge
travels only over an inherited private Unix `SOCK_SEQPACKET` socketpair, never
argv/environment/logs or the stdout pipe. Per-message `SCM_CREDENTIALS` pins both
the actual helper PID and its original compositor parent; pre-fork socket creator
credentials are not mistaken for child identity. The helper is non-dumpable before
requesting the nonce. The supported Qt pre-exec hook duplicates only this socket to stdin; other
compositor descriptors are closed on exec. It runs no KWin/XCB code in the forked
child. Signal reset/unblocking makes the helper watchdog independent of inherited
compositor signal handling. The nonce must not become available to an X11 client before the grab,
since a pre-grab forged marker could bypass the fence. The mailbox is not a
window observer. Wrong DISPLAY/server/authorization cannot yield the matching
marker on that connection, so it cannot produce GO.

KWin processes that marker through its ordinary `X11EventFilter`. On the
inspected native X11 path, Qt's normal FIFO event processing applies preceding
Destroy/Unmap notifications before the marker; those event types are not
compressed away. XWayland uses KWin's own XCB event loop. The effect re-resolves
and compares the **same original object, UUID, backend and XID**. It performs
no X-server round trip while the helper holds the server. Only then does it
write GO to the authenticated private socket. Other X clients cannot destroy/reuse the
resource while the helper owns the grab.

The helper checks bounded `WM_PROTOCOLS` with exact type ATOM, format 32 and
no trailing data, requiring `WM_DELETE_WINDOW`. It sends exactly that protocol
message, checks server processing, ungrabs and disconnects. Missing capability,
BadWindow during property lookup, wrong type, incomplete data, expiry before
dispatch or absent GO prevent the close request. Failure after sending does not
prove that the request was not delivered.
It never invokes KWin X11 `closeWindow()`, `killWindow()`, XKillClient,
DestroyWindow on an application, or a process signal against an application.

The helper has an absolute monotonic dispatch lease and an independent monotonic process watchdog
(grab budget plus 10 ms cleanup allowance), including blocking XCB setup/library calls. All normal
reply/GO waits share the shorter grab budget. Disconnection releases the grab
on every error. Parent death kills only this helper. KWin dispatch can itself
need an X round trip while processing a preceding destruction; then the helper
times out/releases the server and **does not close anything**. OS scheduling and
kernel uninterruptible states are not hard real-time guarantees.

Source grounding: installed `effect/effect{,handler,window}.h`, `window.h`,
`x11eventfilter.h`, and retained release `src/effect/effectloader.cpp`,
`src/x11eventfilter.cpp`, `src/events.cpp`, `src/dbusinterface.cpp`; Qt's
`src/plugins/platforms/xcb/qxcbconnection.cpp`; kwin-x11's `KWIN_PLUGINDIR`
is `kwin-x11`. These interfaces and release sources establish the mechanism for the
verified SDK baseline; changes to them require review and native validation.

## Native Wayland dispatch

A native Wayland target uses ordinary `EffectWindow::closeWindow()` only after
positive Wayland/X11 discrimination. Applications may refuse or show unsaved-work
UI. Existing KWin unresponsive-client UI is not automatic joetoo force-killing.

## Transaction/result semantics

Flow: CLI fields/config → original Python frontend bus connection → authenticated
broker PREPARING/PREPARED preview → confirmation → broker RUNNING → native
exact-target dispatch → authenticated native disappearance → retained result.
Targets serialize; later registrations never enter the fixed set. Prepared work
expires without dispatch or retirement. `-d` retains missing registrations and
reservations. Confirmed `-x` first revalidates authenticated already-missing entries
and retires each immediately without a close request, then closes eligible present
entries. Previews never retire records; uncertain identities stay reserved.
Per-target refusal/no disappearance times out without a resend or
force escalation; known-reaped attempts can proceed to the next fixed target.

For an X11 `dispatch_failed` outcome after the helper has reaped, the retained
per-target result includes `helper_exit_code` (integer), `helper_exit_status`
(`normal` or `crash`) and `helper_receipt_ok` (whether stdout was exactly
`dispatched\n`). These diagnostics distinguish the helper's finite failure
stages without exposing raw stdout, stderr or credentials. They provide no
window-close authority and do not permit automatic retries. An older or
unavailable native effect may omit the diagnostic fields.

Legacy `ObserveWindow`/`SyncInventory` messages do not authenticate destruction.
Completion of a dispatched close requires the native effect's original-window
closed signal and corroborating disappearance (no live managed window for the
UUID); a helper receipt alone does not prove completion.
`-d` completion updates presence to missing and preserves identity, slot and
placement history. `-x` immediately retires each independently verified absent or
closed record from both registry indexes, without alias recycling or rollback.
A legacy missing flag alone is insufficient: retirement requires fresh native
absence or authenticated `closed`/`gone=true` completion. Retained operation
results distinguish `state=closed` or `state=already_missing` with `retired=true`,
from failed/unresolved/skipped entries. Retention booleans describe the fixed
snapshot and are false only after all its registrations/reservations are retired.
Forged/mismatched responses, owner/source loss or
unknown dispatch/helper reaping produce unresolved/cleanup-uncertain state and
block conflicting work. Deterministic failures with known reaped helpers allow
other safe targets to proceed, retaining only the failed entries. A terminal
result cannot conceal owned resources; prior retirements remain retired.

## Failure handling and operational limitations

The effect never blocks unload indefinitely waiting for a helper: an unreaped
Qt process object is detached for Qt-only reaping after the bounded wait; service
loss makes the broker result uncertain. A conservative uncertain transaction
stays blocked for maintainer investigation; no automatic ownership reset is
provided. Broker restart has no recovery/continuation promise for a managed-close
transaction; this is distinct from recovery of session placement recipes.

An already-issued application close cannot be recalled. A delayed application
response can remove the window after timeout; that does not turn the old request
successful or authorize another close. No claim of atomic bulk close/rollback is
made. Window disappearance, local SSH termination and remote tmux persistence
remain independent outcomes. RDP/VNC workers keep their existing cleanup roles.

## Troubleshooting and validation

- An unloaded or incompatible adapter must fail before dispatch. Check that the
  correct compositor variant, plugin namespace and helper path match the running
  environment, and that the native service and `org.kde.KWin` have the same
  authenticated unique D-Bus owner.
- A missing capability, ambiguous window identity or expired authorization is
  not permission to force a close. Inspect retained broker status and helper
  result facts; do not reset ownership or restart services to bypass uncertainty.
- Use disposable managed windows when validating a new build or investigating a
  defect. Check native Wayland and XWayland separately and native X11 if shipped;
  confirmation refusal must not dispatch, and missing/closed records must follow
  the documented retention policy. Never use irreplaceable sessions for testing.

Headless development tests exercise broker/registry/caller authentication, CLI
logic and compiled helper/libxcb wire behavior over isolated sockets. A sandbox
without `SO_PASSCRED` can exercise a synthetic credential seam, but that is not
proof of kernel credential delivery. Production builds contain no test shim.
Builds and offline tests do not establish effect loading, actual event-loop
ordering, application closure, SSH/tmux persistence or remote-worker cleanup.
Those require appropriate live testing of the installed configuration.
