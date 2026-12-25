# Step 1.1a — import record

**Source.** `joetoo-upstream` commit
`a17b932e140f666c8289d8602dd132b36ca299d1`, taken from Git objects, so local
uncommitted edits are not included.

| Upstream | Here | Imported | Left out |
| --- | --- | --- | --- |
| `dev-build/joetoobuild-tools` | `joetoobuild-tools/` | 52 | 19 |
| `dev-sbc/crossbuild-tools` | `crossbuild-tools/` | 198 | 34 |

[import-baseline.tsv](import-baseline.tsv) gives the SHA-256, Git mode and
upstream path of each imported file. It records the import and does not
change when the files are repaired.

## Left out

[import-excluded.txt](import-excluded.txt) lists all 53 files.

| Files | Reason |
| --- | --- |
| `joetoobuild-tools/archive/` (8) and the archived raw disk layouts (25) | Superseded |
| Saved output of scan and test tools (4) | Describes real machines on the maintainer's network |
| `testing/*.bak` and `*.bak2` (2) | Backup copies |
| `cb-layout-device_nvme.luks.georgetesting.conf` (1) | Personal test configuration |
| `cloudsync.conf`, `distcc/hosts`, `resolv.conf`, `conf.d/net` and server certificates (13) | Belong to the maintainer's network, not to the tools |

The last group is still needed by the released packages. A search found
public certificates only, and no private keys.

**Consequence.** These directories are not complete copies. Transfer repairs
back to `joetoo-upstream` file by file or as a patch. Never replace an
upstream directory with one of these, because that would delete the files
listed here.

## Known condition

The import is unmodified, so upstream whitespace errors are present and
`git diff --check` reports them for this commit only.

`joetoobuild-tools` holds two different versions of `finalize-chroot-sys`: one
at its top level and one under `content_for_mkenv_generic_amd64/usr/sbin/`.
Step 1.1b determines which one a new system receives.
