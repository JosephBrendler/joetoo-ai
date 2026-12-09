# Step 1.9 — native C++ remediation evidence, 2026-12-03

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

## Scope and custody

Maintainer accepted native remediation and F1, then signed/pushed `ad76ab0`
(documentation, +145/-30) and `c5388fc` (three native sources, +15/-6).
Both signatures verified through GitHub; source commit parent is `ad76ab0`.
Baseline before native patches: `1ce72e85e9d68c5002436db0f9ca4ab03bb60eb5`.
Final source commit: `c5388fcc3e817cbb6fbcaa7ff65c003c43fa308c`.
Tree: `dc85cffb95fb2f16c1411bb2cc77399be7b1438c`.
This records maintainer-provided terminal evidence, not a new live test or
installation. At this historical checkpoint the comment/readability count
was **24/27**, #24–#26 open. The later final acceptance is recorded in
[native readability acceptance evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md).

| File (mode 644) | Final SHA-256 | Git blob |
| --- | --- | --- |
| adapter.cpp | `ddbdcd0e863211cffee2b5cc1db05424a922230d541416f1dbb8d5924d1f94c8` | `d672190ffffa7a15622ac4daab5f7b033d595428` |
| x11.cpp | `5bba5cc497f0da7fa65ea8bdbe45420ef1c92d2e91ec530ccd6c59664888267d` | `ee76916146cb3fd1b2b0ae142acf025415dd7ae2` |
| channel.h | `576d8d235bb80d8d282a5051a8ad2d3547281b3ef993206c31a40d2e5001e6a0` | `aaec1d5fcaeb101a7c6b8442bea1bc6e2fab3573` |

Unchanged validation inputs: CMakeLists.txt SHA-256
`ccea3c04e92493c4858f832a63577d0b3c70e89b53908f16038cef6449a8792c`,
metadata.json `f49240f4d5ac296fd93f2d759ea60710adc3807b94f9edf97ea7bb9cb70e69e6`,
`tests/test_managed_close_native.py`
`c5b04a377a97c69a6b7abc35be4258c83da20899ab83b4189ed6bcf8200b64a0`.

## Baseline and analyzer reconciliation

Cppcheck 2.20.0, CMake 4.3.4, GNU Make 4.4.1, GCC Hardened 16.2.1,
Qt 6.11.3, XCB 1.17.0, glibc 2.43, KWin/KWinX11 6.7.6. Wayland and
native-X11 configure, AUTOMOC, compile/link passed; no installation/loading.
Wayland build used distcc (adapter and its generated moc unit remotely on
gmki92); native-X11 build restricted distcc to localhost. GCC default GNU
C++20 explained absence of explicit standard flag. Both configure runs
reported KDEInstallDirs ordering warnings; B1–B4 remain separate.

| ID | Verified disposition |
| --- | --- |
| V1 | Installed Qt macro and generated moc guard both 69; analyzer-only `-DQ_MOC_OUTPUT_REVISION=69` resolves preprocessor error. |
| V2 | Exhaustive profile removes helper's normal branch-limit report. |
| V3 | Original database and extra command-line `-I` left factory unexpanded; derivative database reclassifies only adapter SDK include. Wayland output 19,515 lines/212,375 bytes -> 32,392/404,067; X11 28,446/350,101. Real factory bodies and correct variant predicates visible. |
| V4 | Preserve full logs, separate SDK diagnostics from owned source; 31 Wayland and 11 X11 external findings. No global suppression. |

Original database SHA-256: Wayland `b5ea415425734b11dc5c8c2fd83c015208a82d5dddbc0d9492c5456c1c47803d`, X11 `66575f04471a55816b9923175c80a112c1cbe263211b77172018e765814b570b`.
Both actual SDKs declare `internalId() const`; direct base header search
found no competing `valid()` declaration. The actual glibc CMSG_FIRSTHDR
contains C casts. Cppcheck preprocessing also expands CMSG_DATA into
pointer casts despite the installed macro dump using `__cmsg_data`; exact
conditional/model origin not established. Retain standard CMSG macros and
memcpy into a local ucred; no hand-written pointer arithmetic.

## Approved remediation

| ID | Original location / rule | Actual change |
| --- | --- | --- |
| M1 | x11.cpp:136 constVariablePointer | const pointee for property values |
| M2 | adapter.cpp:109 constVariablePointer | const pointee for XCB event |
| M3 | adapter.cpp:128 constVariablePointer | const matching-window pointer |
| J1 | adapter.cpp:255 functionStatic | private valid() static, same body |
| J2 | adapter.cpp:184 useStlAlgorithm | retain independent nonce generation loop; rationale and directive |
| J3 | channel.h:20 cstyleCast | retain CMSG_FIRSTHDR; rationale and directive |
| J4/J5 | channel.h:23 cstyleCast/dangerousTypeCast | retain CMSG_DATA and memcpy; rationale and multi-ID directive |
| F1 | channel.h ancillary buffer | separately approved alignas(cmsghdr); no change to size or credential checks |

Increment 01 +13/-5 in three files. Increment 02 +2/-1 only channel.h.
Three localized directives suppress four findings. Independent negative
controls in both variants observed exactly those four findings; enabled
analysis returned no owned-source diagnostics. Final targets: adapter.cpp:186
useStlAlgorithm; channel.h:23 cstyleCast; channel.h:30 cstyleCast and
dangerousTypeCast. Helper-only analysis (without inline suppressions) returned
zero diagnostics, as the shared-header findings were adapter-context specific.
Both adapters reported 172/186 active checkers; not a coverage score.

| External SDK rule | Wayland | Native X11 |
| --- | ---: | ---: |
| uninitMemberVar | 8 | 0 |
| noExplicitConstructor | 11 | 4 |
| returnByReference | 12 | 7 |
| Total | 31 | 11 |

Adapter exit 2 expected due to external diagnostics; helper exit 0. Both
increments independently passed exact input/candidate hashes, modes, actual
Git apply, whitespace, two native builds, factory/moc checks, and 65 focused
regressions without skips (lint 2.774 s; aligned 2.768 s). Baseline 65 tests
in 2.786 s. Kernel credential availability test passed on gmki91; isolated
XCB wire tests passed. No new live compositor proof, exhaustive runtime proof
or installed-image acceptance inferred. The reported transcript contains
actual application and independent post-validation; original fixture log
was not supplied in full. Do not invent its counts or patch hashes.

## Reproduction and retained evidence

Original delivery `step1.9-native-cpp-remediation-v1.zip`, extracted in
`~/Downloads/step1.9-native-cpp-remediation-v1/`, contains the strict original
`validate_native.py` (SHA-256
`60769881aba8d8326e08e6e7b861f18246a3b8ecd5d8a3ebdc183fe97e8f4f28`),
preflight and application scripts and generated manifests after successful
preflight. Retain that bundle and logs; no duplicate historical code needed
in the curated source tree. Reported independent validation directories under
`~/scratch/joetoo-kwin-cpp-audit/`: `lint-validation-esehpq5j` and
`aligned-validation-5urll91r`. Raw reports include adapter negative controls,
SDK diagnostics, helper checks, checker reports, build and regression logs.
The reusable project wrapper `../tools/joetoo-kwin-cppcheck` and repository
skill `joetoo-cppcheck-remediation-procedure` derive from this procedure;
new wrapper validation is a separate gate, not implied by the old runs.

At the remediation checkpoint the next action was #24–#26 commentary and
individual maintainer acceptance; this was subsequently completed at
`6b972b9`. See [native readability acceptance evidence](step1.9-native-cpp-readability-acceptance-evidence-2026-12-03.md).
B1–B4 remain a separate build-policy increment; source transfer, ebuild
and packaged-path native acceptance remain pending.
