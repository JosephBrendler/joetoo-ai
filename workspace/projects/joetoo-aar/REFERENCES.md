# Inspected reference sources and comparison

## Expanded review on 2026-12-17

See the [consumer audit](evidence/upstream-consumer-compatibility-audit-2026-12-17.md)
and [header findings](evidence/reporting-family-architecture-review-2026-12-17.md)
for published upstream sources at `b8b077fb` and the separate local edit.
[Shell coding conventions](https://github.com/JosephBrendler/joetoo-upstream/blob/b8b077fb/doc/shell_coding_conventions.md)
cover architecture, state ownership and the metadata key.

## Historical candidate comparison

All observations below come from retrieved local source, not historical memory.
KWin definitions/callers were inspected with `git show` at exactly
`9ba8c8556e324ba3124f7ce696839d3d099556bd`; the current task checkout contains
older KWin files, which were not substituted for that checkpoint.

| Source at pinned KWin checkpoint | Useful behavior / limitation |
| --- | --- |
| `joetoo-kwin`, `report_action`, lines 632–657 | Guards `handle_result`, compares whole expected mask, preserves original action failure; uses Bash `local`/arithmetic, PN and unguarded diagnostics/decoder. |
| `joetoo-kwin`, `announce_act_report`, lines 603–630 | Separate-line announcement/result, guarded literal argv in current shell; neither announcement status captured. |
| `tools/restart_joetoo-kwind`, `report_maintenance_result`, lines 30–73 | Expected mask, guarded decoder, explicit action-success/report-failure warning; fixed notice severity/text, untracked result-line status. |
| `tools/regression_test`, same helper, lines 24–67 | Same reporting behavior; caller blocks subsequent regression after failure. No test script was executed. |
| `libexec/joetoo-kwin-launch-functions`, lines 553–593, 1342–1386 | VNC reports then returns action-specific status/continuation policy; successful cohort report fault stops, failed cohort report is ignored while counting/continuing; final report aggregates mission incompleteness. A single wrapper policy cannot replace these. |
| `joetoo-kwin`, broker-reset workflow, lines 2259–2345 | Keeps action/report/archive statuses separate; continues toward safe service recovery after archive failure, accumulates presentation trouble, checks action postconditions before transitions. Demonstrates why aggregate return alone is insufficient. |

Upstream checkout HEAD inspected:
`f6d01aceff5f7d5d1e28bda7d91d869699ddd9a8`. The selected files match HEAD;
unrelated upstream working changes were observed and left untouched.

- `dev-util/joetoolkit/joetoolkit/tmux-workflow`, `cmd_attach`, lines 140–217:
  last file change `bbc15d9abeac6b6cbec71668ea9ecb10df73b8dc`. Captures
  actual tmux status independently, examines action bit and extra bits, and
  applies attach-specific fatal policy. Does not validate expected mask when
  reporting returns zero, relies partly on bit 0 for classification, and leaves
  decoder unguarded. The surrounding program uses Bash. No tmux was run.
- `dev-util/script_header_joetoo/script_header_joetoo`: last file change
  `807983294c1dfb0a6c5996545118ade464038635`. Installed `/usr/sbin/` copy
  is byte-identical (SHA-256
  `917da816dfe1c478c74fd6809a54f02df38c0ec38019009f585ed557983ae59b`).
  Actual integration uses that installed file and its installed assets.
- Overlay checkout HEAD inspected for policy/context only:
  `fb792ff578c7439882995cb305dd7e6f2476c804`. No overlay implementation
  is needed for this independent effort.

Header source inspected: `emit` (3382 onward), `_parse_msg_options` (3706),
`j_msg` (3816), `_maybe_smart_wrap_n` (3959), `right_status` (4009),
`handle_result` (4099), `decode_right_status` (4143), and the metadata parser
`_sh_render_buffered_tag` / `summarize_header` (6755/6791). Initialization,
severity globals, UI asset sourcing and compatibility sourcing were inspected
before safe integration tests.

`handle_result STATUS OK FAIL [LEVEL]` chooses text, emits it, then returns
`right_status`'s mask. Bit 0 denotes any nonzero action, and bits 1..7 denote
empty status text, invalid action argument, emoji error, log access, terminal
width/cursor movement, invalid severity and final message failure respectively.
The decoder returns its input mask. `j_msg` applies independent terminal/log
policies through `emit`, which uses a subshell; other header functions also
write scratch globals. These contracts remain intact.

Metadata uses column-one shell function declarations with a same-line comment,
then column-one lowercase `# @tag ` records. `@append` joins one buffered tag;
`@cont` flushes and forces a new display line. The extractor enumerates
`script_header_joetoo*` under `JOETOO_HEADER_DIR`; the qualification uses a
disposable appropriately named candidate copy, not an installed replacement.

## Guidance discovery

Read root/workspace AGENTS, workspace README/LOCAL_AGENTS, the read-only KWin
instructions (including pinned tools instructions), and both protected policies.
No additional AGENTS was found in the new project ancestry or protected local
source trees. Fetch completed; `origin/main` remains the stated task baseline.

Enumerated the nine repository skills: AAR; script header; header CLI; header SSH;
source maintainability; patch delivery; pseudo-boolean framework; Cppcheck;
and Pylint.
Read/applied AAR, script header, source maintainability, patch delivery and
pseudo-boolean guidance. CLI/SSH/C++/Python remediation are unrelated here.
Inspected the AAR demonstration and staging tool as style references without
executing them; the demonstration's final bare decoder returns nonzero under
`-e`, so executing it is not required to establish candidate correctness.

No separate `source-stabilization_comment_and_readability_audit` skill or
dedicated shell-remediation skill was found in the repository or installed
skill paths searched. The historical
`joetoo-kwin/archive/task_step1.9/step1.9-source-stabilization_comment_audit_prompt.md`
explicitly routes its block-level comprehension method to the current source-
maintainability skill. Both that method and the skill were applied while drafting.
Shell analysis used actual POSIX-mode ShellCheck, inspection and focused reruns;
no unavailable workflow was invented.
