# Historical RDP identity and observation experiments

Retired from routine V1 qualification by maintainer approval on December 16,
2026. All seven tools and four dedicated test files are preserved byte-for-byte
from signed source checkpoint
`9bf5c70386ae5cdbb64eba91a4c490866afce73d` (T01).

## Purpose and disposition

| Historical tool | Engineering purpose |
| --- | --- |
| `tools/rdp_identity-security_proof` | Interactive Stage A operator phases, screenshots, Debug Console observations and correlation timestamps; launches raw SDL FreeRDP |
| `tools/rdp_identity-security_proof.conf` | Numbered human-operated phase data, not shell configuration |
| `tools/joetoo-rdp-diagnostic-run.sh` | Orchestrated temporary receivers, standalone KWin observers and the interactive proof |
| `tools/joetoo-rdp-diagnostic-receiver.py` | Bounded capture, persistence and offline transport verification |
| `tools/joetoo-rdp-window-diagnostic.js` | Standalone observation of the viewer lifecycle, not managed enrollment |
| `tools/joetoo-rdp-x11-use.py` | Isolated X11 activity-property investigation |
| `tools/joetoo-rdp-x11-use.js` | Experimental XID-to-KWin UUID linkage |

The original mission established evidence for designing RDP identity and launch
behavior. The current product owns its own managed registration, verification,
placement and lifecycle mechanisms. No current production, maintenance or
release executable depends on this family. `tests/` here preserves the four
former receiver, window observer and X11 experiment suites. Their continued
execution would qualify historical tools rather than the current product.

## Historical use only

The original paths, source layout, session and private evidence assumptions
are intentionally not rewritten. These files are not supported commands to run
from this directory. A historical reproduction must use the original pinned
source layout and explicit maintainer approval for any native operations;
passing historical headless tests would not establish current native support.
The [maintainer proof protection](AGENTS.md) continues to apply.

See [current tools](../../tools/README.md) and the [retirement record](../../task_v1_0.1.4/maintenance-runtime-and-tool-retirement-evidence-2026-12-16.md).
