# joetoo-build-tools — Version 1 development plan

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

The [architecture](ARCHITECTURE.md) defines the product. This plan defines the
order of work and the scope of each step. Step status lives in the table here,
and the [README](README.md) names the next actor.

The maintainer opens each step, applies and commits patches, runs native
tests, and performs every upstream transfer and release. When a step opens, it
gets its own directory, such as `task_step1.1/`, holding its `HANDOFF.md` and
evidence.

## Steps

| Step | Result | Upstream release | Status |
| --- | --- | --- | --- |
| **1.0** | Project directory and baseline documents | None | In review |
| **1.1** | Upstream source imported; both current packages work again | `joetoobuild-tools` 0.0.27, `crossbuild-tools` 0.14.20 | Not opened |
| **1.2** | Comparison of every duplicated function, and the library interface | None | Not opened |
| **1.3** | One merged source tree using one shared library | None | Not opened |
| **1.4** | Board file format, checker and 21 SBC board files | None | Not opened |
| **1.5** | Eclasses and ebuilds | First `joetoo-build-tools` and `joetoo-bsp` ebuilds, as candidates | Not opened |
| **1.6** | Native qualification and first release | `joetoo-build-tools`, `joetoo-bsp` | Not opened |
| **1.7** | `qemu-tools` reads board files | `qemu-tools` | Not opened |
| **1.8** | Other packages adopt the board files and eclass, one at a time | One per package | Not opened |

Release numbers are the next in sequence and may change.

## 1.0 Project creation

**Scope.** Documents only. No upstream source, code or change to another
project.

**Done when** the maintainer has reviewed and committed the documents.

## 1.1 Import and repair

This is the step that brings `joetoo-upstream` content into this directory.
It makes the current packages usable without waiting for the merge.

### 1.1a Import the baseline

- The maintainer picks the upstream commit and copies in
  `dev-build/joetoobuild-tools` and `dev-sbc/crossbuild-tools`, unmodified.
- Leave out release tarballs, `archive/`, saved output such as
  `scan_remotes.output`, and anything private. The outputs describe real
  machines on the maintainer's network.
- Record the commit and a checksum for each file. Confirm byte parity and
  file modes before any edit.

`qemu-tools` is imported in step 1.7, when work on it starts.

### 1.1b Repair `jb-mksys`

First because a new livecd install probably fails today.

- Install every header file that `script_header_joetoo` needs. The list now
  omits `_uiassets` and `_registries`.
- Capture and report the rsync exit status in `install_files_from_source`.
- Remove the second `run-dispatch-conf` from `finalize-chroot-sys`. It
  overrides the correct one and uses the wrong root.
- Draft a corrected ebuild `SRC_URI`, which Portage now reads as a single
  file.

### 1.1c Repair the `cb-` workflows

Applies to `cb-mkenv`, `cb-mkimg`, `cb-mkupd`, `cb-mkdev`,
`cb-layout-device`, `cb-flash-device`, `cb-mktemplateimage` the three
`finalize-chroot-*`, AND `cb-dashboard` scripts, where each item occurs.

- Replace calls to the removed `validate_status_file` and
  `display_configuration`.
- Move from `run_sequence` with one argument to `run_array`, keeping step
  numbers and resume behavior.
- Move local option files to the current command line handler, so that
  options such as `-b BOARD` work.
- Move the separate legacy local.cmdline_ argument/usage files which predate the converged form presently used in joetoo_cli_example, into a set if functions in the package's new main script (i.e. either converged external. or converged internal)
- Update default verbosity to the current severity scale.
- Update the calls to the two renamed LUKS helpers.
- Seed images with the workstation's installed headers, not the stored
  snapshot.
- Correct the wrong script name and the mismatched descriptions in
  `cb-mkupd`, and the misspelled header name in `cb-flash-device`.

**Not in scope.** Converting the remaining legacy message calls, moving
functions between packages, or changing board data. The compatibility
wrappers carry the old calls until step 1.3. Where compatibility wrappers do not deliver required functionality, they may need repair or augmentation.

### 1.1d Qualify

- Static: `validate_scripts` syntax and lint on each changed file.
- Stubbed: each workflow reaches its first step, accepts `-b`, resumes at the
  recorded step and stops on a failed step.
- Native, by the maintainer: `cb-mkenv` for one 32-bit and one 64-bit board,
  then `cb-mkimg`, `cb-mkupd` and `cb-mkdev` for one of them, and one livecd
  install with `jb-mksys`.

**Done when** those checks pass and the maintainer has released both packages.

## 1.2 Compare functions and define the library

- For each duplicated function, record what each version does, which behavior
  to keep and why. Include defects found in either.
- Settle the open library questions in the architecture.
- Define how the library learns the target root, board and file locations. Understand clearly why the legacy crossbuild-tools scripts reqire a -B BOARD argument in command line. Decide whether board or platform as a required arg enables unification across sbc and amd64.

**Done when** the maintainer has accepted the table and the interface. No code
moves in this step.

## 1.3 Merge and extract

Work in this order. Each part is one or more patches, and both command sets
work after each part.

| Part | Work |
| --- | --- |
| 1.3a | Combine the trees and remove identical copies |
| 1.3b | Stage3 group |
| 1.3c | Content group and header installation |
| 1.3d | Portage setup group |
| 1.3e | Finalize group, for the chroot scripts of both sides |
| 1.3f | Convert remaining legacy messages, mostly in `cb-layout-device` |

**Done when** no function is defined twice, no call uses the compatibility
wrappers, and the step 1.1d static and stubbed checks still pass.

## 1.4 Board files

- Settle the format, required fields and the open board questions.
- Write the checker and a reader function.
- Create the 21 SBC files from existing data. Compare every value with every
  current source, and give the maintainer a list of conflicts to decide.
  Two suspected errors are already in the source review.
- Replace the board tables inside this project with the reader.

**Not in scope.** amd64 board files, or changes to other packages.

**Done when** each workflow gets the same values as before for every board,
except corrections the maintainer approved, and adding a board to these tools
means adding one file plus its disk layout.

## 1.5 Eclasses and ebuilds

- Write `joetoo_board` and `joetoo_install`, with eclass documentation.
- Write the tool that generates the eclass board list from the board files
  and detects differences.
- Draft ebuilds for `joetoo-build-tools` and `joetoo-bsp`.
- Plan the move from the two old packages: blockers or package moves, old
  configuration paths, and existing images.

**Done when** the maintainer has accepted the drafts and the ebuilds pass
`pkgcheck` and a test install.

## 1.6 Native qualification and release

- Repeat the step 1.1d native tests with the merged package.
- Update an image made by the old `crossbuild-tools`.
- Upgrade a workstation from each old package.

**Done when** the maintainer accepts the release. The old packages can then be
retired.

## 1.7 Adopt board files in qemu-tools

- Import `dev-sbc/qemu-tools`, repair it for the current header, and read
  shared facts from board files.
- Let a configuration name a board and then override machine, CPU, memory and
  core count. That supports both a close replica and a faster
  binary-compatible machine.

**Done when** one image runs in each style, or the maintainer accepts a
documented QEMU limit.

## 1.8 Adopt in other packages

Follow [STAKEHOLDERS.md](STAKEHOLDERS.md). Each package is a separate task and
release, opened by the maintainer. A package can stay as it is without
blocking the others.
