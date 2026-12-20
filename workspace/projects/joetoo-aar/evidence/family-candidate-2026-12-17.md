# Reporting family candidate and initial qualification

## Baseline and review

The maintainer pushed draft PR #44 checkpoint
`dd56baf93ec684bead2a6db3d090116e31ef5074`. The preceding scope delivery
passed native preflight, application and independent verification, with
15 paths, 835 insertions and 225 deletions. The commit adds the manual
assembly in aar.sh and refines the scope wording. These two paths had
stale entries in evidence/SHA256SUMS. The revised manifest covers both.

The five planning outcomes visible at this checkpoint are the revised
scope and handoff, shell and delivery guidance, native evidence, focused
consumer review and first architecture and contract. The [consumer audit](upstream-consumer-compatibility-audit-2026-12-17.md)
remains preliminary for indirect status use. The commit combined the
copied primitives with the previous report_action and renamed the wrapper.
The old metadata and tests still addressed the previous names. The old
stubs also substituted two functions now under test.

## Candidate changes

The four public functions share one implementation in aar.sh. Direct
handle_result returns a mask. j_aar preserves the original action exit
code and separately publishes the mask. Caller policy remains external.
The wrapper and both reporting primitives default to normal diagnostics.
The decoder remains callable and returns the supplied byte. Its own write
fault is separate. See the [contract](../CONTRACT.md).

The terminal positioning helper checks CUF directly. The published d_do
returns zero after cleanup even if the command failed. CUF itself can
mask a failed printf. Only returned failures can be classified.
The log access probe confines colon redirection to a child shell and
runs only when logging is requested at this level. Access does not prove
that a later write succeeded. The existing emit fallback can hide errors.
The action itself always runs in the current shell.

## Producer observations on 2026-12-17

The fixture used a disposable copy of the published header and four
companions from upstream b8b077fb. All five SHA-256 values matched the
[earlier installed identities](source-identities.log). A second fixture
substituted bare notice for quoted "$notice" in j_msg arithmetic at lines
3823 and 3830 only. This simulates the maintainer's edit. No deployment,
privileged operation or change in the official repositories occurred.

| Interpreter | Candidate suite | Published header | Two-expression fixture |
|---|---|---|---|
| sh (dash here) | 6,896 passed | blocked at 3823 | passed |
| Bash POSIX mode | 6,896 passed | passed | passed |
| dash explicitly | 6,896 passed | blocked at 3823 | passed |
| zsh in sh emulation | 6,896 passed | parse failure at 1304 | same failure |

The two sh/dash rows exercise one underlying implementation. A header
pass includes real messages and log checks, extraction of eleven functions,
a descriptive-only fault, and the invalid log path. Default Bash also
passed the log-fault case. Calls under nounset passed after initialization
on the working combinations. Sourcing under nounset still failed at the
header's initialization guard. The runner's separate baseline process
tests j_msg before sourcing the candidate. Blocked integrations are
reported separately from unexpected failures.

Both final runner summaries reported zero unexpected failures. The stub
suite exercised 256 decoder masks and all masks injected at right_status
for action 0 and 37 in both modes. It also checked stale state, strict
calls, literal argv, nested actions and diagnostics, suppression, missing
glyphs, cursor and log errors, text and indicator failures and announcement
failures. Bit 1 required an injected empty payload. The ordinary ASCII
fallback supplies a usable payload. This is a defensive path.

## Open qualification

BusyBox ash, ksh, mksh, yash and ShellCheck were unavailable here.
Repeat on gmki91 with the installed header and a trusted corrected source
directory. Complete the compatibility review for invalid and noncanonical
numbers, direct status gates, log fallback, visual positioning, diagnostic
ownership and embedded copies. Test representative tmux and KWin recovery
policies using harmless fixtures before shared adoption. No live consumer
or native graphical qualification is inferred.
