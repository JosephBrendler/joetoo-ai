# Step 1.9 R1/R2 — exhaustive tracked-file inventory and path findings

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**R1/R2 baseline investigation evidence; implementation and acceptance remain separate.**

Baseline: `fd6b0e093870452f9c2f98bd7835e8b7c0b42131`; branch
`task/joetoo-kwin-step1.9-runtime-integration`. Project root:
`workspace/projects/joetoo-kwin/` within `JosephBrendler/joetoo-ai`.

## Evidence and scope

- GitHub recursive tree: not truncated; 169 tracked non-archive regular files.
- MANIFEST: 53 source selections, 116 exclusions; all entries resolve; no duplicate source or target. The sorted path/membership ledger independently matches the remote census using FNV-1a 64-bit checksum `6f8d772b46275dd0` (transcription check, not a cryptographic source-integrity claim).
- Complete runtime/build source texts retrieved for CLI, 21 libexec files, resident, selector, global config, OpenRC unit and five native build inputs (31 files); retrieved byte counts and blob IDs matched tree metadata. Scanned for development path references, test/tool basenames and project-local imports; no executable dependency on excluded files found. One ShellCheck comment and one OpenRC diagnostic refer to excluded development files. This is static evidence, not installed-image execution.
- All 19 tools retrieved; their documented roles and reverse dependency scan support exclusion. Test tree consists of 54 Python test modules, 10 JavaScript test modules and one portable Bash fixture. Individual test bodies were not exhaustively reread; production reverse references were checked instead. Arbitrary trusted operator configuration is outside the built-in dependency closure.
- Local filesystem census supplied by the maintainer on 2026-12-04: exactly the same 169 tracked paths, no untracked nonignored files, 80 ignored Python bytecode caches, and no symlinks outside archive/. See local census below. Upstream tree, external package ownership and actual installed image still require separate checks.
- Source citations: [pinned tree](https://github.com/JosephBrendler/joetoo-ai/tree/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin), [MANIFEST](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/MANIFEST), [packaging contract](https://github.com/JosephBrendler/joetoo-ai/blob/fd6b0e093870452f9c2f98bd7835e8b7c0b42131/workspace/projects/joetoo-kwin/task_1.9/step1.9-packaging-inventory-contract-REVISED-DRAFT.md).

## Path and packaging conclusions

`L=/usr/libexec/joetoo-kwin` is the already documented private production directory, not KDE's architecture-dependent native helper location. All 21 libexec members should remain colocated. For the POC, retain `$HOME/.local/libexec` and install the eight missing files (13 existing + 8 missing). The 17 explicit source/destination pairs become 25, including the POC override, resident, CLI and service. OpenRC rc.conf management is separate. The POC does not replace production native build/install or selector/config setup.

CLI paths: `check_plan` line 326, `move_window` 591, `readonly_managed_query` 952–954, `close_managed_windows` 995–996, `save_managed_snapshot` 1100/1112, restore 1148/1158, build-info 1263–1270, `-o`/`-L` 1313/1318. Use one mode-consistent private directory resolver; select production from installed CLI location, never fall back from incomplete production to per-user code. Source and POC remain explicit modes; do not require native records for help/read-only/dry-run. Preserve exact invoked CLI pathname for persistence's `bash CLI -c -f` validation; helper path and CLI path are different. Existing sibling references in the two Bash libraries and Python imports should work by colocation. Native helper follows KDEInstallDirs: gmki91 observed `/usr/lib64/libexec/joetoo-kwin-close-x11`, NOT L. Both OpenRC defaults currently point incorrectly at `/usr/libexec/joetoo-kwind`; synchronize to L. Resident already has correct global `/usr/share/joetoo-kwin/joetoo-kwin-resident.js` default. No HOME initialization by Portage.

Development-only references requiring documentation treatment: CLI ShellCheck stub comment (no runtime use), OpenRC start_pre error suggests excluded `tools/joetoo-kwind-configure-openrc-user --apply`; user manual links to excluded POC installer; ARCHITECTURE links to staging utility, task and archive records; native README mentions excluded development analyzer. Keep development links as explicit pinned external links where useful; provide complete manual user setup in shipped docs, including the OpenRC environment allowlist, without requiring tools. `release/README.md` still says exact 6.7.6 and undecided X11 USE; correct to AUTO and accepted default-on +x11. Keep original project README excluded because curated release README is explicitly mapped to root README.md. Update stale 16-file POC references and RDP/SFTP docs in R4. Static review of all 13 curated Markdown sources identified 22 excluded/missing relative path targets by source and two references to a development-only README section; candidate redirects those to verified development sources or corrects the renamed selector companion. Recheck actual staged/archive and installed-document links before release.

External dependencies (identified, not exhaustive Gentoo atom resolution): real `/usr/sbin/script_header_joetoo` and `ssh_wrapper`, Bash/core utilities, jq, Python, dbus-python and GLib bindings, qdbus6, OpenRC user services, KDE Plasma/KWin, Konsole, libxcb (including ctypes users), qlist, Dolphin/KIO SFTP, SDL FreeRDP, TigerVNC and OpenSSH; SFTP advisory uses optional getent/nc. CMake 3.25+, ECM 6+, Qt6, KWin/KWinX11 SDKs, pkg-config and C++20 are build requirements. Confirm exact external providers in Phase 2. `BUILD` presently reads `/etc/joetoolkit/BUILD` with fallback; package-specific version metadata is an outstanding release decision, not a missing project file.

Generated files (not MANIFEST inputs): mandatory Wayland effect, one XCB helper and Wayland JSON record; optional native-X11 effect and X11 JSON record, plus source-archive license texts supplied by tarup. Retain approved source-only build and +x11 for v1. User snapshots, rc state, generated plans, logs and configs are runtime state, not source-transfer files.

## Local census and OpenRC configuration utility evidence

The maintainer ran the tracked/untracked/ignored `git ls-files` census and
`find . -path './archive' -prune -o -type l -print` on gmki91. The entire
tracked path set matches the GitHub tree and this ledger. No extra untracked
nonignored entries and no symlinks were reported. Ignored caches: libexec 17,
tests 55, tools 8 (80 total). Root `.gitignore` at the baseline already has
`__pycache__/` and `*.py[cod]`; no ignore edit or cache deletion is needed.
The caches are generated local artifacts, including two stale former-source
names (test_legacy_backup_migration and joetoo-kwind-migrate-legacy-backups).

The complete `tools/joetoo-kwind-configure-openrc-user` source was inspected.
The POC installer line 60 selects it; line 378 calls `--check`; line 404 calls
`--apply` for install/update. `restart_joetoo-kwind` indirectly invokes it
through the POC installer. The OpenRC service only refers to it in an error
message. The utility edits `${XDG_CONFIG_HOME:-$HOME/.config}/rc/rc.conf`
(not system rc.conf), merges literal `rc_env_allow` names preserving existing
entries, handles the recognized old block, rejects malformed/ambiguous input,
refuses root/symlink/non-owned files and atomically publishes user-owned
configuration while preserving mode. No credentials or variable values are
stored. Required names: DBUS_SESSION_BUS_ADDRESS JOETOO_KWIND_EXEC DISPLAY
XAUTHORITY. Retain development utility outside MANIFEST, provide equivalent
manual instructions for packaged users and remove the unavailable tool from
the service error message. Production Portage hooks must not edit HOME.

### Ignored paths reported (all excluded from source transfer)

```text
libexec/__pycache__/joetoo-kwin-exposure.cpython-314.pyc
libexec/__pycache__/joetoo-kwindcpython-314.pyc
libexec/__pycache__/joetoo_kwin_build_info.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_launch_resources.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_managed_close.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_persistence.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_rdp_launch.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_rdp_target.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_recovery.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_registry.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_sftp_advisory.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_sftp_capability.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_sftp_target.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_vnc_identity.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_vnc_launch.cpython-314.pyc
libexec/__pycache__/joetoo_kwin_vnc_target.cpython-314.pyc
libexec/__pycache__/joetoo_python.cpython-314.pyc
tests/__pycache__/test_cli_config_layers.cpython-314.pyc
tests/__pycache__/test_config_chain.cpython-314.pyc
tests/__pycache__/test_config_presentation.cpython-314.pyc
tests/__pycache__/test_control_focus.cpython-314.pyc
tests/__pycache__/test_eselect_profiles.cpython-314.pyc
tests/__pycache__/test_grouped_layers_launch.cpython-314.pyc
tests/__pycache__/test_initial_layout_broker.cpython-314.pyc
tests/__pycache__/test_joetoo_python.cpython-314.pyc
tests/__pycache__/test_kwin_build_info.cpython-314.pyc
tests/__pycache__/test_layers_and_xdg.cpython-314.pyc
tests/__pycache__/test_legacy_backup_migration.cpython-314.pyc
tests/__pycache__/test_managed_close.cpython-314.pyc
tests/__pycache__/test_managed_close_cli.cpython-314.pyc
tests/__pycache__/test_managed_close_native.cpython-314.pyc
tests/__pycache__/test_openrc_user_setup.cpython-314.pyc
tests/__pycache__/test_rdp_broker.cpython-314.pyc
tests/__pycache__/test_rdp_configured.cpython-314.pyc
tests/__pycache__/test_rdp_development_launcher.cpython-314.pyc
tests/__pycache__/test_rdp_diagnostic_receiver.cpython-314.pyc
tests/__pycache__/test_rdp_immediate_placement.cpython-314.pyc
tests/__pycache__/test_rdp_launch.cpython-314.pyc
tests/__pycache__/test_rdp_placement.cpython-314.pyc
tests/__pycache__/test_rdp_target.cpython-314.pyc
tests/__pycache__/test_rdp_x11_use.cpython-314.pyc
tests/__pycache__/test_recovery_snapshot.cpython-314.pyc
tests/__pycache__/test_sftp.cpython-314.pyc
tests/__pycache__/test_sftp_advisory.cpython-314.pyc
tests/__pycache__/test_single_recipe_launch.cpython-314.pyc
tests/__pycache__/test_snapshot_refinements.cpython-314.pyc
tests/__pycache__/test_step1_2a.cpython-314.pyc
tests/__pycache__/test_step1_3a.cpython-314.pyc
tests/__pycache__/test_step1_3a2.cpython-314.pyc
tests/__pycache__/test_step1_3b.cpython-314.pyc
tests/__pycache__/test_step1_3b_cli.cpython-314.pyc
tests/__pycache__/test_step1_4a_registry.cpython-314.pyc
tests/__pycache__/test_step1_4b_broker.cpython-314.pyc
tests/__pycache__/test_step1_4c_queries.cpython-314.pyc
tests/__pycache__/test_step1_4d_cli.cpython-314.pyc
tests/__pycache__/test_step1_4d_managed_cli.cpython-314.pyc
tests/__pycache__/test_step1_4d_managed_ipc.cpython-314.pyc
tests/__pycache__/test_step1_4d_multiwindow.cpython-314.pyc
tests/__pycache__/test_step1_4d_placement.cpython-314.pyc
tests/__pycache__/test_step1_5a_plan.cpython-314.pyc
tests/__pycache__/test_step1_5b_broker.cpython-314.pyc
tests/__pycache__/test_step1_5b_cli.cpython-314.pyc
tests/__pycache__/test_step1_5c4_launch.cpython-314.pyc
tests/__pycache__/test_step1_5c4_resources.cpython-314.pyc
tests/__pycache__/test_step1_5c_corrections.cpython-314.pyc
tests/__pycache__/test_step1_5c_launch.cpython-314.pyc
tests/__pycache__/test_step1_5d_inventory.cpython-314.pyc
tests/__pycache__/test_step1_8_readonly_cli.cpython-314.pyc
tests/__pycache__/test_user_manual.cpython-314.pyc
tests/__pycache__/test_vnc_broker.cpython-314.pyc
tests/__pycache__/test_vnc_identity.cpython-314.pyc
tests/__pycache__/test_vnc_launch.cpython-314.pyc
tools/__pycache__/joetoo-kwind-configure-openrc-usercpython-314.pyc
tools/__pycache__/joetoo-kwind-migrate-legacy-backupscpython-314.pyc
tools/__pycache__/joetoo-rdp-diagnostic-receiver.cpython-314.pyc
tools/__pycache__/joetoo-rdp-x11-use.cpython-314.pyc
tools/__pycache__/joetoo-sdl-immediate-placement.cpython-314.pyc
tools/__pycache__/joetoo-sdl-registration-launch.cpython-314.pyc
tools/__pycache__/joetoo-sdl-registration-smoke.cpython-314.pyc
tools/__pycache__/joetoo-sdl-release-placement.cpython-314.pyc
```

## Complete disposition ledger

All paths are project-relative. YES = selected in current source-transfer MANIFEST; NO = excluded. Production destination is intended policy, not verified ebuild output. POC present = existing declared source/destination pair, not local byte verification. No MANIFEST membership change recommended from this investigation; re-evaluate if a production dependency is newly introduced. This ledger is a baseline audit, not a competing release allowlist.

| Path | MANIFEST | Role | Intended production treatment | POC declaration |
|---|---|---|---|---|
| `AGENTS.md` | NO | Development collaboration policy | — | — |
| `ARCHITECTURE.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `COPYRIGHT.exceptions` | YES | Source-transfer / tarup metadata | Archive only | — |
| `LICENSES.package` | YES | Source-transfer / tarup metadata | Archive only | — |
| `MANIFEST` | YES | Source-transfer / tarup metadata | Archive only | — |
| `README.md` | NO | Development status; release README substituted | — | — |
| `README_joetoo_kwin_launch_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `README_joetoo_kwin_templates_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `account-conf.d/README_account_joetoo_kwind_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `account-conf.d/joetoo-kwind` | YES | Inactive configuration example/template | Package documentation; no automatic activation | — |
| `conf.d/README_global_joetoo_kwind_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `conf.d/joetoo-kwind` | YES | Active global OpenRC defaults | /etc/conf.d/joetoo-kwind (0644, protected) | — |
| `config-examples/system/README_system_defaults_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `config-examples/system/defaults.conf` | YES | Inactive configuration example/template | Package documentation; no automatic activation | — |
| `config-examples/user/README_user_defaults_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `config-examples/user/defaults.conf` | YES | Inactive configuration example/template | Package documentation; no automatic activation | — |
| `docs/configuration-reference.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `docs/joetoo-kwin_user_manual.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `eselect/README_eselect_configs_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `eselect/joetoo-kwin.eselect` | YES | User config selector | /usr/share/eselect/modules/joetoo-kwin.eselect (0644) | — |
| `joetoo-kwin` | YES | Runtime CLI | /usr/bin/joetoo-kwin (0755) | present |
| `joetoo-kwin-per-run-template.conf` | YES | Short launch starter | /usr/share/joetoo-kwin/joetoo-kwin-per-run-template.conf; no automatic activation | — |
| `joetoo-kwin-resident.js` | YES | KWin resident runtime resource | /usr/share/joetoo-kwin/joetoo-kwin-resident.js (0644) | present |
| `joetoo-kwin-template.conf` | YES | Inactive configuration example/template | Package documentation; no automatic activation | — |
| `libexec/joetoo-kwin-exposure.py` | YES | Exposure check, called by planner | L/joetoo-kwin-exposure.py (0644) | MISSING |
| `libexec/joetoo-kwin-launch-functions` | YES | CLI open/restore/one-window orchestration | L/joetoo-kwin-launch-functions (0644) | MISSING |
| `libexec/joetoo-kwin-plan-functions` | YES | CLI check, move, save and launch geometry | L/joetoo-kwin-plan-functions (0644) | MISSING |
| `libexec/joetoo-kwin-session.bashrc` | YES | Konsole interactive session rcfile | L/joetoo-kwin-session.bashrc (0644) | MISSING |
| `libexec/joetoo-kwind` | YES | Python D-Bus service executable | L/joetoo-kwind (0755) | present |
| `libexec/joetoo_kwin_build_info.py` | YES | OpenRC/CLI build provenance check | L/joetoo_kwin_build_info.py (0644) | present |
| `libexec/joetoo_kwin_launch_resources.py` | YES | Desktop capacity and local-path resource checks | L/joetoo_kwin_launch_resources.py (0644) | MISSING |
| `libexec/joetoo_kwin_managed_close.py` | YES | Close frontend and broker native close runtime | L/joetoo_kwin_managed_close.py (0644) | present |
| `libexec/joetoo_kwin_persistence.py` | YES | Save/restore and intent validation | L/joetoo_kwin_persistence.py (0644) | present |
| `libexec/joetoo_kwin_rdp_launch.py` | YES | Managed SDL RDP frontend, worker and broker support | L/joetoo_kwin_rdp_launch.py (0644) | present |
| `libexec/joetoo_kwin_rdp_target.py` | YES | RDP target and settings validation | L/joetoo_kwin_rdp_target.py (0644) | present |
| `libexec/joetoo_kwin_readonly.py` | YES | Read-only CLI rendering | L/joetoo_kwin_readonly.py (0644) | MISSING |
| `libexec/joetoo_kwin_recovery.py` | YES | Broker reconciliation and runtime checkpoint recovery | L/joetoo_kwin_recovery.py (0644) | present |
| `libexec/joetoo_kwin_registry.py` | YES | Managed window registry and observation | L/joetoo_kwin_registry.py (0644) | present |
| `libexec/joetoo_kwin_sftp_advisory.py` | YES | Optional nonvetoing SFTP connectivity advisory | L/joetoo_kwin_sftp_advisory.py (0644) | MISSING |
| `libexec/joetoo_kwin_sftp_capability.py` | YES | Local KIO/Dolphin capability gate | L/joetoo_kwin_sftp_capability.py (0644) | MISSING |
| `libexec/joetoo_kwin_sftp_target.py` | YES | SFTP URI validation and restore intent | L/joetoo_kwin_sftp_target.py (0644) | present |
| `libexec/joetoo_kwin_vnc_identity.py` | YES | Native XCB observation and correlation | L/joetoo_kwin_vnc_identity.py (0644) | present |
| `libexec/joetoo_kwin_vnc_launch.py` | YES | VNC frontend, worker and SSH forwarding | L/joetoo_kwin_vnc_launch.py (0644) | present |
| `libexec/joetoo_kwin_vnc_target.py` | YES | VNC target/settings validation | L/joetoo_kwin_vnc_target.py (0644) | present |
| `libexec/joetoo_python.py` | YES | Shared exact-type validation primitives | L/joetoo_python.py (0644) | present |
| `native/managed-close/CMakeLists.txt` | YES | Native build input | Compiled/generated artifacts; no standalone runtime source install required | — |
| `native/managed-close/README.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `native/managed-close/adapter.cpp` | YES | Native build input | Compiled/generated artifacts; no standalone runtime source install required | — |
| `native/managed-close/channel.h` | YES | Native build input | Compiled/generated artifacts; no standalone runtime source install required | — |
| `native/managed-close/metadata.json` | YES | Native build input | Compiled/generated artifacts; no standalone runtime source install required | — |
| `native/managed-close/x11.cpp` | YES | Native build input | Compiled/generated artifacts; no standalone runtime source install required | — |
| `poc-user-conf.d/README.md` | NO | Development POC override or documentation | — | — |
| `poc-user-conf.d/joetoo-kwind` | NO | Development POC override or documentation | — | present |
| `release/README.md` | YES | Source release README; maps to upstream README.md | Package documentation | — |
| `script_header_joetoo.shellcheck_filtered_stub` | NO | ShellCheck static-analysis stub; real header external | — | — |
| `task_1.9/HANDOFF.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/README.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-comment-readability-audit-ledger.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-eselect-configs-evidence-2026-11-27.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-exposure-readability-panel-warning-evidence-2026-11-28.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-geometry-defaults-gmki91-native-evidence-2026-11-25.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-joetoo-python-incubation-evidence-2026-12-01.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-launch-resources-readability-evidence-2026-11-28.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-managed-close-pylint-part1-evidence-2026-11-30.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-managed-close-pylint-part2-evidence-2026-11-30.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-managed-close-readability-evidence-2026-11-30.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-native-build-acceptance-evidence-2026-12-04.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-native-cpp-lint-strategy-DRAFT.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-native-cpp-remediation-evidence-2026-12-03.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-packaging-inventory-contract-REVISED-DRAFT.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-persistence-readability-cleanup-evidence-2026-12-02.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-pr38-merge-closure-2026-12-03.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-rdp-readability-descriptor-evidence-2026-12-02.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-readonly-readability-evidence-2026-11-29.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-recovery-pylint-f1-f3-evidence-2026-12-01.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-registry-readability-evidence-2026-11-29.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-resident-js-readability-evidence-2026-12-03.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-sftp-advisory-setting-rename-transition.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-sftp-readability-remediation-evidence-2026-12-03.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-source-stabilization_comment_audit_prompt.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `task_1.9/step1.9-vnc-readability-ownership-evidence-2026-12-03.md` | NO | Task dispatch, scope, audit or historical evidence | — | — |
| `tests/fixtures/step1_5a_header.bash` | NO | Portable mocked header fixture | — | — |
| `tests/test_cli_config_layers.py` | NO | Development Python test | — | — |
| `tests/test_config_chain.py` | NO | Development Python test | — | — |
| `tests/test_config_presentation.py` | NO | Development Python test | — | — |
| `tests/test_control_focus.js` | NO | Development Node.js test | — | — |
| `tests/test_control_focus.py` | NO | Development Python test | — | — |
| `tests/test_eselect_profiles.py` | NO | Development Python test | — | — |
| `tests/test_grouped_layers_launch.py` | NO | Development Python test | — | — |
| `tests/test_initial_layout.js` | NO | Development Node.js test | — | — |
| `tests/test_initial_layout_broker.py` | NO | Development Python test | — | — |
| `tests/test_joetoo_python.py` | NO | Development Python test | — | — |
| `tests/test_kwin_build_info.py` | NO | Development Python test | — | — |
| `tests/test_layers_and_xdg.py` | NO | Development Python test | — | — |
| `tests/test_managed_close.py` | NO | Development Python test | — | — |
| `tests/test_managed_close_cli.py` | NO | Development Python test | — | — |
| `tests/test_managed_close_native.py` | NO | Development Python test | — | — |
| `tests/test_openrc_user_setup.py` | NO | Development Python test | — | — |
| `tests/test_rdp_broker.py` | NO | Development Python test | — | — |
| `tests/test_rdp_configured.py` | NO | Development Python test | — | — |
| `tests/test_rdp_development_launcher.py` | NO | Development Python test | — | — |
| `tests/test_rdp_diagnostic_receiver.py` | NO | Development Python test | — | — |
| `tests/test_rdp_immediate_placement.py` | NO | Development Python test | — | — |
| `tests/test_rdp_launch.py` | NO | Development Python test | — | — |
| `tests/test_rdp_placement.js` | NO | Development Node.js test | — | — |
| `tests/test_rdp_placement.py` | NO | Development Python test | — | — |
| `tests/test_rdp_target.py` | NO | Development Python test | — | — |
| `tests/test_rdp_window_diagnostic.js` | NO | Development Node.js test | — | — |
| `tests/test_rdp_x11_use.js` | NO | Development Node.js test | — | — |
| `tests/test_rdp_x11_use.py` | NO | Development Python test | — | — |
| `tests/test_recovery_snapshot.py` | NO | Development Python test | — | — |
| `tests/test_sdl_x11_resolver_protocol.js` | NO | Development Node.js test | — | — |
| `tests/test_sftp.py` | NO | Development Python test | — | — |
| `tests/test_sftp_advisory.py` | NO | Development Python test | — | — |
| `tests/test_single_recipe_launch.py` | NO | Development Python test | — | — |
| `tests/test_snapshot_refinements.py` | NO | Development Python test | — | — |
| `tests/test_step1_2a.py` | NO | Development Python test | — | — |
| `tests/test_step1_3a.js` | NO | Development Node.js test | — | — |
| `tests/test_step1_3a.py` | NO | Development Python test | — | — |
| `tests/test_step1_3a2.py` | NO | Development Python test | — | — |
| `tests/test_step1_3b.py` | NO | Development Python test | — | — |
| `tests/test_step1_3b_cli.py` | NO | Development Python test | — | — |
| `tests/test_step1_4a_registry.py` | NO | Development Python test | — | — |
| `tests/test_step1_4b_broker.py` | NO | Development Python test | — | — |
| `tests/test_step1_4c_queries.py` | NO | Development Python test | — | — |
| `tests/test_step1_4d_cli.py` | NO | Development Python test | — | — |
| `tests/test_step1_4d_managed_cli.py` | NO | Development Python test | — | — |
| `tests/test_step1_4d_managed_ipc.py` | NO | Development Python test | — | — |
| `tests/test_step1_4d_multiwindow.py` | NO | Development Python test | — | — |
| `tests/test_step1_4d_placement.js` | NO | Development Node.js test | — | — |
| `tests/test_step1_4d_placement.py` | NO | Development Python test | — | — |
| `tests/test_step1_5a_plan.py` | NO | Development Python test | — | — |
| `tests/test_step1_5b_broker.py` | NO | Development Python test | — | — |
| `tests/test_step1_5b_cli.py` | NO | Development Python test | — | — |
| `tests/test_step1_5b_move.js` | NO | Development Node.js test | — | — |
| `tests/test_step1_5c4_launch.py` | NO | Development Python test | — | — |
| `tests/test_step1_5c4_resources.py` | NO | Development Python test | — | — |
| `tests/test_step1_5c_corrections.py` | NO | Development Python test | — | — |
| `tests/test_step1_5c_launch.py` | NO | Development Python test | — | — |
| `tests/test_step1_5d_inventory.py` | NO | Development Python test | — | — |
| `tests/test_step1_8_readonly_cli.py` | NO | Development Python test | — | — |
| `tests/test_user_manual.py` | NO | Development Python test | — | — |
| `tests/test_vnc_broker.py` | NO | Development Python test | — | — |
| `tests/test_vnc_identity.py` | NO | Development Python test | — | — |
| `tests/test_vnc_launch.py` | NO | Development Python test | — | — |
| `tests/test_vnc_viewer.js` | NO | Development Node.js test | — | — |
| `tools/AGENTS.md` | NO | AI policy | — | — |
| `tools/eslint-kwin.config.mjs` | NO | Development ESLint configuration | — | — |
| `tools/joetoo-kwin-correlation-probe` | NO | PID/UUID correlation probe | — | — |
| `tools/joetoo-kwin-cppcheck` | NO | Development CMake/Cppcheck validation | — | — |
| `tools/joetoo-kwin-stage-upstream` | NO | Human upstream staging tool | — | — |
| `tools/joetoo-kwind-configure-openrc-user` | NO | Opt-in development OpenRC environment setup; document manual production equivalent | — | — |
| `tools/joetoo-kwind-install-poc` | NO | User-local development installer | — | — |
| `tools/joetoo-rdp-diagnostic-receiver.py` | NO | Temporary RDP diagnostic receiver | — | — |
| `tools/joetoo-rdp-diagnostic-run.sh` | NO | Maintainer diagnostic orchestrator | — | — |
| `tools/joetoo-rdp-window-diagnostic.js` | NO | Observation-only RDP diagnostic KWin script | — | — |
| `tools/joetoo-rdp-x11-use.js` | NO | Diagnostic XID-to-UUID linkage script | — | — |
| `tools/joetoo-rdp-x11-use.py` | NO | Isolated X11 activity-property diagnostic | — | — |
| `tools/joetoo-sdl-immediate-placement.py` | NO | Immediate placement experiment | — | — |
| `tools/joetoo-sdl-registration-launch.py` | NO | Foreground SDL registration experiment | — | — |
| `tools/joetoo-sdl-registration-smoke.py` | NO | Begin/Cancel smoke test | — | — |
| `tools/joetoo-sdl-release-placement.py` | NO | Operator placement experiment | — | — |
| `tools/rdp_identity-security_proof` | NO | Maintainer RDP identity/security proof | — | — |
| `tools/rdp_identity-security_proof.conf` | NO | Interactive proof phase configuration | — | — |
| `tools/restart_joetoo-kwind` | NO | Maintainer restart/test driver (read-only to agents) | — | — |
| `user-conf.d/README_system_user_joetoo_kwind_conf.md` | YES | Release documentation | Package documentation; preserve companion structure | — |
| `user-conf.d/joetoo-kwind` | YES | Inactive configuration example/template | Package documentation; no automatic activation | — |
| `user-init.d/joetoo-kwind` | YES | OpenRC user service | /etc/user/init.d/joetoo-kwind (0755) | present |

## Maintainer authorization and candidate boundary

After reviewing the investigation, the maintainer authorized correction of
all identified runtime paths, POC omissions and documentation discrepancies.
PR #39 merge `fd6b0e0` is the pinned baseline. The R2/R3/R4 candidate
implements the single CLI resolver, both OpenRC defaults, all 25 POC
components, tests and bounded documentation/comment changes. No MANIFEST
membership changes, native C++/JS changes, live installation, service restart,
Portage changes, or protected repository writes are included. R5 isolated
fixture tests, lint, full regressions and personal acceptance are required;
record actual outcomes in subsequent acceptance evidence rather than
claiming them here. Final source-provenance/link review, transfer, tarup and
Phase 2 ebuild/installed-package QA remain separate.

## Runtime integration v1 preflight correction

The maintainer verified the v1 ZIP and all bundle checksums. Local generation
stopped at the obsolete selector README pathname in
`README_joetoo_kwin_launch_conf.md`: anchor count 2, expected 1. The two
occurrences are the Markdown link label and its destination. No actual
checkout application occurred. v2 requires exactly two occurrences and
corrects both. Remaining documentation edit anchors were checked against
the pinned remote source; full local preflight remains required.

The maintainer also raised equivalent OpenRC configuration at package install.
Phase 2 must verify whether the target OpenRC provides a system-wide user
environment allowlist mechanism, and otherwise provide explicit account setup
and post-install instructions. No silent edits to existing user rc.conf
files or automatic service activation are authorized.
