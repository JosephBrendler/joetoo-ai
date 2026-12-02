# Step 1.9 — bounded Joetoo Python incubation (2026-12-01)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition: DRAFTED; maintainer validation and acceptance pending.**

Baseline `0dd757355023496ddbb2b9d58f3eb24006cb95f9` plus the four
applied acceptance-records v2 documentation changes. Audit #13 remains
accepted in `797f908`; the next original audit remains #14 persistence.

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

## Persistence audit #14 — preserve the agreed dispositions

- Initial `validate_scripts-1.0.22 -l`: 8.57/10, 48 reported findings;
  three C0123 findings addressed by this shared-predicate candidate.
  Rerun lint to establish actual residual findings; no new score claimed.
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
- F1: investigate descriptor lifetime around `atomic_private()` cleanup
  and name generation after descriptor acquisition in both publication
  functions using failure-injection tests before Version 1 release.
  No resource-cleanup behavior is changed by this patch.
- F2/F3: deferred decompositions of intent/publication documented in
  ARCHITECTURE.md §12. No functional refactor authorized here.

## Validation and disposition

The collaborator inspected commit-pinned source via GitHub; the isolated
producer environment could not directly fetch the full Git checkout.
The supplied generator therefore constructs the actual patch in a
disposable staged-index fixture from verified local Git objects and
working-document hashes. It checks each complete consumer AST against
the exact approved predicate substitution and single import, tests actual
application in another fixture, and runs the headless regression suite.
Record actual results from preflight and working-tree validation here;
do not infer success or maintainer acceptance from these requirements.
No source publication, independent package or native host administration
is authorized by the candidate. After acceptance, resume #14.
