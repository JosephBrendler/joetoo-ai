# Historical SDL registration and placement experiments

Retired from routine development by maintainer approval on December 16, 2026.
Preserved tool and test originals come from signed checkpoint
`9bf5c70386ae5cdbb64eba91a4c490866afce73d` (T01).

| Archived tool | Original engineering purpose |
| --- | --- |
| `tools/joetoo-sdl-registration-launch.py` | Foreground registration-only launcher before configured RDP integration |
| `tools/joetoo-sdl-registration-smoke.py` | Public Begin/Cancel smoke client requiring an empty managed registry |
| `tools/joetoo-sdl-release-placement.py` | Explicit operator placement after registration |
| `tools/joetoo-sdl-immediate-placement.py` | Combined experiment with observation and diagnostic timing |

The current `libexec/joetoo_kwin_rdp_launch.py`, broker and resident own these
production mechanics. The experiments were not production dependencies. The
registration launcher and smoke client also assumed the retired user-local
POC adapter installation; immediate placement inherited that assumption.
Retirement avoids maintaining a second historical native workflow.

## Regression disposition

- `tests/test_rdp_immediate_placement.py`: complete historical original;
  CLI/experiment timing/reporting and trace-parser cases are retired. Distinct
  real-child success, failure, cancellation and no-registration callback
  coverage is redirected to the active production registration lifecycle suite.
- `tests/test_rdp_development_launcher.py`: complete original; the active
  successor `tests/test_rdp_registration_lifecycle.py` uses production
  `launch_registration` directly rather than importing the old executable.
- `tests/test_rdp_launch.py`: complete mixed original, including retired smoke
  tests. Its active counterpart retains production adapter, broker declaration,
  process identity, diagnostic/descriptor tests and a reusable transport fixture.
- Active `tests/test_rdp_placement.py` calls production registration and
  `release_placement` directly. It also checks observer failure, expected UUID
  mismatch and cancellation before submission without experiment dependencies.

The original source layout is required for historical reproduction; these files
are preserved as evidence, not supported commands or a standalone runnable
suite. Original versions of the active mixed tests and all dependencies remain
available at the pinned Git checkpoint. No native operation is implied by this
archive.

See [current tools](../../tools/README.md) and [retirement evidence](../../task_v1_0.1.4/maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md).
