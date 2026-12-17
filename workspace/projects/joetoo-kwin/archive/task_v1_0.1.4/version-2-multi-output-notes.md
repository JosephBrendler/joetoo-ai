# Deferred Version 2 considerations — multi-output KWin

## Observations, December 14, 2026 (EST)

Adding an extended Dell display to the left of the primary Samsung did not
visibly disturb the existing 59 managed windows. Reported logical geometry:

| Display | Connector | Mode | Scale | Logical geometry | Priority |
| --- | --- | --- | --- | --- | --- |
| Dell U2515H | HDMI-A-2 | 2560x1440 | 1.2 | 0,0 2134x1200 | 2 |
| Samsung SMB2330H | HDMI-A-1 | 1920x1080 | 1 | 2134,120 1920x1080 | 1 |

Current plan screen_width=1920 and screen_height=1080; implicit zero-origin
panel coordinates target Dell, not primary Samsung. Explicit absolute move
to Samsung (2172,141,854,1015) worked. Fractional-scale confirmation failure
is M03, a separate V1 correction. New launches on the current topology are
expected to target zero-origin rectangles; not tested with a full new plan.

Plasma 6.7 independent virtual desktop switching was enabled experimentally.
Maintainer's Ctrl+arrow mappings switched the current desktop on the active
monitor; primary panel Pager affected primary only. A second panel/Pager
was added successfully without mirroring. Secondary Pager behavior has not
been separately reported. Existing managed windows appeared unaffected; no
claim of complete independent-desktop launch/recovery qualification.
Prior discussion identified a shared desktop collection with independently
selected current desktops; verify actual SDK semantics and desktop-count
limits against the target KWin version before adopting a contract. Do not
assume a distinct 25-desktop namespace for each output.

Switching Dell HDMI input to another computer did not remove it from Plasma
Display Configuration. This is compatible with persistent hotplug/EDID,
not proof of stale compositor state. Maintainer accepts GUI disable/enable
as workaround, leaves Dell on left, and does not request a script. Verify
Samsung returns to (0,0) after actual disable/disconnect before relying on
V1 launch geometry; that experiment has not yet been reported. Primary
priority and coordinate origin are distinct.

## Proposed design questions (not approved implementation)

Investigate `(output, desktop, slot)` as an extension of `(desktop, slot)`
consistent with KWin, not an invented virtual-desktop namespace. Maintainer
likes the candidate tuple; terminology (output/monitor/screen) is unsettled.
Consider stable KWin output identity versus connector name, logical geometry
and scale, per-output work area, output-relative versus absolute movement,
active versus configured output, per-output focus/stacking cohorts,
registry conflicts, snapshot/recovery migration and missing/reconnected
outputs. Preserve exact UUID authority and conservative lifecycle behavior.
Inspect real KWin API and independent-desktop semantics; qualify topology
changes, mixed scaling, mirrored/extended and legacy native X11 as relevant.

Comprehensive support is deferred to V2, which remains unopened. Other
compositor portability (GNOME/Mutter, Hyprland, etc.) is low-priority
exploration, not a current requirement; lightweight LXQt/Labwc use has no
identified joetoo-kwin requirement. Do not expand 0.1.4 to cover these items.
