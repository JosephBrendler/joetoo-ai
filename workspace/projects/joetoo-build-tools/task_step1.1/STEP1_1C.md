# Step 1.1c: repair the cb- workflows

The `cb-*` and `finalize-chroot-*` scripts stopped working because the current
headers removed or changed functions they call. This step restores those
functions in one new file, `cb-compat-functions`, instead of converting every
script now. It works with the released `script_header_joetoo` 1.1.0 and needs no
unreleased header change.

**Differs from the development plan:** the plan moves the scripts to `run_array`
and the shared command line in this step. That conversion now comes later, one
script at a time. The file is deleted when the last script is converted.

## Changes

| File | Change |
| --- | --- |
| `cb-compat-functions` | New. Old message, command line, status file and sequence functions |
| 27 scripts | Source it after the main header; default verbosity 3 becomes 5 |
| `cb-populate-env` | Board settings go to `/usr/<TARGET>/root/.cb-config`. They went to the workstation's own `/root/.cb-config` |
| `cb-populate-env`, `-img`, `-upd` | Copy the workstation's installed headers into the image |
| `mkenv-files`, `mkimg-files` | Five old header copies removed; the installed ones replace them |
| `cb-mkupd` | Calls `cb-chroot-upd`; three extra descriptions removed; own status file instead of sharing `cb-mkenv`'s; two misspelled calls fixed |
| `cb-mkdev` | Answering "no" at layout selection now stops. It used to continue to partitioning. Missing `-o` now shows usage |
| `cb-flash-device` | Misspelled header name fixed |
| `cb-dashboard` | Reports read-only or read-write for ordinary mounts |
| Layout config templates | Verbosity uses the current scale. Installed files with `verbosity=3` still work |

Options are unchanged, including `-i` and `-n`. A failed step stops the
sequence, and `-r` runs that step again.

## Evidence

`tests/test_step1.1c.sh` replaces every workflow step and system command with a
stub: 23 checks. It has not been tested with real images, devices, chroots or
Portage.

## Transfer to joetoo-upstream

`cb-compat-functions` must be executable, because the ebuild installs executable
`cb-*` files. Delete the five old header copies there too.
