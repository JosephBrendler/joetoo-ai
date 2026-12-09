# Step 1.9 audit #12 — managed-close pylint remediation Part 2

**Date:** 2026-11-30
**Disposition:** review candidate; not yet maintainer-accepted or committed
**Branch/HEAD prerequisite:** `task/joetoo-kwin-step1.9-packaging-integration` @ `3a3ceb9`
**Required uncommitted base:** Part 1 source SHA-256
`721b5ad9c10166f42bc755f5fabc21c32455d61574460ede6633cf5cad38f27f`

## Evidence before this patch

The maintainer ran the three focused suites after Part 1: 46 broker + 8 CLI +
9 native = **63 tests passing**. `validate_scripts -l` reported **9.33/10**
(previous 7.16/10). The wrapper returned shell status 0 despite reporting
pylint errors; therefore its exit code alone is not proof of lint success.

Remaining reported findings: `C0302` 1, `W0212` 18, `W0718` 11,
`W0707` 3, `R1710` 1, `R0916` 1 (35 total).

## Agreed Version 1 dispositions

- **C0302:** explained module-level suppression. Cohesive authentication,
  ownership, native close and uncertain cleanup take precedence over a line
  count threshold. Version 2 may consider cohesive decomposition.
- **W0212:** internal broker/registry members remain intentionally private.
  `CloseRuntime` is a broker-owned collaborator, not a general public client.
  Scoped suppression preserves existing conflict-admission checks, the
  broker's validated local bus and disposal of received ProcessFD descriptors.
  No member is renamed or bypassed.
- **W0718:** all eleven reported callback, authentication, optional terminal
  proof, and GLib timer catch boundaries retain the existing failure/unknown/
  uncertain transitions. Each exception guard is documented and annotated
  individually; no exception is swallowed merely to silence pylint.
- **W0707:** three top-level command-line exception conversions use
  `raise SystemExit(code) from None` to suppress unintended traceback chains.
  Exit codes and redacted JSON failure output are unchanged.
- **R1710:** two outer `identify_terminal()` early paths now call `ready()`
  and return explicitly. These are the same `None`-returning completion path
  with the same at-most-once reply consumption.
- **R0916:** the complete live-registration identity guard in
  `matching_record()` stays intact; its suppression is function-scoped so the
  multiline predicate is correctly covered.

`ARCHITECTURE.md` Section 12 records these as Version 2 **considerations**:
possible phase-oriented callbacks, better-defined internal broker interfaces,
and narrowed exception contracts. They are not new Version 1 requirements.

## Verification and acceptance gates

Producer fixture: both patch paths apply to a reconstructed source-and-context
Git fixture; full Part 1/Part 2 Python files compile, and narrowly normalized
full-file ASTs agree. The architecture hunk was verified against the actual
committed excerpt; the producer did **not** have a complete local checkout of
`ARCHITECTURE.md`. Recipient full-source preflight verifies that document's
committed Git blob and applies the patch to the **complete** architecture file
in an isolated fixture before real application.

The maintainer should run the preflight, apply only after PASS, rerun all three
focused suites, inspect the **actual** pylint report for zero findings, and
review source/architecture comments before accepting. Native compositor QA,
full project test suite and Portage installation tests are not claimed.

No release packaging, application termination, or native close semantics are
intended to change. No commit or push is authorized by this evidence file.
