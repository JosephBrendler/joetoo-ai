# Maintenance tools retired during V1 0.1.4

Initial retirement archived from signed checkpoint `dcefbab02711eef32a1d1dd9f92a16b75388833f`.
Original file contents and executable modes are retained. They are historical
references, **not supported commands to run from this relocated directory**.
The old installer assumes its original source-tree-relative layout. Its
historical regression reconstructed that layout in a disposable directory.
As of the December 16, 2026 retirement decision, the original mixed
[OpenRC/installer test file](tests/test_openrc_user_setup.py) is preserved
here. At that checkpoint, current configuration-helper and packaged template
tests remained active. The historical suite is not run routinely; use
its original committed source layout to reproduce historical results.
The [correlation probe CLI test](tests/test_step1_3b_cli.py) and complete
original [Step 1.4b broker test file](tests/test_step1_4b_broker.py) also
reside here. The latter preserves the installer-only registry-copy
contract; the sixteen current broker integration tests remain active.

| Archived path | Historical purpose |
| --- | --- |
| `tools/joetoo-kwind-configure-openrc-user` | Standalone literal OpenRC environment allowlist setup and legacy Step 1.2a block migration; retired after the descriptor fix |
| `tests/test_openrc_user_setup_pre_retirement.py` | Complete six-test source at the later retirement checkpoint; five helper-specific tests and one packaged template test |
| `tools/joetoo-kwind-install-poc` | Step 1.2a/1.2b and later POC user-local install/check/update/archive; copied CLI, helpers, resident, service and override |
| `tools/restart_joetoo-kwind` | Old maintainer restart wrapper; used POC installation, unloaded resident and optionally tested after start |
| `tools/joetoo-kwin-correlation-probe` | Step 1.3b.1 experimental PID/UUID correlation protocol client; see [original probe record](../STEP1_3B_PROBE.md) |
| `poc-user-conf.d/joetoo-kwind`, `poc-user-conf.d/README.md` | Original installer-specific account override and explanation |

## OpenRC environment helper retirement (December 16, 2026)

The additional helper and complete pre-retirement six-test file are preserved
byte-for-byte and with their Git executable modes from signed checkpoint
`078288a7796970098b678dc48acc6b7aa00403c6`. This includes the explicit
file-descriptor ownership correction (Pylint 10.00/10, six focused tests
passed on gmki91 before the checkpoint). The older mixed installer test file
above remains unchanged. These relocated historical tests retain their
original source-relative assumptions; reproduce them at that commit, not
by running them from the archive.

Native development now uses the same compatible emerged package's OpenRC
service and account environment configuration as production. The installed
`README_user_configuration` documents literal `rc_env_allow` setup and
preservation of other settings. Runtime selection changes the separate
account service override and does not change `rc.conf`. No active caller
requires the retired helper. The five helper-specific cases are no longer
active regression requirements; the unchanged packaged template test remains
in `tests/test_openrc_user_setup.py`. Expected active suite: 1174 Python and
134 JavaScript tests; qualification of this retirement is pending.

The [current tools inventory and procedure](../../tools/README.md) explains
runtime selection, safe transition, the user configuration prerequisites,
and retained regression/diagnostic tools. The archived bytes are deliberately
not added to the production MANIFEST. Historical task records may still
refer to the former path; this index records its new location without changing
the meaning of those old instructions.
