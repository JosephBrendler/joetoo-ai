# Step 1.9 — exposure helper readability acceptance and panel-warning evidence

<!-- Copyright 2026 Joseph Brendler; SPDX-License-Identifier: GPL-3.0-or-later -->

**Recorded:** 2026-11-28; **host:** `gmki91`; **project:** `workspace/projects/joetoo-kwin`.
**Branch:** `task/joetoo-kwin-step1.9-packaging-integration`.
**Maintainer acceptance/push:** `a8bb924` (`accetance of libexec/joetoo-kwin-exposure.py`).
**Disposition:** production source audit item #7 **ACCEPTED** by maintainer; next #8
`libexec/joetoo-kwind`, then #9 `libexec/joetoo_kwin_launch_resources.py`.
Neither next audit is authorized by this record; the maintainer will issue separate instructions.

## Accepted scope and separate functional change

The maintainer completed a novice-maintainer-oriented, statement/block-level comment and
readability review of `libexec/joetoo-kwin-exposure.py`. Explanations now cover the user goal
(leave sufficient visible/clickable window area to activate a planned window), the practical
`min_window_exposure_px` square threshold, the stdin and command-line interfaces, `main()`'s
`higher` list becoming `exposed()`'s `above` parameter, sequence unpacking, lists/tuples/sets,
stacking rank, candidate-X generation, the generator-expression horizontal-overlap filter,
forbidden Y intervals, and the sorted-interval sweep. The helper is an offline prediction;
it neither proves compositor hit targets nor changes application windows.

The same accepted commit includes a **separate, intentional behavior change**: the previous
`if layer == 'panel': continue` gate was removed from `main()`. Thus panel windows are now
checked for insufficient exposure as well as `under` and `over` windows; panel rectangles
continue to participate as possible occluders. `libexec/joetoo-kwin-plan-functions` also
received two explanatory comments describing the stdin plan rows and `argv[1]` exposure
threshold, and the task audit prompt was updated. This is **not a purely comment-only
commit** and should not be described as one.

The actual GitHub commit response for `a8bb924` lists exactly three changed files:
`libexec/joetoo-kwin-exposure.py`, `libexec/joetoo-kwin-plan-functions`, and
`task_1.9/step1.9-source-stabilization_comment_audit_prompt.md`; the maintainer's terminal
reported **236 insertions, 19 deletions** and successful push (`875d8ca..a8bb924`).
The original audit acceptance of `libexec/joetoo-kwin-plan-functions` in `f4e9ba92` remains
in force; the two additional comments do not imply a new audit of that module.

## Native test supplied by maintainer — panel occlusion by `over`

The maintainer operated the development checkout on `gmki91`, using
`./joetoo-kwin -o -f ~/.config/joetoo-kwin/configs/joetoo-kwin_rdp_over.conf`.
After launch-intent validation completed and **before** the confirmation prompt,
the helper predicted insufficient exposure for two panels on desktop 12:

```text
✨ Validating configured launch intent result: (completed) [ ✅ ]
⚠ desktop [12] slot [1]: overlap; desired 32x32 logical-pixel exposure cannot be maintained (frame prediction; compositor/decorations may differ)
⚠ desktop [12] slot [2]: overlap; desired 32x32 logical-pixel exposure cannot be maintained (frame prediction; compositor/decorations may differ)
```

The second attempt's launch table contained these geometries (application targets omitted):

| Desktop | Slot | Application | Layer | X | Y | Width | Height |
|---|---:|---|---|---:|---:|---:|---:|
| 12 | 1 | Konsole | `panel` | 38 | 21 | 854 | 993 |
| 12 | 2 | Konsole | `panel` | 911 | 21 | 854 | 993 |
| 12 | 3 | SDL FreeRDP | `over` | 19 | 10 | 1881 | 1015 |

The `over` rectangle spans X=19..1900 and Y=10..1025, fully containing both
panel rectangles. The helper therefore issued **one diagnostic for each covered panel**,
not one consolidated warning for the whole plan. It issued no warning for slot 3, since
no higher-stacked planned window occluded that `over` window. This is the intended
new diagnostic for panel usability; warnings are advisory, not launch failures.

The first `-o -f` attempt stopped with `managed desktop/slot conflict [win-056]`
after producing the two exposure warnings, because the earlier managed windows were
still registered. The maintainer ran `./joetoo-kwin -x` and confirmed a clean sweep:
`state=succeeded`, with slots 1 and 2 retired. The repeated `-o -f` test produced the
**same two exposure warnings**, proceeded through confirmation, and reported:

```text
✨ Desktop [12] initial stacking/focus result: (completed) [ ✅ ]
✨ Entries: completed [3], failed [0], skipped [0]; incomplete desktop cohorts [0]
✨ Configured layout: [3/3] windows completed ... (completed) [ ✅ ]
```

The prior two-window `under` RDP plan had produced no exposure warning: the panel
occupied the terminal region, while the larger graphical rectangle still left an
unobstructed 32x32 area. This comparison supports the distinction between insufficient
exposure and mere geometric overlap.

## Validation scope and limits

- Maintainer's earlier `validate_scripts libexec/joetoo-kwin-exposure.py -l`
  on `gmki91` reported `validate_scripts-1.0.20` **Ok**. This output predates
  the final comment revisions/commit and does not by itself validate commit `a8bb924`.
- In the assistant's local container, the separately supplied pre-commit snapshot
  `joetoo-kwin-exposure(4).py` passed `python3 -m py_compile`. With the three
  rectangles above and `n=32`, its CLI produced the same two exact warning lines;
  with the two-row prior `panel`+`under` geometry, it produced no warnings.
  This local snapshot has a different Git blob SHA from the committed file;
  **these are checks of the supplied snapshot, not byte-for-byte post-commit QA**.
- The maintainer's successful three-window launch is native development-checkout
  evidence, **not** an installed-package, Wayland, universal geometry, or compositor
  hit-target acceptance test. No new full Python/JS regression run is claimed here.
- The exposure helper's warning threshold continues to be configurable, normally
  32 logical pixels. A window may have visible pixels without an area meeting that
  practical clickability threshold; the intended purpose is user activation/usability.
- Normal allocator-generated panels are nonoverlapping, but explicit per-recipe
  `desktop_session_frames` may override panel geometry. Higher same-layer panels
  remain eligible occluders; `under` windows are below panels in intended stacking.

## Follow-up / no automatic authorization

1. Record `libexec/joetoo-kwin-exposure.py` **ACCEPTED** as ledger item #7 at
   `a8bb924`; total **7/26 accepted, 19 pending**.
2. Next ordered source-comment/readability audit is #8 `libexec/joetoo-kwind`,
   then #9 `libexec/joetoo_kwin_launch_resources.py`. Start neither until
   the maintainer issues the separate prompt.
3. Keep package-path resolution, OpenRC installed defaults, source provenance,
   release staging, tarup, ebuild and packaged-path QA as separate Step 1.9 gates.
