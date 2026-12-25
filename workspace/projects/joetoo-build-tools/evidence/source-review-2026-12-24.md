# Source review — 2026-12-24

**Method.** An AI collaborator read the source. No script was run and nothing
was built, so every effect described below is inferred from the code. Confirm
each on a real system or with a stub before closing it.

**Source.** `joetoo-upstream` `a17b932e140f666c8289d8602dd132b36ca299d1`,
`joetoo` `184f987926e16e23eac0dd2cfc30fc6c276e3506`. In the tables, `CB` is
`dev-sbc/crossbuild-tools` and `JB` is `dev-build/joetoobuild-tools`.

## Why the cb- workflows stop

The header changed after these scripts were written. The compatibility
wrappers cover messages, but not the following.

| ID | Finding | Where | Expected effect |
| --- | --- | --- | --- |
| R1 | `validate_status_file` and `display_configuration` no longer exist | `CB/cb-mkenv` 533, 543; `cb-mkimg` 280, 295; `cb-mkupd` 404, 418; `cb-mkdev` 297, 308; `cb-layout-device` 328, 1274; also `cb-flash-device`, `cb-mktemplateimage` and the finalize scripts | Script exits before its first step |
| R2 | `run_sequence` is called with one argument. It now needs three, counts from 1 and reads a file. `run_array` handles 0-indexed arrays. | The five workflows and three finalize scripts | Sequence refuses to start |
| R3 | The header no longer reads `local.cmdline_arguments`. It calls `handle_local_arg` when defined. | `CB/local.*`, `CB/cb-mkupd.local/`, `CB/cb-layout-device.local/` | `-b BOARD` and other local options rejected |
| R4 | Default verbosity is 3. On the current scale that shows errors only, while converted `message` calls are severity 6. | Most `cb-` scripts | Normal progress hidden |
| R5 | `get_luks_keyfile` and `get_luks_edev_name` were renamed with a leading underscore | `CB/cb-flash-device` 168, 171; `cb-layout-device` 321, 601 | Encrypted layouts fail |
| R6 | Images receive a stored 3,333-line header. The current one has 8,391 lines. | `CB/mkenv-files`, `CB/mkimg-files` | Image and workstation use different header behavior |

## Other defects

| ID | Finding | Where |
| --- | --- | --- |
| R7 | The header list has four files, but the header also sources `_uiassets` and `_registries` | `JB/jb-mksys`, `install_script_headers` |
| R8 | rsync's exit status is never captured, so the step always reports success | `JB/jb-mksys`, `install_files_from_source` |
| R9 | `SRC_URI` is a Bash array. The metadata cache holds only its first entry, but `src_install` needs the others. | `joetoobuild-tools-0.0.26.ebuild` |
| R10 | The sequence calls `cb-chroot-update`. The script is `cb-chroot-upd`. | `CB/cb-mkupd` 91 |
| R11 | 24 commands but 27 descriptions, so later prompts describe the wrong step | `CB/cb-mkupd` |
| R12 | Sources `script_header_joetoo_inicode` instead of `_unicode` | `CB/cb-flash-device` 8 |
| R13 | `march=skylake` lacks its leading hyphen, twice | `JB/resolve_board_x86` 103, 107 |
| R14 | Compares with `default_string`, but earlier filters turn that value into `default-string` | `JB/resolve_board_x86` 190, 200 |
| R17 | `run-dispatch-conf` is defined twice. The later copy wins, and it looks under `/usr/${TARGET}/` instead of `/`, so configuration updates in the new system are probably missed. | `JB/finalize-chroot-sys` 1090, 1418 |

R13 and R14 matter to the Version 2 amd64 work.

## Suspected board data errors

Both are in `validate_target()` in `CB/cb-common-functions`. The maintainer
decides whether they are intentional.

| ID | Board | Value | Other boards of the same architecture |
| --- | --- | --- | --- |
| R15 | `generic-aarch64` | `QEMU_ARCH=arm` | `aarch64` |
| R16 | `rk3288-tinker-s` (armv7a) | `LLVM_TARGET="AArch64"` | `ARM` |

## Duplication

- About 30 function names are defined in both packages. Only
  `run-dispatch-conf` matches, and only because of R17.
- `JB` also holds byte-identical copies of `cb-common-functions` and four
  `finalize-chroot-*` files from `CB`.
- The `cb-` scripts and finalize scripts make roughly 1,800 legacy message
  calls. About 360 are in `cb-layout-device`. This is a pattern count, not an
  exact parse.

## Board lists

- All 21 boards in `joetoo-sbc-list` are in `validate_target()`, which adds
  four `generic-*` boards.
- `rk3399-rock-4se` has no disk layout template.
- Ten boards have no `qemu-tools` configuration template.
- `rk3588s-orangepi-5b` has no `kernelupdate` configuration directory.
- Six ebuilds contain an `if use <board>` chain, but some use it to select one or more such boards and others use it to select exactly one.
