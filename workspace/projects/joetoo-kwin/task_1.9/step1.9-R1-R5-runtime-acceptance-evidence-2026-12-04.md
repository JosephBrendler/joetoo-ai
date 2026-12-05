# Step 1.9 — R1–R5 installed runtime acceptance (2026-12-04)

**Disposition:** R1–R5 engineering and native installed-path objectives validated
by the maintainer on gmki91 (native X11, KWin 6.7.6); signed checkpoint
`0b6209e2cf7200fd544677d08233b70171100d25`. R6 is separately authorized and not
accepted by this record. Phase 1 is not yet released or merged; actual production
installation, Wayland/X11 package QA and ebuild work remain separate gates.

## Baseline and provenance

- Branch: `task/joetoo-kwin-step1.9-runtime-integration`.
- Original baseline: `fd6b0e093870452f9c2f98bd7835e8b7c0b42131` (PR #39).
- Inventory investigation: [R1/R2 evidence](step1.9-R1-R2-runtime-inventory-evidence-2026-12-04.md).
  All 169 then-tracked non-archive files classified; 53 curated MANIFEST entries
  resolve, all 21 private runtime files included. 116 deliberately excluded,
  including all 65 test and 19 development-tool files. Local census had no
  nonignored untracked files or symlinks and 80 ignored Python bytecode files.
- R1–R5 implementation: v2 generator, complete-source preflight and 22-path
  application; v1 stopped on a nonunique documentation anchor without applying.
  One additional test-only fix normalized shell continuation in a historical
  registry installer assertion. Final checkpoint: 23 files, +833 / -229.
- The signed commit was pushed by the maintainer; remote signature verified.
  Operator reported clean working tree and whitespace checks.
- Exact checkpoint SHA256s reported by maintainer:

```text
041b79ddd634771faee479af8591ce1cc69434d4f2afe065ee5bb2a367f422bf  joetoo-kwin
28ef0a0c7ae8c80699bde77cf248f22a981c9baefba7ed0218bf4c6732ddf7a1  libexec/joetoo-kwind
f3bbd4d6da99e9611f2e71e7866e3cbaffca602cc3f337536357bde09331fd6f  libexec/joetoo_kwin_readonly.py
c7ec5b83877cbefe3a38dc4c1ceeaa1d45da431ba64cf8852a5140fa0215e0c8  libexec/joetoo_kwin_persistence.py
```

## Static and regression verification

Operator ran `validate_scripts` 1.0.22 with `-lC` on CLI, POC installer,
OpenRC user service, global conf.d and build-info Python helper. All five
reported `Ok`; build-info Pylint 10.00/10. The first complete Python run had
one historical assertion failure in `test_step1_4b_broker.py` (multiline
installer inventory). Maintainer changed the assertion to normalize `\\\n`,
without changing runtime code. Focused broker tests: 17 in 0.057 s, OK.

```text
Ran 1162 tests in 171.859s
OK
```

JavaScript: 180 tests, 180 pass, 0 fail, 0 cancelled, 0 skipped, 0 todo.
Git whitespace checks passed. No native C++/JS implementation change or repeat
native build required for R1–R5. The earlier B1–B4 native build/ABI evidence is
retained separately, not duplicated as a new build result.

## Native R5 verification

Operator ran the explicit installed `$HOME/.local/bin/joetoo-kwin` from HOME,
not the checkout. Test directory: `~/scratch/joetoo-kwin-R5.M3afv6wK`.
The interactive umask was restored to `0022`; subsequent isolated private-state
creation did not alter it. Development build-info absent warnings were expected;
the earlier B3 live provenance check is distinct from this POC exercise.

| ID | Result | Observable result |
| --- | --- | --- |
| R5.1 | PASS | Stop/update/start; 25 files installed, three superseded components archived, allowlist already correct |
| R5.2 | PASS | Installer --check 25 current; all 21 libexec files source/installed byte-identical |
| R5.3 | PASS | Installed help, dry run, status/list/detail; six preexisting registrations recovered on restart |
| R5.4 | PASS | Desktop-4 conflict correctly refused, then two-window configured launch after operator closed old desktop-4 windows |
| R5.5 | PASS | Independent Dolphin over on desktop 5, one registration |
| R5.6a | PASS | Clean three-window snapshot after removing old fourth registration |
| R5.7a | PASS | Individual verified native-X11 close, retired ID reports UNKNOWN |
| R5.7b | PASS | Verified close of both remaining test windows; zero reservations |
| R5.6b | PASS | Three newly launched registrations and UUIDs; same recipes/slots |
| R5.8 | PASS | Explicit geometry, right-side planner move and desktop-only move; control terminal remains unmanaged |
| R5.6c | PASS | Explicit-config -S save, separately isolated state, exit 0 |
| R5.9a | PASS | SFTP launch/placement and actual remote directory listing, KIO-FUSE visible |
| R5.9b | PASS | SSH Konsole launch/placement and actual authenticated remote shell |
| R5.9c | PASS (placement/connection) | RDP viewer placed and remote Ubuntu login screen visible; logged-in graphical desktop not independently established |
| R5.10a | PASS | Complete six-window heterogeneous recipe snapshot v2 |
| R5.10b | PASS | Saved snapshot dry run reproduces six recipes, desktops 4–8 and geometry |

The first R5.4 attempt correctly reported `managed desktop/slot conflict [win-077]`;
no new managed record appeared until the preexisting slots were freed. The
successful configured launch registered `win-082` (Konsole/btop panel) and
`win-083` (Dolphin local /tmp under). Independent `-L` registered `win-084`
(Dolphin over). The preexisting `win-064` on desktop 3 remained at that point.

The first explicit-config snapshot attempt produced no file; its exit status
was not captured, and the subsequent direct D-Bus diagnostic was truncated.
After verified retirement of `win-064`, plain `-S` succeeded. The exact first
failure cause cannot be reconstructed: the record could have been incompatible
or ineligible, but file-selected recipe membership is not required. The later
explicit-config save also succeeded with an independently launched third recipe
not in `test.conf`. No production defect established; R6 intentionally replaces
that less useful `-f` interface with a retention-depth operand.

### Snapshot/close/restore excerpts

```text
Snapshot save exit status: 0
state-retry.4y1Q6r13/joetoo-kwin/last-session.conf
  -> snapshot-20261204T144728.785084601Z-0ec8a94a586525b60163868fae5e3554.conf
Directory: 0700; snapshot: 0600; 3302 bytes; umask 0022
```

All successful closes reported `reason: verified`, `registration_retained:
false`, `reservations_retained: false`, target `retired: true`, backend `x11`.
After individual `win-084` retirement, `-i` returned UNKNOWN. Bulk sweep retired
`win-082` and `win-083`:

```text
Managed windows: 0 (present=0, missing=0, uncertain=0)
No managed windows (no retained managed reservations).
```

Restore completed 3/3, with new identities `win-085`, `win-086`, `win-087`.
Unmanaged-obscuration warnings were advisory; actual placement/stacking completed.
The numeric move to desktop 5 `(100,100) 1000x700`, layout move to desktop 4
right-side region, and return to desktop 1 all succeeded (screenshots and
operator output). Final registry stayed at three restored records.

The later explicit-config save was isolated in `state-explicit.SBsFV8L9`, with
exit status 0, 3302 bytes, relative last-good link, directory mode 0700, file
mode 0600, umask 0022. Existing ordinary account snapshot history was not used.

### Final mixed arrangement

The remote SFTP launch emitted KIO worker diagnostics (`Socket not connected`,
`QLocalSocket::PeerClosedError`, worker terminates). Local launch completed;
the screenshot showed the remote root directory and KIO-FUSE mount path.
This was nonfatal for the observed result, not proof that all worker failures
are harmless. SSH screenshot showed an authenticated `joe@nuthuvia` shell;
RDP showed a remote Ubuntu login screen, not a completed graphical user login.

| Managed ID | Desktop/slot | Original recipe | UUID |
| --- | --- | --- | --- |
| win-085 | 4/1 | `4\|konsole\|local\|btop\|panel` | e3e99a27-fd03-4e91-b378-c6df3d5b7cd5 |
| win-086 | 4/2 | `4\|dolphin\|local\|/tmp\|under` | 49ade646-332c-4288-ba2b-e41cf17c973d |
| win-087 | 5/1 | `5\|dolphin\|local\|/tmp\|over` | 33feb429-1bd9-4b10-bf7d-52cc07f5dbae |
| win-088 | 6/1 | `6\|dolphin\|sftp\|sftp://joe@nuthuvia/\|over` | 72946361-d1c2-46ea-9bfe-df08eefc9dd4 |
| win-089 | 7/1 | `7\|konsole\|ssh\|nuthuvia\|over` | 9cb9c734-0fd7-4e25-a393-4917827f0d0c |
| win-090 | 8/1 | `8\|sdl-freerdp\|rdp\|rdp://joe@opi6plus01.brendler:3389\|over` | 6e6beef1-df43-4252-bec8-c13411f91c5b |

At the mixed save: six present/succeeded records, 15 successful requests,
no pending/running/failed/timeout/ambiguous requests, synchronized observation
revision 237, recovery ready. The operator retained all six windows for R6.

```text
state-mixed.EtTKpn1w/joetoo-kwin/last-session.conf
  -> snapshot-20261204T152744.611940362Z-710b5b4a732ae7a06f28a9c630a27a87.conf
Directory: 0700; snapshot: 0600; 3763 bytes; protocol 2; umask 0022
DRY RUN: [6] windows; planner launches no applications
Execution desktop groups: [4 5 6 7 8]; preserve entry order within each group
```

Saved policy included screen 1920x1080, terminal width 90%, panel frame
38,21 1728x993; other frames 19,10 1881x1015; RDP initial/client and remote
1024x768; strict certificate policy, NLA, auto backend; SFTP advisory disabled
(`SFTP_ADVISORY_ENABLED=0`) while local capability preflight succeeded. All six
recipes and original effective policy were present in the generated configuration.
The standalone installed planner returned the same six planned windows. No second
heterogeneous close/restore was necessary; the three-window round trip already
exercised those contracts. A live VNC launch and Wayland POC rerun were not part
of this bounded increment; prior accepted native evidence and automated tests
remain relevant, and packaged-path Wayland/X11 smoke QA remains Phase 2.

## Handoff to R6

Maintainer authorized `-S [HISTORY_DEPTH]` with existing configured defaults,
removal of `-f` for `-S`, unconditional original recipe display in `-i`, and
an informational-verbosity second line for `-l`. Preserve internal slot query,
identity/ownership checks, snapshot format, privacy of effective settings and
native implementation. Actual lint and full regressions plus installed tests,
personal source review and final architecture/user/config documentation and
administrative closure remain to be done. Do not claim R6 acceptance from
this R1–R5 evidence. Original production-source audit stays closed.
