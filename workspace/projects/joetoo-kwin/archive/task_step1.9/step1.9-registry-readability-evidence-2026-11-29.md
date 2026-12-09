# Step 1.9 — registry maintainability audit evidence (2026-11-29)

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Disposition: VALIDATED candidate; maintainer acceptance is pending.**
This is a comment/docstring-only review against the maintainer's pushed
`task/joetoo-kwin-step1.9-packaging-integration` checkpoint `fbce73f`.
The source revision inspected was `libexec/joetoo_kwin_registry.py` Git blob
`682b1c3cbeb96dbd396f3cd7caa54c19c99cb3c7` (317 lines). The proposed
registry file and these task status documents are **not** accepted, committed,
or pushed as part of this candidate.

## Scope and source contracts examined

- Single production target: `libexec/joetoo_kwin_registry.py`; no executable
  behavior, interface, import or default changed
- Inspected its broker callers in `libexec/joetoo-kwind`, Recovery's callback
  installation in `libexec/joetoo_kwin_recovery.py`, close/retirement callers in
  `libexec/joetoo_kwin_managed_close.py`, and relevant registry, broker, close
  and recovery tests at the pushed source revision
- Reviewed the registry's module contract, four state vocabularies,
  `RegistryError`, `canonical_uuid`, `historical_observation`, both dataclasses,
  the `WindowRegistry` constructor and every public/private method

## Function-by-function inline documentation coverage

| Function or record | Contract and explanatory blocks |
|---|---|
| `canonical_uuid` | UUID normalization and explicit translation to RegistryError |
| `historical_observation` | historical-only/no-authority boundary; allowlisted optional text; exact int versus bool PID; one-based desktop list; finite bounded frame; no invented optional fields |
| `LaunchRequest`, `ManagedWindow` | separate launch intent versus positive registration; UUID/alias identities; independent presence/placement/connection fields; per-record mutable defaults and restore intent limits |
| `WindowRegistry.__init__` | per-broker indexes; bounded OrderedDict receipts; serialized active correlation; monotonically assigned aliases; Recovery callback seams |
| `begin_launch` | synchronized source requirement, unique active token, frozen canonical prelaunch baseline, copied recipe and run grouping |
| `mark_running`, `finish_failed` | PID evidence rather than authority; pending/running transition rules; negative terminal outcomes and active-slot release |
| `register_match` | trusted broker boundary; complete PID/candidate history; source and baseline exclusion; current inventory check; restore-intent expansion; prepublication persistence hook; registry insertion and postmutation notification |
| `get_window` | alias/UUID resolution and defensive deep copy |
| `set_presence` | no adoption of unknown windows, no re-adoption from missing/uncertain, copied current observation, persisted last-known state |
| `retire_missing` | exact dual-index/request identity checks, missing/nonpending prerequisites, no alias reuse, broker-owned absence proof |
| `set_placement` | explicit transition table and separation from presence and connection |
| `set_connection` | application-reported-only state, no implied SSH session, no `_changed` call |
| `_existing_window` | mutable internal reference contrasted with public copied lookup |
| `_active_request` | one active request and string-or-tuple allowed-state handling |
| `_finish` | separate completed request receipts, oldest-first OrderedDict eviction, no managed registration deletion |

**Inline coverage exceptions:** small assignments, obvious data field declarations,
and straightforward return/raise statements rely on adjacent comments and their
function/class docstrings. All nontrivial branches and mutation boundaries
were reviewed and accounted for; no material remaining documentation gap was
identified in this candidate.

## Validation and limitations

- Pinned source file confirmed byte-for-byte by Git blob SHA above; HANDOFF,
  README and ledger reconstructed byte-for-byte from the earlier verified
  resource-audit patch at `fbce73f`
- Python parsed/compiled successfully; **ASTs with documentation strings
  removed are identical** between committed source and proposed source
- An isolated **15-case registry smoke suite** ran successfully against both
  the committed source (15/15) and comment candidate (15/15). Cases exercised
  identity, registration, baseline exclusion, request serialization, completed
  retention, placement, presence, retirement, copied lookup, historical data,
  reported connection, and persistence callbacks
- Standalone smoke checks **are not** the repository's committed unit-test
  suite; full Python/JS regression, live KWin D-Bus, native close, and
  installed-package tests were **not run** for this comment-only draft
- Git-root-relative patch, nested-directory actual application, intended file
  list, byte parity and whitespace checks are verified by the patch producer
  before delivery; follow the included APPLY_INSTRUCTIONS file

## Separate implementation observations (not functional edits)

1. `set_connection()` changes the in-memory field but does not invoke
   `_changed()`; unlike presence/placement updates, this change alone does not
   trigger Recovery persistence. This may be intentional because connection
   state is application-reported; assess only if persistence policy is revisited
2. `_changed()` can raise after the registry is already mutated. There is no
   general rollback path in this model. The prepublication `_before_register`
   seam is different: its failure prevents alias publication. Do not describe
   the full registration sequence as an atomic transaction
3. `restore_intent` key expansion expects six keys and can raise `KeyError`
   if an internal caller violates that contract; this was already true in the
   original source. The audit documents the actual requirement, not a fix

No source refactoring or new release gate is proposed by this evidence.

## Proposed ledger result and next actor

Keep #9 `libexec/joetoo_kwin_launch_resources.py` **ACCEPTED** in `fbce73f`.
Set #10 `libexec/joetoo_kwin_registry.py` **VALIDATED** pending maintainer
semantic/inline readability review. After the maintainer accepts #10, advance
to #11 `libexec/joetoo_kwin_readonly.py`. Release/install-path reconciliation,
source staging, provenance, `tarup`, ebuild and native installed-tree QA remain
separate Step 1.9 work.
