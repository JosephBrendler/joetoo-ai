# joetoo-build-tools — Version 1 architecture (draft)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

This document describes the intended product. The
[development plan](DEVELOPMENT_PLAN_V1.md) gives the order of work, and the
[source review](evidence/source-review-2026-12-24.md) holds the evidence.

Each decision is marked:

- **Accepted**: the maintainer has decided.
- **Proposed**: a recommendation awaiting the maintainer's review.
- **Open**: a question to settle in the step named.

## 1. Purpose and boundary

**Accepted.** `dev-sbc/crossbuild-tools` and `dev-build/joetoobuild-tools`
merge into one package named `dev-build/joetoo-build-tools`. The `cb-` and `jb-`
command names stay.

They are merged because the shared library and its callers change together.
One package lets the maintainer release them together. The alternatives were
rejected for these reasons:

| Alternative | Reason |
| --- | --- |
| Keep two packages | About 30 functions exist in both, and all but one have drifted apart |
| Two packages plus a library package | Three coordinated releases, and no help on a livecd, where nothing is installed by Portage |
| A `script_header_joetoo_buildlibs` module | Ties stage3, `make.conf` and board logic to the release cycle of a general-purpose header |

`qemu-tools`, `collect-system-files` and `collect-layout-data` remain separate
packages (**accepted**).

**Proposed.** The category is `dev-build`.

## 2. Where the code runs

Shared code must run in three environments that differ in how files arrive.

| Environment | How the tools arrive | Target root |
| --- | --- | --- |
| Workstation | Installed by Portage in `/usr/sbin` and `/etc` | `/usr/${TARGET}`, a loop-mounted board image |
| Livecd | Tarball extracted under the new root | `/mnt/gentoo` |
| Target chroot | Copied in by the workstation or livecd tools | `/` |

Consequences:

- The library takes the target root as input. It never assumes a path.
- The library is found relative to one configurable directory, as
  `JOETOO_HEADER_DIR` already does for `script_header_joetoo`.
- The release tarball stays usable on its own, because it is what a livecd
  uses.

## 3. Components

```text
jb-* commands      cb-* commands      finalize-chroot-* scripts
       \                 |                 /
        +------ shared build library ----+
                         |
      script_header_joetoo          board files (.bsp)
```

| Component | Responsibility |
| --- | --- |
| Commands | Sequence of steps, options, choice of target root and board |
| Shared library | Work that both sides do, listed below |
| `script_header_joetoo` | Messages, status reporting, command line handling, step sequencing |
| Board files | Facts about a board, with no logic |

### Shared library

**Proposed** groups, in the order they would be extracted:

| Group | Existing functions it replaces |
| --- | --- |
| Stage3 | `wget-stage3`, `verify-stage3-hashes`, `verify_stage3_signature`, `untar-stage3` |
| Content | `install_files_from_source`, `save_config`, header installation |
| Portage setup | the `edit-*` functions, `eselect-profile` and its helpers, `sync-repo`, `run-dispatch-conf`, `remove-default-draft-make-conf` |
| Finalize | `set-hostname`, `set-password`, `set-timezone`, `setup-clock`, `add-user`, `write-fstab`, `make-mountpoints`, `fix-inittab`, `add-default-runlevel-services` and similar |

**Proposed.** Start from the newer `jb-` version of each function, then add
what the `cb-` version does that it lacks. Neither side is always the better
one, so step 1.2 compares each pair before any code moves.

**Open (step 1.2).** The function prefix, the file name, whether the library
is one file or one per group, and whether it is Bash. The existing functions
use arrays and `local`, which suggests Bash.

### Headers inside a new system

**Proposed.** Tools copy the header files from the machine they run on into
the target. No header snapshot is stored in this package. A single list names
the files the header needs, and a check compares it with what the header
actually sources. Two current defects come from the lack of these rules.

## 4. Board files

**Accepted.**

- Each board has one file, named for the board, such as
  `bcm2712-rpi-5-b.bsp`. The name matches the flattened device tree name that
  already identifies boards across joetoo.
- Board files belong to their own small data package, so that any package or
  board can use them without installing build tools. They are developed here.
- The format has room for amd64 machines. Version 1 delivers files for the 21
  supported SBCs. The four `generic-*` boards need a decision in step 1.4.

**Proposed.**

- Package: `joetoo-base/joetoo-bsp`.
- Installed files: `/usr/share/joetoo/bsp/<board>.bsp`. A file of the same
  name in `/etc/joetoo/bsp/` overrides it.
- Contents: one `BSP_NAME="literal value"` per line, plus comments. No
  commands, expansions or substitutions. Root scripts read these files, and
  this rule lets both a shell and a simple parser read them safely.
- A checker rejects anything else, missing required fields, and values that
  contradict each other.

Draft fields, using values now in `validate_target()`,
`id_binhost_and_link_for_board()`, `joetoo-sbc-list` and `sbc-boot-config`:

```sh
BSP_FORMAT="1"
BSP_BOARD="bcm2712-rpi-5-b"
BSP_CLASS="sbc"
BSP_MODEL="Raspberry Pi 5 Model B Rev 1.0"
BSP_MAKER="raspi"
BSP_DTB="bcm2712-rpi-5-b"
BSP_CHOST="aarch64-unknown-linux-gnu"
BSP_ARCH="arm64"
BSP_QEMU_ARCH="aarch64"
BSP_LLVM_TARGET="AArch64"
BSP_STAGE3_SELECTOR="stage3-arm64-openrc-[0-9]"
BSP_PROFILE="default/linux/arm64/23.0"
BSP_BINHOST="raspi5"
BSP_BINHOST_LINK="aarch64-unknown-linux-gnu-rpi5-packages"
```

`BSP_DTB` is separate from `BSP_BOARD` because kernel trees can use a
different file name for the same board. Most values will match.

**Open (step 1.4).** Whether disk layouts, kernel settings and QEMU machine
settings belong in the board file or stay with the package that uses them.
Starting point: a fact goes in the board file when two or more packages need
it.

### Room for amd64

The joetoobuild-tools script `resolve_board_x86` identifies a PC by vendor,
CPU class and model. That work is the starting point for amd64 board files. resolve_board_x86 produces human- and machine-readable board/platform names that are not currently used by any package or automated consumer; so the tool should be considered a research tool, and not a production system component; it can be evovled to fill a tooling gap in unification of amd64 and sbc board/platform management in the joetoo ecosystem.

**Proposed.** Reserve `BSP_CLASS="amd64"` and an optional CPU class field, and
deliver no amd64 board files in Version 1.

**Open (Version 2).** The amd64 board name. Two ideas exist already: a to-do
in the `joetoo-platform-meta` ebuild lists CPU models, and the script prints
`vendor:class:model`. The script's form cannot be used as a USE flag, because
USE flags do not allow colons; a different delimiter can be used to redesign/evolve resolve_board_x86.

## 5. Eclasses

Six ebuilds repeat an `if use <board>` chain, one line per board. Many more
repeat the same install and message code.

**Accepted.** Version 1 includes a board eclass that covers both amd64 and
SBC systems by design.

**Proposed.**

| Eclass | Provides |
| --- | --- |
| `joetoo_board` | The board list, `IUSE`, `REQUIRED_USE`, and a function that sets the selected board or boards |
| `joetoo_install` | `BUILD` and `BPN` files, and recursive installation that keeps executable modes |

The underscore follows the existing `joetoo_license` eclass.

An ebuild says how many boards it accepts before it inherits the board
eclass. Current packages need these modes:

| Mode | Used now by |
| --- | --- |
| Exactly one board | `sbc-headless-meta`, `sbc-status-leds`, `sbc-boot-config`, `raspi-boot-firmware` |
| Exactly one board when `USE=sbc` is set, otherwise `generic-amd64` | `joetoo-platform-meta` |
| One or more boards | `qemu-tools`, `kernelupdate` |

`raspi-boot-firmware` also needs a subset, because it supports eight boards.
`kernelupdate` also accepts `domU`, which is not a board, so an ebuild must be
able to add its own names.

**Constraint.** An eclass cannot read installed `.bsp` files to build `IUSE`.
Portage requires ebuild metadata to be the same on every machine, whatever is
installed. The eclass therefore holds its own copy of the board list.

**Proposed.** A maintainer tool generates that list from the `.bsp` files and
fails if the two differ. This keeps one source of truth without breaking the
metadata rule.

**Open (step 1.5).** Whether boards should become a `USE_EXPAND` variable.
It would read better in `make.conf`, but every flag name would change on every
system. Repair steps of Version 1 keep the current flag names unless the maintainer decides
otherwise. Beyond initial repair, Version 1 may require USE flag modernization to properly implement a converged/unified system of managaing board/platform identity and configuration across all supported sbc and amd64 variants. So, there may need to be a preliminary version 1 release that "just gets it working again," followed by a more complete version 1 implementation that achieves first implementation of the unified approach.

## 6. Package layout and dependencies

**Proposed.**

- A `cross` USE flag controls crossdev, rust-bin, dtc and other dependencies
  that only the `cb-` commands need.
- Generic content stays in the package. Content from live systems is never
  packaged.
- Legacy package messaging techniques span multiple generations of former joetoo standards and they pre-date the availability of the new j_aar() function and updated members of the joetoo AAR family of functions. joetoo-build-tools will employ the new j_msg/emit messaging tools and the AAR methodology, with efficient use of j_aar and family.

**Open (step 1.5).** What happens to `/etc/crossbuild-tools`,
`/etc/joetoobuild-tools` and `/root/.cb-config`. Existing images contain these
paths, so old images must still be updatable. The choice is between keeping
the old paths and reading both for one release.
- `/etc/crossbuild-tools`and `/etc/joetoobuild-tools` are configuration directories for the legacy root-owned scripts. Among other files located here, several parts of the legacy systems are designed to employ the gentoo eselect api to configure a symlink to one of several candidate configuration files, to determine system behavior.  This ability should be preserved, by unification or namespacing of the associated configs and eselect modules.
- `/root/.cb-config` is a precursor configuration file the purpose of which is subsumed by .bsp files discussed above.

## 7. Invariants

- all jb- and cb- scripts impelement (possibly tailored) portions of the standard new system build process as defined in the [gentoo handbook](https://wiki.gentoo.org/wiki/Handbook:Main_Page), generally in the same order as the functional steps are described in the handbook.
- An action's own exit status is preserved and reported separately from any
  failure to print a message.
- A step that destroys data confirms first in interactive mode, and names the
  device or file.
- A command sequence and its descriptions have the same length.
- `cb-` commands never write outside the selected board image, the crossdev
  directories they own, their status files and the stockpile, except where
  the user names a device to flash. Step 1.2 confirms this list against the
  source.
- Build tools never copy private custom content into the package, a log or a
  shared image.

## 8. Version 2 considerations

- Board files for amd64 machines, and one board workflow for both sides
- Running a board image under QEMU as either a close replica or a faster,
  binary-compatible machine
- Bootloader installation, which `cb-mkdev` leaves to the user today
