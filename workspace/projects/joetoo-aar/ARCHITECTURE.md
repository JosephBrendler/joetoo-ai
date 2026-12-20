# Reporting family design for PR #44

The [candidate](aar.sh) implements the [development contract](CONTRACT.md).
The earlier interface is preserved in the [historical contract](evidence/step7f-pre-interface-contract-2026-12-19.md). The revised independently
selectable options passed native qualification and maintainer review.
See the [Step 7 closure record](evidence/step7-closure-2026-12-19.md).

## Responsibilities

The header foundation initializes shared policy and assets once. Core
validators serve all three pillars. AAR belongs to messaging and severity.
It uses UI and layout for positioning and symbols. The CLI and application
retain operational decisions. See [source conventions](REFERENCES.md).

1. `j_aar()` snapshots presentation options, announces, invokes literal
   arguments once in the current shell, captures the action status immediately,
   and optionally opens a separate result line. Enable before, after or
   both; reject neither. Dispatch exactly one chosen reporter through the
   common finishing helper. Preserve independent initial and result-line
   failures and the common reporting mask. For ordinary returning
   failures retain the checkpoint policy of continuing after announcement
   trouble. Never replay an operation to repair output.
2. `handle_result()` validates before arithmetic or output, chooses text,
   captures descriptive `emit` status when requested, then attempts the
   indicator even after a recoverable text failure. Use an explicit guard
   for omitted text so suppression cannot enter an error branch.
3. `right_status()` constructs the indicator, applies severity and silence
   policy to cursor movement and output, attempts delivery, and classifies
   observable failures. Missing requested assets differ from intentional
   ASCII selection. A successful write cannot prove visible glyph rendering.
4. The caller saves independent results before the next invocation and
   decides whether to continue, recover, retry or terminate. A stopped
   service remains stopped even when its status message failed.

## Diagnostic ownership

Default to no diagnostics. The optional --diagnose switch adds best-effort
diagnostics. For the same primary outcomes either choice publishes the
same masks and returns.
For each direct reporting call the outermost public operation owns one
diagnostic pass. A parent leaves diagnostics disabled in its children,
combines their results, then invokes the public decoder at most once if
unexpected bits or an action-bit discrepancy exist. An ordinary failed
action with mask 1 needs no secondary explanation. A missing expected bit
requires an explicit mismatch message even when the returned mask is zero.
Announcement-only failures need their own context, never a fabricated
right-status mask.

Keep diagnostic calls on a path through messaging primitives that cannot
call the reporting family. Guard the decoder's nonzero return. If callbacks
can re-enter diagnostics, inhibit only nested diagnostic dispatch, restore
the guard on every return and test its cleanup. A failed diagnostic must
never recursively diagnose itself or replace the primary outcome. Respect
verbosity, loglevel, severity, quiet and debug policies.

## State and nesting

Use the [shell development rules](../../../.agents/skills/joetoo-shell-development/SKILL.md).
Initialize each owned return variable to zero on entry. Preserve published
values on return. Clean up function-prefixed scratch on all returns.
Copy child results immediately. A prefix prevents accidental collisions
between different functions but cannot isolate two calls of the same one.
Across arbitrary actions or nested diagnostics, preserve needed values in
the current invocation's positional parameters where necessary. Explain
each position and change of layout next to its use. Publish final results
after callbacks return, including zeroes for successful stages. Distinguish
skipped stages from attempted success in the detailed record.

The design assumes synchronous, normally returning dependencies. A shell
terminated by a redirection error cannot publish results. Test that hazard
in a disposable child shell. See the [review](evidence/reporting-family-architecture-review-2026-12-17.md).
