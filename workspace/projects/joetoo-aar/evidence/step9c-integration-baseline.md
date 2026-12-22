# Step 9C integration baseline and open findings

## Decision on 2026-12-21

The maintainer copied the six staging/C files into `integration/`, signed
and pushed `b94da416f00e98586a96b646a07e520fc5372f28` on
`task/joetoo-aar-upstream-integration`. The reported change was six additions
and 10,792 lines. This closes 9C.1 (import) and 9C.2 (versioned checkpoint).
9C.3 corrective work and 9C.4 regression coverage remain open. No release,
installation, production acceptance or upstream edit follows from the import.

The previous signed checkpoint `264d486` records the [standalone transition](step8-9-transition-2026-12-20.md)
after PR #44. The reviewed upstream comparison point was
`eb473e73`, script_header_joetoo 1.0.17. All five installed header files matched
that upstream source on gmki91 at the transition. The earlier eight-shell,
39-consumer and 32,768-decoder results belong to that source state.

## Imported identity

The six files were checked against the Git blob identities at the full import
commit. Modes below are Git modes. These SHA-256 values describe the immutable
import, while [SHA256SUMS](SHA256SUMS) follows reviewed project changes.

| File in integration | Git mode | SHA-256 |
| --- | --- | --- |
| joetoo_cli_example | 100755 | `b94caba2c29089d4b28790123c553d75710d9f1df1882de4e65cab9e9338b1b8` |
| script_header_joetoo | 100644 | `0ec0305d0ed2ae0c7860f2d7818a9d524853c4efc149facbd8173f4b7c864ad1` |
| script_header_joetoo_compat | 100644 | `a54244b40304532be6af3990f9af68a22e2d8b3112f891a68ab9343dc0e0ea7f` |
| script_header_joetoo_registries | 100644 | `28cf07f0d70ff492ceb8baaadeae15fbf9183fb3584efd5c6b9a6698e8f49d0b` |
| script_header_joetoo_uiassets | 100644 | `705dfdaa8016281f40dc707b8af24a1c644dd24665ad1ef49198892085db0f15` |
| script_header_joetoo_unicode | 100644 | `8dd7bb85f3d73382fdf4e541810aa12b32695a1c2cf9b44a04d5b5fa60bc0600` |

The main header, compatibility layer and example differ from the 1.0.17
source set. The registries, UI assets and Unicode helper match. The main
header matches the maintainer's second review attachment. The earlier
staged compatibility SHA-256 was
`85d806de3b13ad68d55a1a82d246bc0e066ff9d32eb9f6cee9e9573ea0d394a3`.
It differs from the imported wrapper. Requalify that file directly.

## Staging history and evidence boundaries

A represented the published reference. B incorporated the AAR family. C
combined that integration with compatibility repairs and subsequent manual
edits. Generated A/B/C comparisons and the original OUTPUTS described the
generator's result. Rebuilding over the maintained files would lose edits.
The repository now supplies the working copy.

The maintainer's first example invocation selected /usr/sbin. The later
explicit-directory, forced-reload run with `-Nv` selected the local header
and showed progress 2, 3, 4, 5, 1. The label 1.0.17 alone cannot distinguish
those runs. The verbose path reported each progress write at info severity.

The following local run identifiers came from the maintainer's transcript.
They are historical references, not portable paths or checks of the import.

| Group | Run | Observation |
| --- | --- | --- |
| Focused | focused-tn0hr9_f | Eight shell invocations completed, ksh diagnostics |
| Integrated | integrated-is7xtj4o | Eight completed, ksh RGB errors and zsh log fault |
| Suite | suite-mxlxy9a4 | Eight completed, negative cases emitted diagnostics |
| Decoder | decoder-b5jzfhwr | Eight completed, no stderr reported |
| Consumers | consumers-s1xet18g | Driver completed, no stderr reported |
| Metadata | metadata-dwq6ohhq | Bash only |
| ksh recheck | focused-q96vlb38 and integrated-z4svypkl | Both completed without a stderr advisory after RGB edits |

The former RGB helpers used `local`. ksh reported missing commands and,
under nounset, unset color variables despite successful group exits. Direct
printf calls removed that dependency. The main header at the ksh recheck was
`fdf754ca310afbca555fd42b629039aae6b56d13740650e63955da94267467ba`.
Usage output, a deliberately missing literal command and zsh's absent-log
diagnostic belong to negative tests. Inspect stderr by case before accepting
a run. The old F03 probes expected changed behavior under injected faults
and used historical snippets for two decisions. Retire those expectations
when testing the current functions.

## Review and reproduction

The first review attachment (`abc20c94f197a0ca8cc9569440b1a8826a0e3b8be6e36a0e39730d703fe8f40b`)
lost both failed-step masks, reported success for a simulated refusal and
a mocked unlock failure, exited 128 during key selection under errexit and
assigned a literal equals sign to a successful config result. These failures
guided the second review.

The second attachment was tested with a reconstructed companion set in
Bash POSIX mode, dash and zsh sh-emulation. The five example steps ran.
Failure sequences 37/0/0 and 37/42/0 returned 2 and 6. The decoy progress
file stayed unchanged and the target wrapped to 1. A mocked negative answer
returned 1. A failed mock unlock followed by success returned 1. Injected
reporting failure allowed successful key selection under errexit.

Three issues reproduced on that second attachment. The configuration probe
redirected /etc paths to a temporary tree, used a writable temporary log and
stubbed external operations. These are focused observations only.

| Probe | Bash POSIX | dash | zsh sh-emulation |
| --- | --- | --- | --- |
| Failed selector, keyfile unset, nounset enabled | expansion error | expansion error | expansion error |
| Initial logging empty after successful configuration | 0 | 0 | 0 |
| Config file returns 37, function status | 0 | 65536 | 65536 |
| Published ac_ret after that call | unset | unset | unset |

Joetoo's nonempty 0 enables logging. The caller had disabled it. The shared
scratch name allowed the nested validator to overwrite the saved state.
A separate experimental copy retained the mask and returned 1 for a config
failure with bit 16 set. That policy is still under review.

The new [smoke driver](../tests/integration-candidate.py) ran with the six
imported blobs under sh, Bash POSIX, dash and zsh sh-emulation in an isolated
producer fixture. All four passed. The sh entry can alias another shell.
This narrow check does not exercise app_configure, storage operations,
installed consumers or the complete wrapper set. No tests touched real
devices or used elevated access.

## Corrective ledger for 9C.3

Line numbers refer to the imported [main header](../integration/script_header_joetoo).
Use function names after edits.

| Finding | Current evidence | Required follow-up |
| --- | --- | --- |
| F01 sequence status | Independent accumulator now tests the action result | Guard eval at 7961. Confirm action-only masks under reporting faults and document the eight-bit limit for later steps |
| F02 compatibility | Direct wrappers delegate status. d_right_status saves dispatch status across cleanup | Retest arguments, severity and preserved decoder globals. Check callers of removed wrapper globals |
| F03 action and report | Reporting errors previously changed key selection, key presence, config flags, rotation and directory validation | Exercise both real action outcomes with and without injected delivery failure. Keep fatal decisions tied to the action |
| F04 progress destination | Explicit operand checked before running. Decoy stayed intact | Recheck missing paths, directories and interrupted writes. Verify no repeat of a completed command |
| F05 resume | Both readers now allow the last step | Test stored 5, next 1, invalid values and newline termination |
| F06 refusal | Negative answer now returns 1 and the caller captures it | Align 6007 with invalid status 2. Verify the wrapper's normalization and use an inert launch sentinel for the caller |

### CLI decisions

- Separate saved logging variables in app_configure (6702, 6916) and
  validate_logfile (7315-7397). Restore and clean up on every return.
- Decide how bit 11 treats ordinary ASCII operation (6819-6821). A physical
  console may return 1 by design. Keep the full ac_ret available and define
  the portable return separately (7005-7018). Check callers using app_configure
  with die before enabling new failure exits.
- Guard the existing-file report at 7298. Propagate failed directory
  validation at 7450. Keep check-only free of creation and permission changes.
  Verify intermediate rotation failures even when the final chown succeeds.
- Check that both configured overrides survive, that multiple configuration
  files remain listed and that mixed low/high bits combine in decimal.

### LUKS decisions

- Capture the name lookup before the message at 6306-6308. Guard both
  cryptsetup operations, device probes at 6397-6399, metadata lookup at
  6416 and mount at 6448. Keep each action's existing failure path.
- Protect optional keyfile expansions at 6520, 6551, 6554, 6608 and 6609.
  Test missing prerequisites at 6573, 6583 and 6592 with nounset.
  Compare the fixed crypt/dat test at 6465 and 6471 with the configurable
  name consumed at 6333. Resolve that mismatch before relying on other names.
- Review 6316-6319 separately. Double quotes in a here-document body
  are literal bytes around the expansion. Use a fake reader and dummy data
  to verify the intended input before any real unlock test.
- Check method failure before dispatch, guard the device call at 6657 and
  verify that earlier failures survive later successes. Review the initramfs
  caller in dev-util/mkinitramfs/init around 296-298. Its report can still
  trigger die after an otherwise successful operation. Keep credentials
  out of test output and use synthetic inputs.

## Next decisions

Record the corrected revision and the new test driver identities with the
[qualification gates](../QUALIFICATION.md). Defer module extraction and
legacy d_do conversion. Require QEMU-backed initramfs evidence before
affected production distribution. The maintainer selects the upstream
changes and repeats qualification before publication.
