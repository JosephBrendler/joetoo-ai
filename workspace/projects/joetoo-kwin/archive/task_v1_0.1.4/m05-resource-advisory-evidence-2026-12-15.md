# V1 0.1.4 — M05 resource advisory implementation and acceptance

December 15, 2026 (EST). Maintainer-reported native and headless results;
[scope](SCOPE.md), [M01–M03 native evidence](native-corrective-acceptance-evidence-2026-12-15.md).
Source base `2a1e5563ae0ed966f8dbef940a13cabcd0054cc6`, maintenance branch.
M05 seven-file candidate remains uncommitted at this evidence capture.

## Original resource investigation

New Dolphin's private application log retained the Solid fstab watch
failure (Too many open files). An ordinary-user empty inotify allocation
failed with EMFILE at `fs.inotify.max_user_instances=128`. Other observations:
`max_user_watches=257412`, `max_queued_events=16384`, process soft/hard
NOFILE 1024/4096, shell 4 FDs, Dolphin 35, Konsole 33; system file-nr
26150 allocated of 3247944 maximum. The maintainer increased only the
instance limit to 512; repeated allocation succeeded. This supports instance
capacity exhaustion, not the number of watches or a system-wide descriptor
shortage. Existing failed watches need not be automatically reestablished.
The maintainer configured `fs.inotify.max_user_instances = 512` in local
`/etc/sysctl.d/99-inotify-local.conf`; active setting observed, reboot
persistence not tested. No package-required limit or automatic repair.

## Candidate contract and delivery

Read-only point-in-time empty instance probe before confirmation and each
actual adapter call in open_plan; immediately close descriptor, no watches.
Classify probable instance exhaustion using EMFILE, RLIMIT_NOFILE and actual
ordinary FD allocation; distinguish process FD limit, ambiguous, ENFILE,
ENOMEM and unavailable results. Healthy silent; identical warnings once per
mission; fail-open through existing `j_msg` policy. Validated current limit,
bounded doubled suggestion, literal temporary sysctl command and persistent
administrator guidance only on appropriate diagnosis. No privileges, writes,
watchdog, broker changes, recipe changes, dry-run probing or launch veto.

Bundle `joetoo-kwin-v1-0.1.4-m05-inotify-v1.zip`, SHA256
`856427caf257eeba6027317862d0a5af4c7a740b8bd64666764a6fb674508b8a`.
Producer 14 focused tests and synthetic nested fixture passed; producer
full-source limitation resolved by maintainer complete-source preflight.
Archive/extracted checksums, six exact input blob/mode pins, all seven
isolated and actual application messages, exact post-application bytes/modes,
Python/Bash syntax and generated patch checksums passed. Original patch
+463 lines (7 paths), no removals. Isolated tests 14/14 (0.044 s) and
11/11 full-source orchestration (6.440 s). Real checkout unchanged by
preflight; actual apply was separate. Three shell validator missions passed
(contextual launch library 0.804 s, contextual CLI 5.214 s, direct CLI
4.762 s). Python C0301 at line 159 (106/100), score 9.94/10, led to one
formatting-only maintainer correction. An intermediate malformed f-string
and strict original byte-verifier refusal were not accepted as qualification.
Final attached complete source reconstructed the original SHA and established
complete-module AST equivalence; revised verifier checked all seven working
paths while preserving original bundle and generated manifests. Final
Pylint 10.00/10, actual checking output, 0.862 s. No other source change.

### Final working source identity (SHA256; all modes 0644)

| Project-relative path | SHA256 |
| --- | --- |
| libexec/joetoo_kwin_launch_resources.py | `b1f8b423ab02d055490356d4b57eb1403a36e86e1aeb25fa934d38bb22ebe8f9` |
| libexec/joetoo-kwin-launch-functions | `9f13c104acfe73c1a884dedda41b03162fcfb30801735161d199b7864d508513` |
| docs/configuration-reference.md | `5432bdb5828bf644fd94106e3599b35deedf7886cb5ef3080e05cf01305aab74` |
| task_v1_0.1.4/SCOPE.md (before this evidence consolidation) | `392b513a251f7ecd726c25c37d4bdb6299eb254e65e17a172fb9a2b778b59004` |
| tests/test_step1_5c_launch.py | `9ed657438bd5ef1e754aa8412e069424cce46d9f813765f12bff9a405f6e0f39` |
| tests/test_step1_5c4_launch.py | `2062e97bdecd8c2c5f1aa8c3a89d206ff1a7f49e1f7cba31fbd4fd9cf87b7bb1` |
| tests/test_m05_inotify.py (new) | `7a5f515b85dfd532883e7e27dfab50e52d1ebba8c5a3224a6aaf2aa4dee0059f` |

Original resource-helper SHA256 before formatting was
`381ae86b43d25f75689ce9615fcf5cf74bdcb469d01aef030757f547c0720faf`.
Only that file changed relative to the M05 delivery; the subsequent
consolidation intentionally updates task documentation separately.

## Final regression qualification

| Mission | Result |
| --- | --- |
| Revised exact bytes/modes and full syntax | 7/7; PASS |
| Focused M05 | 14/14; 0.059 s |
| Mixed launch orchestration | 11/11; 6.562 s |
| Complete Python | 1310/1310; 223.063 s |
| Complete JS | 180/180; 229.887 ms; no failures/skips |
| Git whitespace | PASS |

The 15-test increase is 14 focused tests and one orchestration test; focused
counts are subsets. Negative cases cover both EMFILE interpretations, other
errno, unavailable imports/symbols, invalid/boundary limit, cleanup,
malformed response, reporting failures, warning deduplication, post-confirm
rechecks, cancellation and offline dry run. No previously accepted test was
removed. All seven intended working paths remained unstaged at this point.

## Native probe, controlled exhaustion advisory, launch and closure

The actual ordinary-user helper returned `{ "state": "available", "warning": null }`
at kernel limit 512. In a disposable Python process the maintainer injected
only `inotify_init1()` returning -1 with errno EMFILE; actual RLIMIT_NOFILE,
ordinary FD allocation/close and live sysctl read remained real. It returned
`instance-limit`, current_limit=512 and suggested_limit=1024. Warning explained
probable instance exhaustion, possible KDE monitoring failure, closing unused
apps, administrator's literal `sysctl -w fs.inotify.max_user_instances=1024`,
temporary/persistent policy and continued launch. The kernel limit before and
after remained 512. This is simulated instance-allocation failure, not actual
re-exhaustion or a recommendation to increase a healthy host's limit.

At 15:57:31 the checkout CLI launched a temporary Konsole/btop on desktop 1
slot 1, layer over. Registered win-072, PID 655205, UUID
`7c96b439-31b0-42f9-8c49-a826c0892f95`; registration request
`6cdda46893e24706b64c40e94a27b336`, placement
`b9ca0b44e41b480dbc4c834f1a8d12eb`. Requested (19,32),1785x972;
before (664,354),803.8333333333335x440.16666666666674; after
(19,32),1784.666666666667x971.8333333333335, non-tiled/non-fullscreen.
Layout `e31a9e7f33a848648a5352227ebbfdcd` SUCCEEDED; geometry unchanged
by stack operation, stacking/focus verified, 1/1 complete, zero failed/skipped.
No inotify warning on terminal or private CLI log. Existing exposure and
KWin freshness warnings retained; not M05 failures. Registry after launch:
58 present, 63 observed, revision 5325, synchronized, recovery ready,
67 successful requests, no other request states, no active layout/close,
no viewer cleanup uncertainty. Same observation source as preceding tests.

Maintainer closed only this window using titlebar X. Follow-up `ps` confirmed
PID absent, ListManaged omitted win-072, and `-i win-072` returned UNKNOWN
(no positively registered record). Registry after close: 57 present,
0 missing/uncertain, 62 observed, revision 5326, synchronized, same source;
67 successful requests, zero pending/running/failed/timeout/ambiguous,
placement OK, recovery ready, no active layout/close or viewer cleanup
uncertainty. `-s` corroborated; private CLI log 0600, owner ordinary user,
7023 bytes. `-V` continued reporting installed 0.1.3-r1 metadata and protected
freshness caveat. No restart or sysctl mutation for M05 qualification.

Disposition: M05 development acceptance on gmki91 complete. Controlled
exhaustion path and real healthy launch both passed. No forced depletion
of the graphical user's resources, reboot or cross-platform/install claim.
Proceed to signed corrective checkpoint, then maintenance tooling work
per [HANDOFF](HANDOFF.md). Original evidence remains private; no raw logs
or secrets are included in this public record.
