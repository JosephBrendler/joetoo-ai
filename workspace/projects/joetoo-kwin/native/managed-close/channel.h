// Copyright 2026 Joseph Brendler
// SPDX-License-Identifier: GPL-3.0-or-later
/// @file channel.h
/// @brief shared Linux credentialed packet-receive contract
///
/// used by the KWin adapter and disposable XCB helper; requires Linux
/// SCM_CREDENTIALS/SO_PASSCRED and a private packet-oriented Unix socket;
/// no KWin ABI or Qt types are needed in this shared implementation
#pragma once                // prevent repeated inclusion in one translation unit
#include <sys/socket.h>     // recvmsg(), socket structures and credential macros
#include <unistd.h>         // geteuid() for sender UID verification
#include <cstring>          // memcpy() for copying ancillary credential data

// Per-message kernel credentials, not SO_PEERCRED's pre-fork socket creator.
// Unix sockets cannot be reopened as byte streams through /proc/PID/fd, unlike
// pipes. No secret is placed in argv/environment or the QProcess stdout pipe.
/**
 * @brief receive one exact-size packet from the expected process and UID
 * @param fd borrowed socket descriptor; caller enables SO_PASSCRED
 * @param expectedPid PID of the authorized sender
 * @param buffer caller-owned writable storage for size bytes
 * @param size exact required packet payload length
 * @return true only on exact length, no truncation and matching credentials;
 *         false on missing credentials, mismatch, incomplete I/O or error
 * @note nonblocking; the buffer may be modified even on failure, so callers
 *       must not use its contents as authorization unless true is returned;
 *       this helper does not close or otherwise own the descriptor
 */
inline bool receiveOwnedPacket(int fd, pid_t expectedPid, void *buffer, size_t size)
{
    // guarantee the alignment required by the ancillary header
    alignas(cmsghdr) char control[CMSG_SPACE(sizeof(ucred))]{};
    // iovec describes the caller's payload buffer; msghdr also points to
    // aligned ancillary storage for the kernel-supplied credential message
    iovec io{buffer, size};
    msghdr msg{};
    msg.msg_iov = &io; msg.msg_iovlen = 1;
    msg.msg_control = control; msg.msg_controllen = sizeof(control);
    // never block the compositor or helper on an absent packet;
    // reject partial/oversized data or truncated ancillary messages
    const auto count = recvmsg(fd, &msg, MSG_DONTWAIT);
    if (count != ssize_t(size) || msg.msg_flags & (MSG_TRUNC | MSG_CTRUNC)) return false;
    // walk ancillary headers using the platform's alignment-aware macros;
    // unrelated ancillary records are not proof of sender identity
    // CMSG_FIRSTHDR supplies the casts required by the socket API
    // cppcheck-suppress cstyleCast
    for (auto *header = CMSG_FIRSTHDR(&msg); header; header = CMSG_NXTHDR(&msg, header)) {
        // accept only a kernel socket-credential record of the exact
        // expected structure size; inspect no payload before this check
        // maintainer c++ educational comment:
        // note that -> accesses a member of a structure through a pointer,
        // whereas . accesses a member of a structure directly
        //   header->cmsg_len   <is equivalent to>   (*header).cmsg_len
        // * dereferences the pointer, providing access to the structure
        // -> is shorthand for "dereference and access"
        if (header->cmsg_level == SOL_SOCKET && header->cmsg_type == SCM_CREDENTIALS &&
            header->cmsg_len == CMSG_LEN(sizeof(ucred))) {
            ucred peer{};   // create a zero-initialized credential structure
            // CMSG_DATA may expand to C-style casts in system headers;
            // copy bytes without directly dereferencing the payload
            // cppcheck-suppress[cstyleCast,dangerousTypeCast]
            memcpy(&peer, CMSG_DATA(header), sizeof(peer));
            // authenticate both actual sending PID and effective UID;
            // matching only the UID would not distinguish peer processes
            return peer.pid == expectedPid && peer.uid == geteuid();
        }
    }
    // no matching credential record was present; fail closed
    return false;
}
