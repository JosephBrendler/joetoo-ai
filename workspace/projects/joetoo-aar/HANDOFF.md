# Joetoo AAR — Step 9 handoff

**Standalone qualification passed on gmki91, 2026-12-20.** Step 8 ended
with [PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44) merged
at `1c35539` after reconciliation with PR #45. The [transition evidence](evidence/step8-9-transition-2026-12-20.md)
records the subsequent help, decoder and tooling changes, all eight shell
runs, 32,768 decoder checks across those runs, 39 consumer cases and
maintainer confirmation of ANSI colors in both visual exercises.

## Current checkpoint and next owner

The maintainer signed and pushed the transition at `264d486` and the
six-file [integration baseline](evidence/step9c-integration-baseline.md)
at `b94da41`. Steps 9C.1 and 9C.2 are complete. Continue on
`task/joetoo-aar-upstream-integration` in [integration](integration/README.md).
Preserve Downloads as historical material only. Keep raw logs local.

1. **9C.3** Review F01-F06. Decide configuration status, ASCII fallback and
   unlock failure policy with the maintainer. Fix the remaining control
   flow and logging issues separately from the import record.
2. **9C.4** Extend the [smoke driver](tests/integration-candidate.py) with
   isolated fault and caller cases in [qualification](QUALIFICATION.md).
   Keep real storage, credentials and privileged operations out of probes.
3. **9D** Qualify the corrected integrated source directly on gmki91.
   Record per-shell results and unresolved differences before acceptance.
4. **9E** Compare the reviewed changes with upstream 1.0.17 (`eb473e73`)
   and any newer authoritative source. Preserve CUF and legacy d_do.
   The maintainer selects changes and verifies upstream parity, lint,
   consumer behavior, terminal output and release readiness before tarup.

Step 10 covers the ebuild via `ebup`, installation and installed qualification.
This record authorizes no upstream writes or deployment. Consult the
[contract](CONTRACT.md), [architecture](ARCHITECTURE.md) and
[safe techniques](docs/safe-techniques.md).

Retain [Strategy A](QUALIFICATION.md#7d3-transition-assessment) and
[D01–D06](QUALIFICATION.md#7d2-findings-triaged). Migrate consumer policy
incrementally. Keep crossbuild modernization in its backlog and require
QEMU-backed initramfs testing before affected production distribution.
Reconcile the [draft graphic](docs/j_aar-execution-flow.png) during manual
development. Follow [project instructions](AGENTS.md).
