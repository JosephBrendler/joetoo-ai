# Step 1.9 — Supplemental BI build-info reporting: baseline and acceptance plan

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition (2026-12-04):** existing checker baseline validated; the maintainer
approved displaying built, installed and running identities in both status
commands. Supplemental reporting candidate and personal source review remain
pending until the separate post-application evidence is recorded. R1–R6 remain
accepted; their administrative closure is signed/pushed at
`195cd2da777b8e02325c27f61e664f459bd9eda3` (documentation only).

**Subsequent disposition:** all BI.4–BI.12 gates completed; native and
personal source acceptance signed/pushed at `942e3c9`. See
[BI final acceptance evidence](step1.9-BI-build-info-acceptance-evidence-2026-12-04.md).
The original baseline and pending-gate plan below are preserved as historical
evidence, not as current dispatch.

## Baseline identity and previous evidence

- Branch `task/joetoo-kwin-step1.9-runtime-integration`, clean working tree
  reported by the maintainer; signed HEAD above verified remotely.
- [Native build integration evidence](step1.9-native-build-acceptance-evidence-2026-12-04.md)
  already established real native-X11 provenance using staged KWin 6.7.6
  records, not a production package installation.
- [R1–R5 evidence](step1.9-R1-R5-runtime-acceptance-evidence-2026-12-04.md)
  recorded Pylint 10.00/10 and expected missing-development-record warnings.
- [R6B acceptance](step1.9-R6B-acceptance-evidence-2026-12-04.md) records
  1,175 Python and 180 JavaScript regressions, 25 installed POC components,
  native acceptance and six-file personal review. No R6 reopening.

## BI.1 — actual checker lint, tests and installed parity

Maintainer ran `validate_scripts libexec/joetoo_kwin_build_info.py -lC` on
`gmki91`, validator 1.0.22. ShellCheck and Pylint detected; actual Python check
reported `Your code has been rated at 10.00/10` and `result: (Ok)`. Real
0m0.826s, user 0m0.802s, sys 0m0.024s. Total 0.929s.

`python3 -B -m unittest discover -s tests -p test_kwin_build_info.py -v`:

```text
test_invalid_record ... ok
test_match ... ok
test_other_package_and_ambiguous ... ok
test_record_and_optional_x11 ... ok
test_revision ... ok
test_running_stale ... ok
test_running_version ... ok
test_upstream ... ok
Ran 8 tests in 0.005s
OK
```

Source and installed `~/.local/libexec/joetoo_kwin_build_info.py` compared equal.
Both SHA256 values:

```text
4da6be43ab593cc2f08bfd761742664d431e8ef46b093fc4c824c019ddb0e268
```

This is the original 159-line helper, not the BI reporting candidate.
Reviewing the original listing and running lint do not by themselves constitute
explicit personal acceptance of the revised helper.

## BI.2 — actual positive native provenance check

Both staged records were present (Wayland 131 bytes, native X11 134 bytes,
mode 0644) at the original B1–B4 scratch staging image. Their schema-1
contents and the exact host-root `qlist -IveC --root /` queries agree:

```text
kwin_wayland: SDK KWin, version 6.7.6, package kde-plasma/kwin-6.7.6
kwin_x11: SDK KWinX11, version 6.7.6, package kde-plasma/kwin-x11-6.7.6
kde-plasma/kwin-6.7.6
kde-plasma/kwin-x11-6.7.6
Severity: 0
Result:   built=kde-plasma/kwin-x11-6.7.6; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6
```

The actual installed helper's `check(Path(records))` contacted the current
session-bus owner and installed package database. Only native X11 was checked
live. This does not prove which native effect binary is currently loaded.

## BI.3 — actual negative native provenance check

Maintainer copied both records into a disposable private scratch directory,
then used `jq` to replace only the copied X11 record's `sdk_version` with
`0.0.0` and `package` with `kde-plasma/kwin-x11-0.0.0`. The actual installed
helper was invoked with `--development` and the disposable record-directory
override. No installed package, running compositor or original staged
record was altered.

```json
{
  "schema": 1,
  "compositor": "kwin_x11",
  "sdk": "KWinX11",
  "sdk_version": "0.0.0",
  "package": "kde-plasma/kwin-x11-0.0.0"
}
```

```text
joetoo-kwin: ERROR: KWin SDK mismatch (built=kde-plasma/kwin-x11-0.0.0; installed=kde-plasma/kwin-x11-6.7.6; running=6.7.6). Rebuild from source: emerge -av --usepkg=n dev-util/joetoo-kwin; restart graphical session.
Exit status: 2; expected: 2
PASS: incompatible SDK refused
```

This is a negative control using the real running version and installed CPV,
with intentionally false build metadata; not an actual incompatible SDK build.
It proves the decision boundary, not a real KWin upgrade or stale process.

## Remaining BI gates (not yet claimed)

- BI.4: complete-source preflight, actual per-file lint and full regressions.
- BI.5: POC update/check, three changed installed components match source,
  25-component inventory unchanged.
- BI.6–BI.8: startup accepts genuine staged matching metadata; both service
  and CLI status independently display a match with all three identities.
- BI.9–BI.10: incompatible copied metadata produces ERROR in both reports;
  service/registry state and their return codes remain meaningful. Missing
  development records remain explicitly UNVERIFIED, never a false match.
- BI.11: service startup and CLI graphical mutation guards continue refusing
  incompatible metadata; no launch, package upgrade or KWin restart required.
- BI.12: maintainer's personal review of helper, CLI and OpenRC service changes;
  record actual candidate results and signed checkpoint before PR/merge.

Production installed records, both compositor variants and exact installed
native-effect loader verification remain Phase 2 packaged-path QA. See
[HANDOFF](HANDOFF.md) for the authoritative next transition.
