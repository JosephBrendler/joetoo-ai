# 0.1.4 — renewed ShellCheck qualification and approved remediation

Date: December 14, 2026 (EST). Baseline: published M01/M03 checkpoint
`1f8743149e04394f4c28af014b05724ef1292eb6`. This records baseline evidence
and approved dispositions; candidate acceptance requires subsequent native
validator output and regression results.

## Validator correction and qualification (maintainer reports)

The former contextual wrapper followed sources with `-x` but did not request
sourced-file diagnostics. A syntactically valid unquoted-expansion canary
passed the old wrapper and failed with `-a -x`, at its original source line.
This was false success, distinct from the aggregate failure-status defect.
The validator now latches mission-wide failures, distinguishes unsupported
interpreters from missing required checkers, and uses `-a -x` for contextual
analysis. The filtered stub substitutes static definitions for expensive
runtime headers; the contextual wrapper supplies additional caller context.
`insert_into_file` was corrected to exclude redundant extended-header and
informational BPN source analysis. Joetoolkit devtools then passed 13/13
checked targets (15 ingested, 2 not shown checked); aggregate status 0,
8.039 s. Test directory: seven expected failures and one clean stub, aggregate
status 1, 3.315 s. Four malformed shell canaries report SC1094 rather than
individual parse errors; this known diagnostic limitation does not mask failure.
The installed `validate_scripts-1.0.28` was used for the project runs below.

## Baseline reports

| Mode/target | Findings |
| --- | --- |
| `-lC ./joetoo-kwin` (integrated) | 41: 37 SC2016, 2 SC2086, 1 SC2174, 1 SC2004 |
| `-lC ./libexec/joetoo-kwin-launch-functions` | 61: 34 SC2016, 26 SC2154, 1 SC2004 |
| `-lC ./libexec/joetoo-kwin-plan-functions` | 7 SC2034 |
| Unique combined findings | 74 across three files |
| `-l libexec/*.py` individually and `-l libexec/joetoo-kwind` | 18/18, each 10.00/10 |

The last iteration of the maintainer's Python loop used the wrong root-relative
broker path; the earlier correct path independently passed under 1.0.28.
The historical contextual pass is superseded; do not assert that all baseline
findings predated M01/M03 without a historical comparison. The corrected
validator revealed them; most are intentional source contracts, not bugs.

## Maintainer-approved decision ledger

| ID | Code / count | Disposition |
| --- | --- | --- |
| S01 | SC2086 / 2 | Quote complete BUILD pathnames (CLI lines 25–26). |
| S02 | SC2004 / 1 | Remove `$` from local integer arithmetic bound (launch line 1210). |
| S03 | SC2016 / 37 | Preserve literal jq fragments and right-hand comments; localized directives, existing compound scope only when sufficiently narrow. |
| S04 | SC2174 / 1 | Retain `mkdir -p -m 700` and document intentional deepest-directory mode, caller umask and unchanged existing directories. |
| S05 | SC2154 / 26 | Retain verified caller-provided variables, localized suppressions. |
| S06 | SC2034 / 7 | Retain verified external/indirect consumers, localized suppressions. |

S03: CLI managed-close settings and version rendering; launch RDP/VNC job
construction, slot conflict and overlap predicates, registration/terminal
state checks, cohort entries and initial-layout payload. All 37 quoted
expressions must remain byte-identical. No rewrite of incremental assignments.
S04: `reset_obsolete_checkpoint()` establishes umask 077 and calls
`archive_obsolete_checkpoint()`; the latter validates ownership, no symlink
and mode 700 before creating an archive. A disposable GNU mkdir probe found
new intermediate and final directories mode 700 under umask 077, and existing
mode 750 unchanged. No permission behavior change.

S05 provider inventory (26 variables): CLI `bus`, `path`, `iface`, `config`;
planner arrays `planned_desktop`, `planned_slot`, `planned_program`,
`planned_mode`, `planned_target`, `planned_layer`, `planned_x`, `planned_y`,
`planned_width`, `planned_height`, `planned_sftp_uri`, `desktop_groups`;
planner `rdp_settings`, `rdp_bounds`; defaults `sftp_advisory_timeout_ms`,
`sftp_advisory_ssh_port`, `vnc_dbus_timeout_ms`, `vnc_placement_timeout_ms`,
`sftp_capability_timeout_ms`, `initial_focus_timeout_ms`,
`initial_focus_poll_interval_ms`, `single_lower_settle_ms`. CLI `check_plan()`
sources planner, establishes defaults/configuration, validates and calculates
before launch consumption; `open_plan()` requires that call to succeed.
Do not introduce runtime defaults or dummy assignments for static analysis.

S06: four managed-close defaults (`managed_close_prepare_timeout_ms`,
`managed_close_x11_grab_ms`, `managed_close_poll_ms`,
`managed_close_dbus_timeout_ms`) are indirectly validated in
`validate_close_settings()` and directly used in CLI managed-close settings.
`rdp_mission_retention_seconds` and `rdp_mission_retention_limit` are used by
launch environment; `rdp_bounds` is consumed by RDP job construction.

## Candidate acceptance (completed at `5d62c7c`)

Candidate delivery targets only the approved three shell files, active task
records and the new DRAFT remediation skill, with project navigation updates.
Require exact full source pins, syntax and complete isolated patch application;
verify integrated and independent lint with 1.0.28 and corrected `-a -x`.
Maintainer ran full complete-source preflight and actual application on
December 15, 2026 (EST). All 11 intended files applied; exact bytes/modes,
no staging, Bash syntax, GNU mkdir mode and arithmetic probes, negative
SC2086 canary, candidate and post-application contextual three-file lint,
ordinary integrated CLI lint, and Git whitespace checks passed using
validate_scripts 1.0.28/ShellCheck 0.11.0. Full regression: 1282 Python
(184.761 s), 180 JavaScript (zero failures/skips). The maintainer signed
and pushed `5d62c7c2f67ac801b07a8d2ca199843a005bae36` (11 paths, +430/-48).
S01–S06 are accepted; the 74-diagnostic docket is closed for these three files. Other curated shell
components/configuration fragments must be assessed separately; new findings
are not implicitly authorized suppressions. Do not claim project-wide shell
qualification until coverage and results are recorded. No live operation,
archive closure, publication or release is authorized by this record.

The companion [ShellCheck remediation skill](../../../../../.agents/skills/joetoo-shellcheck-remediation-procedure/SKILL.md)
records reusable procedure and the validation lessons; it remains DRAFT.
