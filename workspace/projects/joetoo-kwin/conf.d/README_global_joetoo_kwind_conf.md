# Global OpenRC user-service configuration — `joetoo-kwind`

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Paired source:** `conf.d/joetoo-kwind` (same directory). **Installed active
file:** `/etc/conf.d/joetoo-kwind`, root-owned, normally readable `0644`.
The ebuild installs this global file; it never starts the user service or
creates account-specific configuration.

The user OpenRC script `/etc/user/init.d/joetoo-kwind` explicitly sources
this file if readable. It establishes Joetoo's `TRUE=0` and `FALSE=""`
pseudo-booleans and its broker executable, resident JS and KWin script names.
It then conditionally sources the administrator and account layers, **in order**:

1. `/etc/user/conf.d/joetoo-kwind` — optional root-owned override.
2. `${XDG_CONFIG_HOME}/rc/conf.d/joetoo-kwind` when XDG_CONFIG_HOME is
   absolute, or `$HOME/.config/rc/conf.d/joetoo-kwind` if unset and HOME is
   absolute — optional account override.

The optional account override is owned by the graphical account, with private
mode `0600` recommended for manual configuration and enforced whenever the
maintenance selector writes it. The root-managed global and system-wide
user-service files normally use `0644`. Repository templates are not private
account files. The loader itself does not require an exact account mode;
legacy migration verifies the old POC file before replacing it. Read-only
previews do not change the active file. Original permissions are retained in
private recovery metadata for reviewed rollback.

**Important:** If `XDG_CONFIG_HOME` is set but *relative*, the present OpenRC
loader does not load the account override; do not assume it falls back to HOME.
The CLI launch-plan loader has different XDG fallback rules.

This global file is **shell code, not a plain key-value parser**. Keep it
root-managed and do not set passwords, user paths, or user-specific profiles.
An existing administrator-edited `/etc/conf.d` file must be preserved under
Portage config protection during upgrades; do not replace it with a copied
source file without review.

The packaged broker and service default both use
`/usr/libexec/joetoo-kwin/joetoo-kwind`. The resident is system-wide under
`/usr/share/joetoo-kwin/`. The user manual's OpenRC environment setup section
explains the literal `rc_env_allow` assignment and how to preserve existing
entries; no development tool is required for production users.

**Service usage, as the graphical account:** `rc-service -U joetoo-kwind status`.
`rc-service -U` does not change to that account on your behalf. The service
must not run as root and should not terminate managed application children.

Further details: [`../docs/joetoo-kwin_user_manual.md`](../docs/joetoo-kwin_user_manual.md)
and [`../docs/configuration-reference.md`](../docs/configuration-reference.md).

`JOETOO_KWIND_CORRELATION_SETTLE_MS=500` sets the generic broker identity
observation interval (decimal 100..2000 ms). The usual layer precedence
applies. A missing setting defaults to 500; invalid explicit values refuse
startup. Restart in the graphical session to adopt a change. Reducing
the interval shortens observation of competing identities; retain 500
for ordinary use. This is not a CLI launch-plan setting.
