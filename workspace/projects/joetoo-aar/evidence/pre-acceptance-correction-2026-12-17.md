# PR #44 pre-acceptance correction — 2026-12-17

## Maintainer observations and decisions

On the published candidate, the maintainer sourced the library in Bash.
With verbosity/loglevel 5, DEBUG and QUIET empty, `report_action 1 7 ok bad`
was silent but returned 1 and published numeric action/report/expected statuses
1/1/1 and reporting fault/announcement/result-line statuses 0/0/0.
At severity 5 the failure description and indicator appeared. The convenience
wrapper preserved a missing command's status 127 and a successful echo's
status 0. These are maintainer observations of the original candidate.

The maintainer approved renaming all six numeric results to lowercase
(`aar_action_rc`, `aar_report_rc`, `aar_expected_rc`, `aar_report_fault`,
`aar_announce_rc`, `aar_result_line_rc`), and the two optional configuration
strings to `aar_ok_msg`, `aar_err_msg`. Uppercase documentation placeholders
remain unchanged. There is no compatibility alias: this is pre-acceptance,
before shared-header or fleet integration.

The inspected upstream header at
`807983294c1dfb0a6c5996545118ade464038635`, lines 4099–4138, compares the
selected message with `no_msg` before applying its own null/unset fallback
(`success!` or `error!`). The maintainer confirmed the installed sentinel
assignment is `no_msg=" \b"`. AAR now forwards explicit operands first, optional
caller values second, and empty strings otherwise. Explicit empty arguments
bypass configured overrides; suppression requires the quoted sentinel. The
wrapper captures configuration before executing an action, as before.
No header modification, new dependency, action-policy change or new API.

## Cloud verification and remaining gate

Complete published input bytes from PR #44 head
`a0a914b970747f4942783a1f93808edf39b7c1b0` were independently matched against
all 20 Git blob IDs and the original SHA256SUMS. All original qualification
logs remain historical and unchanged. Source comments/metadata and tests now
use the lowercase results and optional strings; the old uppercase help
operands remain documentation, not shell variables.

The revised `sh tests/run.sh` ran in a disposable candidate checkout:
each of sh (dash), Bash POSIX, dash, and zsh sh-emulation passed 3,184 suite
assertions. All five shell sources passed syntax checks in each invocation;
bare strict-mode failure statuses remained 37, 1 and 37. Qualification failures:
0. The matrix still exercises all 256 masks for action success and failure,
and new assertions cover source-without-initialization, unset/empty/custom
configuration, paired overrides, sentinel forwarding, precedence, both
presentation modes and independent defaults. Existing nested snapshot and
action-status tests were retained.

Unavailable in this workspace: ShellCheck, BusyBox ash, ksh, mksh, yash, the
installed Joetoo header and its assets/metadata parser. Actual rendering probes
for defaults/custom/empty/sentinel and right-margin indicators are included
but not executed here. Maintainer must rerun the existing suite against the
installed header and review raw logs, especially known inherited defects.
No claim is made that the cloud run requalifies those dependencies.

The old qualification report describes its original source, not the revised
candidate. See [QUALIFICATION](../QUALIFICATION.md) and [HANDOFF](../HANDOFF.md).
PR #44 remains draft; acceptance and publication belong to the maintainer.
