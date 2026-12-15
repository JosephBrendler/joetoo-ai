# Maintenance tools retired during V1 0.1.4

Archived from signed checkpoint `dcefbab02711eef32a1d1dd9f92a16b75388833f`.
Original file contents and executable modes are retained. They are historical
references, **not supported commands to run from this relocated directory**.
The old installer assumes its original source-tree-relative layout; regression
tests reconstruct that layout inside a disposable temporary directory.

| Archived path | Historical purpose |
| --- | --- |
| `tools/joetoo-kwind-install-poc` | Step 1.2a/1.2b and later POC user-local install/check/update/archive; copied CLI, helpers, resident, service and override |
| `tools/restart_joetoo-kwind` | Old maintainer restart wrapper; used POC installation, unloaded resident and optionally tested after start |
| `tools/joetoo-kwin-correlation-probe` | Step 1.3b.1 experimental PID/UUID correlation protocol client; see [original probe record](../STEP1_3B_PROBE.md) |
| `poc-user-conf.d/joetoo-kwind`, `poc-user-conf.d/README.md` | Original installer-specific account override and explanation |

The [current tools inventory and procedure](../../tools/README.md) explains
runtime selection, safe transition, the separate user environment helper,
and retained regression/diagnostic tools. The archived bytes are deliberately
not added to the production MANIFEST. Historical task records may still
refer to the former path; this index records its new location without changing
the meaning of those old instructions.
