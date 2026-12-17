# Maintainer qualification of the corrected checkpoint

Source is the maintainer's 2026-12-17 console record. The correction ZIP
SHA-256 was `99a9dcd4943f562166ce97a2d7cf4706bba892fef7d82440098f5a6c7ec2320f`.
Archive and member checks passed. Twelve paths applied cleanly, including
the [correction record](pre-acceptance-correction-2026-12-17.md).
Independent verification and whitespace checks passed. Selected output follows.

```text
PASS suite: 3184 checks
PASS preflight; real checkout unchanged
PASS actual application and output parity
PASS actual output parity, inventory, index and syntax; no reapplication
PASS busybox-header-known-failure (exit 2)
PASS busybox-header-failure-cause (exit 0)
PASS bash-default-log-fault (exit 0)
PASS shellcheck-posix (exit 0)
Qualification failures: 0
```

The native run `evidence/run.1pmhg9` passed the sh, Bash and BusyBox suites.
sh and Bash header and metadata checks passed. BusyBox reproduced an
expected installed-header failure. dash, ksh, mksh, yash and zsh were
unavailable on this host. Dependency probes were reported separately.

| Probe exit status | sh | Bash | BusyBox |
|---|---:|---:|---:|
| Source under nounset | 1 | 1 | 2 |
| Calls under nounset | 0 | 0 | 2 |
| Logging fault | 1 | 1 | 1 |
| Descriptive text fault | 0 | 0 | 2 |

## Native observations

With verbosity and loglevel 5 and DEBUG and QUIET empty, Bash preserved
statuses 0 and 42 with explicit verified / verification failed descriptions.
Configured completed / failed strings worked. Explicit empty strings selected
success! / error! and left configuration unchanged. Quoted `"$no_msg"`
suppressed descriptions and preserved indicators and statuses. Unquoted
expansion produced a stray closing parenthesis. Output mode preserved the
echo line. Silent true and false produced single-line results and statuses
0 and 1, including configured sentinel suppression.

In ash, `. ./aar.sh` succeeded. Before header initialization an empty level
was rejected with 2. After sourcing the installed header, reporting raised
an arithmetic syntax error. A plain source attempt did not establish that
the edited definition replaced the loaded one. The maintainer forced a
reload with `JOETOO_FORCE_RELOAD=$TRUE` using the locally corrected upstream
header. The quoted sentinel case then printed the failure indicator and
`Return status: 42`. This is one corrected-header observation. Full ash
qualification against that edit remains pending.

The maintainer reported good signatures on both commits and pushed
`a0a914b..6c3996e`. The latter is a pre-acceptance checkpoint. PR #44 remains
draft. No shared-header deployment or redesign qualification is inferred.
