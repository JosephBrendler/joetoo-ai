# Optional Plasma lifecycle templates

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

These inactive examples are installed under
`/usr/share/joetoo-kwin/config-examples/plasma/`. The ordinary graphical user
may copy them after configuring OpenRC's user environment allowlist as
explained in the installed user manual. The package does not edit HOME,
activate these files, or start or stop services during emerge.

For a conventional `$HOME/.config` layout, run as the graphical user:

```bash
mkdir -p ~/.config/autostart ~/.config/plasma-workspace/shutdown
cp -ai /usr/share/joetoo-kwin/config-examples/plasma/joetoo-kwind.desktop \
    ~/.config/autostart/
cp -ai /usr/share/joetoo-kwin/config-examples/plasma/joetoo-kwind.shutdown \
    ~/.config/plasma-workspace/shutdown/
# End of commands

```

For a nondefault absolute `XDG_CONFIG_HOME`, substitute that directory for
`~/.config`. Inspect existing files before replacing them. The desktop entry
is mode 0644; the shutdown script is mode 0755. Plasma starts/stops the
OpenRC **user** service at graphical-session boundaries. The broker still
requires a working graphical session bus and available KWin. An explicit
start from the established graphical session remains supported. Remove the
copied hooks to opt out. Keep ordinary session-bus and authorization policy;
no separate user D-Bus daemon is needed solely for these hooks.
