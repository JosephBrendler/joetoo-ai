// Copyright 2026 Joseph Brendler
// SPDX-License-Identifier: GPL-3.0-or-later
// Disposable helper: no application signals, XKillClient or DestroyWindow.
// A private credentialed socket gates one WM_DELETE_WINDOW under a short server
// grab. Every reply wait and the GO wait share one monotonic absolute deadline.
/// @file x11.cpp
/// @brief one-shot X11/XWayland graceful-close protocol helper
///
/// launched by the KWin effect through an inherited authenticated socket;
/// uses Linux process supervision and XCB, not KWin's C++ ABI;
/// the helper owns its separate X connection and never kills an application;
/// no secret is passed on the command line; stdout is a dispatch receipt
#include "channel.h"         // authenticated socket packet reception
#include <xcb/xcb.h>         // X11 requests, events, properties and connection
#include <xcb/xcbext.h>      // xcb_poll_for_reply() for bounded reply waits
#include <poll.h>            // poll(), pollfd and POLLIN readiness flag
#include <sys/prctl.h>       // prctl() parent-death and dumpability controls
#include <unistd.h>          // getppid() and write()
#include <signal.h>          // signal actions, masks and SIGALRM watchdog
#include <chrono>            // steady_clock, durations and time points
#include <cstring>           // memcpy() and memcmp() for protocol bytes
#include <cstdlib>           // strtoull(), strtoll(), free() and test getenv()
#include <cstdio>            // puts() for the dispatch receipt
#include <cstdint>           // uint32_t and UINT32_MAX
#include <time.h>            // POSIX monotonic timer functions and structures
#include <algorithm>         // std::min() and std::max() deadline bounds
#include <cerrno>            // errno for absolute expiry parsing
#include <limits>            // numeric limits; no direct use identified here
#include <string>            // string utilities; no direct use identified here

// use monotonic time throughout the protocol; deadline is established once
// from the lesser of the helper budget and the broker's absolute lease
using Clock = std::chrono::steady_clock;
static Clock::time_point deadline;
/// @brief obtain remaining time in whole milliseconds
/// @return signed time until deadline, nonpositive when exhausted
/// @note callers clamp negative values before passing them to poll()
static int remaining()
{
    // duration_cast converts the clock duration to whole milliseconds;
    // count() extracts its numeric representation before conversion to int
    return int(std::chrono::duration_cast<std::chrono::milliseconds>(
        deadline - Clock::now()).count());
}
/**
 * @brief poll for an XCB reply within the shared deadline
 * @param c borrowed, connected XCB handle
 * @param sequence request sequence returned by XCB
 * @return allocated reply (caller frees), or nullptr on error/timeout
 * @note never wait indefinitely on a server reply; errors are freed here
 */
static void *reply(xcb_connection_t *c, unsigned int sequence)
{
    while (remaining() > 0 && !xcb_connection_has_error(c)) {
        void *r = nullptr;
        xcb_generic_error_t *e = nullptr;
        // check buffered replies before waiting on the connection socket;
        // XCB may provide an error allocation instead of the expected reply
        if (xcb_poll_for_reply(c, sequence, &r, &e)) {
            if (e) {
                free(e);
                free(r);
                return nullptr;
            }
            return r;
        }
        // wait only for available input and re-evaluate the shared deadline
        // on the next pass; a negative poll result fails the operation
        // pollfd members: descriptor, requested events, returned events
        pollfd fd{xcb_get_file_descriptor(c), POLLIN, 0};
        if (poll(&fd, 1, std::max(0, remaining())) < 0)
            return nullptr;
    }
    return nullptr;
}
/// @brief issue a round-trip marker on this helper's X connection
/// @param c borrowed XCB connection
/// @return whether a reply was received within the shared deadline
/// @note a reply orders previously submitted requests; it does not prove
///       that a particular application acted on a client message
static bool sync(xcb_connection_t *c)
{
    auto cookie = xcb_get_input_focus(c);
    xcb_flush(c);
    auto *r = reply(c, cookie.sequence);
    free(r);
    return r != nullptr;
}
/// @brief parse a command-line decimal value into an unsigned 32-bit value
/// @param s NUL-terminated argument or nullptr
/// @return converted value, or zero on rejected input (also valid for zero)
/// @note this parser is not a canonical decimal-string validator;
///       callers apply the argument-specific range checks
static uint32_t number(const char *s)
{
    if (!s || !*s || *s == '-')
        return 0;
    char *end = nullptr;
    // &end lets strtoull report where decimal conversion stopped;
    // the ternary returns zero unless all input fits the expected range
    auto n = strtoull(s, &end, 10);
    return end && !*end && n <= UINT32_MAX
        ? uint32_t(n)
        : 0;
}
/**
 * @brief execute at most one authorized WM_DELETE_WINDOW request
 * @param argc expected count: program plus six arguments
 * @param argv guard XID, fence atom, target XID, budget ms, absolute
 *             monotonic expiry ms and inherited channel descriptor
 * @return 0 after checked dispatch/release; 2 setup/input failure;
 *         3 connection or fence failure; 4 expiry/authorization failure;
 *         5 property/capability failure or expiry at property check;
 *         6 dispatch or release verification failure
 * @note nonzero after sending does not prove the request was not delivered;
 *       watchdog or parent death may terminate via signal instead of return
 */
int main(int argc, char **argv)
{
    // Parent death disconnects this connection even if KWin crashes mid-grab.
    const auto parent = getppid();
    // || stops at the first failure; keep the parent recheck after prctl()
    if (prctl(PR_SET_PDEATHSIG, SIGKILL) ||
        prctl(PR_SET_DUMPABLE, 0) ||
        getppid() != parent ||
        argc != 7)
        return 2;
    // parent recheck closes the setup race around PR_SET_PDEATHSIG;
    // dumpability is disabled before accepting any nonce or XCB work;
    // require valid nonzero protocol identifiers and bounded grab budget
    const uint32_t guard = number(argv[1]),
                   atom = number(argv[2]),
                   xid = number(argv[3]);
    const auto budget = number(argv[4]);
    uint32_t nonce[4]{};  // four zero-initialized 32-bit words
    if (!guard || !atom || !xid || budget < 10 || budget > 500)
        return 2;
    // Independent monotonic watchdog also bounds blocking setup/library calls.
    // It terminates only this helper and releases any grab by disconnection.
    // restore default SIGALRM disposition and unblock it before starting
    // the timer; the process-level watchdog does not depend on poll progress
    struct sigaction alarmAction{};
    alarmAction.sa_handler = SIG_DFL;
    sigemptyset(&alarmAction.sa_mask);
    sigset_t alarmMask;
    sigemptyset(&alarmMask);
    sigaddset(&alarmMask, SIGALRM);
    if (sigaction(SIGALRM, &alarmAction, nullptr) ||
        sigprocmask(SIG_UNBLOCK, &alarmMask, nullptr))
        return 2;
    timer_t watchdog;
    sigevent notification{};
    notification.sigev_notify = SIGEV_SIGNAL;
    notification.sigev_signo = SIGALRM;
    if (timer_create(CLOCK_MONOTONIC, &notification, &watchdog))
        return 2;
    itimerspec timer{};
    // convert milliseconds to whole seconds and remaining nanoseconds;
    // zero it_interval from brace initialization makes this a one-shot timer
    timer.it_value.tv_sec = (budget + 10) / 1000;
    timer.it_value.tv_nsec = ((budget + 10) % 1000) * 1000000;
    if (timer_settime(watchdog, 0, &timer, nullptr))
        return 2;
    // parse the broker's absolute monotonic lease separately from the
    // relative watchdog; reject malformed or excessive future expiry
    char *expiryEnd = nullptr;
    errno = 0;
    const auto expiryMs = strtoll(argv[5], &expiryEnd, 10);
    const auto nowMs = std::chrono::duration_cast<std::chrono::milliseconds>(
        Clock::now().time_since_epoch()).count();
    if (errno || !expiryEnd || *expiryEnd ||
        expiryMs <= 0 || expiryMs > nowMs + 120000)
        return 2;
    // every subsequent bounded wait consumes the same time budget;
    // no individual round trip or GO wait renews the lease
    deadline = std::min(Clock::now() + std::chrono::milliseconds(budget),
                        Clock::time_point(std::chrono::milliseconds(expiryMs)));
    if (remaining() <= 0)
        return 4;
    // the socketpair is inherited, not a named endpoint or a reopenable pipe;
    // SCM_CREDENTIALS authenticates the actual sender after fork/exec.
    const int channel = int(number(argv[6]));
    int type = 0;
    socklen_t typeLength = sizeof(type);
    if (channel < 0 ||
        getsockopt(channel, SOL_SOCKET, SO_TYPE, &type, &typeLength) ||
        type != SOCK_SEQPACKET)
        return 2;
    // request SCM_CREDENTIALS before accepting any packet; the expected
    // sender is the original parent, not merely a socket endpoint owner
    int pass = 1;
    if (setsockopt(channel, SOL_SOCKET, SO_PASSCRED, &pass, sizeof(pass)))
        return 2;
    // handshake precedes X connection setup; the nonce is accepted only
    // as an exact-length packet authenticated to the parent PID and UID
    if (write(channel, "ready", 5) != 5)
        return 4;
    pollfd authorization{channel, POLLIN, 0};
    if (poll(&authorization, 1, std::max(0, remaining())) != 1 ||
        !receiveOwnedPacket(channel, parent, nonce, sizeof(nonce)))
        return 4;
    // test-only compilation branch uses the offline protocol fixture;
    // production uses the compositor's DISPLAY/X authorization
#ifdef JOETOO_CLOSE_TEST_FD
    // Offline ABI tests supply a socketpair, never DISPLAY or an X server.
    auto *c = xcb_connect_to_fd(int(number(getenv("JOETOO_CLOSE_TEST_FD"))), nullptr);
#else
    auto *c = xcb_connect(nullptr, nullptr); // Compositor-owned DISPLAY authorization.
#endif
    if (!c || xcb_connection_has_error(c)) {
        if (c)
            xcb_disconnect(c);
        return 3;
    }
    // disconnect is the ungrab backstop, including every early return
    // maintainer C++ educational comment:
    // RAII ties a resource to a local object's lifetime; the destructor (~Owner)
    // runs when owner leaves scope, including early returns from main();
    // the struct is declared here and owner{c} initializes its connection member
    struct Owner {
        xcb_connection_t *c;
        ~Owner()
        {
            xcb_disconnect(c);
        }
    } owner{c};
    // resolve the standard protocol and graceful-delete atoms before
    // taking the grab; batch requests and free both allocated replies
    auto protocolsCookie = xcb_intern_atom(c, false, 12, "WM_PROTOCOLS");
    auto deleteCookie = xcb_intern_atom(c, false, 16, "WM_DELETE_WINDOW");
    xcb_flush(c);
    auto *p = static_cast<xcb_intern_atom_reply_t *>(
        reply(c, protocolsCookie.sequence));
    auto *d = static_cast<xcb_intern_atom_reply_t *>(
        reply(c, deleteCookie.sequence));
    if (!p || !d) {
        free(p);
        free(d);
        return 3;
    }
    const auto protocols = p->atom, remove = d->atom;
    free(p);
    free(d);
    // serialize this helper's native checks and one possible dispatch;
    // connection teardown releases the grab on every early return
    xcb_grab_server(c);
    // Fence event goes to the creating KWin connection, through its ordinary
    // FIFO native-event processing, after pre-grab destruction notifications.
    xcb_client_message_event_t fence{};
    fence.response_type = XCB_CLIENT_MESSAGE;
    fence.format = 32;
    fence.window = guard;
    fence.type = atom;
    memcpy(fence.data.data32, nonce, sizeof(nonce));
    // reinterpret_cast exposes the event's bytes in the form XCB expects;
    // the event structure itself remains local and owned by this helper
    xcb_send_event(c, false, guard, XCB_EVENT_MASK_NO_EVENT,
                   reinterpret_cast<char *>(&fence));
    xcb_flush(c);
    // a successful sync orders the preceding grab and marker requests
    if (!sync(c))
        return 3;
    // wait for the exact authenticated GO packet; no fallback dispatch
    // on timeout, wrong sender, short message or invalid contents
    pollfd fd{channel, POLLIN, 0};
    char go[3]{};
    if (remaining() <= 0 ||
        poll(&fd, 1, std::max(0, remaining())) != 1 ||
        !receiveOwnedPacket(channel, parent, go, 3) ||
        memcmp(go, "GO\n", 3))
        return 4;
    // Only the post-fence original UUID/object check in KWin can send GO.
    // query WM_PROTOCOLS while the grab still protects the numeric XID;
    // request ATOM values with a bounded length, not an arbitrary property
    auto cookie = xcb_get_property(c, false, xid, protocols, XCB_ATOM_ATOM, 0, 1024);
    xcb_flush(c);
    auto *property = static_cast<xcb_get_property_reply_t *>(
        reply(c, cookie.sequence));
    if (!property)
        return 5;
    bool supports = false;
    // require a complete array of 32-bit atoms, then search for delete
    // support; the values pointer borrows storage owned by the reply
    if (property->type == XCB_ATOM_ATOM &&
        property->format == 32 &&
        !property->bytes_after) {
        const auto *values = static_cast<const uint32_t *>(
            xcb_get_property_value(property));
        // maintainer C++ educational comment:
        // |= combines the existing boolean with each equality result;
        // once true, supports remains true even after later nonmatching atoms;
        // the length is measured in bytes, so divide by four for 32-bit atoms
        for (int i = 0; i < xcb_get_property_value_length(property) / 4; ++i)
            supports |= values[i] == remove;
    }
    free(property);
    if (!supports || remaining() <= 0)
        return 5;
    // construct only the standard ICCCM graceful-delete client message;
    // no XKillClient, DestroyWindow or application-signal fallback
    xcb_client_message_event_t event{};
    event.response_type = XCB_CLIENT_MESSAGE;
    event.format = 32;
    event.window = xid;
    event.type = protocols;
    event.data.data32[0] = remove;
    event.data.data32[1] = XCB_CURRENT_TIME;
    // Checked request, followed by bounded reply processing, before release.
    auto send = xcb_send_event_checked(c, false, xid, XCB_EVENT_MASK_NO_EVENT,
                                       reinterpret_cast<char *>(&event));
    xcb_flush(c);
    if (!sync(c))
        return 6;
    // preceding sync has already ordered the checked send request
    auto *error = xcb_request_check(c, send);
    if (error) {
        free(error);
        return 6;
    }
    // release the grab explicitly and confirm ordering with a final reply;
    // RAII connection destruction remains the unconditional cleanup path
    xcb_ungrab_server(c);
    xcb_flush(c);
    if (!sync(c))
        return 6;
    // exact receipt means the checked request and release completed;
    // it does not mean that the target complied or disappeared
    puts("dispatched");
    return 0;
}
