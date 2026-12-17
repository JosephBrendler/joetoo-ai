# joetoo-kwin development and diagnostic tools

The 0.1.4 maintenance workflow uses the installed OpenRC **user** service and
installed native KWin build records/effect. It selects explicit source or
packaged paths instead of installing another copy of the package into HOME.
All native operations are maintainer-operated, in the ordinary graphical user
session, with no concurrent joetoo-kwin commands, direct D-Bus mutations,
service administration, source edits or package updates. None of these
commands starts applications, stops KWin or force-cleans managed windows.

## Prerequisites for native development

First install a compatible joetoo-kwin package through Portage (`emerge`),
then complete the per-account configuration described by the installed
`/usr/share/joetoo-kwin/README_user_configuration` and the
[user manual](../docs/joetoo-kwin_user_manual.md). Verify normal production
operation before selecting the development checkout. Additional source
qualification tools and dependencies must be available as needed.

Both runtimes share the installed OpenRC user service, global service
configuration, native KWin components and account environment allowlist.
The allowlist in `${XDG_CONFIG_HOME:-$HOME/.config}/rc/rc.conf` is configured
by the user, following the package instructions; preserve existing names and
other settings. The runtime selector changes only its service override block
in `${XDG_CONFIG_HOME:-$HOME/.config}/rc/conf.d/joetoo-kwind`, not `rc.conf`.
It requires the installed service and global loader to match the reviewed
checkout contract; divergent versions need manual integration review.
Offline source editing and independent unit tests need not use a live service.

## Inventory and disposition

| Tool | Purpose / disposition |
| --- | --- |
| `joetoo-kwind-select-runtime` | New account-local runtime selection, read-only status/preview, bounded restart implementation |
| `restart_joetoo-kwind` | New explicit development/production restart wrapper; full regression before stop |
| `regression_test` | Retained and corrected: complete Python/JS regression, source-relative cwd, actual exit status |
| `joetoo-kwin-stage-upstream` | Retained: curated source staging, parity, release checks; not an installation tool |
| `joetoo-kwin-cppcheck`, `eslint-kwin.config.mjs` | Retained: development lint configuration/checks |
| `dbus_tools` | Retained: read-only command-reference candidate for optional installed diagnostics |
| `readable_archive_inventory.py` | Read-only human-readable transition archive inventory; latest transition by default |
| Historical RDP identity and observation tools | Archived together with dedicated tests in [RDP identity experiments](../archive/rdp-identity-experiments/README.md) |
| Historical SDL registration/placement tools | Archived in [SDL experiments](../archive/sdl-registration-placement-experiments/README.md); current production lifecycle/placement tests call the runtime directly |
| Old POC installer/restart, early correlation probe and POC override template | Archived in [pre-0.1.4 maintenance tools](../archive/maintenance-pre-0.1.4/README.md), now including retired installer and correlation-probe tests |

The former standalone OpenRC environment configuration helper is now
[archived](../archive/maintenance-pre-0.1.4/README.md): package instructions
provide the account setup procedure, and neither active runtime selects
or changes the allowlist automatically. Its five helper-specific tests are
retired; the independent packaged template test remains active.

The active regression wrapper discovers only tests in `tests/`. Historical
tools and tests are not active qualification requirements or supported native
commands. Retain tests because they qualify current product or maintenance
contracts, not because a superseded tool once had tests. See the
[retirement evidence](../archive/task_v1_0.1.4/maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md)
for the precise disposition and baseline qualification limits.

## Runtime selection and restart

Run from the project checkout. These read-only previews do not stop/start
OpenRC, unload scripts or write account configuration. The service's trusted
shell configuration is evaluated to reproduce its existing load order; any
operator-authored side effects in sourced configuration are not sandboxed.
The selected runtime inventory must be complete; the installed global loader
and service script must agree byte-for-byte with the reviewed checkout
contract. Custom or divergent service scripts require manual review, not
an automatic overwrite.

```bash
./tools/joetoo-kwind-select-runtime --status
./tools/joetoo-kwind-select-runtime --check development
./tools/joetoo-kwind-select-runtime --check production
# End of commands

```

`--development` or `--production` writes an explicit account selection only
when both OpenRC and the session bus establish that the broker is stopped.
It does not start the broker. The trailing selector-owned shell block sets
only `JOETOO_KWIND_EXEC` and `JOETOO_KWIND_RESIDENT_JS`. Other account policy
bytes remain intact (apart from a missing final newline needed for the block).
The selector writes its account override as an account-owned regular file with
mode `0600`, regardless of the previous override or restoration backup mode.
Read-only checks do not change the active file or its permissions. The preview
reports the proposed mode; publication verifies exact bytes, owner and mode
before removing any legacy shadow. Recovery records retain the original mode
for a reviewed rollback, not as the selected configuration policy.
Malformed/edited blocks are refused. The script name and correlation interval
are checked through the existing loader. Production selection uses explicit
package paths, not whatever arbitrary binary happens to be first on PATH.
Use `./joetoo-kwin` (or its absolute checkout path) with development and
`/usr/bin/joetoo-kwin` with production; selection does not change PATH, aliases
or the invoking shell's command cache. `-V` still reports installed BUILD.

For a normally running broker, the replacement wrapper is the complete
switch/restart workflow. It requires a selected mode, runs full source Python
and JS regression first, then holds the existing configured-launch flock,
checks owner/UID/PID/script path and resident environment, verifies quiescent
synchronized recovery, and captures exact managed IDs, UUIDs and intended
associations before stopping the service. The lock prevents concurrent
configured launches; it does not exclude all possible direct D-Bus clients.
The operator must keep the session otherwise quiescent. Do not edit the source
or install packages during this operation.

```bash
./tools/restart_joetoo-kwind development
# End of commands

```

The broker and selected on-disk runtime hashes are checked before/after.
KWin does not expose the actual loaded JavaScript bytes: reuse establishes
configured-file parity and preservation of the observed resident generation,
not a loaded-code hash. An explicit `--replace-resident` request is accepted
only when the managed registry is empty; otherwise refuse rather than
invalidate existing identities. A differing loaded resident is refused even
for an ordinary restart unless the operator explicitly requests replacement
with an empty registry. No automatic effect load/unload is done by the tool;
the installed OpenRC service retains its existing effect startup policy.
Post-start success requires a new broker owner, same compositor, recovery
ready, synchronized inventory, exact associations, resident source unchanged
when reused, and the native-effect owner matching KWin. Individual service and
D-Bus calls have finite budgets; the readiness deadline can be exceeded by one
in-flight query batch. Failure does not authorize forced cleanup or reset.

## One-time migration of the old user-local POC

The normal selector refuses active CLI/service shadows and legacy broker
selection. First use the status and preview; explicitly identify the full
Git commit from which the actual POC copies were installed (an ancestor of
HEAD). Supply either a positively identified prior account override backup
and its full SHA256, or `--no-prior-account` **only if there was no prior
account override**. The tool checks every present allowlisted POC file
against the exact committed bytes, owner and expected mode, including the
current legacy override. Missing optional copies are not manufactured;
modified, linked or unknown copies require manual reconciliation. It never
moves arbitrary other files or touches the existing `rc.conf` allowlist.

The same migration arguments are accepted by `--check MODE`, the stopped
selection modes and `restart_joetoo-kwind MODE`. For example, substitute the
known actual legacy commit and backup (do not invent them):

```bash
./tools/joetoo-kwind-select-runtime --check development \
    --legacy-from "$legacy_commit" \
    --restore-account "$prior_account_backup" \
    --restore-sha256 "$prior_account_sha256"
# End of commands

```

A reviewed live transition uses the restart wrapper with the same migration
arguments. It copies and verifies all recognized old files in a fresh private
`${XDG_STATE_HOME:-$HOME/.local/state}/joetoo-kwin/runtime-transitions/transition-*`
directory, records original paths/modes/SHA256s, prior/selected account state,
selected hashes and before/after identities. Only the old CLI and user-local
init-script shadows are removed after proving the broker stopped and verifying
backups. The prior account policy is restored as the base for the explicit
selector block. The old `~/.local/libexec` and resident payloads are deliberately
retained in place as non-shadowing files: existing remote workers might still
need them. Their later removal requires a separate evidence-based review of
live users; there is no broad prune command. Use `hash -r` in the invoking shell
after the verified transition if it had cached the legacy CLI pathname.

On any failure stop and inspect the printed private evidence directory. If
a service stop has already succeeded, the service might remain stopped or a
start might have partially succeeded. Do not blindly retry, zap, reset or
unload a resident. The `inputs.json` entries identify the exact preserved
payload and original mode; restore only reviewed account/shadow files if
needed, after proving the broker stopped and comparing their current bytes
and backups. Do not overwrite a newer user edit or change an active client.
No automatic rollback of a partially completed native transition is claimed.

## Readable transition archive inventory

With no argument, the helper reads `inputs.json` in the most recently modified
non-symlink `transition-*` directory under
`${XDG_STATE_HOME:-$HOME/.local/state}/joetoo-kwin/runtime-transitions/`.
Equal directory modification times are resolved by directory name. To inspect
an older transition, supply its directory or its `inputs.json` pathname.
The selected manifest pathname is reported to stderr; stdout retains the
original three columns: backup name, original octal mode, original pathname.
An unreadable or invalid manifest fails with a nonzero status; an incomplete
newest transition does not silently fall back to an older one. This utility
lists the manifest, not the integrity or completion of a transition; it never
modifies the archive or running runtime. It is development-only, not shipped.

```bash
python3 ./tools/readable_archive_inventory.py
# or inspect a specific existing transition directory or inputs.json
python3 ./tools/readable_archive_inventory.py "$transition_dir"
# End of commands

```

## Optional installed D-Bus reference

`dbus_tools` only prints assignments and example queries; executing it does
not run those queries. Its abbreviations must be copied into the invoking
shell. It intentionally does not print script/effect loading commands as
routine advice. Introspection exposes available methods; direct mutation is
not a substitute for the CLI's sequencing/authorization/placement checks.
The curated MANIFEST candidate maps this script to
`tools/joetoo-kwin-dbus-tools` in the upstream source. Proposed Gentoo local
USE flag: `debug-tools` (default off), installing it as
`/usr/bin/joetoo-kwin-dbus-tools`. No new D-Bus or systemd dependency; qdbus6
and jq are existing package prerequisites and busctl examples are optional.
The actual ebuild/metadata and enabled/disabled installed-image verification
belong to the later maintainer-operated release stage. No selector, restart,
regression or legacy tool is shipped as a production runtime dependency.
