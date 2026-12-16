# Maintenance runtime and tool retirement — December 16, 2026 (EST)

## Accepted pre-retirement qualification (maintainer-reported)

The replacement maintenance workflow was accepted on gmki91 at signed
checkpoint `9bf5c70386ae5cdbb64eba91a4c490866afce73d` (T01), following
readability acceptance `9ba8c8556e324ba3124f7ce696839d3d099556bd` and F02
`89e1b3dd0a7d292edad5c3a74fc75a1a64f6f9ad`. F02 standardizes selected
account overrides at 0600 and verifies publication before shadow retirement.
T01 corrected a test fixture's reliance on inherited umask, not production
archive security. Original T01 test passed under 0022 and failed under 0077;
corrected checkpoint reset suite passed 27/27 under each. The first attempted
restart correctly aborted at the regression gate before service stop.

| Gate | Observed result |
| --- | --- |
| Integrated development restart | Python 1332 PASS (216.482 s), JS 180 PASS; new broker PID 1930398, owner `:1.5697` |
| Legacy migration | 25/25 verified archived inputs: two CLI/service shadows retired, account replaced, 22 private files retained unchanged; independent byte, mode and identity checks PASS |
| Development-to-production switch | Python 1332 PASS (201.917 s), JS 180 PASS; packaged broker PID 2099846, owner `:1.5867` |
| Account policy | Actual mode 0600, exact reviewed candidate hashes, 100 ms correlation verified in both running brokers |
| Managed recovery | 57/57 pre-transition managed identities and associations retained; synchronized, ready, no missing/uncertain registered windows |
| Configured inventory | 57 of 59 launch recipes present; yorsqui VNC and opi6plus01 RDP absent before migration, not migration losses |
| Resident/native effect | Resident generation preserved, configured file parity, native managed-close effect available and owned by KWin |

The historical successful request count changed from 67 to 57 on the first
restart, not the managed population. Prior temporary/replaced viewer activity
accounts for historical ledger entries; no exact attribution of all ten is
claimed. The installed runtime remains 0.1.3-r1, not installed 0.1.4. Executable
freshness could not be verified through protected `/proc/PID/exe`; KWin does
not expose loaded script bytes. The maintainer retains private logs and evidence
locally under the runtime-transition directories `transition-_ilyzhjt`
(development migration) and `transition-w7m8epks` (production selection).
The first archive's independent verification passed; no claim is made here of a
separate manual audit of the second archive.

## Approved source-only retirement

Directory-wide validator output showed Pylint findings in seven Python tools
and ShellCheck findings in the numbered interactive proof phase data. Rather
than maintain historical experiments merely because they have tests, the
maintainer approved archival of all eleven RDP/SDL experimental tools and
obsolete test obligations on December 16. The active production implementation,
protocol, curated MANIFEST and live environment are out of scope.

Cloud review at T01 scanned 60 non-document non-test tracked files, the two
native CMake/metadata files and all 74 files under `tests/`, comparing fetched
blob identities to the tree. The identified historical names, interfaces and
consumer references were internal to the two families and their test consumers;
no production or current maintenance caller was found. Current Markdown
references were reviewed; historical records are not rewritten.

| Disposition | Reason |
| --- | --- |
| Seven Stage A tools + four dedicated tests | Historical observation, transport and X11 activity experiments; no current product consumer |
| Four SDL tools | Current production runtime owns registration/placement; obsolete POC adapter assumptions need not be remediated |
| Complete original immediate-placement and development launcher test files | Preserve history; experiment-only CLI/trace tests retire; production real-child tests redirect to direct production functions |
| Original mixed RDP launch test file | Preserve historical smoke cases; keep current production cases and shared disposable transport fixture active |
| Original mixed OpenRC setup test file | Preserve superseded POC installer integration and POC override-only cases; retain current helper and packaged template tests active |
| Active RDP placement tests | Direct current runtime calls, preserve existing broker/process/identity cases and targeted callback/observer/cancellation checks |

Archive indexes: [Stage A](../archive/rdp-identity-experiments/README.md),
[SDL experiments](../archive/sdl-registration-placement-experiments/README.md),
[old maintenance tools](../archive/maintenance-pre-0.1.4/README.md).

## First preflight finding and corrected disposition (v2)

The maintainer's v1 delivery integrity and complete 573-file input verification
passed. All four original active test output pins matched. Fixture A then
refused the remaining installer reference in `tests/test_step1_4b_broker.py`;
no patch was published or applied and no regression was reached. This was an
incomplete retirement inventory, not a production regression. The revised scan
covers all 134 active non-document source/test files and the additional retired
installer/probe names. It identifies only the expected installer-specific
OpenRC suite and registry-copy class, and the standalone historical probe CLI
test. The selector's old account-template pathname is deliberately retained:
it is a current migration provenance lookup at an older Git commit, not an
invocation of a retired tool.

The v2 candidate archives the complete original `test_step1_4b_broker.py`
in the old maintenance archive, removes only its final installer-specific
class (one test) and keeps all sixteen current broker integration tests byte
identical within the retained class. It also moves `test_step1_3b_cli.py`
(one test of the already archived correlation probe) into that archive.
The new preflight reports all remaining obsolete references together rather
than stopping at the first match. The strict rejection gate is retained.

## Qualification and remaining work

This record accompanies a retirement candidate, not a claim of applied or
published archival acceptance. Full-source isolated preflight must verify
original bytes/modes, actual nested patch application, archived byte/mode
parity, no active obsolete dependencies, unchanged MANIFEST/runtime and full
active Python/JS regression under 0077. The resulting active test counts are
new measured baselines, not required to equal the historical counts above.
The maintainer reviews the generated patch, applies, verifies and records
actual results before signing/publishing. No native restart is needed.

Remaining: retained `joetoo-kwind-configure-openrc-user` Pylint and readability
stabilization; separately generalize the locally preserved archive inventory
helper; consolidate skill guidance SK01–SK09; integer-scale Wayland/XWayland,
native X11 and installed 0.1.4 acceptance and release. No fleet rollout or V2
opening claimed.
