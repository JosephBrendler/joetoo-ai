# joetoo-build-tools — effects on other joetoo packages

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

This project introduces board files, a board eclass and a merged package.
Other packages rely on the names and tables that these replace. This document
lists them so that each effect is a decision, not a surprise.

Source: `joetoo-upstream` `a17b932` and `joetoo` `184f987`, newest ebuild of
each package. Recheck before acting on a row.

## What stays the same in Version 1

- Board names and board USE flags
- `cb-` and `jb-` command names
- Every package listed here keeps working if it adopts nothing

## Packages that keep their own board list

| Package | What it holds now | Change if it adopts | Risk |
| --- | --- | --- | --- |
| `joetoo-base/joetoo-platform-meta` | 21 boards, exactly one when `USE=sbc` is set, plus `generic-amd64`; per-board `make.conf` tooling and package settings | Eclass; read the board file for toolchain facts | **High.** Installed on every joetoo system. Adopt last. |
| `sys-kernel/kernelupdate` | 21 boards plus `domU`, one or more; 20 per-board configuration directories | Eclass; read architecture, toolchain and device tree name from the board file | **High.** Builds kernels |
| `sys-boot/sbc-boot-config` | 21 boards, exactly one; board and maker table | Eclass; maker from the board file | **High.** Can stop a board from booting |
| `sys-boot/raspi-boot-firmware` | 8 Raspberry Pi boards, exactly one | Eclass with a subset | **High.** Can stop a board from booting |
| `dev-sbc/sbc-headless-meta` | 21 boards, exactly one | Eclass | Medium |
| `dev-sbc/sbc-status-leds` | 21 boards, exactly one | Eclass | Low. A good first adopter. |
| `dev-sbc/qemu-tools` | 21 boards, one or more; configurations for 11 of them | Eclass and board files in step 1.7 | Low |
| `dev-util/joetoolkit` | Board names and models in `joetoo-sbc-list` | List the installed board files | Low. Needs a dependency on the board package. |

`kernelupdate` lists 21 boards in its ebuild but has no configuration
directory for `rk3588s-orangepi-5b`. This is the kind of gap that one source
of board data prevents.

## Packages that use build-tools names or content

| Package | Connection | Effect of the merge |
| --- | --- | --- |
| `dev-sbc/collect-system-files` | Gathers content for `cb-mkimg` and `jb-mksys`; names `crossbuild-tools` in its README | Update names and any destination paths |
| `dev-sbc/collect-layout-data` | Supplies the data behind the disk layout templates | None unless templates move |
| `joetoo-base/joetoo-platform-meta` | Installs the crossbuild and chroot versions of `make.conf` that the `cb-` tools switch between | Keep both file names, or change both packages together |
| `dev-util/script_header_joetoo` | Supplies messages, options and step sequencing | None. Changes needed there are proposed to that package, not copied here. |
| `dev-sbc/sbc-headless-meta` | Layout documents mention the tools | Update names |

## Systems and files already in use

| Item | Concern |
| --- | --- |
| Existing board images and the stockpile | They contain `/etc/crossbuild-tools` and `/root/.cb-config`. The merged tools must still update them. |
| Binhosts | Clients use links such as `aarch64-unknown-linux-gnu-rpi5-packages`. Link names must not change. |
| Livecd instructions | They download a tarball by its package name and version. |
| Local start scripts | `/etc/local.d` copies made from `cb-mount-binhosts_template.start` use `cb-` names and header paths. |

## Decisions with ecosystem-wide effect

| Decision | Settled in | Who is affected |
| --- | --- | --- |
| Board file fields and location | Step 1.4 | Every adopter |
| Keep board USE flags, or change to `USE_EXPAND` | Step 1.5 | Every joetoo system's `make.conf` and `package.use` |
| amd64 board names | Version 2 | `joetoo-platform-meta` and every amd64 system |

## Suggested adoption order

1. `sbc-status-leds`, as the trial
2. `joetoolkit` and `sbc-headless-meta`
3. `sbc-boot-config` and `raspi-boot-firmware`
4. `kernelupdate`
5. `joetoo-platform-meta`

`qemu-tools` adopts first, in step 1.7.
