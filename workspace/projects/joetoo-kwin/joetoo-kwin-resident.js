// joetoo-kwin-resident.js
// Copyright 2026 Joseph Brendler
// SPDX-License-Identifier: GPL-3.0-or-later
/**
 * Resident KWin 6 bridge: observe windows and execute broker-authorized operations.
 *
 * This script runs inside KWin's Qt JavaScript engine, not Node.js. KWin
 * provides workspace (window and virtual desktop access), callDBus
 * (asynchronous D-Bus requests), registerShortcut (named KWin actions),
 * QTimer (bounded asynchronous observation) and console (diagnostics).
 *
 * The Python joetoo-kwind broker owns request admission, correlation and
 * managed ownership. The resident observes exact KWin window identities,
 * performs authorized placement and one-shot stacking/focus operations,
 * and reports observed results. It is not a transport connection check,
 * launch recipe store, native close authority or independent D-Bus service.
 *
 * A D-Bus address consists of a bus service, object path, interface and
 * method. The service and interface happen to share the BRIDGE string;
 * they are distinct concepts. Replies arrive through callbacks, so the
 * original window identity, request lifetime and source must be respected.
 */
const BRIDGE = "org.joetoo.KWinBridge";
const PATH = "/org/joetoo/KWinBridge";

/**
 * Report an ordinary placement operation's status to the broker.
 *
 * The request ID identifies the operation, not a window UUID. Convert
 * arbitrary detail to printable text; the optional SDL diagnostic envelope
 * is bounded and carries local stage names, not additional clock readings.
 * The asynchronous Complete call does not wait for a completion reply.
 *
 * @param {Object} request - Broker request containing id and optional diagnostic stages.
 * @param {string} result - Completion status, such as ERROR or VERIFY.
 * @param {*} detail - Text or other value converted to a string.
 */
function finish(request, result, detail) {
    let sent = String(detail);
    if (request.sdlDiagnostic) {
        // No additional D-Bus round trip or clock: these are ordered local
        // stages, timestamped as receipts by the broker's monotonic clock.
        const wrapped = JSON.stringify({sdl_diagnostic: request.sdlDiagnostic, detail: sent});
        if (wrapped.length <= 8192) sent = wrapped;
    }
    callDBus(BRIDGE, PATH, BRIDGE, "Complete", request.id, result, sent);
}

// Return a display-friendly virtual desktop number for a KWin window.
/**
 * Describe the first assigned virtual desktop, or a special membership state.
 *
 * The two strings handle cases where a single desktop number cannot be
 * reported. x11DesktopNumber is KWin's desktop-number property, available
 * through its scripting API even in the tested Wayland session.
 *
 * @param {Object} win - Live KWin Window object.
 * @returns {number|string} First desktop number, "all", or "none".
 */
function desktopNumber(win) {
    if (win.onAllDesktops) return "all";
    if (!win.desktops || !win.desktops.length) return "none";
    // Arrays are zero-indexed: desktops[0] is the first assigned desktop.
    return win.desktops[0].x11DesktopNumber;
}

/**
 * Format desktop membership and frame rectangle for CLI status messages.
 *
 * frameGeometry includes window decorations; x and y are its top-left
 * coordinates, and width and height are frame dimensions.
 *
 * @param {Object} win - Live KWin Window object.
 * @returns {string} Human-readable desktop, position and size.
 */
function geometryText(win) {
    const g = win.frameGeometry;
    return "[" + desktopNumber(win) + "] (" + g.x + "," + g.y + ") " +
           g.width + "x" + g.height;
}

/**
 * Apply a previously accepted broker request to a specific KWin window.
 *
 * Change window desktop membership and frame geometry, not the displayed
 * virtual desktop. Assignment is only a placement attempt: Wayland clients
 * may converge asynchronously. Report VERIFY with the exact UUID and
 * immediate frame; the broker confirms the final observed geometry.
 *
 * @param {Object} win - Captured KWin Window object.
 * @param {Object} request - Parsed broker placement request.
 * @param {string} operation - Operation label, such as "move" or "launch".
 */
function placeWindow(win, request, operation) {
    if (!win || win.deleted) {
        finish(request, "ERROR", "Window disappeared before placement");
        return;
    }
    // Convert the broker's one-based desktop number to a zero-based array index.
    const desktop = workspace.desktops[request.desktop - 1];
    if (!desktop) {
        finish(request, "ERROR", "Virtual desktop " + request.desktop +
               " does not exist");
        return;
    }
    // UUID is the identity of the exact window acted on, never an ownership
    // claim. The broker must cross-check it with positive managed correlation.
    const uuid = windowUUID(win);
    if (!uuid) {
        finish(request, "ERROR", "Target window has no KWin UUID");
        return;
    }
    try {
        const before = geometryText(win);
        const tiled = win.tile !== null;
        const fullscreen = win.fullScreen;
        // Wayland geometry can require a client configure/commit round-trip.
        // Assigning these properties is not proof they have already settled.
        win.desktops = [desktop];
        win.frameGeometry = {
            x: request.x, y: request.y,
            width: request.width, height: request.height
        };
        // The broker's existing window-observation event stream confirms the
        // final frame asynchronously, or times out if the client rejects it.
        // Do not return ERROR simply because an immediate readback is stale.
        finish(request, "VERIFY", JSON.stringify({
            window_uuid: uuid, operation: operation,
            before: before, immediate: geometryText(win),
            tiled: tiled, fullscreen: fullscreen
        }));
    } catch (err) {
        finish(request, "ERROR", "KWin operation failed: " + err);
    }
}

// The original working active-window path remains available.
/**
 * Claim an ordinary move for the window active when the KWin action fires.
 *
 * The Bash CLI has already called Submit; Take retrieves the waiting
 * request. Capture the window before the asynchronous reply, not after.
 * A missing or malformed payload does not authorize a placement.
 */
function moveFromBroker() {
    // Save the currently focused window *before* starting the asynchronous
    // D-Bus call: focus could move to a different window before the callback.
    const win = workspace.activeWindow;
    // The final function argument is a callback, executed when the D-Bus
    // response arrives. An empty payload means there is nothing to move.
    callDBus(BRIDGE, PATH, BRIDGE, "Take", function(payload) {
        if (!payload) return;
        let request;
        // The broker sends JSON text, not an already constructed JS object.
        // Parsing may throw if the text is malformed; do not attempt to place
        // a window using an invalid request.
        try { request = JSON.parse(payload); }
        catch (err) { console.warn("joetoo: malformed move payload: " + err); return; }
        placeWindow(win, request, "move");
    });
}

/**
 * Claim an optional move for the captured active window and resident source.
 *
 * Optional moves use a distinct claim path: an old resident must never
 * interpret zero placeholders as actual position, size or desktop values.
 * Check the exact captured identity and remaining lifetime before applying.
 */
function moveOptionalFromBroker() {
    // Capture the window, clock and UUID before sending the asynchronous claim.
    const win = workspace.activeWindow;
    const started = Date.now();
    const identifier = windowUUID(win);
    callDBus(BRIDGE, PATH, BRIDGE, "TakeMove", observerSource, identifier, function(payload) {
        if (!payload) return;
        let request;
        try { request = JSON.parse(payload); }
        catch (_unusedError) { console.warn("joetoo: malformed optional move payload"); return; }
        // Reject a disappeared or replaced captured window; never substitute current focus.
        if (!win || win.deleted || windowUUID(win) !== identifier) {
            finish(request, "ERROR", "Captured window disappeared"); return;
        }
        // Starting the local timer before TakeMove is conservative about bus
        // latency; never apply a callback after its remaining request lifetime.
        const elapsed = Date.now() - started;
        if (!Number.isFinite(request.remaining_ms) || elapsed < 0 ||
            elapsed >= request.remaining_ms) {
            finish(request, "ERROR", "Optional move request expired"); return;
        }
        placeOptionalWindow(win, request);
    });
}

/**
 * Resolve and apply an optional move or explicit SDL viewer placement.
 *
 * Capture the current frame and desktop membership, then resolve omitted
 * fields using that snapshot. Validate desktop, dimensions and window mode
 * before mutating KWin. Desktop-only changes need not assign geometry.
 * Report captured and resolved values for broker verification; failures
 * produce ERROR rather than silently substituting another target.
 *
 * @param {Object} win - Exact window selected by the claim path.
 * @param {Object} request - Broker request with preservation flags and values.
 */
// Keep geometry resolution and ordered mode/range guards together.
// eslint-disable-next-line complexity
function placeOptionalWindow(win, request) {
    try {
        const uuid = windowUUID(win);
        if (!uuid || win.deleted) throw new Error("Captured window disappeared");
        // Copy the current KWin properties into plain JavaScript data for verification.
        const captured = {
            geometry: {x: win.frameGeometry.x, y: win.frameGeometry.y,
                       width: win.frameGeometry.width, height: win.frameGeometry.height},
            desktops: (win.desktops || []).map(d => Number(d.x11DesktopNumber))
                .sort((a, b) => a - b),
            on_all_desktops: Boolean(win.onAllDesktops)
        };
        // Deep-copy the snapshot so resolving fields cannot alter captured evidence.
        const resolved = JSON.parse(JSON.stringify(captured));
        const desktop = request.preserve_desktop ? null : workspace.desktops[request.desktop - 1];
        if (!request.preserve_desktop && (!Number.isInteger(request.desktop) ||
                request.desktop < 1 || !desktop)) {
            throw new Error("Virtual desktop does not exist");
        }
        // Resolve each component independently; preserve position and size as requested.
        for (const key of ["x", "y", "width", "height"]) {
            // Note: 3-char equality comparison operators ===, !== are considered "strict";
            // they compare both value and type with no automatic type conversion
            // the 2-char form ==, != is cosidered "loose (abstract)" and coerces types to
            // match before comparing (according to complex rules)
            const preserve = key === "x" || key === "y"
                ? request.preserve_position : request.preserve_size;
            if (!preserve) resolved.geometry[key] = request[key];
            const value = resolved.geometry[key];
            if (!Number.isFinite(value) || value > 32768 ||
                value < (key === "x" || key === "y" ? -32768 : 1)) {
                throw new Error("Resolved geometry out of range");
            }
        }
        // Explicit desktop selection replaces membership; otherwise retain the snapshot.
        if (!request.preserve_desktop) {
            resolved.desktops = [request.desktop];
            resolved.on_all_desktops = false;
        }
        // Both null and undefined denote an absent tile reference.
        // eslint-disable-next-line eqeqeq
        const tiled = win.tile != null;
        const fullscreen = Boolean(win.fullScreen);
        const changesGeometry = !request.preserve_position || !request.preserve_size;
        // Installed KWin window.h exposes maximizeMode; MaximizeRestore is 0
        // in effect/globals.h. Unknown mode support also fails closed here.
        if (changesGeometry && (tiled || fullscreen || win.maximizeMode !== 0)) {
            throw new Error(
                "Refusing geometry change on tiled/fullscreen/maximized or unknown-mode window");
        }
        const before = geometryText(win);
        // Resolve all omitted fields immediately before assignment, without
        // an intervening D-Bus round trip or a second active-window lookup.
        if (!request.preserve_desktop) win.desktops = [desktop];
        if (changesGeometry) {
            if (request.sdlDiagnostic) request.sdlDiagnostic.push("assignment_attempt");
            win.frameGeometry = resolved.geometry;
        }
        // Return attempted values, not a claim that asynchronous placement has converged.
        if (request.sdlDiagnostic) request.sdlDiagnostic.push("assignment_returned");
        finish(request, "VERIFY", JSON.stringify({
            window_uuid: uuid, source: observerSource, before: before,
            tiled: tiled, fullscreen: fullscreen, captured: captured, resolved: resolved
        }));
    } catch (err) {
        finish(request, "ERROR", "Optional move failed: " + err);
    }
}

registerShortcut("joetoo_bridge_move_optional", "Joetoo optional active-window move", "",
    moveOptionalFromBroker);

/**
 * Claim the broker-authorized SDL viewer placement after operator release.
 *
 * Resolve only the broker-owned UUID, never activeWindow. Verify source,
 * remaining lifetime, unique window identity, PID, resource class and title
 * marker before invoking optional placement with all fields explicit.
 * No focus or stacking request is made and no additional observer is installed.
 */
function sdlPlacementFromBroker() {
    const started = Date.now();
    // Keep expiry, source and exact viewer identity checks in the callback.
    // eslint-disable-next-line complexity
    callDBus(BRIDGE, PATH, BRIDGE, "TakeSdlPlacement", observerSource, function(payload) {
        if (!payload) return;
        let r;
        try { r = JSON.parse(payload); } catch (_unusedError) { return; }
        // Allocate diagnostic stages only for requests that explicitly opt in.
        if (r.sdl_diagnostic === 1) r.sdlDiagnostic = [];
        const elapsed = Date.now() - started;
        if (r.source !== observerSource || !Number.isFinite(r.remaining_ms) ||
            elapsed < 0 || elapsed >= r.remaining_ms) {
            if (r.sdlDiagnostic) r.sdlDiagnostic.push("callback_rejected");
            finish(r, "ERROR", "SDL placement callback expired/source changed"); return;
        }
        /**
         * Normalize UUID spelling for comparison, without substituting window identity.
         * @param {*} value - UUID-like value exposed by the scripting API.
         * @returns {string} Lower-case string without braces.
         */
        const canonical = value => String(value).replace(/[{}]/g, "").toLowerCase();
        const matches = workspace.stackingOrder
            .filter(win => canonical(windowUUID(win)) === r.window_uuid);
        // Require exactly one matching window and a fully specified placement request.
        const win = matches.length === 1 ? matches[0] : null;
        if (!win || win.deleted || !win.normalWindow || Number(win.pid) !== r.pid ||
                String(win.resourceClass || "").toLowerCase() !== r.resource_class ||
                String(win.caption || "") !== r.title_marker || r.preserve_desktop !== false ||
                r.preserve_position !== false || r.preserve_size !== false) {
            if (r.sdlDiagnostic) r.sdlDiagnostic.push("uuid_rejected");
            finish(r, "ERROR", "Registered SDL viewer identity unavailable"); return;
        }
        if (r.sdlDiagnostic) r.sdlDiagnostic.push("uuid_selected");
        placeOptionalWindow(win, r);
    });
}
registerShortcut("joetoo_bridge_sdl_placement", "Joetoo operator SDL placement", "",
    sdlPlacementFromBroker);

// New-window path: handle the exact window supplied by KWin.
/*
 * The windowAdded signal supplies the exact new KWin Window object.
 * connect(function(win) { ... }) registers a callback for later execution.
 *
 * This legacy armed-launch path asks the broker to match application hints
 * (class and desktop-file name). Those hints do not establish managed
 * ownership or authority to close/delete the window. The managed paths use
 * separate positive correlation and authorization.
 */
workspace.windowAdded.connect(function(win) {
    if (!win || !win.normalWindow) return; // Ignore panels, tooltips, etc.
    // `|| ""` substitutes an empty string if KWin did not provide a value;
    // String(...) makes the D-Bus inputs consistently strings.
    const resourceClass = String(win.resourceClass || "");
    const desktopFile = String(win.desktopFileName || "");

    // Broker only returns a request if we armed one for this application.
    // The two class hints are passed to the Python TakeLaunch method, which
    // decides whether this new window matches the one pending launch request.
    callDBus(BRIDGE, PATH, BRIDGE, "TakeLaunch",
             resourceClass, desktopFile, function(payload) {
        if (!payload) return;
        let request;
        try { request = JSON.parse(payload); }
        catch (err) { console.warn("joetoo: malformed launch payload: " + err); return; }
        // `win` is captured from this particular windowAdded notification.
        // Another window becoming active does not change that reference.
        placeWindow(win, request, "launch");
    });
});

// Make a named KWin shortcut action available to kglobalaccel. Its first
// argument is the identifier used by the Bash CLI's invokeShortcut call;
// the second is a human-readable description. The empty shortcut string
// specifies no default key combination. KWin calls moveFromBroker when this
// action is invoked. There is no polling loop inside the resident script.
registerShortcut("joetoo_bridge_move", "Joetoo brokered move", "", moveFromBroker);

/*
 * Resident window observation: evidence, not ownership.
 * KWin exposes window existence, application hints, desktop and geometry.
 * It cannot establish a Konsole's shell command, SSH destination or launch
 * recipe; those application-level contracts belong to the broker/CLI.
 *
 * Source and revision labels distinguish resident instances and order
 * asynchronous messages. They are not ownership proof or authentication.
 */
const observerSource = String(Date.now()) + "-" + Math.random().toString(36).slice(2);
let observerRevision = 0;

// Store plain snapshots keyed by KWin UUID. Unlike request IDs from the
// Python broker, internalId belongs to the WINDOW and lasts only as long as
// that KWin window does. No managed_id or permission to close is created.
const observedWindows = new Map();
// Keep signal subscriptions separately so they can be disconnected on removal.
const observationSignals = new Map();

/**
 * Extract the Qt internalId as a usable window identity string.
 *
 * The Python broker normalizes the Qt QUuid string representation. If a
 * backend does not expose a usable value, return an empty string rather
 * than invent identity from a title, PID or class.
 *
 * @param {Object} win - KWin Window reference, possibly absent.
 * @returns {string} Window identity, or an empty string when unavailable.
 */
function windowUUID(win) {
    if (!win || win.internalId === undefined || win.internalId === null) return "";
    const identifier = String(win.internalId);
    if (!identifier || identifier === "[object Object]") return "";
    return identifier;
}

/**
 * Copy currently available KWin properties into a plain observation record.
 *
 * Never serialize a Qt Window object itself. Caption, class and PID are
 * application hints, not proof of shell commands, SSH hosts, VNC transport
 * connections or browser pages. Non-normal or unidentified windows are
 * not represented in this inventory.
 *
 * @param {Object} win - Window supplied by KWin.
 * @returns {?Object} Plain observation record, or null when ineligible.
 */
function captureWindow(win) {
    const id = windowUUID(win);
    if (!id || !win.normalWindow) return null;

    const g = win.frameGeometry;
    // `onAllDesktops` is explicit because an empty desktops array alone is
    // not an ordinary desktop number. KWin desktop numbers start at 1.
    const desktops = [];
    const assigned = win.desktops || [];
    for (let i = 0; i < assigned.length; i++) {
        desktops.push(Number(assigned[i].x11DesktopNumber));
    }
    // Convert Qt properties to JSON-compatible values; limit caption length.
    return {
        uuid: id,
        pid: Number(win.pid) || 0,
        resource_class: String(win.resourceClass || ""),
        resource_name: String(win.resourceName || ""),
        desktop_file: String(win.desktopFileName || ""),
        caption: String(win.caption || "").slice(0, 200),
        on_all_desktops: Boolean(win.onAllDesktops),
        desktops: desktops,
        geometry: {x: Number(g.x), y: Number(g.y),
                   width: Number(g.width), height: Number(g.height)}
    };
}

/**
 * Publish a diagnostic observation with a resident source and revision.
 *
 * This calls ObserveWindow, not SubmitLaunch, managed registration or a
 * close operation. The revision increments before the asynchronous send.
 *
 * @param {string} event - Observation event name.
 * @param {Object} snapshot - Plain captured window record; absent records are ignored.
 */
function sendObservation(event, snapshot) {
    if (!snapshot) return;
    callDBus(BRIDGE, PATH, BRIDGE, "ObserveWindow",
             JSON.stringify({source: observerSource, revision: ++observerRevision,
                             event: event, window: snapshot}));
}

/**
 * Refresh the cached snapshot and report meaningful observation changes.
 *
 * An unchanged changed event is suppressed; added/existing observations are
 * reported even when the snapshot matches. Store the new snapshot first.
 *
 * @param {string} event - Observation event name.
 * @param {Object} win - Window supplied by KWin.
 * @returns {string|undefined} Observed UUID, or undefined when ineligible.
 */
function observeWindow(event, win) {
    const snapshot = captureWindow(win);
    if (!snapshot) return;
    const before = observedWindows.get(snapshot.uuid);
    observedWindows.set(snapshot.uuid, snapshot);
    if (event !== "changed" || !before ||
            JSON.stringify(before) !== JSON.stringify(snapshot)) {
        sendObservation(event, snapshot);
    }
    return snapshot.uuid;
}

/**
 * Subscribe to changes on an eligible window once per UUID.
 *
 * Capture the specific Window reference, never whichever window is active
 * later. Retain the callback and window so removal can disconnect signals
 * and release references to closed Qt objects.
 *
 * @param {Object} win - Window supplied by KWin.
 */
function followWindow(win) {
    const id = windowUUID(win);
    if (!id || !win.normalWindow || observationSignals.has(id)) return;
    /**
     * Recapture this window whenever one of its subscribed Qt signals fires.
     */
    const changed = function() { observeWindow("changed", win); };
    // These signals notify us about user-driven movement, resizing, desktop
    // changes, app identity hints and captions even without joetoo actions.
    win.frameGeometryChanged.connect(changed);
    win.desktopsChanged.connect(changed);
    win.captionChanged.connect(changed);
    win.desktopFileNameChanged.connect(changed);
    win.windowClassChanged.connect(changed);
    observationSignals.set(id, {win: win, changed: changed});
}

/**
 * Report removal from the last snapshot and release observation subscriptions.
 *
 * A removed Qt object may be invalid, so do not reread disappearing frame
 * or caption data. Try UUID and then the exact stored object reference.
 * Signal disconnection is best-effort; remove local subscription records.
 *
 * @param {Object} win - Window reference delivered by windowRemoved.
 */
function forgetWindow(win) {
    // KWin normally keeps internalId readable here, but find the stored
    // identity by the same window-object reference if deletion hid its ID.
    let id = windowUUID(win);
    if (!id || !observedWindows.has(id)) {
        for (const [candidate, hooks] of observationSignals) {
            if (hooks.win === win) { id = candidate; break; }
        }
    }
    const prior = id ? observedWindows.get(id) : null;
    if (!prior) return;
    sendObservation("removed", prior);
    observedWindows.delete(id);
    const hooks = observationSignals.get(id);
    if (hooks) {
        // The Qt object may already be in deletion; disconnect when possible
        // but always release our JavaScript references in the local map.
        try {
            hooks.win.frameGeometryChanged.disconnect(hooks.changed);
            hooks.win.desktopsChanged.disconnect(hooks.changed);
            hooks.win.captionChanged.disconnect(hooks.changed);
            hooks.win.desktopFileNameChanged.disconnect(hooks.changed);
            hooks.win.windowClassChanged.disconnect(hooks.changed);
        } catch (err) {
            console.warn("joetoo: window signal cleanup: " + err);
        }
        observationSignals.delete(id);
    }
}

/**
 * Synchronize the existing window inventory on startup or explicit refresh.
 *
 * Enumerate the current stack, refresh snapshots and establish missing
 * subscriptions. A refresh can repopulate the broker cache after an OpenRC
 * broker restart while the same KWin resident remains loaded. The single
 * inventory message defines the broker's synchronization boundary.
 */
// Keep capability predicates with the synchronized inventory report.
// eslint-disable-next-line complexity
function reportExistingWindows() {
    const windows = workspace.stackingOrder;
    const snapshots = [];
    for (const win of windows) {
        const id = observeWindow("existing", win);
        followWindow(win);
        if (id) snapshots.push(observedWindows.get(id));
    }
    // The separate existing events retain backward-compatible diagnostics.
    // This ONE complete inventory message marks a synchronization boundary:
    // the broker validates it first, then atomically replaces its current map.
    // KWin runs this enumeration synchronously on its scripting thread.
    // Advertise capability flags from the APIs exposed by this KWin scripting engine.
    callDBus(BRIDGE, PATH, BRIDGE, "SyncInventory", JSON.stringify({
        source: observerSource, revision: ++observerRevision, windows: snapshots, move_protocol: 1,
        viewer_protocol: typeof workspace.getClient === "function" ? 1 : 0,
        single_raise_protocol: typeof workspace.raiseWindow === "function" &&
            workspace.stackingOrder ? 1 : 0,
        single_lower_protocol: typeof workspace.slotWindowLower === "function" &&
            typeof workspace.raiseWindow === "function" && workspace.stackingOrder &&
            typeof workspace.activeWindow !== "undefined" ? 1 : 0,
        initial_layout_protocol: typeof workspace.raiseWindow === "function" &&
            workspace.stackingOrder &&
            workspace.currentDesktop &&
            Number.isInteger(Number(workspace.currentDesktop.x11DesktopNumber)) &&
            typeof workspace.activeWindow !== "undefined" ? 1 : 0
    }));
}

// Install event handlers BEFORE enumerating, so windows created during script
// initialization are not silently omitted. Added/removed are KWin events;
// they are not requests to launch or terminate applications.
workspace.windowAdded.connect(function(win) {
    observeWindow("added", win);
    followWindow(win);
});
workspace.windowRemoved.connect(forgetWindow);

// The existing Bash CLI can invoke this named KWin action using kglobalaccel
// to refresh diagnostics (e.g. after the broker restarts). No default hotkey.
registerShortcut("joetoo_bridge_observe", "Joetoo refresh window observations",
                 "", reportExistingWindows);
reportExistingWindows();
// ---------------- End resident window observation ----------------

/**
 * Claim and correlate a TigerVNC desktop-role window before placement.
 *
 * XIDs come from the broker's scoped X11 observer. Resolve them through
 * KWin and submit UUID/PID/class/lifecycle evidence for broker validation.
 * After the asynchronous response, resolve the same XID and UUID again;
 * no title matching or current-focus substitution is allowed.
 */
function managedViewerFromBroker() {
    // This path requires the KWin X11 client lookup API.
    if (typeof workspace.getClient !== "function") return;
    // Keep XID/PID/class/UUID checks with the asynchronous claim.
    // eslint-disable-next-line complexity
    callDBus(BRIDGE, PATH, BRIDGE, "TakeManagedViewer", observerSource, function(payload) {
        if (!payload) return;
        let request;
        try { request = JSON.parse(payload); } catch (_unusedError) { return; }
        if (request.source !== observerSource || !Array.isArray(request.xids)) return;
        // Build only eligible XID/UUID candidates for the broker to adjudicate.
        const matches = [];
        for (const xid of request.xids) {
            const win = workspace.getClient(xid);
            if (!win || win.deleted || !win.normalWindow ||
                Number(win.pid) !== request.pid) continue;
            const cls = String(win.resourceClass || "").toLowerCase();
            if (cls !== "vncviewer") continue;
            const identifier = windowUUID(win);
            if (identifier) matches.push({xid: xid, uuid: identifier});
        }
        // Start the clock for the second asynchronous broker authorization round trip.
        const resolutionStarted = Date.now();
        callDBus(BRIDGE, PATH, BRIDGE, "CompleteManagedViewer", JSON.stringify({
            id: request.id, claim: request.claim, source: observerSource, matches: matches
        }), function(placement) {
            if (!placement) return;
            let r;
            try { r = JSON.parse(placement); } catch (_unusedError) { return; }
            if (r.source !== observerSource ||
                Date.now() - resolutionStarted >= r.remaining_ms) return;
            // Re-resolve the same XID and UUID after the async broker round-trip.
            const selected = matches.find(
                m => m.uuid.replace(/[{}]/g, "").toLowerCase() === r.window_uuid);
            const win = selected ? workspace.getClient(selected.xid) : null;
            if (!win || win.deleted || Number(win.pid) !== request.pid ||
                    windowUUID(win).replace(/[{}]/g, "").toLowerCase() !== r.window_uuid) {
                finish(r, "ERROR", "Verified viewer disappeared before placement"); return;
            }
            placeWindow(win, r, "launch");
        });
    });
}
registerShortcut("joetoo_bridge_viewer", "Joetoo verified TigerVNC desktop", "",
    managedViewerFromBroker);

/**
 * Perform one initial stack/focus transaction for a positively registered cohort.
 *
 * The broker supplies authorized UUIDs, order, geometry and timing bounds.
 * Capture the pre-claim active window and displayed desktop for comparison,
 * not as an operation target. Raise the cohort once and optionally request
 * one activation; observe convergence without reclaiming competing focus.
 * The single-lower variant uses its own transaction below. No persistent
 * stacking rule or subscription to future user overrides is installed.
 */
function initialLayoutFromBroker() {
    /**
     * Normalize a Qt UUID to the broker's canonical spelling.
     *
     * Remove braces from a correctly shaped UUID and lower-case the string.
     * Never substitute class, title or PID for missing identity.
     *
     * @param {Object} win - KWin Window reference, possibly absent.
     * @returns {string} Canonical identity string, or empty string.
     */
    function layoutUUID(win) {
        return windowUUID(win)
            .replace(
                /^\{([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\}$/i,
                "$1").toLowerCase();
    }
    // Capture the pre-claim context and clock before the asynchronous request.
    const beforeActive = workspace.activeWindow;
    const beforeDesktop = workspace.currentDesktop;
    const beforeDesktopId = String(beforeDesktop && beforeDesktop.id);
    const beforeDesktopNumber = Number(beforeDesktop && beforeDesktop.x11DesktopNumber);
    const beforeActiveId = layoutUUID(beforeActive);
    const started = Date.now();
    // Keep the cohort checks and callback-owned observation state together.
    // eslint-disable-next-line complexity, max-statements
    callDBus(BRIDGE, PATH, BRIDGE, "TakeInitialLayout", observerSource, function(payload) {
        if (!payload) return;
        let r;
        try { r = JSON.parse(payload); } catch (_unusedError) { return; }
        // Dispatch the one-shot lower variant; it owns its own result and cleanup.
        if (r.single_lower === true) {
            singleLowerFromBroker(r, beforeActiveId, beforeDesktopId, beforeDesktopNumber, started);
            return;
        }
        // Initialize plain result evidence, not a claim of completed placement or focus.
        const result = {source: observerSource, order: [], focus_attempted: false,
                        before_active_uuid: beforeActiveId,
                        active_uuid: layoutUUID(workspace.activeWindow),
                        current_desktop: Number(workspace.currentDesktop &&
                            workspace.currentDesktop.x11DesktopNumber),
                        geometry_unchanged: false};
        /*
         * These closure variables belong only to this claimed transaction.
         * done fences queued callbacks; guardPending limits outstanding status
         * queries; the timer and connection list own temporary observation hooks.
         * The focus deadline is bounded by both request lifetime and focus timeout.
         */
        let done = false, timer = null, guardPending = false;
        let focusStarted = null, focusDeadline = null;
        const connections = [];
        /**
         * Connect a supported Qt signal and remember the exact callback for cleanup.
         * @param {Object} signal - Qt signal, possibly unavailable.
         * @param {Function} callback - Observer to register.
         * @returns {boolean} Whether the connection was installed.
         */
        function connect(signal, callback) {
            if (signal && typeof signal.connect === "function" &&
                typeof signal.disconnect === "function") {
                signal.connect(callback);
                connections.push([signal, callback]);
                return true;
            }
            return false;
        }
        /**
         * Stop temporary observation and release callback and timer references.
         * Destroyed Qt objects may reject disconnect; cleanup remains best-effort.
         * The caller sets done before cleanup so queued callbacks cannot act.
         */
        function cleanup() {
            if (timer) timer.stop();
            for (const [signal, callback] of connections) {
                try {
                    signal.disconnect(callback);
                } catch (_unusedError) {
                    /* QObject may already be destroyed. */
                }
            }
            connections.length = 0;
            if (timer && typeof timer.deleteLater === "function") timer.deleteLater();
            timer = null;
        }
        /**
         * Check the resident source, transaction lifetime and displayed desktop.
         * @returns {string} Diagnostic reason, or empty string if context remains valid.
         */
        function contextError() {
            const elapsed = Date.now() - started;
            if (r.source !== observerSource)
                return "Observer source replaced during initial layout";
            if (!Number.isFinite(r.remaining_ms) || elapsed < 0 || elapsed >= r.remaining_ms)
                return "Initial layout transaction expired";
            if (String(workspace.currentDesktop && workspace.currentDesktop.id)
                !== beforeDesktopId ||
                Number(workspace.currentDesktop &&
                    workspace.currentDesktop.x11DesktopNumber) !== beforeDesktopNumber)
                return "Displayed desktop changed during initialization";
            return "";
        }
        /**
         * Re-resolve every requested cohort UUID from the current KWin stack.
         * Reject incompatible modes or changed desktop/frame membership; use
         * windowList only for a diagnostic when the stack lacks the UUID.
         * @returns {Object[]} Current KWin windows corresponding to requested entries.
         * @throws {Error} Required identity, mode or geometry evidence is incompatible.
         */
        function resolveCohort() {
            const available = workspace.stackingOrder;
            return r.entries.map(e => {
                const win = available.find(w => layoutUUID(w) === e.uuid);
                // Keep resolution anchored to the actual stack. windowList is
                // diagnostic evidence only, never an alternate ownership path.
                if (!win) {
                    const listed = typeof workspace.windowList === "function" ?
                        workspace.windowList().some(w => layoutUUID(w) === e.uuid) : "unavailable";
                    throw new Error("Cohort UUID [" + e.uuid +
                        "]: stackingOrder match=false; windowList match=" + listed);
                }
                // Do not coerce an unknown Qt enum/property into a normal mode.
                // Include its JS type: undefined and numeric zero differ here.
                const checks = [
                    ["deleted", win.deleted, Boolean(win.deleted)],
                    ["fullScreen", win.fullScreen, Boolean(win.fullScreen)],
                    ["keepAbove", win.keepAbove, Boolean(win.keepAbove)],
                    ["keepBelow", win.keepBelow, Boolean(win.keepBelow)],
                    // Both null and undefined denote an absent tile reference.
                    // eslint-disable-next-line eqeqeq
                    ["tile", win.tile, win.tile != null],
                    ["maximizeMode", win.maximizeMode, win.maximizeMode !== 0]
                ];
                // The first failing predicate provides a property-specific diagnostic.
                const incompatible = checks.find(check => check[2]);
                if (incompatible) {
                    throw new Error("Cohort UUID [" + e.uuid + "]: incompatible " +
                        incompatible[0] +
                        "=" + String(incompatible[1]) + " (type=" + typeof incompatible[1] + ")");
                }
                // Verify the admitted frame and desktop membership before operating on the cohort.
                const g = win.frameGeometry;
                const desktops = (win.desktops || []).map(d => Number(d.x11DesktopNumber));
                if (["x", "y", "width", "height"].some(k => g[k] !== e.geometry[k]) ||
                    JSON.stringify(desktops) !== JSON.stringify(e.desktops) ||
                    Boolean(win.onAllDesktops) !== e.on_all_desktops)
                        throw new Error("Cohort UUID [" + e.uuid +
                            "]: frame/membership changed");
                return win;
            });
        }
        /**
         * Read actual post-operation focus, stack order and geometry into result.
         * Activation may itself restack a window, so use observed order rather
         * than assuming the earlier raise calls achieved the desired final state.
         */
        function readback() {
            // Read back after activation as activation itself may raise a window.
            result.active_uuid = layoutUUID(workspace.activeWindow);
            result.current_desktop = Number(workspace.currentDesktop &&
                workspace.currentDesktop.x11DesktopNumber);
            result.order = workspace.stackingOrder.map(layoutUUID)
                .filter(id => r.order.includes(id));
            if (r.single_raise === true) {
                result.raise_order = workspace.stackingOrder
                    .filter(w => !w.deleted && w.normalWindow &&
                    (w.onAllDesktops || (w.desktops || [])
                        .some(d => Number(d.x11DesktopNumber) === r.entries[0].desktop)))
                    .map(layoutUUID);
            }
            // Keep geometry and stack evidence even when focus never converges.
            const windows = workspace.stackingOrder;
            result.geometry_unchanged = r.entries.every(e => {
                const w = windows.find(win => layoutUUID(win) === e.uuid);
                return w && !w.deleted && ["x", "y", "width", "height"]
                    .every(k => w.frameGeometry[k] === e.geometry[k]) &&
                    JSON.stringify((w.desktops || []).map(d => Number(d.x11DesktopNumber)))
                    === JSON.stringify(e.desktops) &&
                    Boolean(w.onAllDesktops) === e.on_all_desktops;
            });
        }
        /**
         * Complete the initial-layout transaction at most once.
         * Fence late replies, release observers, collect final evidence and send
         * CompleteInitialLayout. Preserve readback even on an unsuccessful focus
         * attempt; the final context check can override the reported reason.
         * @param {string} reason - Error explanation, or empty string on success.
         * @param {string} phase - Focus observation outcome reported to the broker.
         */
        function finishInitialLayout(reason, phase) {
            if (done) return;
            done = true; // In-flight DBus replies and queued Qt signals become inert.
            cleanup();
            result.focus_observation = phase;
            result.focus_elapsed_ms = focusStarted === null
                ? 0 : Math.max(0, Date.now() - focusStarted);
            try {
                readback();
                if (r.single_raise === true && (!result.raise_order.length ||
                    result.raise_order[result.raise_order.length - 1] !== r.order[0]))
                    reason = reason ||
                        "Single-window raise did not verify above existing normal windows";
            } catch (err) { reason = reason || String(err); }
            const invalid = contextError();
            if (invalid) reason = invalid;
            if (reason) result.error = reason;
            callDBus(BRIDGE, PATH, BRIDGE, "CompleteInitialLayout", r.id, JSON.stringify(result));
        }
        /**
         * Observe bounded focus convergence without requesting another activation.
         * Revalidate the cohort and context, interrupt on competing activation or
         * expiry, and confirm the existing broker lease before delayed success.
         * @param {boolean} authorised - Whether this observation follows a valid status reply.
         */
        function observe(authorised) {
            if (done) return;
            try {
                const invalid = contextError();
                if (invalid) { finishInitialLayout(invalid, "interrupted or expired"); return; }
                resolveCohort(); // Never retain a vanished/incompatible QObject as a target.
                const active = layoutUUID(workspace.activeWindow);
                // An unchanged pre-request window is not evidence of intervention.
                // A different activation may be a user or client: do not reclaim it.
                if (active && active !== r.preferred_uuid && active !== beforeActiveId) {
                    finishInitialLayout("Competing activation observed: UUID [" + active +
                        "]; user/client cause unknown", "interrupted");
                    return;
                }
                if (Date.now() >= focusDeadline) {
                    finishInitialLayout("Focus observation timed out: preferred UUID [" +
                        r.preferred_uuid +
                           "] observed [" + active + "]", "timeout");
                    return;
                }
                // Confirm the existing broker lease/source/ownership is still live.
                // This read-only call never renews the lease or requests activation.
                if (authorised) {
                    if (active === r.preferred_uuid) finishInitialLayout("", "delayed");
                } else if (!guardPending) {
                    guardPending = true;
                    callDBus(BRIDGE, PATH, BRIDGE, "InitialLayoutStatus", r.id,
                        function(statusPayload) {
                        // Ignore late replies; otherwise release the pending-query flag.
                        if (done) return;
                        guardPending = false;
                        let status;
                        try { status = JSON.parse(statusPayload); } catch (_unusedError) {
                            finishInitialLayout(
                                "Initial-layout status unavailable during focus observation",
                                "interrupted");
                            return;
                        }
                        if (status.id !== r.id || status.state !== "RUNNING") {
                            finishInitialLayout(
                                "Initial-layout lease/source/ownership no longer valid: " +
                                String(status.state), "interrupted");
                            return;
                        }
                        observe(true);
                    });
                }
            } catch (err) { finishInitialLayout(String(err), "interrupted"); }
        }
        /**
         * Run one watchdog observation and rearm only while the operation is live.
         * The next interval is bounded by the configured poll, focus deadline and
         * remaining transaction lifetime.
         */
        function tick() {
            observe(false);
            if (!done) timer.start(Math.max(1, Math.min(r.focus_poll_interval_ms,
                                                      focusDeadline - Date.now(),
                                                      r.remaining_ms - (Date.now() - started))));
        }
        try {
            // Reject stale context or changed focus before the first stack mutation.
            const invalid = contextError();
            if (invalid || layoutUUID(workspace.activeWindow) !== beforeActiveId)
                throw new Error(
                    invalid || "Initial layout stale or user focus changed during claim");
            // Validate the broker-provided observation timing before using a Qt timer.
            if (!Number.isInteger(r.focus_timeout_ms) || r.focus_timeout_ms < 1 ||
                r.focus_timeout_ms > 2000 ||
                !Number.isInteger(r.focus_poll_interval_ms) || r.focus_poll_interval_ms < 1 ||
                r.focus_poll_interval_ms > Math.min(250, r.focus_timeout_ms))
                throw new Error("Invalid focus observation timing in initial-layout claim");
            // Resolve the entire cohort first, then raise in the broker-provided order.
            const cohort = resolveCohort();
            if (typeof workspace.raiseWindow !== "function")
                throw new Error("KWin raiseWindow unavailable");
            for (const id of r.order) workspace.raiseWindow(cohort.find(w => layoutUUID(w) === id));
            // Skip activation when no preferred target is requested on the displayed desktop.
            if (!r.preferred_uuid || beforeDesktopNumber !== r.entries[0].desktop) {
                finishInitialLayout("", "not attempted"); return;
            }
            const target = cohort.find(w => layoutUUID(w) === r.preferred_uuid);
            if (!target || !(target.desktops || [])
                .some(d => Number(d.x11DesktopNumber) === beforeDesktopNumber))
                throw new Error("Preferred target is not visible on this desktop");
            // Bound focus observation by both the focus timeout and original claim lifetime.
            focusStarted = Date.now();
            focusDeadline = Math.min(focusStarted + r.focus_timeout_ms, started + r.remaining_ms);
            result.focus_attempted = true;
            workspace.activeWindow = target; // Exactly one activation request.
            result.initial_active_uuid = layoutUUID(workspace.activeWindow);
            if (result.initial_active_uuid === r.preferred_uuid) {
                finishInitialLayout("", "immediate"); return;
            }
            // If immediate activation did not converge, require a bounded observation timer.
            if (typeof QTimer !== "function") {
                finishInitialLayout(
                    "KWin QTimer unavailable for bounded focus observation", "unsupported");
                return;
            }
            timer = new QTimer();
            timer.singleShot = true;
            if (!connect(timer.timeout, tick))
                throw new Error("KWin timer timeout signal unavailable");
            // Event-driven observations are primary; the configurable timer is
            // also a watchdog for source/lease loss and missed/missing signals.
            connect(workspace.windowActivated, function(win) {
                if (done) return;
                const id = layoutUUID(win);
                // Unlike unchanged polling, an activation signal is new event
                // evidence, even if the original active window is reactivated.
                if (id && id !== r.preferred_uuid) {
                    finishInitialLayout("Competing activation event: UUID [" + id +
                        "]; user/client cause unknown", "interrupted");
                    return;
                }
                observe(false);
            });
            connect(workspace.currentDesktopChanged, function() { observe(false); });
            connect(workspace.windowRemoved, function() { observe(false); });
            tick();
        } catch (err) { finishInitialLayout(String(err), "interrupted"); }
    });
}
/**
 * Lower one already positively registered window as a one-shot operation.
 *
 * KWin exposes an active-window lower slot, not lowerWindow(window). On the
 * shown desktop, verify activation of the exact target before one lower.
 * On an inactive desktop, raise only participating normal-layer peers in
 * their existing order; never raise protected or hidden helpers. Verify
 * raw and participating stack evidence and geometry. Neither path installs
 * a persistent keep-below rule or switches the displayed desktop.
 *
 * @param {Object} r - Claimed broker transaction and timing/identity evidence.
 * @param {string} beforeActiveId - Active UUID captured before the claim.
 * @param {string} beforeDesktopId - Displayed desktop identity before the claim.
 * @param {number} beforeDesktopNumber - Displayed desktop number before the claim.
 * @param {number} started - Local pre-claim wall-clock time in milliseconds.
 */
// Keep the single-lower operation and callback-owned state together.
// eslint-disable-next-line complexity
function singleLowerFromBroker(r, beforeActiveId, beforeDesktopId, beforeDesktopNumber, started) {
    /**
     * Normalize a window UUID using the same canonical convention as initial layout.
     * @param {Object} win - KWin Window reference, possibly absent.
     * @returns {string} Canonical identity string, or empty string.
     */
    function uuid(win) {
        const raw = windowUUID(win);
        return raw
            .replace(
                /^\{([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\}$/i,
                "$1").toLowerCase();
    }
    // Keep both full physical stack evidence and participating-window order.
    const result = {source: observerSource, order: r.order.slice(), focus_attempted: false,
        before_active_uuid: beforeActiveId, active_uuid: uuid(workspace.activeWindow),
        current_desktop: beforeDesktopNumber, geometry_unchanged: false,
        lower_invoked: false, lower_settled: false, lower_peers_intact: false,
        lower_before: [], lower_order: [], lower_participants_before: [],
        lower_participants_order: [], lower_exclusions: []};
    /*
     * Transaction-local state: done fences late callbacks, pending limits
     * status queries, stable counts consecutive target-focus observations,
     * and activationStarted records the one activation attempt. baseline holds
     * pre-operation peer evidence; target is the positively resolved window.
     */
    let done = false, timer = null, stable = 0, activationStarted = null, pending = false;
    let baseline = null, target = null;
    const targetId = r.entries.length === 1 ? r.entries[0].uuid : "";
    const targetDesktop = r.entries.length === 1 ? r.entries[0].desktop : -1;
    const connections = [];
    /**
     * Register a supported Qt signal and retain its callback for cleanup.
     * @param {Object} signal - Qt signal, possibly unavailable.
     * @param {Function} callback - Observer to connect.
     * @returns {boolean} Whether the signal was connected.
     */
    function connect(signal, callback) {
        if (!signal || typeof signal.connect !== "function" ||
            typeof signal.disconnect !== "function") return false;
        signal.connect(callback); connections.push([signal, callback]); return true;
    }
    /**
     * Stop the timer, disconnect temporary callbacks and release references.
     * The completion caller fences further work before invoking this cleanup.
     */
    function stop() {
        if (timer) timer.stop();
        for (const pair of connections) {
            try {
                pair[0].disconnect(pair[1]);
            } catch (_unusedError) {
                /* KWin QObject may have vanished. */
            }
        }
        connections.length = 0;
        if (timer && typeof timer.deleteLater === "function") timer.deleteLater();
        timer = null;
    }
    /**
     * Read the number of the currently displayed virtual desktop.
     * @returns {number} Numeric conversion of KWin's current desktop number.
     */
    function current() {
        return Number(workspace.currentDesktop && workspace.currentDesktop.x11DesktopNumber);
    }
    /**
     * Check source, remaining lease, displayed desktop and single-under claim shape.
     * @returns {string} First diagnostic reason, or empty string if valid.
     */
    function guard() {
        if (r.source !== observerSource) return "Resident source changed";
        if (!Number.isFinite(r.remaining_ms) || Date.now() - started >= r.remaining_ms)
            return "Initial-layout lower lease expired";
        if (String(workspace.currentDesktop && workspace.currentDesktop.id) !== beforeDesktopId ||
            current() !== beforeDesktopNumber) return "Desktop changed during one-shot lower";
        if (r.entries.length !== 1 || r.order.length !== 1 || r.order[0] !== targetId ||
            r.entries[0].layer !== "under" || !targetId) return "Invalid single-lower cohort";
        return "";
    }
    /**
     * Select live normal windows belonging to the target desktop or all desktops.
     * Protected and invisible normal windows remain in this raw evidence set;
     * participation is classified separately.
     * @returns {Object[]} KWin Window references in physical stack order.
     */
    function eligible() {
        return workspace.stackingOrder.filter(w => !w.deleted && w.normalWindow &&
            (w.onAllDesktops || (w.desktops || [])
                .some(d => Number(d.x11DesktopNumber) === targetDesktop)));
    }
    /**
     * Classify a normal window's exclusion from the participating stack.
     *
     * In KWin 6.7.6, BelowLayer=1 and NormalLayer=2. A normalWindow can still
     * be invisible or kept below (for example xwaylandvideobridge). Never use
     * class/title or skipTaskbar as a shortcut. Required properties are public
     * Q_PROPERTY values on KWin Window; reject unavailable evidence first.
     *
     * @param {Object} w - KWin Window whose participation is being classified.
     * @returns {?string} Exclusion reason, or null for a participating peer.
     * @throws {Error} Visibility or layer evidence is unavailable or invalid.
     */
    // Validate visibility, layer and opacity before classifying peers.
    // eslint-disable-next-line complexity
    function exclusion(w) {
        if (typeof w.minimized !== "boolean" || typeof w.hidden !== "boolean" ||
            typeof w.keepAbove !== "boolean" || typeof w.keepBelow !== "boolean" ||
            !Number.isInteger(w.layer) || typeof w.opacity !== "number" ||
            !Number.isFinite(w.opacity) || w.opacity < 0 || w.opacity > 1)
            throw new Error("Single-lower peer visibility/layer evidence unavailable");
        if (w.minimized) return "minimized";
        if (w.hidden) return "hidden";
        if (w.keepBelow || w.layer === 1) return "below_layer";
        if (w.keepAbove || w.layer === 3) return "above_layer";
        if (w.layer !== 2) return "other_layer";
        if (w.opacity === 0) return "transparent";
        return null;
    }
    /**
     * Capture a window's identity, frame, membership, layer and exclusion evidence.
     * @param {Object} w - Live normal KWin Window on the target desktop.
     * @returns {Object} Plain snapshot used for before/after comparison.
     */
    function details(w) {
        const g = w.frameGeometry;
        return {id: uuid(w), frame: [g.x, g.y, g.width, g.height],
            desktops: (w.desktops || []).map(d => Number(d.x11DesktopNumber)),
            all: Boolean(w.onAllDesktops), above: Boolean(w.keepAbove), below: Boolean(w.keepBelow),
            minimized: w.minimized, hidden: w.hidden, layer: w.layer, opacity: w.opacity,
            exclusion: exclusion(w)};
    }
    /**
     * Capture the current raw target-desktop stack as plain snapshots.
     * @returns {Object[]} Evidence records in physical stack order.
     */
    function capture() { return eligible().map(details); }
    /**
     * Extract participating UUIDs without changing their relative order.
     * @param {Object[]} rows - Captured raw window snapshots.
     * @returns {string[]} UUIDs of non-excluded windows.
     */
    function participating(rows) {
        return rows.filter(row => row.exclusion === null).map(row => row.id);
    }
    /**
     * Extract excluded UUIDs and their classification reasons in stack order.
     * @param {Object[]} rows - Captured raw window snapshots.
     * @returns {Object[]} Exclusion evidence for final verification.
     */
    function excluded(rows) { return rows.filter(row => row.exclusion !== null).map(row =>
        ({uuid: row.id, reason: row.exclusion})); }
    /**
     * Compare current raw peer properties with the captured baseline by UUID.
     * Membership and every recorded property must match; stack order is checked
     * separately. A missing baseline or duplicate baseline identity fails.
     * @returns {boolean} Whether the recorded peer properties remain unchanged.
     */
    function unchanged() {
        const final = capture();
        const before = baseline;
        if (!before || final.length !== before.length) return false;
        const start = new Map(before.map(x => [x.id, x]));
        return start.size === before.length && final.every(x =>
            start.has(x.id) && JSON.stringify(x) === JSON.stringify(start.get(x.id)));
    }
    /**
     * Resolve the unique admitted single-lower target and verify its mode and frame.
     * Reject deleted, non-normal, excluded, incompatible or moved windows.
     * @returns {Object} Exact live KWin Window matching the admitted UUID.
     * @throws {Error} Identity, window mode, desktop membership or frame differs.
     */
    // Keep exact target identity, mode, membership and frame checks together.
    // eslint-disable-next-line complexity
    function checkTarget() {
        const windows = workspace.stackingOrder.filter(w => uuid(w) === targetId);
        if (windows.length !== 1 || !windows[0].normalWindow || windows[0].deleted)
            throw new Error("Original single-lower UUID unavailable or non-normal");
        const w = windows[0], e = r.entries[0], g = w.frameGeometry;
        // Both null and undefined denote an absent tile reference.
        // eslint-disable-next-line eqeqeq
        if (w.fullScreen || w.keepAbove || w.keepBelow || w.tile != null || w.maximizeMode !== 0 ||
            exclusion(w) !== null)
            throw new Error("Single-lower target has an incompatible stacking/window mode");
        if ((w.desktops || []).length !== 1 ||
            Number(w.desktops[0].x11DesktopNumber) !== targetDesktop ||
            w.onAllDesktops || ["x", "y", "width", "height"].some(k => g[k] !== e.geometry[k]))
            throw new Error("Single-lower original UUID changed desktop or frame");
        return w;
    }
    /**
     * Finish the single-lower transaction once and publish final readback evidence.
     * Stop temporary observation before verifying both raw and participating
     * stack order, exclusions, peer geometry and inactive-desktop focus.
     * @param {string} error - Existing failure reason, or empty string for verification.
     */
    // Keep one-shot cleanup, readback and final verification together.
    // eslint-disable-next-line complexity
    function finishSingleLower(error) {
        if (done) return;
        done = true;
        stop();
        try {
            const problem = guard(); if (problem && !error) error = problem;
            result.active_uuid = uuid(workspace.activeWindow);
            result.current_desktop = current();
            const final = capture();
            // Physical order, including protected surfaces.
            result.lower_order = final.map(row => row.id);
            result.lower_participants_order = participating(final);
            result.geometry_unchanged = unchanged();
            result.lower_peers_intact = result.geometry_unchanged;
            result.lower_settled = !error;
            result.focus_elapsed_ms = activationStarted === null
                ? 0 : Math.max(0, Date.now() - activationStarted);
            // Compare peers with the target removed; lowering must not reorder other windows.
            const beforePeers = result.lower_before.filter(id => id !== targetId);
            const finalPeers = result.lower_order.filter(id => id !== targetId);
            if (!error && (!result.geometry_unchanged ||
                result.lower_participants_order[0] !== targetId ||
                JSON.stringify(result.lower_exclusions) !== JSON.stringify(excluded(final)) ||
                JSON.stringify(beforePeers) !== JSON.stringify(finalPeers) ||
                JSON.stringify(result.lower_participants_before.filter(id => id !== targetId)) !==
                    JSON.stringify(result.lower_participants_order.filter(id => id !== targetId))))
                error =
                    "Single-lower participating stack, peer order or geometry failed verification";
            if (!error && beforeDesktopNumber !== targetDesktop &&
                result.active_uuid !== beforeActiveId)
                error = "Inactive-desktop lower changed active window";
        } catch (e) { error = error || String(e); }
        if (error) result.error = error;
        callDBus(BRIDGE, PATH, BRIDGE, "CompleteInitialLayout", r.id, JSON.stringify(result));
    }
    /**
     * Handle the delayed post-lower readback after the settling interval.
     * Recheck the lease context and exact target before final verification.
     */
    function settle() {
        if (done) return;
        const problem = guard(); if (problem) { finishSingleLower(problem); return; }
        try { checkTarget(); } catch (e) { finishSingleLower(String(e)); return; }
        // The readback is deliberately delayed, to catch focus-driven restacks.
        finishSingleLower("");
    }
    /**
     * Replace focus polling with a one-shot stack-settling timeout.
     * Reuse the timer, remove the previous poll connection from the cleanup
     * list and install the settle callback before starting the delay.
     */
    function startSettle() {
        // One timer is reused: disconnect focus polling before observing the
        // final stack, or its callback could invoke a second lower.
        try {
            timer.timeout.disconnect(poll);
        } catch (_unusedError) {
            /* No pending focus hook. */
        }
        const index = connections.findIndex(pair => pair[0] === timer.timeout && pair[1] === poll);
        if (index !== -1) connections.splice(index, 1);
        timer.timeout.connect(settle);
        connections.push([timer.timeout, settle]);
        timer.start(r.lower_settle_ms);
    }
    /**
     * Confirm the broker still authorizes this operation before running a callback.
     * Allow one outstanding status request; never renew the lease. Ignore a
     * reply after completion, and reject invalid JSON or a wrong request/state.
     * @param {Function} callback - Continuation to invoke after a valid status reply.
     */
    function lease(callback) {
        if (pending || done) return;
        pending = true;
        callDBus(BRIDGE, PATH, BRIDGE, "InitialLayoutStatus", r.id, function(payload) {
            pending = false;
            if (done) return;
            let response;
            try {
                response = JSON.parse(payload);
            } catch (_unusedError) {
                finishSingleLower("Initial-layout lower lease unavailable");
                return;
            }
            if (response.id !== r.id || response.state !== "RUNNING") {
                finishSingleLower("Initial-layout lower lease no longer running"); return;
            }
            const problem = guard(); if (problem) { finishSingleLower(problem); return; }
            callback();
        });
    }
    /**
     * Invoke KWin's active-window lower slot once for the verified target.
     * Recheck current focus and the exact target immediately before the call,
     * then collect pre-lower order and schedule delayed verification.
     */
    function applyActiveLower() {
        try {
            if (uuid(workspace.activeWindow) !== targetId) {
                finishSingleLower("Active UUID changed before lower slot"); return;
            }
            checkTarget();
            result.lower_verified_active_uuid = targetId;
            result.pre_lower_order = eligible().map(uuid);
            workspace.slotWindowLower(); // One exact active-window lower, never by class/title.
            result.lower_invoked = true;
            result.lower_method = "active_slot";
            startSettle();
        } catch (e) { finishSingleLower(String(e)); }
    }
    /**
     * Observe target activation until stable, interrupted or timed out.
     * Require two consecutive target-focus observations before requesting the
     * broker lease check. Never reclaim focus from a competing activation.
     */
    function poll() {
        if (done) return;
        try {
            const problem = guard(); if (problem) { finishSingleLower(problem); return; }
            checkTarget();
            const active = uuid(workspace.activeWindow);
            if (active !== targetId && active !== beforeActiveId) {
                finishSingleLower("Competing activation before lower (not reclaimed)"); return;
            }
            stable = active === targetId ? stable + 1 : 0;
            if (stable >= 2) { lease(applyActiveLower); return; }
            if (Date.now() - activationStarted >= r.focus_timeout_ms) {
                finishSingleLower("Single-lower activation did not settle before timeout"); return;
            }
            timer.start(r.focus_poll_interval_ms);
        } catch (e) { finishSingleLower(String(e)); }
    }
    try {
        // Validate the original claim and pre-claim focus before any operation.
        const problem = guard(); if (problem) throw new Error(problem);
        if (uuid(workspace.activeWindow) !== beforeActiveId)
            throw new Error("User focus changed before single-lower claim");
        // Reject unsupported KWin operations and invalid timing before creating a timer.
        if (typeof workspace.slotWindowLower !== "function" ||
            typeof workspace.raiseWindow !== "function" ||
            typeof QTimer !== "function")
                throw new Error("KWin single-lower capability unavailable");
        if (!Number.isInteger(r.lower_settle_ms) || r.lower_settle_ms < 100 ||
            r.lower_settle_ms > 1000 ||
            !Number.isInteger(r.focus_timeout_ms) || !Number.isInteger(r.focus_poll_interval_ms) ||
            r.focus_timeout_ms < 1 || r.focus_timeout_ms > 2000 ||
            r.focus_poll_interval_ms < 1 ||
            r.focus_poll_interval_ms > Math.min(250, r.focus_timeout_ms))
            throw new Error("Invalid single-lower timing");
        // Capture peer evidence before mutation and require a unique participating target.
        target = checkTarget();
        baseline = capture(); result.lower_before = baseline.map(x => x.id);
        result.lower_participants_before = participating(baseline);
        result.lower_exclusions = excluded(baseline);
        if (baseline.filter(x => x.id === targetId).length !== 1 ||
            result.lower_participants_before.filter(id => id === targetId).length !== 1 ||
            baseline.length !== new Set(result.lower_before).size)
            throw new Error("Single-lower target/peer UUID or participation evidence inconsistent");
        // Use one single-shot timer for focus polling and final stack settlement.
        timer = new QTimer(); timer.singleShot = true;
        lease(function() {
            if (beforeDesktopNumber !== targetDesktop) {
                // No desktop switch or focus stealing. Deliberately raises peers;
                // resulting relative peer order and all frames are verified.
                try {
                    checkTarget();
                    if (!unchanged())
                        throw new Error("Single-lower peer properties changed before restack");
                    const participantIds = new Set(result.lower_participants_before);
                    const peers = eligible().filter(w =>
                        participantIds.has(uuid(w)) && uuid(w) !== targetId);
                    result.lower_method = result.lower_participants_before[0] === targetId ?
                        "already_lowest" : "raise_peers";
                    if (result.lower_method === "raise_peers") {
                        for (const peer of peers) workspace.raiseWindow(peer);
                    }
                    startSettle();
                } catch (e) { finishSingleLower(String(e)); }
                return;
            }
            // Displayed-desktop path: request activation once, then observe before lowering.
            activationStarted = Date.now(); result.focus_attempted = true;
            if (!connect(timer.timeout, poll)) {
                finishSingleLower("Single-lower timer unavailable");
                return;
            }
            workspace.activeWindow = target; // Exactly one request for original UUID.
            poll();
        });
    } catch (e) { finishSingleLower(String(e)); }
}
registerShortcut("joetoo_bridge_initial_layout", "Joetoo initial cohort layout", "",
    initialLayoutFromBroker);

/**
 * Capture or restore the CLI's control-window focus independently of layout.
 *
 * The initial active window is operator-designated control context, not
 * managed registration or destructive authority. A restore targets only
 * the exact UUID, if it is live, eligible and on the displayed desktop.
 * One normal activation may raise it; never switch desktops or repair stack.
 */
function controlFocusFromBroker() {
    // Match the existing layout UUID convention: Qt QUuid String() includes
    // braces, while broker-owned UUIDs are canonical lower-case strings.
    /**
     * Normalize the captured/restored window identity for broker comparison.
     * @param {Object} win - KWin Window reference, possibly absent.
     * @returns {string} Normalized UUID spelling or an empty string.
     */
    const uuid = win => windowUUID(win)
        .replace(
            /^\{([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\}$/i,
            "$1").toLowerCase();
    // Capture context and start time before the asynchronous control-focus claim.
    const started = Date.now();
    const initial = workspace.activeWindow;
    // Keep request expiry and capture/restore eligibility checks together.
    // eslint-disable-next-line complexity
    callDBus(BRIDGE, PATH, BRIDGE, "TakeControlFocus", observerSource, function(payload) {
        if (!payload) return;
        let request;
        try {
            request = JSON.parse(payload);
            if (request.source !== observerSource || !Number.isFinite(request.remaining_ms) ||
                Date.now() - started < 0 || Date.now() - started >= request.remaining_ms) return;
            // Capture returns identity only; restore verifies eligibility before activation.
            let state, id = request.window_uuid;
            if (request.action === "capture") {
                id = initial && !initial.deleted ? (uuid(initial) || null) : null;
                state = id ? "captured" : "no_active_window";
            } else if (request.action === "restore") {
                const matches = workspace.windowList().filter(w => uuid(w) === id && !w.deleted);
                const target = matches.length === 1 ? matches[0] : null;
                if (!target) state = "missing";
                else if (target.minimized) state = "minimized";
                else if (!target.onAllDesktops && (!workspace.currentDesktop ||
                    !Number.isInteger(Number(workspace.currentDesktop.x11DesktopNumber)) ||
                    Number(workspace.currentDesktop.x11DesktopNumber) < 1 ||
                    !(target.desktops || []).some(d => Number(d.x11DesktopNumber) ===
                        Number(workspace.currentDesktop.x11DesktopNumber)))) state = "off_desktop";
                else if (uuid(workspace.activeWindow) === id) state = "already_active";
                else {
                    // One ordinary KWin activation; raising the control window
                    // is intentional. Never change desktop or repair the stack.
                    workspace.activeWindow = target;
                    state = "requested";
                }
            } else return;
            callDBus(BRIDGE, PATH, BRIDGE, "CompleteControlFocus", request.id,
                     JSON.stringify({state: state, window_uuid: id}));
        } catch (_unusedError) {
            // Report an unavailable restore without asserting that focus changed.
            if (request && request.action === "restore")
                callDBus(BRIDGE, PATH, BRIDGE, "CompleteControlFocus", request.id,
                    JSON.stringify({state: "unavailable", window_uuid: request.window_uuid}));
        }
    });
}
registerShortcut("joetoo_bridge_control_focus", "Joetoo control-window focus", "",
    controlFocusFromBroker);
