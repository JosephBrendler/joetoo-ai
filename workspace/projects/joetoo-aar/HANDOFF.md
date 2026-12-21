# Joetoo AAR — Step 9 handoff

**Standalone qualification passed on gmki91, 2026-12-20.** Step 8 ended
with [PR #44](https://github.com/JosephBrendler/joetoo-ai/pull/44) merged
at `1c35539` after reconciliation with PR #45. The [transition evidence](evidence/step8-9-transition-2026-12-20.md)
records the subsequent help, decoder and tooling changes, all eight shell
runs, 32,768 decoder checks across those runs, 39 consumer cases and
maintainer confirmation of ANSI colors in both visual exercises.

## Finish the checkpoint

On `task/joetoo-aar-upstream-integration`, review the combined diff from
`1ccb40b`. Include the 1.0.17 consumer pin, example stub inventory entry,
updater locale fix, documentation, new evidence and regenerated project
checksums in the signed checkpoint. Verify and push it before integration.
Keep raw run directories local. See [qualification](QUALIFICATION.md).

## Step 9 — maintainer integration

1. Record the published checkpoint and recheck the candidate and authoritative
   source identities against the evidence. The tested upstream baseline is
   `eb473e73` (1.0.17). Its five installed files matched the source.
2. Map the existing reporters and decoder, public additions, private helpers,
   globals, initialization order and metadata boundaries. Preserve upstream
   `CUF` and legacy `d_do`. Review `d_do_argv` separately from `d_do`.
3. Assemble a disposable merged header. Exercise the integrated definitions
   directly. Loading standalone `aar.sh` afterward would hide integration faults.
   Review the pinned consumer slices again before using changed header bytes.
4. After fixture review, the maintainer incorporates the family into the
   authoritative header and repeats lint, eight-shell, decoder, consumer,
   help and terminal checks. Record results before source release via `tarup`.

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
