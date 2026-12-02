# Step 1.9 — bounded Joetoo Python incubation (2026-12-01)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition (2026-12-02): ACCEPTED — audit #27; signed and pushed by
maintainer in `1349e43ae45d6a650534be3f9e888c865d902bf6`.**

Baseline `0dd757355023496ddbb2b9d58f3eb24006cb95f9` plus the four
applied acceptance-records v2 documentation changes. Audit #13 remains
accepted in `797f908`; audit #14 persistence followed and is now accepted
in `0225234` / `865751c`.

The maintainer approved incubating `libexec/joetoo_python.py` inside
joetoo-kwin and eventually graduating it to an independently packaged
general-purpose Joetoo Python library. Only `is_exact_int()` is added now.
Keep `from joetoo_python import is_exact_int` stable; no application policy
or import-time side effects in the library. Keep range and policy checks
at their existing call sites. Exact int, not bool or any int subclass.
Mixed int/float, bool, string, dict/list and unrelated checks are unchanged.

## Migration inventory

| Consumer | Exact integer predicates |
| --- | ---: |
| `libexec/joetoo-kwind` | 20 |
| `libexec/joetoo_kwin_registry.py` | 2 |
| `libexec/joetoo_kwin_readonly.py` | 1 |
| `libexec/joetoo_kwin_managed_close.py` | 4 |
| `libexec/joetoo_kwin_recovery.py` | 6 |
| `libexec/joetoo_kwin_persistence.py` | 3 |
| `libexec/joetoo_kwin_rdp_launch.py` | 9 |
| `libexec/joetoo_kwin_rdp_target.py` | 1 |
| `libexec/joetoo_kwin_vnc_target.py` | 1 |
| `libexec/joetoo_kwin_vnc_identity.py` | 1 |
| `libexec/joetoo_kwin_sftp_advisory.py` | 2 |
| `libexec/joetoo_kwin_sftp_capability.py` | 1 |
| **Total** | **51** |

One shared documented pylint suppression replaces the equivalent
consumer suppressions; retain mixed-type suppressions where needed.
No global suppression or change of lint recognition is authorized.
The installer now includes the library in all destination safety,
archive/provenance, check and installation mappings (16 files).
The packaging gate remains separate; no installed-production QA claimed.
Audit inventory is 27; the new module is #27 so existing IDs stay stable.

## Persistence audit #14 — historical dispositions at incubation baseline

- Initial `validate_scripts-1.0.22 -l`: 8.57/10, 48 reported findings;
  three C0123 findings addressed by this shared-predicate candidate.
  After migration, actual lint was 8.66/10 with 45 findings (three C0123
  findings removed). The separate #14 audit is now complete; see below.
- M1–M5: pending separate mechanical package (21 line wraps, eight
  docstrings, three dict literal rewrites, remove only the unused
  `normalized` binding while retaining its validation call, split two
  multi-statement lines). Reconcile the revised finding list first.
- J1: agreed exact-type helper, including rejection of bool and subclasses.
- J2: agreed retain three lazy target-parser imports; document locality.
- J3/J4: agreed retain `intent()` and `publish_snapshot()` cohesion;
  localized complexity waivers, no current structural decomposition.
- J5: agreed explicit `raise ... from exc` for dangling latest selection.
- J6: agreed explicit `subprocess.run(..., check=False)`; confirm actual
  planner behavior with integrated regression.
- J7: agreed preserve the outer CLI exception-redaction boundary.
- F1 (persistence investigation, not recovery F1–F3): investigate
  descriptor lifetime around `atomic_private()` cleanup
  and name generation after descriptor acquisition in both publication
  functions using failure-injection tests before Version 1 release.
  No resource-cleanup behavior was changed by the incubation patch;
  the separately authorized cleanup task was later accepted in `865751c`.
- F2/F3: deferred decompositions of intent/publication documented in
  ARCHITECTURE.md §12. These Version 2 considerations remain deferred.

## Validation and disposition

The collaborator inspected commit-pinned source via GitHub; the isolated
producer environment could not directly fetch the full Git checkout.
The supplied generator therefore constructs the actual patch in a
disposable staged-index fixture from verified local Git objects and
working-document hashes. It checks each complete consumer AST against
the exact approved predicate substitution and single import, tests actual
application in another fixture, and runs the headless regression suite.

### Maintainer validation and final disposition (2026-12-02)

The gmki91 preflight and applied-patch transcripts establish:

- 51 exact predicates in 12 consumers, including 33 in the five previously
  accepted broker/registry/readonly/managed-close/recovery modules. All
  complete consumer ASTs matched the authorized replacement and import.
- Complete-file syntax and output bytes, installer shell/embedded Python
  syntax, 16 archive mappings, MANIFEST/ledger checks; 28 exact paths
  generated and independently applied, with all output hashes verified.
- `tests/test_joetoo_python.py`: **4/4**, 0.016s; complete headless Python
  discovery: **1,129/1,129**, 174.146s, `OK`.
- Applied-patch verification passed all output hashes, preserved prior
  evidence and the then-current audit prompt, whitespace and reverse check.
- `validate_scripts-1.0.22 -l` reported **10.00/10, Ok** for
  `libexec/joetoo_python.py` and each of the five previously accepted
  consumers listed above. Persistence improved from 8.57 to 8.66/10.
- Maintainer completed the library's personal documentation review, signed
  off/signed the acceptance commit `1349e43`, and pushed it.

The later gmki91 development `restart_joetoo-kwind` transcript (HEAD
`0225234`, persistence cleanup applied before `865751c`) records the shared
library at `~/.local/libexec/joetoo_python.py`, 16-file installation update
and `--check` with the library reported `Current`, successful broker stop/
restart, **1,135/1,135 Python** and **180/180 JavaScript** tests, and
successful KWinBridge/KWinCloseNative readiness/introspection. This resolves
the earlier development-install verification gap; it is not an independent
isolated installed import check or production packaged-path QA.

#14 was then separately accepted; see [persistence acceptance evidence](step1.9-persistence-readability-cleanup-evidence-2026-12-02.md)
for its lint, AST, regression and functional cleanup records. The six
new cleanup tests and corrected implementation do not reopen #27 or
recovery F1–F3. The next audit is #15/#16 per the prompt at `fa99776`.
The independently packaged general-purpose library remains a future
transition, not a Version 1 release prerequisite.
