# Step 1.9 — SFTP remediation and readability acceptance (#20–#22)

Date: 2026-12-03; maintainer host gmki91; repository JosephBrendler/joetoo-ai,
project `workspace/projects/joetoo-kwin/`, branch
`task/joetoo-kwin-step1.9-packaging-integration`.

## Authority and checkpoints

- `dae0cb6f0eff53210dd9528dabdee5072f2f4f32`: clean original baseline,
  VNC lint evidence complete. Maintainer confirmed original hashes, index
  modes 100644 and working permissions 644; Python 3.14.10, pylint 4.1.3,
  astroid 4.3.4, validate_scripts 1.0.22.
- `b2950dfbdb064b46ca1eeb0d599f4d896f640e1c`: maintainer signed, signed off and
  pushed SFTP pylint remediation (5 files, +208/-24).
- `954276970fdf4bcec15a495874104d66ae40022c`: maintainer signed, signed off and
  pushed comment/readability acceptance (3 files, +391/-78).
- `ab8a6694c6949520698afe2a195f29a0f2ae0fa4`: maintainer signed, signed off and
  pushed next audit prompt targeting `joetoo-kwin-resident.js` only.
  Attached prompt bytes match the committed blob exactly.

Maintainer explicitly accepted #20–#22. No remaining source acceptance
blocker identified. Audit accounting: **23/27 accepted**, #23 next;
#24–#26 pending; CMake commentary remains outside the production count.

## Original findings and approved dispositions

| Code | Target | Advisory | Capability | Total |
|---|---:|---:|---:|---:|
| C0301 | 4 | 5 | 9 | 18 |
| C0116 | 2 | 4 | 3 | 9 |
| R0912 | 1 | 0 | 1 | 2 |
| R0915 | 1 | 0 | 0 | 1 |
| W0718 | 0 | 1 | 0 | 1 |
| W0640 | 0 | 0 | 2 | 2 |
| Total | 8 | 10 | 15 | 33 |
| Score | 8.86 | 8.89 | 7.86 | |

Maintainer baseline focused tests: `test_sftp.py` 14/14 (4.020s),
`test_sftp_advisory.py` 11/11 (6.690s), total 25/25. Previous accepted
full regression 1,144 Python and 180 JavaScript. Expected after adding the
three proposed contract tests: 16 + 12 = 28 focused; 1,147 Python, 180 JS
(subsequently measured; see below).

## Disposition ledger

- M1 (18) approved: wrap long lines, preserve literal strings and evaluation
  order; maximum 100 columns in all three production files.
- M2 (9) approved: add nine missing function docstrings; comprehensive
  personal block-level commentary audit remains a subsequent step.
- J1 (2) approved: localized `too-many-branches,too-many-statements` on
  `sftp_uri()`; preserve ordered URL validation, fixed redacted diagnostics
  and accepted grammar. Defer decomposition to version 2 review.
- J2 (1) approved: localized `too-many-branches` on `discover_worker()`;
  preserve discovery order, candidate fallback and shared subprocess deadline.
- J3 (1) approved: retain `Exception` at optional advisory CLI boundary,
  with a local `broad-exception-caught` waiver and rationale. Existing
  ordinary exception fallback is fixed redacted JSON and status 0; exit
  and interruption exceptions propagate. The Bash caller independently
  handles helper failure without vetoing launch.
- V1 (2) approved: explicit `query(tool_path, key)` instead of capturing
  the enclosing loop variable; use parameter in TimeoutExpired and runner
  argv; pass current `tool` at both call sites. Retain synchronous invocation,
  closure over deadline, timeout_ms and runner, query order and fallback.
  Original code is operationally correct; change makes data flow explicit.
- F1 approved: retain multiple context managers, and add the requested
  adjacent explanation in this patch, not only in the later commentary audit.
- F2 approved: retain synchronous subprocess.run ownership, timeout and
  failure-classification mechanisms; no detached child acquisition.
- Architecture discrepancy approved for separate documentation correction;
  do not modify ARCHITECTURE.md here.

29 findings corrected; four justified suppressions. Actual final lint 10.00/10 for all three was subsequently
measured locally. No global pylint configuration change. No functionality
correction patch warranted by the bounded probes.

## Relevant contracts and probes

Original source/caller/test inspection: Bash planner passes raw URI on stdin;
SFTP capability check in `joetoo-kwin-launch-functions` rejects inconclusive
local discovery before confirmation; advisory invoked after confirmation,
its result is informational and does not replace target or veto launch.
`tests/test_sftp.py` covers valid/invalid URI tables, one-pass path encoding,
credential redaction, local plugin-path/package-record/Qt6 discovery and
launch gate; `tests/test_sftp_advisory.py` covers NSS/TCP classifications,
argument vectors, timeouts, and nonvetoing advisory integration.

V1 bounded probe on pinned original and explicit-parameter candidate:
`broken, qt5, qt5, qt6` leads to four commands, in order, with remaining
budgets .09, .08, .07, .06 seconds; identical argv, kwargs and selected
worker. On deadline expiry between Qt version and plugin path queries,
only the first query runs; later tool not invoked and discovery inconclusive.

F1 real temporary-file probes: verify acquired fd using fstat, inject mmap
construction OSError, verify EBADF afterward; on successfully acquired mmap,
inject metadata find ValueError, independently verify mapping.closed and
EBADF. Both return False. Original and final candidate passed. Context
managers enter left to right and exit in reverse; first stream is protected
before mapping acquisition, and both resources close if body fails. No
comparable fdopen handoff defect reproduced. F2: no direct persistent Popen
ownership in these modules; synchronous run with timeout preserved. This is
bounded comparable-pattern investigation, not exhaustive exceptional-path QA.

Three contract-preservation methods added to existing modules:
`test_qt_tool_fallback_deduplication_and_shared_budget`,
`test_qt_shared_deadline_expires_before_second_query` in test_sftp.py;
`test_cli_unexpected_failure_is_redacted_and_nonvetoing` in
 test_sftp_advisory.py (RuntimeError, ValueError, OSError fallback; verify
KeyboardInterrupt and SystemExit still propagate). All pass on original
production sources with new tests and final candidate. These are positive
contract controls, not expected-failure negative controls. No new test module.

## Separate documentation finding / deferred work

ARCHITECTURE.md section 3 SFTP row states that neither advisories nor local
capability veto a valid launch. This contradicts actual preconfirmation
capability gate and test_capability_uncertainty_rejects_before_confirmation.
Suggested separately scoped correction: an inconclusive optional advisory
never vetoes launch; inconclusive local capability discovery prevents
launch confirmation without disproving SFTP capability. Neither is evidence
of authentication or remote usability. No architecture change in this patch.
`joetoo-kwin-template.conf` calls the capability timeout a tool budget;
filesystem discovery itself is not hard wall-clock bounded. Document this
limitation, not an invented guarantee. No demonstrated new functional defect.

## Actual maintainer remediation validation

The original local focused run passed 14/14 test_sftp (4.020s) and 11/11
advisory (6.690s). The v1 remediation archive and checksums passed; nine
ANSI-aware lint-gate controls passed. The isolated real project baseline
passed 14 (3.873s) + 11 (6.732s) = 25/25. All five paths applied cleanly;
exact bytes/modes, compilation, reverse check and approved AST deltas passed.
Actual isolated lint 10.00/10 Ok for advisory (1.074s total), capability
(1.079s), target (0.801s). Candidate 16 (3.952s) + 12 (6.657s) = 28/28.
Concluding preflight: `PASS: SFTP patch, complete local lint and focused regressions; real checkout unchanged`.
Actual application and exact five-path verification passed. Retained corrected
baseline `~/Downloads/joetoo-kwin-sftp-readability-baseline/` verified all
three hashes. Actual working-file lint again 10.00/10 Ok: target 0.776s,
advisory 1.022s, capability 0.834s. Development restart/test passed 1,147
Python (163.299s) and 180 JS (216.800603ms), installer update and restart;
this transcript ends after JavaScript testing, not final installer check.
The maintainer then signed and pushed `b2950df`.

## Complete-file identities and custody

The following SHA256 values identify original, corrected pre-commentary and
accepted readability source bytes, respectively. All modes 100644.

### joetoo_kwin_sftp_target.py

- Original: `2a9bdad4bc37ec9a029ee02b708f2f6ae107efad7754b80d21538455c6a60c00`
- Corrected: `25009c97bd7d4ef1182ecacfe62f667c52aec9858dd97dc954f4198e53e54a48`
- Accepted: `7a49fe5ddef929f1654818a0ab9260f1f5c62edf8ed322d1682026b1148dce07`
- Accepted Git blob: `cacf840d9d990fb2006a7955cf8756f89ad2a0f6`

### joetoo_kwin_sftp_advisory.py

- Original: `4f3cfa9eff2ac5dc4968a47ee7ff333e387d569839cf099210698be9310863d0`
- Corrected: `3a63ba7cda0a75f47ed9776709a2570cba153350196340ec428e00b51a128aee`
- Accepted: `73a8c4c4143fa2b9ad9d250c2a779e3c77c1f36fdbf9e57505055b3587f7f373`
- Accepted Git blob: `cd66dbe01c255c166e8adb47792b25a7f071fdcf`

### joetoo_kwin_sftp_capability.py

- Original: `bd25cf5a2383e886fde6fee887e1dfb759ff35f4e65e211924068f62f76c1ecc`
- Corrected: `bcaeb8413a9f673b885e613d4a60a105f2b52d73330eb2960cde01f04771bfe4`
- Accepted: `8d91f6060c0cfb2bcbd6fbc0176fc53de6556429affc91e165ad1aab82d29bdb`
- Accepted Git blob: `fb05b6cf73b76102da5231df3951877f3901f7e6`

Both accepted test files and the shared Python helper were independently
verified unchanged since `b2950df`. Accepted source blobs were matched to
complete producer candidate files and rechecked against the retained corrected
sources. All three complete executable AST comparisons and compilation passed;
only genuine docstrings and source-location attributes excluded. No new
executable normalization allowed in the readability increment.

- `tests/test_sftp.py`: SHA256 `0eef5fcca2a886698c88894a61c2c87e863407344ddb1d1ef3a841d99a89bf81`, blob `48841c9d949cbbbd7836c6aada23095c0cf532bd`.
- `tests/test_sftp_advisory.py`: SHA256 `fa14225983166adc445907ee70191646fa0fe6db1bf6992d2b771523566bc2cd`, blob `24608b58babd1732ad89a55fe6347d85174a32be`.
- `libexec/joetoo_python.py`: SHA256 `42881f33ec25016b8a9849407d329e83ecd2fe5208f8a444e1146f63be05585d`, blob `cd193347fbd5ce8fee11fe1ecf5af973e637335f`.

## Per-function coverage review

### #20 — joetoo_kwin_sftp_target.py

The module contract and per-import rationales explain the planner's stdin
boundary, reusable validation, normalized URL and redacted diagnostics.
`sftp_uri()` documents the exact lower-case scheme guard, short-circuiting,
ord()/any() and generator mechanics, pre-parser ASCII/structural checks,
netloc rather than lowercased hostname, account grammar, exact @ split,
IPv6 capture syntax/validation and retained spelling, unbracketed partition,
IPv4 validation without alias fallback, omitted vs explicit port, decimal
range checks, path policy, negative lookahead, encoded separator rejection,
strict UTF-8 and once-only decoding, dot segments and reconstruction with
quote(). `main()` explains JSON string framing, stderr, exception order and
exit codes; the entry guard explains import vs direct execution. Existing
complexity waivers remain adjacent and unchanged. Trivial assignments and
fixed error statements within explained blocks need no independent narration.

### #21 — joetoo_kwin_sftp_advisory.py

Module and import comments identify the Bash post-confirmation call and
optional, nonvetoing policy. `resolve()` explains PATH lookup, NSS (not only
DNS), ahosts, runner injection, capture/check/timeout options, status
classification, output parsing, invalid-line handling and deduplication.
`probe_tcp()` explains -n/-z/-w, ceil and outer subprocess timeout, shared
monotonic deadline across addresses, rc/stderr qualification and final
precedence, including empty-batch handling. `advisory()` explains exact
integer bounds, shared URI validation, parsed hostname lowercasing/bracket
removal and explicit port precedence without substituting a launch URL,
numeric bypass, injectable helper selection, separate per-stage budgets,
warning precedence and timeout advice. `main()` explains stdin vs argv,
JSON output and broad ordinary-exception redaction, and its output failure
limitation; the existing local W0718 waiver is preserved. Direct CLI vs
import guard documented. Simple assignments, literal returns and individual
fixed messages are covered by adjacent group explanations.

### #22 — joetoo_kwin_sftp_capability.py

Module/import documentation differentiates this pre-confirmation local
capability gate from the advisory. `worker_present()` explains is_file()
and symlink limits, binary open, nested context acquisition/unwind (approved
F1 protection retained), length-zero read-only mmap, ELF prefix and metadata
marker tests, short-circuiting and candidate rejection. `discover_worker()`
explains exact integer limits and the deadline's restricted scope; None vs
empty lists, QT_PLUGIN_PATH filtering, Path joining, Gentoo CONTENTS search
and obj record right-splitting, candidate verification and record fallback;
Qt tool lookup, walrus binding, Dolphin-derived installation prefix/glob,
ordered tool deduplication, Qt6 requirement, absolute plugin root and
per-tool failure handling. The nested `query()` now has its own contract and
adjacent explanations of explicit tool-path argument, shared remaining
budget, TimeoutExpired and runner options/output. `main()` explains argv,
JSON evidence, status 2 and exception scope; import guard documented. The
existing complexity suppression is retained. Simple return dictionaries
and assignments are covered by the surrounding block comments.

## Separate observations — no functional changes

- The target parser uses the project's token grammar, not full DNS syntax;
  no explicit input-length limit is imposed. The original port initializer
  is assigned again in either authority branch. No normalization of aliases
  or recursive decoding has been added.
- Advisory stage timeouts are not a universal wall-clock guarantee; hostname
  parsing can lowercase aliases for probing, but not change launch URLs.
- Capability evidence uses marker heuristics, not proof of loadability or
  actual SFTP service; is_file() follows symlinks and does not lock identity.
  Qt discovery subprocess deadline does not bound every filesystem action;
  decoding failures from Qt output are not in the per-tool fallback catch.
- Preserve the separately recorded ARCHITECTURE.md discrepancy: capability
  uncertainty stops preflight; advisory uncertainty does not. Do not edit
  architecture here. Preserve the development installer coverage observation:
  the existing 16-file development installer explicitly installs the SFTP
  target only, not advisory/capability. Packaging coverage remains separate.
- No new functional defect is demonstrated by these observations. No scope
  expansion or new live SFTP/network, native or packaged-path verification.

## Readability validation and acceptance

One three-path readability patch (+391/-78), no test or helper changes;
all four approved pylint suppressions preserved; maximum line length 79.
Producer isolated 14/14 tests passed before and after; real mmap acquisition
and inspection failure probes passed; two integration harness imports stubbed
only for standalone test selection. Actual Gentoo lint and fourteen integration
tests were unavailable in producer environment, subsequently run by maintainer.

Maintainer readability archive/checksums and nine lint-gate controls passed;
28/28 baseline focused tests (16 in 3.905s, 12 in 6.589s), all three paths
applied in temporary fixture, exact bytes/modes, compile, reverse and full
executable AST equality for each module. Actual isolated lint 10.00/10 Ok
for all three; advisory 1.066s, capability 0.865s, target 0.811s. Candidate
focused regression 16 (3.918s) + 12 (6.560s) = 28/28. Preflight concluded:
`PASS: SFTP readability patch, complete AST, local lint and 28/28 focused regressions; real checkout unchanged`.
The supplied readability log stops after preflight, not the actual application
command; actual accepted bytes are independently confirmed by committed blobs
and the maintainer's signed/pushed three-file diff statistics.

Final actual working-file lint after readability:

| Module | Original | Remediation | Final | Total elapsed s | Result |
|---|---:|---:|---:|---:|---|
| Target | 8.86 | 10.00 | 10.00 | 0.780 | Ok |
| Advisory | 8.89 | 10.00 | 10.00 | 1.015 | Ok |
| Capability | 7.86 | 10.00 | 10.00 | 0.831 | Ok |

Final `./tools/restart_joetoo-kwind test` on gmki91: service stop, sixteen-file
installer update, old SFTP target backed up at corrected SHA256, unload bridge,
service start, native managed-close effect already available, **1,147/1,147
Python (163.688s)** and **180/180 JavaScript (226.196751ms)** passed; no JS
failures/skips/cancellations. Final reported `Checks done; result: (success!)`.
The excerpt elides intermediate installer-check details, so do not infer
additional file coverage or live D-Bus/registry/native SFTP results. The
maintainer's `git commit -s -S` and push output establishes acceptance
`9542769`; next prompt `ab8a669` was committed and pushed separately.

## Separate follow-ups and next audit

- Correct ARCHITECTURE.md's assertion that capability and advisory cannot veto
  valid launch: capability uncertainty stops before confirmation; advisory
  uncertainty never vetoes. This discrepancy is deferred, not silently fixed.
- Development POC installer explicitly installs only SFTP target (needed by
  broker persistence); advisory/capability omitted. Reconcile runtime lookup,
  packaged paths and inventory with the already-open CLI closure work; the
  16-file development check is not proof of installed CLI/package completeness.
- No fresh native authenticated SFTP, live registry/recovery or packaged-path
  QA is claimed. No demonstrated new ownership defect from the bounded probes;
  preserve synchronous subprocess and context-manager semantics. Version 2
  parser/discovery decomposition remains deferred.
- Skill lessons: preserve ANSI-aware validation; distinguish positive contract
  controls from defect-reproducing negative controls; retain verified corrected
  sources; include explicit ownership rationale when requested. No skill edits.
- #23 `joetoo-kwin-resident.js`: follow the maintainer's prompt at `ab8a669`,
  JSDoc and inline block-level audit, exact baseline, syntax/structural parity,
  focused JS/relevant integration tests, maintainer acceptance. Then #24–#26
  (`adapter.cpp`, `x11.cpp`, `channel.h`) and related CMake commentary.
  Keep source/provenance/runtime-path/packaging gates separate.

## Delivery traceability

- `joetoo_kwin_dae0cb6_sftp_remediation-v1.zip`, `sftp-remediation.patch`
- `joetoo_kwin_b2950df_sftp_readability-v1.zip`, `sftp-readability.patch`
- Both original evidence/manifest/producer logs and checksum lists remain in
  the respective extracted Downloads directories; this record consolidates
  the observed maintainer outputs and producer checks, not raw log archives.

Remediation patch SHA256: `bc673d3162bc572d7e9b88417e34eb4d94da9b1df1bac8fc9686956d08f3ccea`.

Readability patch SHA256: `ffba16a33b268d008e93313eec61d6d74e89cd99bf9f5b67221c24893219d06f`.

### Original finding anchors

```text
file	line	code	disposition	original source anchor
joetoo_kwin_sftp_target.py	18	C0301	M1 wrap	raise ValueError('SFTP URL requires ASCII percent-encoded path data without controls, query or fragment')
joetoo_kwin_sftp_target.py	30	C0301	M1 wrap	raise ValueError('SFTP account must be a plain account token; credentials are prohibited')
joetoo_kwin_sftp_target.py	65	C0301	M1 wrap	if any(ord(c) < 32 or ord(c) == 127 for c in decoded) or any(c in ('.', '..') for c in decoded.split('/')):
joetoo_kwin_sftp_target.py	77	C0301	M1 wrap	print('Invalid SFTP target; use sftp://[USER@]HOST[:PORT][/ABSOLUTE/PATH], without credentials', file=sys.stderr)
joetoo_kwin_sftp_target.py	12	C0116	M2 docstring	def sftp_uri(target):
joetoo_kwin_sftp_target.py	72	C0116	M2 docstring	def main():
joetoo_kwin_sftp_target.py	12	R0912	J1 local waiver	def sftp_uri(target):
joetoo_kwin_sftp_target.py	12	R0915	J1 local waiver	def sftp_uri(target):
joetoo_kwin_sftp_advisory.py	58	C0301	M1 wrap	result = runner([probe, '-n', '-z', '-w', str(math.ceil(remaining)), address, str(port)],
joetoo_kwin_sftp_advisory.py	64	C0301	M1 wrap	states.append('failed' if result.returncode == 1 and not result.stderr.strip() else 'uncertain')
joetoo_kwin_sftp_advisory.py	93	C0301	M1 wrap	warning = f'remote host TCP connectivity check failed for [{host}] port [{port}]; this is not proof the host is down'
joetoo_kwin_sftp_advisory.py	98	C0301	M1 wrap	warning += '; more time may be needed: set sftp_advisory_timeout_ms in the selected configuration'
joetoo_kwin_sftp_advisory.py	100	C0301	M1 wrap	'; KIO/SSH configuration may differ. Launching app [Dolphin] with the requested SFTP URL anyway.')
joetoo_kwin_sftp_advisory.py	18	C0116	M2 docstring	def resolve(host, timeout_ms, runner=subprocess.run):
joetoo_kwin_sftp_advisory.py	44	C0116	M2 docstring	def probe_tcp(addresses, port, timeout_ms, runner=subprocess.run):
joetoo_kwin_sftp_advisory.py	74	C0116	M2 docstring	def advisory(target, timeout_ms, default_port, resolver=None, connector=None):
joetoo_kwin_sftp_advisory.py	104	C0116	M2 docstring	def main():
joetoo_kwin_sftp_advisory.py	107	W0718	J3 local waiver	except Exception:
joetoo_kwin_sftp_capability.py	22	C0301	M1 wrap	with path.open('rb') as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
joetoo_kwin_sftp_capability.py	35	C0301	M1 wrap	roots = [Path(p) for p in os.environ.get('QT_PLUGIN_PATH', '').split(os.pathsep) if p and Path(p).is_absolute()]
joetoo_kwin_sftp_capability.py	39	C0301	M1 wrap	return {'worker': str(path), 'evidence': 'Qt plugin path metadata; remote state unverified'}
joetoo_kwin_sftp_capability.py	49	C0301	M1 wrap	if path.is_absolute() and path.as_posix().endswith('/kf6/kio/sftp.so') and worker_present(path):
joetoo_kwin_sftp_capability.py	50	C0301	M1 wrap	return {'worker': str(path), 'evidence': 'installed package/worker metadata; remote state unverified'}
joetoo_kwin_sftp_capability.py	58	C0301	M1 wrap	tools += [str(p) for p in prefix.glob('lib*/qt6/bin/qtpaths*') if p.is_file() and os.access(p, os.X_OK)]
joetoo_kwin_sftp_capability.py	64	C0301	M1 wrap	return runner([tool, '--query', key], capture_output=True, text=True, timeout=remaining, check=True).stdout.strip()
joetoo_kwin_sftp_capability.py	71	C0301	M1 wrap	return {'worker': str(path), 'evidence': 'Qt6 installation/worker metadata; remote state unverified'}
joetoo_kwin_sftp_capability.py	74	C0301	M1 wrap	raise ValueError('Cannot confirm KIO SFTP capability offline; check KDE worker/search paths. A working installation is not disproved.')
joetoo_kwin_sftp_capability.py	18	C0116	M2 docstring	def worker_present(path):
joetoo_kwin_sftp_capability.py	30	C0116	M2 docstring	def discover_worker(timeout_ms, roots=None, records=None, tools=None, runner=subprocess.run):
joetoo_kwin_sftp_capability.py	77	C0116	M2 docstring	def main():
joetoo_kwin_sftp_capability.py	63	W0640	V1 explicit tool_path	raise subprocess.TimeoutExpired(tool, timeout_ms / 1000)
joetoo_kwin_sftp_capability.py	64	W0640	V1 explicit tool_path	return runner([tool, '--query', key], capture_output=True, text=True, timeout=remaining, check=True).stdout.strip()
joetoo_kwin_sftp_capability.py	30	R0912	J2 local waiver	def discover_worker(timeout_ms, roots=None, records=None, tools=None, runner=subprocess.run):
```
