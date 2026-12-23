# Integrated Joetoo header candidate

Work on the Step 9 header here. The maintainer imported the six files from
staging/C in `b94da41`. The [baseline record](../evidence/step9c-integration-baseline.md)
identifies the exact files, open defects and evidence that predates the import.
The published source remains in joetoo-upstream.

## File ownership

| File | Role during integration |
| --- | --- |
| [script_header_joetoo](script_header_joetoo) | Integrated AAR implementation, header initialization and consumer decisions |
| [script_header_joetoo_compat](script_header_joetoo_compat) | Deprecated dispatchers, severity forwarding and decoder-state isolation |
| [joetoo_cli_example](joetoo_cli_example) | CLI consumer with a selectable header directory |
| [script_header_joetoo_registries](script_header_joetoo_registries) | Registry dependency from 1.0.17 |
| [script_header_joetoo_uiassets](script_header_joetoo_uiassets) | UTF-8 glyph assets from 1.0.17 |
| [script_header_joetoo_unicode](script_header_joetoo_unicode) | Unicode dependency from 1.0.17 |

Review changes against the upstream baseline identified in the record. Treat
the last three files as pinned inputs. If upstream changes, compare and review
the new inputs before refreshing any checksums. Preserve the standalone
[reference](../aar.sh) for the existing test suite. Sourcing it after the
integrated header would replace the definitions under test.

## Repeat the smoke check

From the AAR project root, with trusted sources and a reviewed inventory,
run the following in Bash. Python 3.9+ and all eight shell invocations are
needed for the default run. To isolate a failure append names such as
`bash dash` to the Python command.

```bash
(
    set -euo pipefail
    sha256sum --quiet -c evidence/SHA256SUMS
    python3 -B tests/integration-candidate.py
)

# End of commands

```

The [driver](../tests/integration-candidate.py) verifies the six source hashes,
copies the files to a temporary directory per shell, and parses each file.
It sources the main header with a fresh environment and an explicit absolute
`JOETOO_HEADER_DIR`. It checks RGB bytes, simulated refusal, action masks,
injected reporting failure and progress-file isolation. It never invokes the
example's main program or wipe, mount or unlock operations. Successful ksh syntax warnings are retained for review. Unexpected runtime stderr,
missing interpreters and missing completion markers fail the check.

For a native CLI demonstration, use an isolated test system. The example can
read configuration, change file ownership and rotate logs. Set
`JOETOO_HEADER_DIR` to the absolute integration directory, clear
`JOETOO_ENVIRONMENT_ALREADY_SOURCED` and set `JOETOO_FORCE_RELOAD=0`
(Joetoo TRUE). Verify the printed header path before attributing results.
Running the example from this directory alone still defaults to /usr/sbin.

## Focused checks

Add `--focused` to the driver invocation for Step 9C.4. See the
[case record](../evidence/step9c4-focused.md) and
[qualification procedure](../QUALIFICATION.md). The shell probe belongs
to the driver and requires its temporary fixture.

## Qualified source checkpoint

The [9D native evidence](../evidence/step9d-native-2026-12-22.md) covers
the integrated header at `062e72c` under all eight shell invocations.
It resolves the initial yash metadata failure and records the terminal
review. Preserve that evidence at its original source identity.

The maintainer's [9E.2 correction](../evidence/step9e2-emit-correction.md)
and supplemental screen-pipeline correction change only inherited emit
and its metadata. The [9E.5 native record](../evidence/step9e5-native-2026-12-23.md)
qualifies the integrated header at `d9c7fe5`, SHA-256
`381479d6c70f310d8ff275a058244e11996e1773e21e6876a41edb529e352d39`.
Direct emission, real AAR propagation, integrated regression, lint and
terminal checks passed on the eight native shell invocations (terminal
appearance reviewed separately). This qualifies the candidate, not a
transferred or installed upstream package. Reconcile and verify transfer
at 9E.6 before packaging.

## Custody

Keep edits here, review the diff, then run `./tools/update-checksums --project`
from the project root. This records the reviewed source state. It does not
qualify it. Keep the upstream inventory separate. Retain raw logs locally
under `evidence/run.*` and commit a curated record with the source revision,
inputs, commands, results and limitations. See [qualification](../QUALIFICATION.md).
