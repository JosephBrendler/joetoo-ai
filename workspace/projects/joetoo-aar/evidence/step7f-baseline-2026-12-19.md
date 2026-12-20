# Step 7F dependency migration baseline — 2026-12-19

## Provenance

The maintainer reported that header 1.0.16 was released, emerged on
gmki91, and that installed and upstream main header hashes match.
Upstream commit 3bddd385 contains the HVP/CUP semicolon repairs and
the corrected CUF body preserving printf's exit status. The maintainer's
Zsh 5.9.2 syntax check in sh emulation passed. CUF was removed from
aar.sh at c601059 and the resulting source archived at b8eb4cf.
The 7E evidence at 959c932 is historical, not a qualification claim
for the modified dependency or future changed interface.

The reviewer retrieved the pinned upstream and candidate sources and
verified that the archive and active candidate are byte-identical.
The upstream comparison from c9a48535 to 3bddd385 confirms that the
other nine consumer-source pins are unchanged.

| Source | SHA-256 |
|---|---|
| aar.sh and archive/candidates/aar.sh.20261219-16:04:24 | 08a36a48fee305d725474f5cb66932d32a6e190c4179849c0d9cd3655cfb5384 |
| script_header_joetoo | ba813059002ea2dc6ee20f8c663a2667e9613a5be964ae5b3b81546b0c6df0df |
| script_header_joetoo_compat | cbbff39706c10303f1592bd90d0bb51ca268cc2c814fa3cd3be3178af1faf574 |
| script_header_joetoo_registries | 28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b |
| script_header_joetoo_uiassets | 705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15 |
| script_header_joetoo_unicode | 8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600 |

## Producer observations

With the unmodified current candidate and the complete pinned header,
the original test runner fails metadata extraction on sh, Bash POSIX,
dash and Zsh 5.9 in sh emulation, because it still searches the
candidate for CUF. The substantive suite, cursor, normal, text-fault,
log-fault and both nounset probes pass in all four interpreters.

With the reconciled test runner, each of those four interpreters passes
the syntax checks, 6,919 controlled checks, bare-call status tests, real
header integration, metadata, cursor error propagation, and both
nounset probes. Bash default log-fault passes. Qualification failures
are zero. Zsh runs in sh emulation, with startup files disabled where
supported by -f. This is not qualification of native Zsh-specific syntax.

The metadata test now checks twelve candidate functions and the real
header's CUF independently. Known stale header blockers are no longer
excused; nounset failures count against the 1.0.16 baseline.

Ten focused consumer pins and 39 current cases pass. Three obsolete
1.0.15 concealed-write cases are retired, not silently reclassified.
The published 1.0.16 CUF now returns injected printf status 42. Feeding
that fault to the current handle_result returns 32 after action success,
33 after action failure. The 1.0.15 contrast remains in historical
[7D evidence](step7d-consumers-2026-12-17.md). No consumer source was edited.

BusyBox, ShellCheck, ksh, mksh and yash were unavailable in the producer
environment. Native qualification and a fresh interactive check remain
required. No binaries were installed and neither aar.sh nor its archive
was modified. The actual header, not the ShellCheck stub, supplied CUF
during native-header integration.

## Next gate

Use the full test runner against a trusted, verified 1.0.16 header tree.
Require native sh, Bash POSIX, BusyBox ash and Zsh (sh emulation),
both nounset probes, native ShellCheck, the focused consumer cases and
the seven-case visual example. Compare installed and upstream header
identities and keep raw native logs. Then implement the approved
interface in aar.sh and repeat qualification against that new source.
The archive is a frozen reference rather than an active publication
inventory member. PR acceptance and deployment remain reserved.
