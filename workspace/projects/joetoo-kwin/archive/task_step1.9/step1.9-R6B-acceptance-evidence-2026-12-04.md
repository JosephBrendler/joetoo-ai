# Step 1.9 — R6B final runtime-integration acceptance evidence

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition (2026-12-04 EST): ACCEPTED — R1–R6 development runtime
integration.** R6B functional verification and supplemental personal source
review are complete. Administrative closure and runtime-integration PR/merge
remain pending at the engineering checkpoint. Final provenance, curated
upstream transfer, tarup and Phase 2 package/installed-image QA remain separate
release gates.

## 1. Source identity and evidence boundary

- Repository: `JosephBrendler/joetoo-ai`; project `workspace/projects/joetoo-kwin/`.
- Branch: `task/joetoo-kwin-step1.9-runtime-integration`.
- Merged native-build baseline: `fd6b0e093870452f9c2f98bd7835e8b7c0b42131` (PR #39).
- R1–R5 accepted checkpoint: `0b6209e2cf7200fd544677d08233b70171100d25`;
  [inventory](step1.9-R1-R2-runtime-inventory-evidence-2026-12-04.md) and
  [acceptance](step1.9-R1-R5-runtime-acceptance-evidence-2026-12-04.md).
- R6A engineering checkpoint: `b4aeeda704c9b94afabec353cdf389afb16b9d4b`;
  [historical acceptance and blocked retention evidence](step1.9-R6A-acceptance-evidence-2026-12-04.md).
- Final R6B engineering checkpoint: [2e269e5df39705358fd4332a4aa8396c475f5830](https://github.com/JosephBrendler/joetoo-ai/commit/2e269e5df39705358fd4332a4aa8396c475f5830),
  parent R6A, tree `3d22adbef769f7b5db0179648c2e51029b6f281a`.
  Maintainer ran `git add .`, `git commit -s -S` and `git push origin HEAD`;
  commit subject: `R6 runtime integration verification prior to admin closure of phase 1 step 1.9`.
  Commit time 2026-12-04 20:30:13 EST; remote signature verified valid and
  sign-off independently confirmed. 21 paths, +732/-376; 20 modified tracked
  files and one new R6A historical evidence record. No merge claimed.

This record summarizes actual maintainer-provided console output and personal
review, not agent execution on the host. Private endpoint values are replaced
with illustrative `.example` names below; runtime IDs and selected nonsecret
validation facts are retained to correlate results. Timestamped filenames use
UTC (December 5), while operator activity and the record date use EST
(December 4). Native tests used the existing KWin 6.7.6 development environment
on gmki91, native X11, not a production Portage installation.

## 2. R6B candidate integrity, actual lint and regression evidence

Bundle `step1.9-R6B-cli-snapshot-refinement-v1.zip` passed extraction,
all supplied SHA256 checks and six producer fixture tests (0.045s). The
complete-source isolated preflight used the pinned 523-file R6A baseline,
including archived fixtures; every one of the 21 intended paths applied with
explicit clean confirmations. Syntax, retired-probe/embedded-Python audit,
protected-source parity, curated relative link checks and regenerated patch
parity passed. Actual `validate_scripts-1.0.22 -lC` output in that fixture:

| Source | Result | Elapsed (validator total) |
| --- | --- | --- |
| `joetoo-kwin` | ShellCheck Ok | 4.703s |
| `libexec/joetoo-kwin-plan-functions` | ShellCheck Ok | 0.652s |
| `libexec/joetoo-kwind` | Pylint 10.00/10, Ok | 3.255s |
| `libexec/joetoo_kwin_readonly.py` | Pylint 10.00/10, Ok | 0.743s |
| `libexec/joetoo_kwin_persistence.py` | Pylint 10.00/10, Ok | 1.257s |

Complete Python discovery: **1,175 PASS in 190.059s**, final `OK`.
Complete JavaScript: **180 PASS**, 0 failures/cancelled/skipped/todo,
221.56021ms. Combined **1,355 PASS**. Preflight reported:

```text
PASS: actual static checks and full regressions: 1175 Python, 180 JavaScript
PASS: full baseline, isolated nested application, syntax, links, actual lint, full regressions and exact bytes; real checkout unchanged.
```

Maintainer subsequently applied the verified patch to the real checkout;
all 21 paths applied cleanly, complete tracked project bytes/executable bits
and changed-path parity passed; `git diff --check` passed. These results
establish that the applied/committed source matches the fully tested candidate.
Do not claim an additional independent real-checkout full-suite rerun for R6B;
the supplied complete regression transcript is the disposable preflight.

## 3. Installed POC parity and broker recovery (N1–N2)

The user service was stopped, `tools/joetoo-kwind-install-poc --update` and
`--check` completed, then the service started successfully. All 25 components
current (including all 21 private libexec files); exactly five superseded
files archived by previous digest: broker, CLI, persistence, plan-functions,
read-only helper. OpenRC allowlist already correct; no service auto-start by
installer. Expected development build-info absent warning remains a POC-only
condition, not a production provenance waiver.

The following five `cmp` checks passed against installed counterparts and
source SHA256 values matched the candidate. The configuration template is
listed separately as a personally accepted source file, not a POC install.

| Source | SHA256 |
| --- | --- |
| `joetoo-kwin` | `be44c29f1f4712e581b5b5390c8ea968aefd9a5823d8480342c9840fc52e9c12` |
| `libexec/joetoo-kwind` | `0e0a90604c23e2238304589223f926f97309eb6972135c61f8b934b47e7f2304` |
| `libexec/joetoo_kwin_readonly.py` | `ef4bb249349ba3bfc1e0518866cd047de82c28bff652a6cccc9efca87791dd83` |
| `libexec/joetoo_kwin_persistence.py` | `4a3b12d0dcb5a94ef1977f55357ae4ded2d3b664c61fd5eea6f43ac6e8b0d308` |
| `libexec/joetoo-kwin-plan-functions` | `2b817558489ef35ef8746324472fba53b65b5a97676175084a4879e8c492053f` |
| `joetoo-kwin-template.conf` (source only) | `433833a8cc3f391222d991ddaac2b491451117d3dcc46b4f34b14996c4b98cd1` |

The original R6A two-window fixture survived broker restart with identical
managed IDs and UUIDs, both present/succeeded. RegistryStatus: synchronized,
11 observations, revision 379; two succeeded requests, placement IDLE,
recovery ready, no Busy/uncertain flags, all five displayed capabilities 1.

| Managed ID | Desktop/slot | UUID | Recorded recipe (endpoint redacted) | Original desktop ceiling |
| --- | --- | --- | --- | --- |
| win-091 | 2/1 | `8cd3793c-8f2b-4951-bf31-30aee1a011f9` | `2\|konsole\|ssh\|ssh.example\|over` | 20 |
| win-090 | 8/1 | `6e6beef1-df43-4252-bec8-c13411f91c5b` | `8\|sdl-freerdp\|rdp\|rdp://user@rdp.example:3389\|over` | 24 |

This is the same live fixture that independently reproduced the R6A
mixed-effective-settings export refusal. Neither original checkpoint record
was altered to make the test pass.

## 4. Native CLI/read-only acceptance (N3–N6)

- N3: maintainer explicitly approved the redesigned `-h` screen (Joetoo colors,
  visible-width dotted alignment, SSH example, separate notes and clear
  executable Bash warning). No obsolete launch probe in help.
- N4: installed `test-launch` and `test-multi-launch` each reported
  `joetoo-kwin: select an operation`, printed usage and returned 2. Final
  compact inventory unchanged; no additional managed launch observed.
- N5: installed `-l` compact and `-v -l` (verbosity 6) indented original recipe
  rows correctly sorted desktop 2 then 8. Final `-i win-090` and
  `-q -i win-091` both reported original program/mode/target/layer plus
  last-known observations. Lower verbosity does not hide original recipe.
  R6A had already established `-vv` and `-q -l` behavior. Live recipe
  projection is not remote authentication or independent live identity proof.
- N6: production `-L` through relocated internal slot selection successfully
  registered a disposable local Konsole/btop on desktop 9 slot 1, as detailed
  in N9 below. No new Python helper, runtime destination or native ABI.
  Existing automated tests cover missing reservations, duplicate rejection,
  full slot sets and numeric-only slot selection; native N6 proves the
  actual installed path with a free slot, not every boundary permutation.

## 5. Native mixed-ceiling reconciliation (N7a–c)

Private test root basename `joetoo-kwin-R6B.TlFWfRXu` in the maintainer's
scratch directory; XDG config/state overrides restricted to test subshells.
Test config was `snapshot_history_depth=2`, mode 0600; parent directories
0700. Initial and final observed umask 0022. Normal snapshot history was not
selected by these commands.

First ordinary `-S` succeeded on the two original registrations at 20:04 EST.
Published `snapshot-20261205T010431.044356761Z-bee142c81300c2ea3f0ddeda83cefee3.conf`,
3241 bytes, mode 0600 in private directory 0700; relative `last-session.conf`
symlink points directly to that file. Symlink itself displayed 0777.

```text
Last-good managed recipes saved privately [...]; manual geometry and remote authentication are not saved
PASS: snapshot save returned success
PASS: original recorded launch metadata unchanged
true
PASS: saved ceiling and original recipes verified
```

The saved JSON reports protocol 2, `settings.desktop_limit` string `24`,
original recipes ordered by desktop/slot and `desktop_session_frames=()`.
The maintainer's exact `cmp` of sorted `{managed_id, restore_intent}` before
and after export passed. Independent `jq -e` verified the common ceiling
is the maximum of the originals and `.entries` exactly equals the original
restore-intent recipes with their settings removed and sorted. No change to
historical metadata was required. Original effective width budget 90%,
1920x1080, graphical width 98%, and original RDP settings were retained.

Installed `-c -f last-session.conf`: two-window dry run, groups 2 and 8,
slot 1 on both, frame 19,10 1881x1015 for both. Previously adjusted observed
SSH geometry (38,21 854x993) was not captured as a frame override. Registry
remained two present/succeeded records, synchronized revision 380, recovery
ready. No additional applications launched. The validation ceiling is 24;
actual desktop count 20; required highest desktop 8. No request to provision
24 desktops. The historical first R5 snapshot failure remains unclassified;
R6B proves the R6A mixed-ceiling diagnosis, not the cause of every earlier failure.

## 6. Native retention and negative arguments (N8a–d; deferred R6A N5–N9)

All eight initial saves (including N7) succeeded, with distinct names,
relative last-good symlink to newest history file, 0700 directory and 0600
files checked at every count. Retention overrides are invocation-local.

| Operation | Expected / actual retained files |
| --- | --- |
| Initial `-S` | 1 / 1 |
| `-S` | 2 / 2 |
| `-S` | 2 / 2 |
| `-S 3` | 3 / 3 |
| `-S 3` | 3 / 3 |
| `-S 1` | 1 / 1 |
| `-S` | 2 / 2 |
| `-S` | 2 / 2 |

Final isolated config still `snapshot_history_depth=2`; umask 0022;
`PASS: configured and explicit retention`. The two retained filenames at
20:06 EST were:

```text
snapshot-20261205T010614.608380074Z-cae5b283b599efa785620f09f39e598f.conf
snapshot-20261205T010615.779225962Z-b4e8f9621fb9cdc3a03fb47a941370fa.conf
```

Each of nine invalid invocations returned 2 and left both history SHA256
fingerprints and the symlink target unchanged: `-S 0`, `-S -1`, `-S 1001`,
`-S 01`, `-S abc`, `-S ""`, `-S 2 3`, `-f /dev/null -S`, `-S -f /dev/null`.
The negative-depth case reported unknown option `-1`, other invalid operands
or combinations were diagnosed; the new usage was printed. Final JSON and
installed dry run reproduced the two original recipes and ceiling 24.
`PASS: invalid operands and snapshot preservation`. No history pruning after
rejection. The duplicated attached transcript was counted once.

All deferred R6A retention checks are now accepted on R6B; historical R6A
BLOCKED/NOT REACHED outcomes remain unchanged in their evidence record.

## 7. Native incompatible material policy and recovery (N9a–d)

A separate ordinary Bash test config was copied from the generated snapshot
and appended `terminal_width_percent=89` (original 90). Its `-c` completed;
normal graphical frames for `over` were unchanged, but the recorded policy
was deliberately different. `-L 9 konsole local btop over` requested one
window, with 20 existing desktops and required 9, no additional provisioning.
Operator confirmed. At 20:11:48 EST:

```text
Armed managed launch e4a796670c85498c9b6a3cbd70c11a55
Placement 611d9484ea924ac489374782ffda69ab
Registered win-092 UUID 488c4eaa-8d6a-4c59-bc66-a22293aa4b05
Launch PID 3934628; before desktop 1 (38,21) 854x993
After desktop 9 slot 1 (19,10) 1881x1015; tiled=false fullscreen=false
Initial stacking/focus completed; completed 1/1, failed 0, skipped 0
```

Registry: three present/succeeded records, three succeeded requests,
12 observations, synchronized revision 385, placement OK, recovery ready.
`-S 1` with all three registrations returned 1 and printed the specific
sanitized native diagnostic (not merely generic fallback):

```text
Snapshot refused: incompatible recorded launch settings; no snapshot published
Exit status: 1; expected: 1
PASS: rejected snapshot did not publish or prune
```

The two previous file fingerprints and last-good pointer were unchanged.
A premature repeat of the final-save block still had `win-092` present at
revision 386 and correctly refused again. This was expected, not a new defect.
The maintainer subsequently inspected `win-092` (`-i` correctly reported its
local btop recipe), confirmed `-d win-092`, and obtained:

```text
request_id: 991124d65b3f4ee392420f46fef9279f
state: succeeded; reason: verified; self_terminal: excluded
backend: x11; target: win-092; state: closed; retired: true
registration_retained: false; reservations_retained: false
```

Only the disposable registration/slot retired; original two UUIDs retained.
Registry: two present, no missing/uncertain, three succeeded historical
requests, synchronized 11 observations revision 388, placement OK, recovery
ready, five capabilities 1. The final `-S 3` succeeded at 20:17 EST, published
`snapshot-20261205T011730.915157740Z-d8bdd293fd5ee0d363d6e3a322f7916a.conf`,
3241 bytes mode 0600; three snapshots retained and the pointer advanced.
Installed dry run again reproduced exactly the two original recipes with
90% terminal budget, desktop groups 2 and 8, normal frames, no launch.
`PASS: snapshot eligibility restored`.

This establishes the native positive–negative–positive cycle: reconciliation
of validation ceilings succeeds; other incompatible effective settings fail
closed with a useful bounded diagnostic and preserve existing history; verified
retirement restores eligibility. Protocol-1 historical strictness and invalid
original ceiling rejection remain covered by automated tests. No new close/
restore round trip or remote-login proof is claimed; those previously accepted
lifecycle tests need not be repeated merely for administrative closure.

## 8. Personal source acceptance and residual gates

The maintainer explicitly reviewed and accepted all six R6B files:
`joetoo-kwin`, `libexec/joetoo_kwin_readonly.py`,
`libexec/joetoo_kwin_persistence.py`, `libexec/joetoo-kwind`,
`libexec/joetoo-kwin-plan-functions`, and `joetoo-kwin-template.conf`.
Signed and pushed final engineering checkpoint `2e269e5`. All bounded R6B
native plan groups N1–N9 passed (including their detailed subchecks).
Original PR #38 27/27 audit remains closed; no additional R6 remediation
indicated. The separate earlier R1–R5 build-info helper commentary review
was not included in this six-file acceptance; record it during provenance
review if not already separately accepted (actual lint already passed).

Runtime source selection remains 53 MANIFEST entries, with 21 private libexec
files and 25 development installer components. No R6 additions to runtime
inventory, JS/C++/CMake/native ABI or snapshot protocol. This is not a claim
of final source provenance, staged upstream parity, accepted source tarball,
production ebuild, installed-image or native packaged-path acceptance.
No new live Wayland/VNC repeat was required for this bounded X11 increment;
Phase 2 must exercise installed package paths on appropriate Wayland/X11
sessions, retain strict native SDK/version checks, and verify actual package
ownership, source-only delivery and OpenRC policy. Human review, signing,
publication, upstream transfer, tarup and deployment remain reserved.

Next: apply and review administrative closure, sign/commit/push and complete
runtime-integration PR/merge, record actual merge identity, then proceed with
final Phase 1 source provenance and transfer using the curated MANIFEST.
[HANDOFF.md](HANDOFF.md) is the active dispatcher; [task README](README.md)
records status/history, and the [audit ledger](step1.9-comment-readability-audit-ledger.md)
records supplemental source acceptance.
