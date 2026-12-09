# Step 1.9 P6 — 0.1.1 installed qualification and corrective-development checkpoint

Date: 2026-12-07 EST. Status: **P6 remains active; 0.1.1 is not accepted for
fleet deployment.** P1–P5 and the merged Phase 1 audit remain accepted.
This record supersedes the release-next dispatch in the earlier [corrective
source acceptance evidence](step1.9-P6-corrective-source-acceptance-evidence-2026-12-07.md),
not its historical test results. The active [HANDOFF](HANDOFF.md) controls
next actions. The maintainer supplied all native execution evidence; no cloud
agent performed service administration or production builds. Selected outputs
below omit unnecessary host/network/session details and private file contents.

## Release custody and engineering baseline

| Item | Observed maintainer result |
| --- | --- |
| joetoo-ai accepted A/B source | `7fb1257bf5b10c8815bbfe3ad578eddd0bea759e`; 24 focused reset tests and 1,408 headless regressions passed at that baseline |
| Prior administrative checkpoint | `a38cb0c0550550c0c2740799cdd2cc7d9a8efed5`, signed commit requested and successfully pushed |
| Source staging 0.1.1 | plan 108, apply 268, verify 108, release-check 112; zero failures (596 total); 53 curated entries |
| Upstream release | `faf8e4f1`, `joetoo-kwin-0.1.1.tbz2`, 356,545 bytes; published |
| Previous source archive | 0.1.0 restored and published at `9c9d1032`; 351,349 bytes |
| Overlay | `bf7037fc`, signed-off/signed pkgdev commit requested and published; 0.1.1 ebuild, Manifest and md5-cache |
| Overlay QA | pkgcheck and pkgdev scans: PythonCompatUpdate for python3_15 only, both versions; no other finding reported |
| Installed production | Both gmki91 X11 and q552u01 Wayland: source emerge 0.1.1 completed, `/usr/bin/joetoo-kwin`, automatic SDK selection 6.7.6 |
| Local package policy | gmki91 excludes joetoo-kwin from binpkg use and generation; retain per-host native SDK rebuild policy |
| Current engineering baseline | [`542100f353d33ad8c3b89de1fe028c9bccaf4787`](https://github.com/JosephBrendler/joetoo-ai/commit/542100f353d33ad8c3b89de1fe028c9bccaf4787), maintainer signed-off/signed commit and push reported; only `tools/regression_test` (now 100755) and new `tools/dbus_tools` (100755) changed |

The published engineering commit identity and its two changed paths were
retrieved from GitHub. Release commits, build/scan results and sizes above
are from maintainer transcripts, not independently repeated builds or
signature checks. The earlier 0.1.0 source removal by `tarup` was corrected
by the maintainer without touching unrelated work. `tarup-001` is recorded
in an uncommitted joetoolkit BUG_tracker for separate maintenance: keep the
current and previous source builds when upgrading from one existing tarball.
Do not fold that repair into joetoo-kwin P6.

## Installed native results

A = independent native pass of the build-info remediation: gmki91 reports
MATCH; q552u01 reports WARN for protected `/proc/PID/exe` but starts and
operates without weakening permissions. Reboot on q552u01 did not eliminate
the warning; this is not evidence of stale KWin or a reason to weaken the
kernel. C is a separate confirmed startup defect. D is a confirmed version
reporting defect. Neither C nor D has been corrected or accepted.

| Qualification | gmki91 X11 | q552u01 Wayland |
| --- | --- | --- |
| Source emerge / fresh boot | PASS | PASS |
| Correction A native checker | MATCH | WARN, operation permitted |
| Production service auto-activates native effect | FAIL | FAIL |
| Explicit effect load / same D-Bus owner as KWin | PASS | PASS |
| Five-window configured launch and stacking | 5/5 | 5/5 |
| All six supported application/mode combinations, multi-desktop plan | 9/9 | 9/9 |
| eselect configuration selection, dry run | PASS | PASS |
| Managed `-d`, `-x` with native effect loaded | PASS | PASS (including XWayland VNC) |
| Manual-close retirement with effect loaded | PASS | PASS |
| Same-compositor broker stop/start reconciliation | PASS | PASS; initial RegistryStatus transient failure |
| `-S`, explicit snapshot launch, dedicated `-r` | PASS | PASS |
| Individual `-L` | PASS incl. RDP under/slot reuse | PASS SSH |
| `-m` | left/right, desktop and explicit geometry (unmanaged control terminal) PASS | left PASS; other forms not explicitly tested |
| Viewer resource lifecycle | VNC full cleanup PASS; RDP processes/registrations PASS, retained directories intentional | partial process evidence; full cleanup not completed |
| `-z` current compositor refusal | PASS with unchanged checksums and rc 2 | PASS refusal; no runtime-byte check in that test |
| `-z` confirmed historical checkpoint | FAIL safely (see below) | not exercised |
| Package-specific BUILD | FAIL (1.0.26) | FAIL (1.0.20) |

Functional passes are conditional on manual native-effect activation where
required. Window placement is not remote authentication. Visual review
corroborated multi-desktop geometry, VNC shared session, SFTP remote listing,
RDP login screen and recalculated panel geometry on snapshot restore.
q552u01 final baseline: 13/13 present, 17 successful requests since broker
restart, zero pending/running/failure/timeout/ambiguity, synchronized, ready.
One managed VNC worker/viewer and one RDP worker/viewer remained active;
separate VNC process ownership was not established. Do not claim exhaustive
Wayland viewer cleanup or positive reset acceptance.

## Correction B — native reset evidence and failure

The historical checkpoint was preserved from a valid three-record X11
arrangement (IDs win-006, win-007, win-020, slots 1, 2, 4), after stopping
OpenRC and confirming loss of broker bus ownership. It is protocol 1,
7,336 bytes, mode 0600, next_id 21. The genuine old compositor ended on
reboot (old PID 8789, new PID 8668; boot identity changed). The exact file
was copied back into an otherwise absent runtime checkpoint with the broker
stopped, not edited or fabricated; the old durable snapshots and selected
configuration were verified unchanged. After starting the new broker and
manually loading the native effect, B5 established the intended fence:

```text
Managed windows: 3 (present=0, missing=3, uncertain=0)
Launch requests: 0 (pending=0, running=0, succeeded=0, failed=0, timeout=0, ambiguous=0)
Observation: synchronized; observed=4; revision=11
Placement transaction: IDLE
Recovery: different_compositor_session
PASS: checkpoint unchanged
```

C1 recorded identical checkpoint bytes, ten existing archive entries, broker
owner `:1.119`, all idle flags and zero pending/running requests. C2 was
intended as a decline but the maintainer actually entered RESET. The prompt
was reached; the confirmed operation failed before the service was stopped:

```text
Type RESET to proceed: RESET
joetoo-kwin -z: reset evidence changed; checkpoint preserved; inspect service status and checkpoint archive.
Reset exit status: 2
```

C3 verified exact checkpoint bytes, unchanged broker owner and archive
inventory, both snapshot checksums, last-session target and selected config.
Its literal "declined reset" PASS label is misleading: this was preservation
on a failed confirmed reset, not a declined-confirmation test. The recovery
classification changed even though the observation revision remained 11:

| Property | C1 before | C3/C7A after |
| --- | --- | --- |
| Recovery | different_compositor_session | awaiting_authenticated_inventory |
| Present / missing / uncertain | 0 / 3 / 0 | 0 / 0 / 3 |
| Observation synchronized / revision | true / 11 | true / 11 |
| Managed count | 3 | 3 |
| Broker owner | :1.119 | :1.119 |
| Checkpoint, archive, snapshots and selection | baseline | preserved |

C4 immediately refused before prompting:

```text
joetoo-kwin -z: broker does not confirm an idle obsolete checkpoint; inspect service status and checkpoint archive.
Reset exit status: 2
```

C7A reconfirmed service started, native effect loaded, current native and KWin
D-Bus ownership equal, unchanged old checkpoint and three uncertain records.
C7B located `different_compositor_session` and
`awaiting_authenticated_inventory` assignments and reset gates in
`libexec/joetoo_kwin_recovery.py`. Source inspection at the prior accepted
baseline shows `reset_checkpoint_data()` independently verifies the old
compositor is gone, then `reset_checkpoint()` unnecessarily requires the
live broker to report a specific classification both before and after the
prompt (lines 1869–1883). The state assignment in the revision-gap handling
path (around 1337) is a plausible cause of the observed transition, but it
has **not** been established as the actual triggering path. Investigate only
as independently necessary; do not make reset depend on that investigation.

The failure was non-destructive, but the positive reset function did not
work. Decline, archive publication, restart readiness and post-reset launch
remain unqualified in this native test. Original current-session refusal
passed (rc 2, 12 present and revision 332 unchanged). The 24 headless reset
passes did not establish native positive operation.

Reusable private fixture, retained by the maintainer outside Git:
`~/joetoo-kwin-reset-test-gmki91/managed-windows.json`.
SHA-256 `baad30045397043101384d99ce8bf5cb916d8119b6ac810d493ee39202aab765`.
Keep the preserved bytes and existing evidence; no additional reboot is
needed just to test another reset implementation. A stopped broker and an
absent active checkpoint are prerequisites to installing a historical test
fixture; never overwrite live state. At latest report, the broker on gmki91
is still fenced and the obsolete checkpoint remains present. Do not remove
it as part of this documentation checkpoint.

## Correction C — native effect startup ownership

Fresh graphical sessions on both hosts independently reproduced the failure.
The effect was discoverable but unloaded; `org.joetoo.KWinCloseNative` had
no owner. `-o` still succeeded, but `-d` rejected and `-S` refused. Explicit
`qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect joetoo_managed_close`
returned true; the native adapter and KWin then had the same D-Bus owner.
Without restarting the broker, `-d`, `-S` and `-x` worked. X11 MATCH and
Wayland WARN showed the same dependency, so C is not Correction A.

The earlier gmki91 success was not an independent production-startup test:
prior development effect loading in the still-running compositor plausibly
masked the omission. Reboot proved the omission independently. The maintainer
approved making the production OpenRC service startup responsible for native
effect availability. Reuse existing effect activation mechanisms; verify
actual loaded state and authenticated owner, tolerate already-loaded effect,
and fail/report clearly if activation fails. Do not unload a working effect
on ordinary broker restart or close unrelated windows. Investigate the
immediate post-start RegistryStatus failure as a bounded readiness issue;
avoid redesign of the resident/native adapter.

## Correction D — package BUILD reporting

The CLI at current source line 26 sources `/etc/joetoolkit/BUILD` with
fallback 0.0.1. Installed 0.1.1 therefore reports toolkit version 1.0.26 or
1.0.20, not its own package version. The maintainer requires a package-owned
BUILD file populated from ebuild PVR during installation (image staging),
with the CLI sourcing the agreed package path and development fallback
handled deliberately. Exact path/install method to be confirmed in the
implementation/packaging review; do not guess it or write a bare `${D}/BUILD`
at the filesystem root. Keep KWin SDK build-info separate from package BUILD.
Review other joetoo-kwin entry points for the same mistake. Protected ebuild
changes are maintainer-only; agent may draft advisory instructions.

## Correction E — RDP mission retention

Observed gmki91 three independent completed RDP transactions: a sweep, a
managed close and a manual titlebar close. All three mission directories
remained under `/run/user/1000/` with `ack`, `handoff`, `job`, `status`,
`worker.stderr`, `worker_exited`; each used 24 KiB (72 KiB total). A fourth
RDP launch subsequently reused the released slot with a new managed ID.
The former VNC worker, SSH tunnel and viewer PIDs 73729/73742/73745 were
all absent on direct check and its runtime directory was removed; unrelated
RDP viewer remained alive when another was closed. This is not an RDP
process leak. Current frontend intentionally retains the mission directory
for inspection. Retention is volatile but can accumulate in long sessions.

Maintainer proposes/requests E for corrective development: clean successful,
fully resolved missions when worker/viewer and handoff no longer need them;
keep failure/uncertainty diagnostics only temporarily and with a bounded
policy. No automatic durable archival of successful missions. Preserve
ownership, acknowledgment, identity, registration and cleanup fences; never
remove active or unresolved evidence merely because the frontend exits.
Inspect the worker/frontend lifecycle and existing VNC precedent before
editing. Exact retention bounds and implementation remain to be determined
with the maintainer; keep E narrowly scoped and do not expand to unrelated
archive cleanup.

## Approved B2 redo — original zap is the design reference

The maintainer supplied the original `~/scratch/zap` Bash script. Its core
sequence is stop the OpenRC user service, validate/archive the checkpoint,
restart the service, and poll `RegistryStatus` until `.recovery == "ready"`
and `.observation.synchronized == true`, every 50 ms for at most 200 polls
(nominal 10 seconds of polling sleep; reported usual readiness about 150 ms).
Original script accepts protocol 1, a records array and zero records before
`mv` to a private `checkpoint-archive/` directory. B2 retains the existing
approved ability to archive **nonempty obsolete** checkpoints; an empty-only
predicate would regress that requirement. An old checkpoint has forensic
interest, not a supported source of restore recipes. `-r` uses the durable
last-good snapshot independently. Reference body from the maintainer's supplied script (historical reference,
not a runnable candidate; the original also sources the header, changes to
the project directory and restores the working directory):

```bash
checkpoint="$XDG_RUNTIME_DIR/joetoo-kwin/managed-windows.json"
archive_dir="$HOME/.local/state/joetoo-kwin/checkpoint-archive"

bus=org.joetoo.KWinBridge
path=/org/joetoo/KWinBridge

sleep_wait=50     # milliseconds
max_attempts=200  # 10 seconds

declare -a query=()

# Stop the broker before moving its checkpoint.
rc-service -U joetoo-kwind stop

# Move ONLY a valid, empty checkpoint from the prior compositor session.

j_msg "-${notice}" -p "zapping registry"

if [[ -f $checkpoint ]] &&
   jq -e '.protocol == 1 and
          (.records | type == "array") and
          (.records | length == 0)' "$checkpoint" >/dev/null; then

    mkdir -p -m 700 "$archive_dir"
    mv -v -- "$checkpoint" "$archive_dir/managed-windows-$(date +%Y%m%d-%H%M%S).json" | sed 's|^|    |'
else
    j_msg "-${err}" -p 'STOP: checkpoint is absent, invalid or nonempty; preserve it'
fi

# Restart the broker.
rc-service -U joetoo-kwind start || die "failed to restart joetoo-kwind service"

# Wait for the broker to become fully operational after restarting.
# Check every $sleep_wait ms, for up to $((max_attempts * sleep_wait)) seconds.
# Require both recovery readiness and synchronized KWin inventory.
READY=$FALSE
query=(jq -e )
query+=( '.recovery == "ready" and .observation.synchronized == true' )
for (( attempt=1; attempt<="$max_attempts"; attempt++ )); do

    if status=$(qdbus6 $bus $path $bus.RegistryStatus 2>/dev/null) &&
       "${query[@]}" <<< "$status" >/dev/null 2>&1; then

        READY=$TRUE
        break
    fi

    milli_sleep "$sleep_wait"
done

if [[ $READY ]]; then
    msg="Broker ready on check [$attempt/$max_attempts]"
    msg+=" after $(( sleep_wait * ( attempt - 1) )) ms of polling sleep"
    j_msg "-${notice}" -p "$msg"
    ./joetoo-kwin -s | sed 's|^|    |'
else
    j_msg "-${err}" -p "ERROR: Broker not ready after $(( sleep_wait * max_attempts )) milliseconds"
    ./joetoo-kwin -s | sed 's|^|    |'
    exit 1
fi
# End of commands
```

The original is a design reference, not a mechanically copied implementation.
Check actual stop/archival return statuses, safe naming, nonempty obsolete
eligibility, package-installed paths, pseudo-boolean semantics and bounded
D-Bus calls. Do not copy incidental development working-directory changes.

The maintainer approved simplification, not another parallel administrative
framework. Prefer a readable Bash function in `joetoo-kwin`, dispatched in
the ordinary operation case; remove superseded standalone Python reset
orchestration and obsolete tests only after checking callers. Reuse Python
validation narrowly if needed to avoid duplicated schema/identity logic.
Do not make pre-reset broker availability, recovery classification, revision,
record count agreement or an idle RegistryStatus an authorization dependency.
The current compositor and obsolete file, not a broken broker's self-report,
are the basis for validation. Retain the already agreed protections: ordinary
user, validated obsolete checkpoint, reject current/live historical compositor,
operator confirmation before mutation, verified service stop, safe private
unique byte-verified archive before removing the active file, unchanged file
revalidation, and bounded post-start empty/synchronized/ready check. No window
closure, force-clear, snapshot/configuration changes, or concurrent service
administration. Handle absent/invalid/current checkpoint, archive/stop failure
and restart failure clearly; preserve original or verified archive as applicable.

Use the existing `script_header_joetoo` functions and AAR style, especially
`confirm_continue_or_exit()` rather than inventing a literal RESET prompt.
The inspected header implementation at lines 4356–4372 returns/exits 1 on
negative confirmation in script context; test this actual contract, not the
old Python decline rc 0. No full checkpoint display is required. If a brief
configuration display proves useful, assign data to variables and use
`display_vars` with `get_longest`/`show_config` conventions and typed dot
notation (`bool.FLAGGED`, `rlv.pathname`); no new formatter or full JSON dump.
Reuse `milli_sleep`; use named configurable timing defaults in keeping with
root AGENTS and existing service/CLI configuration policy. Bound each status
call as well as polling; distinguish polling sleep from total elapsed time.

### QA/QC requirements for the redo

- Review the complete dispatch and adjacent code, including CLI help, docs,
  operation parsing, applicable verbosity/build-info checks, comments and
  existing call sites. The maintainer explicitly rejected the single long
  conditional at CLI line 1324 (`if [[ $cli_operation != -S && ... != move ]];
  then apply_cli_verbosity || exit $?; fi`). Replace with readable multi-line
  control flow or a clear case, preserving behavior for all other operations.
- Use the current source-maintainability, script_header_joetoo, CLI, AAR,
  pseudo-boolean and patch-delivery skills. Preserve existing comments unless
  a documented correction is approved; add meaningful function metadata and
  block-level comments. Perform actual ShellCheck/validate_scripts checks,
  syntax, focused tests, contextual Python lint if modified, and full direct
  Python/JS regressions; do not mistake an ingested filename for real lint.
- Exercise no/invalid/current/live-old checkpoint, decline without mutation,
  valid obsolete empty/nonempty, stopped/unavailable broker, obsolete broker
  state changing between reads, archive collision/failure, service-stop and
  restart failure, readiness timeout and normal success. Use simple generated
  fixtures/mocks for unit tests; use the existing genuine historical fixture
  for a short installed native confirmation rather than repeated reboot cycles.
- Verify actual normal dispatcher routing (not merely a Python helper test),
  byte-exact archive, unchanged durable snapshots/configs, new empty ready
  broker, no unexpected window closure and subsequent launch/restore. Negative
  current-checkpoint and decline tests must remain non-destructive. Review
  complete changed files with the maintainer before source acceptance.

## Remaining observations and next disposition

Unmanaged-window warnings following successful sweep occurred on both hosts
but did not block placement; identify the observed window before declaring a
bug. Inventory DESKTOP currently presents intended allocation, not necessarily
observed desktop. One yorsqui window was found on a different desktop; the
cause of the move is unknown, manual close retired its record. Do not reopen
layout policy or add a Correction F without a controlled reproduction and
approval. No V2 redesign, KWin 6.8 qualification, broad audit reopening or
kernel/security relaxation is in scope.

Next: maintainer reviews/signs/publishes this documentation checkpoint;
correct B2/C/D/E in joetoo-ai on the active branch (D packaging integration
advisory only), with staged review and focused/full QA as warranted. Then
maintainer transfers curated sources, publishes 0.1.2 tarball and ebuild,
retaining 0.1.1, emerges from source and qualifies installed corrections on
fresh native X11 and Wayland sessions without POC tooling. Final acceptance,
Phase 2 closure, task archival and PR/merge remain reserved for the maintainer.
