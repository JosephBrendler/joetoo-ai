// Copyright 2026 Joseph Brendler
// SPDX-License-Identifier: GPL-3.0-or-later
// Exact-version KWin effect. No rendering, shortcuts, placement or app supervisor.
/// @file adapter.cpp
/// @brief broker-authenticated native window close effect for KWin
///
/// built separately against the exact Wayland or native-X11 KWin SDK;
/// Qt supplies D-Bus, asynchronous process handling and meta-object code;
/// XCB supplies the fence mailbox for X11 windows (including XWayland);
/// the broker owns registration, user confirmation and retirement policy;
/// this effect supplies native evidence and requests graceful closure only
#include "channel.h"                  // authenticated socket packet reception
#include <effect/effect.h>            // Effect base class and factory macros
#include <effect/effecthandler.h>     // window lookup, signals and XCB connection
#include <effect/effectwindow.h>      // native window identity and close operations
#include <window.h>                   // resource class and closeability checks
#include <x11eventfilter.h>           // receive X11 client-message fence events
#include <QDBusConnection>            // session bus, service and object registration
#include <QCoreApplication>           // identify the running compositor executable
#include <QFileInfo>                  // extract executable filename from its path
#include <QDBusConnectionInterface>   // asynchronous broker owner lookup
#include <QDBusContext>               // identify and authenticate the D-Bus caller
#include <QDBusServiceWatcher>        // detect changes in broker service ownership
#include <QDBusPendingCallWatcher>    // observe asynchronous D-Bus call completion
#include <QDBusPendingReply>          // retrieve the typed D-Bus reply or error
#include <QElapsedTimer>              // monotonic elapsed time and local deadlines
#include <QJsonDocument>              // serialize result objects as compact JSON
#include <QJsonObject>                // construct structured native result data
#include <QProcess>                   // launch, supervise and reap the XCB helper
#include <QPointer>                   // non-owning pointers that clear on deletion
#include <QTimer>                     // periodic polling and timeout callbacks
#include <QRandomGenerator>           // generate fresh random fence nonce words
#include <QSocketNotifier>            // asynchronous socket readiness notification
#include <fcntl.h>                    // file descriptor control; no direct use here
#include <xcb/xcb.h>                  // X11 requests, events, windows and atoms
#include <xcb/xcbext.h>               // asynchronous XCB reply polling
#include <memory>                     // std::unique_ptr and std::make_unique
#include <time.h>                     // clock_gettime(), timespec, CLOCK_MONOTONIC

namespace KWin {
// well-known session-bus names and object path; authorization uses the
// broker's current unique connection name, not the well-known name alone
static constexpr auto service = "org.joetoo.KWinCloseNative";
static constexpr auto path = "/org/joetoo/KWinCloseNative";
static constexpr auto broker = "org.joetoo.KWinBridge";
/// @brief encode native evidence or state as compact JSON for D-Bus
/// @param object result fields to serialize; ownership remains with caller
/// @return UTF-8 JSON converted to QString, not a D-Bus structured map
static QString json(const QJsonObject &object)
{
    // construct a document from the object, serialize it, then decode UTF-8
    return QString::fromUtf8(
        QJsonDocument(object).toJson(QJsonDocument::Compact));
}

/**
 * @brief supply exact-window evidence and one authorized close transaction
 *
 * Effect provides access to KWin-owned windows; QDBusContext identifies the
 * current method caller; X11EventFilter receives client-message fences
 * on the compositor's event path
 *
 * callbacks execute in the compositor's Qt event loop; no blocking XCB
 * reply waits are permitted while the helper holds the X server grab;
 * QPointer observes QObject destruction without owning the window or helper;
 * the effect owns the channel descriptors and its notifier
 */
class ManagedClose : public Effect, protected QDBusContext, public X11EventFilter
{
    // Qt moc generates meta-object support and D-Bus interface metadata
    Q_OBJECT
    Q_CLASSINFO("D-Bus Interface", "org.joetoo.KWinCloseNative")
public:
    /// @brief connect observers, initialize fence resources and export slots
    /// @note registration failure leaves no exported service/object pair;
    ///       guard initialization is asynchronous and may be unavailable
    /// @note the colon introduces the constructor initializer list; initialize
    ///       the base event filter and session-bus member before the body runs
    ManagedClose()
        : X11EventFilter(XCB_CLIENT_MESSAGE),
          m_bus(QDBusConnection::sessionBus())
    {
        // relative monotonic clock for local timer deadlines; broker expiry
        // is checked separately against the system monotonic clock
        m_clock.start();
        // track broker ownership changes; invalidate in-flight authority
        // before storing a replacement unique owner; QObject parent owns
        // the watcher and disconnects receiver callbacks on destruction
        auto *watch = new QDBusServiceWatcher(QString::fromLatin1(broker), m_bus,
            QDBusServiceWatcher::WatchForOwnerChange, this);
        // maintainer C++ educational comment:
        // connect(sender, signal, context, callback) binds a signal to a lambda;
        // :: is the scope resolution operator, identifying a class member;
        // &Class::member obtains a pointer to a member function, analogous
        // to &x (address of x) obtaining a pointer to a variable, as in
        // int* p = &x [note c++ preference, emphasizes pointer to int is the type]
        // int *p, q [would be c preference, so p is a pointer but q is a plain int]
        // member-function pointer also requires an object instance for invocation;
        // watch identifies the particular sender object;
        // this identifies the receiving context for connection lifetime;
        // [this] captures the current object pointer for access to its members;
        // const QString & declares a read-only reference, not a pointer;
        // the two unnamed parameters are the unused service name and
        // previous owner
        connect(watch, &QDBusServiceWatcher::serviceOwnerChanged, this,
            [this](const QString &, const QString &, const QString &owner) {
                invalidate();
                m_ownerSeen = true;
                m_owner = owner;
            });

        // obtain the initial owner without synchronously waiting on D-Bus;
        // the watcher above protects against a late, stale lookup reply
        auto pending = m_bus.interface()->asyncCall(
            "GetNameOwner", QString::fromLatin1(broker));
        auto *ownerCall = new QDBusPendingCallWatcher(pending, this);
        connect(ownerCall, &QDBusPendingCallWatcher::finished, this,
            [this, ownerCall] {
                // template parameter QString specifies the expected reply type;
                // *ownerCall accesses the pending-call object through its pointer
                QDBusPendingReply<QString> answer = *ownerCall;
                // never overwrite a newer owner-change event with an old reply
                if (!m_ownerSeen && !answer.isError())
                    m_owner = answer.value();
                ownerCall->deleteLater();
            });
        // remember closure only for the tracked UUID; status() additionally
        // verifies that no live managed window with that identity remains
        connect(effects, &EffectsHandler::windowClosed, this,
            [this](EffectWindow *w) {
                if (w->internalId() == m_uuid && m_state != "idle") {
                    m_gone = true;
                    if (m_state == "dispatching")
                        m_state = "closed";
                }
            });
        // a replaced connection invalidates old XIDs, atoms and outstanding
        // reply sequences; obtain a new guard instead of reusing them
        connect(effects, &EffectsHandler::xcbConnectionChanged, this,
            [this] {
                invalidate();
                m_guard = 0;
                m_atom = 0;
                m_atomSequence = 0;
                setupGuard();
            });
        // poll atom replies and helper expiry without stalling the event
        // loop; the helper has its own independent monotonic watchdog
        m_timer.setInterval(20);
        connect(&m_timer, &QTimer::timeout, this, [this] {
            if (m_atomSequence && effects->xcbConnection()) {
                // XCB transfers reply/error allocation to the caller;
                // release both, or discard the pending reply at expiry
                void *raw = nullptr;
                xcb_generic_error_t *error = nullptr;
                // &raw and &error pass addresses of local pointer variables;
                // the library writes the allocated reply/error pointers there
                if (xcb_poll_for_reply(effects->xcbConnection(),
                                       m_atomSequence, &raw, &error)) {
                    // static_cast converts the generic reply pointer to the
                    // expected typed layout after checking reply/error status
                    if (!error && raw)
                        m_atom = static_cast<xcb_intern_atom_reply_t *>(raw)->atom;
                    free(raw);
                    free(error);
                    m_atomSequence = 0;
                } else if (m_clock.elapsed() >= m_atomDeadline) {
                    xcb_discard_reply(effects->xcbConnection(), m_atomSequence);
                    m_atomSequence = 0;
                }
            }
            if (m_deadline && m_clock.elapsed() >= m_deadline && m_process) {
                // Kill only our disposable helper; never an application.
                m_process->kill();
                m_state = "helper_timeout";
            }
            // stop polling when neither asynchronous resource needs service
            if (!m_atomSequence && !m_process)
                m_timer.stop();
        });
        m_timer.start();
        setupGuard();
        // publish only scriptable slots; undo service registration if
        // object export fails rather than advertise an unusable endpoint
        if (!m_bus.registerService(QString::fromLatin1(service)))
            return;
        m_registered = m_bus.registerObject(QString::fromLatin1(path), this,
            QDBusConnection::ExportScriptableSlots);
        if (!m_registered)
            m_bus.unregisterService(QString::fromLatin1(service));
    }
    /// @brief revoke authority and release native resources on effect unload
    /// @note terminate only the effect-owned helper; wait at most 500 ms
    ///       before detaching it for deferred reaping
    ~ManagedClose() override
    {
        invalidate();
        if (m_process) {
            auto *process = m_process.data();
            process->kill();
            if (!process->waitForFinished(500)) {
                // detach the reap-only object from the effect parent;
                // the self-connection below arranges deferred deletion
                process->setParent(nullptr);
                // connect the process object to its own deferred deletion;
                // SIGNAL() and SLOT() identify Qt methods by signature;
                // when the helper finishes, schedule deletion of its QObject
                QObject::connect(
                    process,
                    SIGNAL(finished(int,QProcess::ExitStatus)),
                    process,
                    SLOT(deleteLater()));
            }
        }
        // abandon pending atom lookup and destroy only our own mailbox;
        // the compositor owns the XCB connection, so do not disconnect it
        if (m_atomSequence && effects->xcbConnection()) {
            xcb_discard_reply(effects->xcbConnection(), m_atomSequence);
        }

        if (m_guard && effects->xcbConnection()) {
            xcb_destroy_window(effects->xcbConnection(), m_guard);
            xcb_flush(effects->xcbConnection());
        }

        if (m_registered) {
            m_bus.unregisterObject(QString::fromLatin1(path));
            m_bus.unregisterService(QString::fromLatin1(service));
        }
    }
    /// @brief no rendering activity is requested by this effect
    /// @note const permits calls through a const object; override asks the
    ///       compiler to verify that this implements an inherited virtual method
    bool isActive() const override
    {
        return false;
    }
    /**
     * @brief validate the helper's fence and authorize its single X11 request
     * @param event borrowed XCB client-message event from KWin's filter
     * @return false for unrelated messages; true for our mailbox messages,
     *         including rejected, expired or stale fences
     * @note no synchronous server queries while the helper holds the grab
     */
    bool event(xcb_generic_event_t *event) override
    {
        // filter registration selects client messages; interpret the
        // borrowed event as that layout without modifying its data
        //
        // maintainer C++ educational comment:
        // reinterpret_cast<type>(expression) performs a low-level cast;
        // here it reinterprets a generic XCB event pointer as a pointer
        // to the specific client-message event structure;
        // the underlying event data are neither copied nor converted;
        // the cast does not verify that the actual event has this layout;
        // our X11EventFilter registration selects the expected event type;
        // auto allows the compiler to deduce the type from the initializer;
        // const auto *e declares a pointer to read-only data, not a
        // constant pointer; e may be reassigned but cannot modify the event
        const auto *e = reinterpret_cast<const xcb_client_message_event_t *>(event);
        if (e->window != m_guard ||
            e->type != m_atom ||
            e->format != 32)
            return false;
        // a mailbox match is not sufficient authorization; require the
        // active helper, its fencing state, deadline and all nonce words
        if (!m_process ||
            m_state != "fencing" ||
            m_clock.elapsed() >= m_deadline)
            return true;
        // compare all four 32-bit words of the nonce; reject any mismatch
        for (int i = 0; i < 4; ++i)
            if (e->data.data32[i] != m_nonce[i])
                return true;
        // No server round trips here: the helper holds the server. Normal FIFO
        // processing has already applied preceding Destroy/Unmap notifications.
        // re-resolve the UUID and compare the original guarded object,
        // numeric XID, PID, class and close capability before granting GO
        //
        // maintainer C++ educational comment:
        // || is logical OR; evaluation stops at the first true condition;
        // ! negates a boolean expression; preserve the validation order
        // so invalid pointers are not dereferenced by subsequent checks
        auto *w = effects->findWindow(m_uuid);
        if (w != m_window ||                            // original object mismatch
            !valid(w) ||                                // invalid window
            !w->isX11Client() ||                        // wrong backend
            w->windowId() != m_xid ||                   // XID mismatch
            w->pid() != m_pid ||                        // PID mismatch
            w->window()->resourceClass() != m_class ||  // class mismatch
            !w->window()->isCloseable()) {              // no close capability
            m_state = "identity_lost";
            m_process->kill();  // terminate only our disposable helper
            return true;        // event handled, not closure confirmed
        }
        // grant the helper permission only after all identity checks;
        // a short/failed channel write cannot be treated as authorization
        m_state = "dispatching";
        if (m_channel < 0 ||
            write(m_channel, "GO\n", 3) != 3) {
            m_state = "helper_channel_lost";
            m_process->kill();
        }
        return true;
    }
public Q_SLOTS:
    // Q_SCRIPTABLE marks slots eligible for ExportScriptableSlots
    /**
     * @brief identify a unique managed normal window for a terminal PID
     * @param pid positive process ID supplied by the authenticated broker
     * @return JSON identified with UUID, or unknown on denial, invalid PID,
     *         no match or ambiguity; never choose among multiple matches
     * @note this is identification evidence, not a close request
     */
    Q_SCRIPTABLE QString Terminal(int pid)
    {
        if (!authorized() || pid <= 0)
            return json({{"state", "unknown"}});
        // the stacking order supplies borrowed KWin objects; retain only
        // a read-only pointer long enough to retrieve the unique UUID
        const EffectWindow *match = nullptr;
        for (auto *w : effects->stackingOrder()) {
            if (valid(w) && w->pid() == pid) {
                if (match)
                    return json({{"state", "unknown"}});
                match = w;
            }
        }
        // maintainer C++ educational comment:
        // the ternary operator has the form condition ? true_value : false_value;
        // a pointer evaluates to true when non-null, false when null;
        // only the selected expression is evaluated;
        // nested initializer lists construct JSON key/value entries
        return match
            ? json({
                {"state", "identified"},
                {"uuid", match->internalId().toString(QUuid::WithoutBraces)}
            })
            : json({
                {"state", "unknown"}
            });
    }
    /**
     * @brief obtain current native identity and close capability evidence
     * @param uuid KWin internal window UUID, not a numeric X11 window ID
     * @return JSON denied, missing, unsupported or present; present includes
     *         UUID, PID, class, backend, XID and closeability
     * @note the broker must validate evidence before issuing a close token
     */
    Q_SCRIPTABLE QString Inspect(const QString &uuid)
    {
        if (!authorized())
            return json({{"state", "denied"}});
        auto *w = effects->findWindow(QUuid(uuid));
        if (!w || w->isDeleted())
            return json({{"state", "missing"}, {"uuid", uuid}});
        // distinguish missing/deleted from unsupported; bound the UTF-8
        // class evidence and require a supported managed window
        //
        // maintainer C++ educational comment:
        // chained method calls operate on each preceding return value;
        // -> accesses an object through a pointer;
        // . accesses the returned object directly;
        // toUtf8().size() measures bytes rather than characters;
        // short-circuit evaluation prevents dereferencing an invalid window
        if (!valid(w) ||
            w->window()->resourceClass().toUtf8().size() > 256) {
            return json({{"state", "unsupported"}});
        }
        // authenticated native evidence, never caller-selected PID/class adoption
        return json({
            {"state", "present"},                                      // window exists
            {"uuid", w->internalId().toString(QUuid::WithoutBraces)},  // internal UUID
            {"pid", int(w->pid())},                                    // associated PID
            {"class", w->window()->resourceClass()},                   // resource class
            {"backend", w->isX11Client() ? "x11" : "wayland"},         // window backend
            {"xid", QString::number(w->windowId())},                   // XID as string
            {"closeable", w->window()->isCloseable()}                  // close capability
        });
    }
    /**
     * @brief request graceful closure of the broker-authorized exact window
     * @param token 32-character transaction token; bounded replay history
     * @param uuid internal KWin UUID obtained during inspection
     * @param pid expected positive native process ID
     * @param appClass expected native resource class (at most 256 UTF-8 bytes)
     * @param grabMs requested X11 grab budget, clamped to remaining lease
     * @param expiresMs absolute CLOCK_MONOTONIC expiry in milliseconds
     * @return JSON denial, rejection or current transaction status;
     *         dispatch is not proof of window disappearance
     * @note Wayland uses closeWindow(); X11/XWayland uses a disposable helper
     *       and asynchronous fence, not an application signal or forced close
     */
    Q_SCRIPTABLE QString Close(const QString &token,
                               const QString &uuid,
                               int pid,
                               const QString &appClass,
                               int grabMs,
                               const QString &expiresMs)
    {
        if (!authorized())
            return json({{"state", "denied"}});
        // format bounded rejection evidence without adopting the request
        // or clearing an earlier helper's ownership state
        // [&] captures referenced local inputs by reference; this lambda is
        // used only within this call, never stored for later execution
        const auto reject = [&](const QString &reason) {
            return json({
                {"state", reason},
                {"token", token.left(32)},
                {"uuid", QUuid(uuid).toString(QUuid::WithoutBraces)},
                {"helper_reaped", !m_process},
                {"gone", false}
            });
        };
        // validate the broker's absolute lease in the shared monotonic
        // clock domain; wall-clock changes cannot extend authorization
        bool parsed = false;
        const auto expiry = expiresMs.toLongLong(&parsed);
        timespec now{};
        clock_gettime(CLOCK_MONOTONIC, &now);
        const qint64 monotonicMs = qint64(now.tv_sec) * 1000 + now.tv_nsec / 1000000;
        if (!parsed ||
            expiry <= monotonicMs ||
            expiry - monotonicMs > 120000)
            return reject(QStringLiteral("expired"));
        // clamp the requested budget; reject concurrent helpers, out-of-
        // range budgets, malformed lengths and remembered replay tokens
        grabMs = qMin(grabMs, int(expiry - monotonicMs));
        if (m_process ||
            grabMs < 10 ||
            grabMs > 500 ||
            token.size() != 32 ||
            appClass.toUtf8().size() > 256 ||
            m_used.contains(token))
            return reject(QStringLiteral("busy_or_replay"));
        // resolve the original UUID; PID and class are corroborating
        // evidence, not a replacement identity or search fallback
        auto *w = effects->findWindow(QUuid(uuid));
        if (!valid(w) ||
            w->pid() != pid ||
            w->window()->resourceClass() != appClass ||
            !w->window()->isCloseable())
            return reject(QStringLiteral("identity_or_capability_rejected"));
        // only now accept the token; keep bounded replay history and
        // snapshot the exact object plus native identity for the fence
        m_used.append(token);
        if (m_used.size() > 128)
            m_used.removeFirst();
        m_token = token;
        m_uuid = w->internalId();
        m_window = w;
        m_xid = w->windowId();
        m_pid = pid;
        m_class = appClass;
        m_gone = false;
        m_state = "dispatching";
        // reset diagnostics for this accepted token, not a prior attempt
        m_helperExitKnown = false;
        m_helperExitCode = 0;
        m_helperExitStatus.clear();
        m_helperReceiptOk = false;
        if (w->isWaylandClient() && !w->isX11Client()) {
            // Native Wayland only. X11 closeWindow() is deliberately unreachable.
            w->closeWindow();
            return status();
        }
        // the X11 route needs a ready guard mailbox and atom; never fall
        // back to the native Wayland API when that route is unavailable
        if (!w->isX11Client() || !m_guard || !m_atom) {
            m_state = "unsupported";
            return status();
        }
        // allow helper startup/reaping margin in the local deadline;
        // its own absolute lease and watchdog bound actual XCB work
        m_state = "fencing";
        m_deadline = m_clock.elapsed() + grabMs + 500;
        auto *process = new QProcess(this);
        m_process = process;
        // argument order is the helper's command-line protocol
        QStringList args{
            QString::number(m_guard),
            QString::number(m_atom),
            QString::number(m_xid),
            QString::number(grabMs)
        };
        // generate a fresh random value for each element; direct loop for clarity
        // auto &nonce is a reference to each array element, not a copied value
        // cppcheck-suppress useStlAlgorithm
        for (auto &nonce : m_nonce) nonce = QRandomGenerator::system()->generate();
        // private packet-oriented transport; close-on-exec prevents
        // accidental inheritance and nonblocking I/O protects KWin's loop
        int pair[2]{};
        if (socketpair(AF_UNIX,
                       SOCK_SEQPACKET | SOCK_CLOEXEC | SOCK_NONBLOCK,
                       0, pair)) {
            m_state = "helper_channel_unavailable";
            m_process = nullptr;
            process->deleteLater();
            return status();
        }
        m_channel = pair[0];
        m_childChannel = pair[1];
        // require kernel per-message sender credentials at both endpoints;
        // failure closes the pair and prevents helper launch
        int pass = 1;
        if (setsockopt(m_channel, SOL_SOCKET, SO_PASSCRED, &pass, sizeof(pass)) ||
            setsockopt(m_childChannel, SOL_SOCKET, SO_PASSCRED, &pass, sizeof(pass))) {
            closeChannel();
            m_state = "helper_channel_unavailable";
            m_process = nullptr;
            process->deleteLater();
            return status();
        }
        // Qt runs this supported hook after stdio setup and before closing
        // extra descriptors; preserve the authenticated socket as fd 0;
        // no KWin/XCB/malloc code in our pre-exec child callback
        const int childChannel = m_childChannel;
        // capture the descriptor number by value; dup2 installs it as fd 0;
        // _exit avoids running ordinary C++ cleanup in the pre-exec child
        process->setChildProcessModifier([childChannel] {
            if (dup2(childChannel, STDIN_FILENO) < 0)
                _exit(127);
        });
        process->setUnixProcessParameters(QProcess::UnixProcessFlag::CloseFileDescriptors |
                                         QProcess::UnixProcessFlag::ResetSignalHandlers);
        process->setStandardInputFile(QProcess::nullDevice());
        // helper gets absolute expiry and inherited descriptor number;
        // nonce stays in authenticated socket messages, not its arguments
        // QStringList overloads << to append elements in order, not shift bits
        args << expiresMs << QStringLiteral("0");
        // one-shot readiness handler; weak process pointer and token guard
        // protect current state from callbacks belonging to an older helper
        // unique_ptr owns the notifier; get() lends its pointer to connect()
        m_notifier = std::make_unique<QSocketNotifier>(
            m_channel, QSocketNotifier::Read, this);
        // capture a QPointer by value to observe process destruction; capture
        // token by value so delayed callbacks retain their original identity
        connect(m_notifier.get(), &QSocketNotifier::activated, this,
            [this, process = QPointer<QProcess>(process), token] {
                if (!process || m_token != token || m_process != process)
                    return;
                if (m_notifier)
                    m_notifier->setEnabled(false);
                // accept exactly the ready packet from this helper PID/UID;
                // only then disclose the fresh fence nonce through the socket
                char packet[5]{};
                if (m_state != "fencing" ||
                    !receiveOwnedPacket(m_channel, pid_t(process->processId()),
                                        packet, sizeof(packet)) ||
                    memcmp(packet, "ready", 5)) {
                    m_state = "helper_channel_rejected";
                    process->kill();
                    return;
                }
                if (write(m_channel, m_nonce, sizeof(m_nonce)) != sizeof(m_nonce)) {
                    m_state = "helper_channel_lost";
                    process->kill();
                }
            });
        // after successful launch the parent must relinquish its copy of
        // the child endpoint; retain the parent endpoint for fence GO
        connect(process, &QProcess::started, this,
            [this, process = QPointer<QProcess>(process), token] {
                if (process &&
                    m_token == token &&
                    m_process == process &&
                    m_childChannel >= 0) {
                    close(m_childChannel);
                    m_childChannel = -1;
                }
            });
        // CMake supplies the installed helper path; stdout is reserved
        // for the bounded receipt check, stderr is not retained
        process->setProgram(QString::fromLatin1(JOETOO_CLOSE_HELPER));
        process->setArguments(args);
        process->setStandardErrorFile(QProcess::nullDevice());
        // normal process completion and exact receipt acknowledge dispatch,
        // not disappearance; preserve specific earlier failure states;
        // stale completions may reap their object but cannot mutate ours
        // qOverload selects the signal with the specified parameter types
        connect(process, qOverload<int, QProcess::ExitStatus>(&QProcess::finished),
            this,
            [this, process = QPointer<QProcess>(process), token]
            (int code, QProcess::ExitStatus exit) {
                if (!process)
                    return;
                const auto receipt = process->readAllStandardOutput();
                if (m_token == token && m_process == process) {
                    // retain bounded facts, not raw output or credentials
                    m_helperExitKnown = true;
                    m_helperExitCode = code;
                    m_helperExitStatus = exit == QProcess::NormalExit
                        ? QStringLiteral("normal")
                        : QStringLiteral("crash");
                    m_helperReceiptOk = receipt == "dispatched\n";
                    if (exit == QProcess::NormalExit &&
                        code == 0 && m_helperReceiptOk)
                        m_state = m_gone ? "closed" : "dispatching";
                    else if (m_state == "fencing" || m_state == "dispatching")
                        m_state = "dispatch_failed";
                    closeChannel();
                    m_process = nullptr;
                    m_deadline = 0;
                }
                process->deleteLater();
            });
        // failed start may not emit finished; clean up separately without
        // accepting a receipt or leaving a channel owned by a dead attempt
        connect(process, &QProcess::errorOccurred, this,
            [this, process = QPointer<QProcess>(process), token]
            (QProcess::ProcessError error) {
                if (process &&
                    m_token == token &&
                    m_process == process &&
                    error == QProcess::FailedToStart) {
                    closeChannel();
                    m_process = nullptr;
                    m_state = "helper_unavailable";
                    process->deleteLater();
                }
            });
        // arm supervision before asynchronous launch; return immediately
        // so the event loop can receive readiness and the native fence
        m_timer.start();
        process->start();
        return status();
    }
    /// @brief return the current transaction's authenticated native status
    /// @param token exact current close token
    /// @return JSON denied or status evidence; does not initiate a close
    Q_SCRIPTABLE QString Status(const QString &token)
    {
        if (!authorized() || token != m_token)
            return json({{"state", "denied"}});
        return status();
    }
private:
    /// @brief require a D-Bus call from the current broker's unique owner
    /// @return false outside D-Bus or if owner identity is absent/mismatched
    bool authorized() const
    {
        return calledFromDBus() &&
            !m_owner.isEmpty() &&
            message().service() == m_owner;
    }
    /// @brief identify an eligible managed window without changing it
    /// @param w borrowed KWin window pointer, possibly null
    /// @return true only for a live managed normal window with positive PID,
    ///         exactly one backend and an underlying native window object
    /// @note short-circuit order protects subsequent pointer dereferences
    static bool valid(EffectWindow *w)
    {
        // && stops at the first false condition; test the pointer first;
        // unequal backend booleans mean exactly one backend is true
        return w &&
            !w->isDeleted() &&
            w->isManaged() &&
            w->isNormalWindow() &&
            w->pid() > 0 &&
            (w->isX11Client() != w->isWaylandClient()) &&
            w->window();
    }
    /// @brief assemble native evidence for the current accepted token
    /// @return JSON state, identity, helper ownership and disappearance proof;
    ///         bounded helper diagnostics only for known-reaped failure
    QString status() const
    {
        auto *live = effects->findWindow(m_uuid);
        // neither a successful dispatch nor missing lookup alone proves
        // closure; require the tracked close notification and no live
        // managed object; report dispatching if closure is not yet proven
        const bool gone = m_gone &&
            (!live || live->isDeleted() || !live->isManaged());
        const QString state = m_state == "closed" && !gone
            ? QStringLiteral("dispatching")
            : m_state;
        QJsonObject result{
            {"state", state},
            {"token", m_token},
            {"uuid", m_uuid.toString(QUuid::WithoutBraces)},
            {"helper_reaped", !m_process},
            {"gone", gone}
        };
        // Optional diagnostics appear only after a known-reaped X11 dispatch failure.
        if (state == "dispatch_failed" && m_helperExitKnown && !m_process) {
            result.insert("helper_exit_code", m_helperExitCode);
            result.insert("helper_exit_status", m_helperExitStatus);
            result.insert("helper_receipt_ok", m_helperReceiptOk);
        }
        return json(result);
    }
    /// @brief disable socket notification before releasing owned descriptors
    /// @note idempotent; -1 marks an absent/closed endpoint
    void closeChannel()
    {
        m_notifier.reset();
        if (m_channel >= 0) {
            close(m_channel);
            m_channel = -1;
        }
        if (m_childChannel >= 0) {
            close(m_childChannel);
            m_childChannel = -1;
        }
    }
    /// @brief revoke authority after broker/connection loss or effect unload
    /// @note keep helper ownership until reaped; never signal an application
    void invalidate()
    {
        closeChannel();
        if (m_process)
            m_process->kill();
        if (!m_token.isEmpty())
            m_state = "source_lost";
    }
    /// @brief create an XCB fence mailbox on the current KWin connection
    /// @note use asynchronous atom lookup; the polling timer owns its
    ///       deadline; no guard is available without connection/root
    void setupGuard()
    {
        auto *c = effects->xcbConnection();
        if (!c || !effects->x11RootWindow())
            return;
        m_guard = xcb_generate_id(c);
        // Unmapped InputOnly protocol mailbox, not an application/window observer.
        xcb_create_window(c, XCB_COPY_FROM_PARENT, m_guard,
            effects->x11RootWindow(),
            0, 0, 1, 1, 0,  // position, dimensions, border width
            XCB_WINDOW_CLASS_INPUT_ONLY, XCB_COPY_FROM_PARENT, 0, nullptr);
        // intern the private protocol atom without a blocking reply;
        // retain its sequence for later polling or discard
        // sizeof includes the literal's NUL; subtract one for the atom name
        auto cookie = xcb_intern_atom(c, false,
            sizeof("_JOETOO_KWIN_CLOSE_FENCE_V1") - 1,
            "_JOETOO_KWIN_CLOSE_FENCE_V1");
        m_atomSequence = cookie.sequence;
        m_atomDeadline = m_clock.elapsed() + 3000;
        m_timer.start();
        xcb_flush(c);
    }
    // owned notifier and descriptors; reset notifier before closing either
    // descriptor to prevent stale readiness from a reused descriptor number
    std::unique_ptr<QSocketNotifier> m_notifier;
    int m_channel = -1, m_childChannel = -1;
    // session-bus handle and authority/transaction state; m_used is the
    // bounded recent-token history, not persistent replay storage
    QDBusConnection m_bus;
    QString m_owner, m_token, m_state = "idle", m_class;
    QStringList m_used;
    // exact identity and weak QObject references; KWin owns the window;
    // the helper is parented to this effect until reaping or unload
    QUuid m_uuid;
    QPointer<EffectWindow> m_window;
    QPointer<QProcess> m_process;
    // local monotonic elapsed time, polling timer and helper deadline
    QElapsedTimer m_clock;
    QTimer m_timer;
    qint64 m_deadline = 0;
    // mailbox, target XID and atom are connection-specific; nonce is per close;
    // the sequence and deadline represent an outstanding atom reply
    xcb_window_t m_guard = 0, m_xid = 0;
    xcb_atom_t m_atom = 0;
    uint32_t m_nonce[4]{};
    unsigned int m_atomSequence = 0;
    qint64 m_atomDeadline = 0;
    // native identity and bounded helper result facts for current token
    int m_pid = 0;
    int m_helperExitCode = 0;
    QString m_helperExitStatus;
    bool m_helperExitKnown = false, m_helperReceiptOk = false;
    // closure notification, successful export and newer owner-change flag
    bool m_gone = false, m_registered = false, m_ownerSeen = false;
};
// Refuse the other compositor variant before constructing native window code.
// The loader separately checks the exact KWin factory IID/version.
// SDK macro generates the effect factory and Qt plugin metadata;
// support requires the selected compositor and connected session bus;
// enabledByDefault returns false so loading remains an explicit action
KWIN_EFFECT_FACTORY_SUPPORTED_ENABLED(ManagedClose, "metadata.json",
    return effects && QDBusConnection::sessionBus().isConnected() &&
        QFileInfo(QCoreApplication::applicationFilePath()).fileName() ==
            QLatin1StringView(JOETOO_COMPOSITOR_BINARY);,
    return false;)
} // namespace KWin
// CMake AUTOMOC generates this meta-object implementation at build time;
// keep the generated file out of the curated upstream source archive
#include "adapter.moc"
