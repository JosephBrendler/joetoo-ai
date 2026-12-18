# PR #44 — reporting family modernization

The maintainer pushed `60c5bb845de7a439bcae0f9d9db920f6c7e505a2`
on `task/joetoo-aar-development` into draft PR #44 targeting main.
The committed assembly follows the scope checkpoint. The proposed
implementation and initial qualification are pending maintainer review.

See [scope](SCOPE.md), [architecture](ARCHITECTURE.md), [contracts](CONTRACT.md)
and [initial results](evidence/family-candidate-2026-12-17.md). Controlled
tests pass on available shells. Header-specific limits and unrun checks
are recorded separately.

**Step 6** assembled the original eleven functions. The review keeps
the executable lines intact and aligns the metadata test with `_hr_emit`
and the bit 7 label. The [focused audit](evidence/upstream-consumer-compatibility-audit-2026-12-17.md)
leaves implicit callers and embedded copies open. The development contract
remains subject to compatibility testing.

**Step 7C passed.** The [native record](QUALIFICATION.md#step-7c)
covers upstream 1.0.15 at `c9a48535`. On gmki91, sh, Bash POSIX and
BusyBox ash passed all required cases and both nounset probes.
ShellCheck passed. The earlier ash arithmetic and sourcing failures
are resolved for this source run. Installed qualification remains open.

**Next actor** is the maintainer. Review the combined unstaged changes,
retain the native logs and make the signed checkpoint commit. Keep
PR #44 in draft while completing the remaining Step 7 work.

- **7D** Use isolated tmux-workflow and KWin fixtures to confirm a
  reporting fault cannot cause a successful action to run twice.
  Review implicit status checks, CUF errors and embedded header copies.
- **7E** Check terminal positioning and visual presentation interactively.
- **7F** Reconcile the contract with the results and record remaining risks.

Steps 8–10 remain reserved for PR review and acceptance, upstream
integration and publication, then ebuild release and installed checks.

**Stop before** edits outside the [approved paths](SCOPE.md), installation,
application retrofits, acceptance, commit, push, merge or release without
the applicable maintainer authorization. Official repositories remain advisory.
