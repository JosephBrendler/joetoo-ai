# Step 1.9 — R6A acceptance and deferred snapshot-retention evidence

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition (2026-12-04):** R6A signed engineering checkpoint, not complete
R6 acceptance. R6B implementation and acceptance are separate. This record
summarizes the maintainer's gmki91 outputs and decisions; it is not evidence
that the R6B candidate has passed any native or static checks.

**Resolution (2026-12-04 EST):** the original blocked tests below remain
historical evidence. All deferred R6A retention tests subsequently passed on
the same mixed-ceiling registrations in R6B. See [R6B final acceptance evidence](step1.9-R6B-acceptance-evidence-2026-12-04.md)
and signed engineering checkpoint `2e269e5`. No retroactive R6A pass is claimed.

## Source identity and preflight

- Branch: `task/joetoo-kwin-step1.9-runtime-integration`.
- R1–R5 parent: `0b6209e2cf7200fd544677d08233b70171100d25`.
- R6A checkpoint: `b4aeeda704c9b94afabec353cdf389afb16b9d4b`, committed
  2026-12-04 19:18:22 EST, signed and pushed by maintainer; remote signature
  verified independently. 19 paths, +670/-69, clean tree after commit.
- R6A v1 bundle: full isolated Git preflight, actual lint, complete Python and
  JavaScript regressions; real checkout unchanged. All 19 paths applied with
  explicit clean confirmations and complete file-byte/mode parity. Repeated
  real-checkout `validate_scripts -lC`, `python3 -B -m unittest discover -s tests`,
  `node --test tests/*.js`, and `git diff --check` passed.
- CLI ShellCheck passed; both broker and read-only helper Pylint 10.00/10.
- Python: 1,169 tests in 188.121s; JavaScript: 180 pass, zero failures/skips,
  226.258932ms. Total: 1,349. No R6B validation inferred from these results.

Installed and candidate SHA256 values (R6.N1):

| Source/installed counterpart | SHA256 |
| --- | --- |
| `joetoo-kwin` | `16018fc6df7b2d98adbbc44c3e6cb4b48f1f56fd50e0ec9343149c34a3739ca2` |
| `libexec/joetoo-kwind` | `fad05d4e5930b5f17af9974c71d4c4f06340da81b301dd0d45da07f1a2a4c632` |
| `libexec/joetoo_kwin_readonly.py` | `441bedbbe8f7c3d65c799fb607a65438019b2e5dcb9c99043750283b9afbe0c8` |
| Unchanged persistence source | `c7ec5b83877cbefe3a38dc4c1ceeaa1d45da431ba64cf8852a5140fa0215e0c8` |

## Native results (gmki91, native X11)

| Check | Result | Maintainer evidence |
| --- | --- | --- |
| R6.N1 | PASS | Stop/update/check/start; 25 components current, exactly prior CLI/broker/readonly archived; OpenRC allowlist unchanged; startup successful; three source/installed digest pairs equal. |
| R6.N2 | PASS for observed inventory | Two present/succeeded records (`win-090`, `win-091`); observation synchronized (11 observations, revision 345); 2 successful requests; no Busy/uncertain flags; placement IDLE; recovery ready; all five reported capability bits 1. Earlier test population was deliberately changed in ordinary use, so no claim that six old windows survived. |
| R6.N3 | PASS at normal verbosity | `-i` displayed original program/mode/target/layer for both records separately from last-known geometry. Lower-verbosity `-i` was not separately shown in the native transcript; automated coverage remains. |
| R6.N4 | PASS | Normal and `-q` compact; `-v` (6) and `-vv` (7) added one indented recipe per managed row; sorted desktop 2 then 8. |
| R6.N5 | BLOCKED | New isolated XDG config with history depth 2; first `-S` returned before any history count. |
| R6.N6 | NOT REACHED | Explicit depth 3 exercise stopped with preceding failure. |
| R6.N7 | BLOCKED | Initial explicit `-S 1` in separate isolated state exited 1 without publication; no history counts. |
| R6.N8 | NOT REACHED | Invalid arguments and unchanged-pointer fingerprint checks not executed. |
| R6.N9 | NOT REACHED | No successful snapshot to dry-run. |

The POC development build-info warning was expected; this is not installed
production package QA. Native RDP recipe display is not proof of remote login.

## Reproduced cause of blocked snapshot acceptance

The maintainer reported an independently launched SSH Konsole on desktop 2,
then used a local tab to invoke `-m l` and returned to its SSH tab. The manual
geometry change is not captured in the original recipe and should not make a
same-desktop snapshot invalid. The two live records have different historical
configuration ceilings; both original restore intents validate.

Offline diagnostic using `runtime_path()`, `read_private()`, `intent()` and
`snapshot_text()` on the private checkpoint, without editing it:

```text
Checkpoint: /run/user/1000/joetoo-kwin/managed-windows.json
win-090: present; succeeded; valid restore intent
win-091: present; succeeded; valid restore intent
EFFECTIVE SETTING DIFFERENCES
desktop_limit
    win-090: 24
    win-091: 20
Differing settings: 1
REJECTED: mixed effective settings cannot be faithfully exported
```

Direct live `qdbus6` ExportManagedSnapshot returned status 2 without a useful
visible diagnostic. The CLI returned 1; its early `|| return 1` prevented the
persistence writer from running. Offline rejection independently reproduces the
preexisting shared-policy incompatibility. It does not prove that no other
live admission condition could fail. The earlier R5 silent failure involving
an older registration was not diagnosed and must remain unresolved.

## Accepted R6B decisions and remaining work

- Retain `desktop_limit=24` as the built-in operator validation ceiling; do
  not conflate it with KWin capacity or actual desktop count. Upstream Plasma
  6.6 release records list 25 desktops for both KWin and KWin-X11, rather than
  the former 20; the actual gmki91 inventory contains 20. Provision only the
  highest required desktop (existing resource-helper contract).
- Validate each recipe's own original desktop ceiling before reconciling it
  to the largest recorded value in the shared protocol-2 snapshot. All other
  effective settings must remain equal. Preserve the original registry and
  checkpoint; do not capture manual geometry. No schema or native change.
- Report a fixed, sanitized export refusal category when available, otherwise
  an explicit generic refusal; never print arbitrary private diagnostics.
- Retire `test-launch`/`test-multi-launch` CLI missions and exclusive functions;
  preserve production `launch_managed_window()` and ordinary `-o`/`-L` tests.
  Consolidate embedded inventory Python into the existing read-only helper;
  numeric internal free-slot output and retained reservations are invariant.
- Help: Joetoo/jping style, visible-length dotted padding, configured SSH
  example, one meaningful note per line, clear trusted executable Bash warning.
- Maintainer accepted the R6A broker and read-only code subject to native
  functional confirmation (normal recipe displays confirmed). Review R6B
  changed sections; original 27-file audit remains closed. Prior new build-info
  comments remain subject to personal review if not separately accepted.
- Repeat R6.N5–N9 on the actual mixed-ceiling registrations if still present,
  including both default and explicit retention, invalid-argument immutability,
  and generated-plan validation. Confirm new inventory and `-L` behavior and
  inspect the real help colors/alignment. Update final evidence, architecture,
  user manual, configuration reference, release-facing docs, task README,
  HANDOFF, ledger and packaging contract; signed commit/PR/merge only after
  maintainer acceptance. No release or production package QA is implied.
