---
name: joetoo-pylint-remediation
description: Investigate and resolve Pylint reports for Joetoo Python sources through evidence-based maintainer decisions before implementation, then deliver one verified behavior-preserving remediation patch when feasible. Use with validate_scripts output, Python lint cleanup, and Step 1.9 source stabilization.
status: DRAFT -- use as a guide, and provide recommendations for its improvement based on experience with use
---

# Joetoo pylint remediation — maintainer-directed procedure

## Purpose and operating principle

Turn Pylint findings such as presented by `validate_scripts` output into a maintainable, demonstrably safe remediation. **The maintainer owns qualitative engineering decisions.** The assistant researches each decision-dependent finding and recommends a specific disposition; it must not quietly turn a tentative recommendation into a code change or suppression.

**Default workflow:** investigate and decide interactively **before** implementation; then perform three implementation passes internally and deliver **one complete verified patch**. Conversations and decisions may occur over several turns without producing a succession of partial patches. A new issue discovered during implementation reopens only that decision, not the entire approved plan.

Goals are readable code, preserved contracts and safety properties, few *justified* localized suppressions, an honest validation record, and ideally Pylint 10.00/10 with no unexplained findings. A numerical score is neither proof of safety nor an excuse to weaken code. Do not hide, skip, or change Pylint recognition of a source file to improve the score.

This skill supplements `.agents/skills/joetoo-source-maintainability/SKILL.md`, `.agents/skills/joetoo-patch-delivery/SKILL.md`, relevant `AGENTS.md`, and the current project handoff. Those instructions take precedence where applicable. Consult their **actual current contents**, rather than assuming a remembered version.

## Authority and non-negotiable boundaries

- **Never alter executable behavior merely to satisfy Pylint.** A style recommendation is advisory; actual protocol, resource, callback, security, and lifecycle contracts prevail.
- The maintainer must approve qualitative decisions: preserving non-idiomatic but safer expressions, moving imports, narrowing or retaining broad exceptions, regrouping predicates, suppression rationale/scope, architecture-related complexity, and any semantic change.
- Do not guess that a pattern is intentional or necessary. Determine what it does and why, inspect relevant callers/callees/tests, distinguish evidence from inference, and present a defensible recommendation.
- Mechanical changes may be provisionally recommended together, but do not implement in the user's checkout or issue the final remediation patch until the maintainer authorizes the consolidated scope.
- Keep functional defects, potential refactors, Version 2 ideas, and documentation contradictions in a **separate findings register**. Do not fix them within a comment/style audit without separate authorization.
- Never modify `joetoo-upstream`, `joetoo`, installed copies, host settings, or running services. Never commit, push, merge, or deploy unless expressly authorized by the maintainer; do not create commits even in disposable preflight Git fixtures, disable signing, or impersonate the maintainer's signature.
- A user-approved prior decision applies only to the same sufficiently comparable code and contract. It is precedent, **not** blanket permission to suppress all warnings with that code.

Use the [patch-delivery skill](../joetoo-patch-delivery/SKILL.md) for exact
working-source custody, independent Git and filesystem modes, maintainer
refinement reconciliation, language-checker selection, permission-sensitive
fixtures, integrated invocation and four separately runnable delivery phases.
Use the [canonical maintainability skill](../joetoo-source-maintainability/SKILL.md)
for novice-maintainer explanations and bounded review of recurring resource
and permission defects. These are completion requirements, not optional
formatting suggestions.

## Phase I — investigation, interaction, and decision closure

### 0. Establish an exact, reproducible baseline

Before recommending changes, gather and report:

1. Repository root, nested project directory, branch, commit, current `git status --short`, and exact **working-file** bytes/hash, including earlier uncommitted edits and patches; distinguish GitHub's committed version from the maintainer's local version. Record the actual index/tree file modes and working-file permissions; do not infer executable mode from a shebang. Preserve both in the fixture and patch.
2. The full Pylint/`validate_scripts` output, command, tool versions, relevant Pylint configuration and disable directives; `validate_scripts -l FILE` targets one file, whereas a directory target covers eligible files in that directory. Confirm the file is actually classified and checked, and that any executable-script shebang remains at byte zero; never change file recognition to hide findings. Do not infer that a quick or quiet run skipped the file without evidence.
3. Warning code, symbolic name, count, and exact searchable code anchor for **every occurrence**; group related findings but split occurrences whose rationale differs. Account for visually similar unreported constructs separately (for example, broad catches that re-raise), so the proposed suppressions target only reported findings and do not become useless.
4. Earlier accepted design decisions and test evidence that genuinely bear on these exact blocks; identify whether a warning predates the current documentation/formatting changes.
5. Relevant imports, callers, downstream methods, helpers, cleanup paths, asynchronous callbacks and tests needed to understand safety-sensitive findings.

If complete current source is unavailable, say so, obtain or request the missing section, and label any provisional advice accordingly. **Do not claim the repository is synchronized based only on an older commit.**

### 1. Classify findings without deciding prematurely

Create a **warning disposition docket** using these tracks:

- **M — Mostly mechanical:** proven safe line wraps, missing documentation, clearly unused imports, simple idiomatic changes with verified equivalence. Even these require accurate source review; a `dict(...)` to `{...}` rewrite changes the raw Python AST.
- **J — Judgment-dependent:** multiple defensible approaches with different semantics, dependency costs, readability, suppression scope, or lifecycle consequences.
- **V — Verification-dependent:** a plausible static-analysis false positive or lifecycle assumption requiring a runtime probe, focused test, import-graph check, or contract inspection before choosing a remedy.
- **F — Functional concern:** a suspected or demonstrated code defect, potentially outside lint scope; record separately and request a distinct maintainer decision before changing behavior.

The tracks describe **investigation effort**, not whether the assistant may make the decision alone.

### 2. Produce decision-ready recommendations

For each judgment-dependent or verification-dependent group, supply these fields, concisely but concretely:

| Field | Requirement |
|---|---|
| Source anchor | Function, exact expression or block; warning code and occurrences |
| Existing behavior | What is actually executed; input types, state, order, failure and side effects |
| Evidence | Relevant imports/callers/callees/tests, and what has or has not been verified |
| Pylint's recommendation | What change Pylint suggests and why |
| Alternatives | Correctness, security, dependency, performance, maintenance, and test implications |
| Assistant's judgment | **Specific recommended choice**, with confidence and verified rationale, never merely “if intentional” |
| Maintainer decision | A short, answerable approve/change/defer choice, grouped with related decisions |
| Decision state | `NEEDS_EVIDENCE`, `READY_FOR_DECISION`, or `DECIDED` |

**Do not call an item `READY_FOR_DECISION` while essential facts remain unknown.** Investigate first; where the facts require local testing unavailable to the assistant, provide the exact focused command/probe and explain what each outcome would imply. The maintainer can authorize postponing that item, but postponed items do not silently become approved suppressions.

**Evidence provenance:** distinguish source inspection, an assistant-executed isolated test, a maintainer-executed test on the real project, and an inference. A matching source pattern is not the same as a runtime probe. When a new test or deeper inspection changes an earlier recommendation, explicitly show the revised options and request a revised maintainer disposition; do not silently reuse an earlier conditional approval.

**Conditional approvals:** maintain separate states for `APPROVED_SUBJECT_TO_TEST`, `VERIFIED`, and `DECIDED` as needed. An authorized primary remedy plus fallback (for example, public dataclass introspection, with suppression only if the test fails) does not authorize silently taking the fallback. Report the test and ask the maintainer if a materially different remedy becomes necessary.

A good initial reply to a Pylint listing shows: (a) counts and groupings; (b) already uncontroversial mechanical recommendations; (c) the small number of *actual decisions*, with a reasoned recommendation and options; (d) investigations still needed; and (e) an explicit proposed point at which one consolidated implementation may begin. Avoid a 50-question questionnaire, and do not issue a stream of one-warning patches.

### 3. Investigation rules for recurring Pylint findings

These are **questions to resolve**, not preauthorized dispositions:

| Warning family | Required investigation before recommending |
|---|---|
| `C0321` multiple statements | Split every reported compact suite, including loops and `try`/`except`/`finally`; use the original finding inventory and complete-file AST comparison to detect missed or changed statements. |
| `C0301` long lines | Can formatting preserve expression evaluation, binding, comments and precedence? Prefer clear PEP 8 formatting without fragmenting logical safety guards |
| `C0115` / documentation | What class/function contract, resource ownership and limitations are missing? Never invent guarantees |
| `W0611` unused imports | Check source and externally observed module attributes where relevant before removal |
| `R1735` dictionary constructor | Determine whether `dict(...)` to literal changes relevant behavior, ordering, names or instrumentation; compare and test as appropriate |
| `C0415` local imports | Inspect dependency and circular-import graphs, import-time side effects, standalone/offline modes, lazy initialization, test mocks, and module loading costs **for each occurrence**; recommend top-level relocation only if those contracts remain sound, otherwise a local justified suppression |
| `C0123` exact type tests | Check whether subclasses, `bool` (which is an `int`), JSON booleans, or noncanonical types must be excluded; **prefer `isinstance` when equally safe**, preserve exact `type` or explicit bool exclusion only when required or better evidenced, with a local rationale |
| `W0212` protected access | Determine whether access is an intentional internal broker/registry protocol, what it mutates or authorizes, and whether an alternate public method exists; do not invent a new facade just to silence lint |
| `W0718` broad exceptions | Identify expected exception types and what could raise unexpectedly, cleanup ownership, whether errors are intentionally redacted, whether broad handling is the fail-closed boundary, and whether a narrower catch alters failure classification; analyze **each handler**, not just the warning code |
| `R0916` complex conditions | Map each predicate to its invariant, short-circuit order and side effects; decide between readable grouping, limited local suppression, or separately authorized extraction after examining tests |
| `E1101` dynamic attribute | Confirm runtime/object structure (e.g., `@dataclass` produces `__dataclass_fields__`), analyze Pylint inference and run an independent targeted probe/test before suppressing as false-positive; do not suppress based solely on assertion |
| `R0902` / `R0915` complexity | Assess whether current state machine/transaction cohesion protects ordering, failure and ownership invariants; document justified retention, with explicit potential future decomposition rather than premature restructuring |
| `W0201` attribute initialized later | Inspect all reads, lifecycle, constructor expectations, and whether adding a constructor field changes observable behavior; prefer initialization only with evidence or approval, otherwise a precise documented exception |
| Other warnings | Use the same evidence → alternatives → specific recommendation → maintainer decision process; do not create a global ignore policy |

**Security and correctness examples:** `isinstance(True, int)` is true. Consequently, converting `type(value) is int` to `isinstance(value, int)` changes admissible inputs unless another explicit check rejects booleans. Python objects can also advertise a misleading `__class__` and satisfy
`isinstance(value, bool)`; where actual Boolean identity is required,
`value is True or value is False` preserves that contract. Verify the
real input domain rather than adopting this expression indiscriminately.
Conversely, not every exact-type check is necessary; the calling contract may safely admit subclasses. Inspect actual data paths before deciding.

A local import may exist to avoid import-time coupling, circular imports, or requirements in a lightweight CLI mode, but the mere fact it is local does **not** prove any such rationale. Verify it. Likewise, a broad catch is not safe merely because its comment says “fail closed”; inspect what state it leaves behind.

### Bounded reuse of proven failure patterns

During Phase I, compare resource-acquisition, ownership-transfer, cleanup
and permission-handling blocks against relevant defects already demonstrated
and corrected in the project (including atomic publication modes, actual
permissions and umask-sensitive test fixtures). For example, persistence audit #14 exposed descriptor leaks on
file-object construction failure and cleanup-result inaccuracies; RDP audit
#15 then contained three comparable `os.open()` / `os.fdopen()` transfers.
Use a small focused failure-injection probe of the actual code, not an
assumption that similar syntax is necessarily defective.

- Verify the resource was really acquired, inject failure before ownership
  transfer, and independently check release and the returned cleanup facts.
  Use temporary private files, mocked collaborators and existing test
  fixtures; do not invoke a live viewer, service or deployment.
- Confirm the result on the pinned baseline. Distinguish a demonstrated
  defect from a suspected edge case. Record the bounded scope and obtain
  authorization for any functional correction separately from lint.
- Prefer one focused corrective patch and regressions in existing suites;
  verify the failing baseline and passing candidate. Preserve prior
  acceptance and avoid reopening unrelated tests or creating a growing
  catalogue of speculative defects. Address confirmed Version 1 resource
  defects before the personal documentation review where practical.
- Assess operational severity (short-lived utility versus persistent service);
  investigate comparable concerns before personal readability review when
  practical. Do not treat this rule as a mandate to audit every possible
  exceptional path, nor as authorization for architectural refactoring.

### 4. Interactive decision sequence

1. **Initial docket:** list all findings and distinguish the apparently easy subset from those needing investigation.
2. **Evidence round(s):** analyze the nontrivial groups in coherent batches; supply exact anchored examples and the assistant's recommendation for each. Accept the maintainer's qualifications as binding for this task. Continue source/test investigation where requested.
3. **Decision ledger:** record each approved disposition and its scope. Use `DECIDED`, `NEEDS_EVIDENCE`, `DEFERRED_OUT_OF_SCOPE`, or `REJECTED`; include unresolved validation dependencies. The assistant may propose acceptance of a group, but cannot declare the maintainer's decision.
4. **Consolidated authorization memo:** present a *decision-complete* plan naming what will be reformatted, rewritten, preserved, suppressed, tested, and deferred. State any resulting warnings intentionally expected to remain. **Only now** ask for/act on a single “agreed; proceed” authorization. A maintainer's prior conditional approval must be accompanied by its successful verification result before this gate closes.
5. **Version 1 risk triage:** classify separately any discovered possible correctness, ownership, or security defect. State whether it deserves investigation before the current release, regardless of whether remediation is outside the lint patch. Do not categorize a potentially safety-critical defect as Version 2 work merely because its discovery occurred during a style audit.

If the maintainer has already approved particular items (for example, line wrapping, a class docstring, or deletion of an unused import), carry those forward without re-asking. If the maintainer qualifies an apparent agreement, preserve the qualification rather than simplifying it to unrestricted approval.

**Prefer one preimplementation decision phase and one final patch.** If genuinely new decisions arise mid-implementation, stop that work and bring only the new items back for approval; do not silently choose and do not create multiple patches unless the maintainer requests staged delivery or independently testable behavior changes make it necessary.

## Phase II — three internal implementation passes after authorization

### Pass A — approved mechanical and documentation changes

- Apply approved line wrapping, docstrings, shebang corrections where authorized, unused-import removal and narrowly analyzed idiom conversions.
- Keep comments close to meaningful blocks and consistent with the canonical maintainability skill: individual right-hand import explanations, narrowly aligned constant groups, and concise operator help distinct from maintainer commentary. Preserve legitimate tutorial explanations; verify changed `--help` separately from docstring-excluded AST parity.
- Verify full-file syntax and compare the baseline and result at each coherent increment. For comments/formatting, compare Python AST with source-position attributes ignored; when docstrings change, compare after removing **only genuine module/class/function docstring nodes** from both trees.
- A different AST is not automatically a defect, but it is **not** evidence of identical code. Enumerate any approved AST changes (e.g. `dict(...)` to a literal or type-check rewrites) and test their behavioral consequences; do not mask arbitrary differences by overbroad normalization.

### Pass B — approved policy decisions, local suppressions, and focused tests

- Implement **only** the maintainer's decided warning dispositions; preserve intentional exact-type guards, import locality, boundary exception semantics, callback ordering and protected internal protocols where required.
- Attach `# pylint: disable-next=<symbolic-warning>` immediately to the intended statement when possible. Use the smallest appropriate statement, method, class or region scope. A module metric such as `too-many-lines` may require a module-level exception; justify it against documentation needs and architectural cohesion, assess executable complexity separately, and never split code or widen a suppression merely for the score.
- Place a truthful adjacent comment explaining the contract or constraint, not “Pylint is wrong” or an unverified claim of necessity. Check that the suppression actually applies to the reported warning and does not hide others.
- Validate suspected false positives with independent focused tests/probes, and record exact results. Include positive and negative cases for authentication, booleans, aliases, missing fields, callback failures, resource cleanup, or state transitions as relevant.
- Record separately any authorized semantic correction; do not label a behavior-changing fix as a comment-only or strictly mechanical patch.

### Pass C — integrated validation, patch production, and delivery

- Rerun syntax/compile, the project's actual `validate_scripts -l <file>` and/or Pylint command, focused tests, and relevant broader regression suite when available. Report both raw warnings and suppressions; a perfect score with unjustified disables is not acceptance. If pylint is unavailable in the producer environment, say so, explicitly reserve the real lint result for the maintainer, and do not claim the warning count or score improved until reported.
- When local lint is unavailable, a recipient preflight must run the actual
  validator on the complete disposable candidate and inspect per-file output
  (not merely exit status); require the intended score and no unexplained
  findings. A readiness-only check verifies identity/applicability, not
  completed lint or regression. If providing such a shortcut, require a
  successful full-preflight record bound to the exact baseline, patch and
  resulting hashes; do not let it bypass a failed or unrun full preflight.
  Check every C0321 anchor, including compact loop bodies left behind by
  formatting. Reconcile unexpected file-mode warnings before delivery;
  do not change permissions to silence them.
- Perform full-file code/AST comparison appropriate to the actual change categories; inspect *all* diff hunks and the final comments for accuracy and readability. Keep separate: reproduced baseline issues, introduced regressions, unfixed approved deferrals, and unrun tests.
- Produce a **single** reviewable final patch from the exact approved working-file baseline, with Git-root-relative paths even when the project is nested in a larger repository. Follow `.agents/skills/joetoo-patch-delivery/SKILL.md` for complete-file temporary application, expected hashes, explicit applied-path messages, checksum-verified ZIP and preflight where appropriate.
- Preflights must use an uncommitted Git fixture with staged index and an unborn `HEAD`; **never run `git commit`, disable signing, modify the real checkout, or auto-apply after PASS**.
- Provide exact extract, checksum, preflight, apply, validate, and inspection instructions. Human acceptance, signing (`-s -S`), commit/push and host-integrated/native tests remain the maintainer's responsibility.

### What AST comparison means (explain to the maintainer)

Python builds an *abstract syntax tree* (AST) representing operations, expressions and control flow. Wrapping lines or changing comments should leave that tree unchanged. A docstring is represented in the AST, so for a documentation audit compare executable trees **after deliberately excluding only recognized docstring statements**. Replacing `dict(...)` with `{...}` changes the tree even when behavior is equivalent; exact-type changes can alter which inputs pass. AST equivalence does **not** prove identical runtime effects (for example import timing, reflection, or environment differences). Explain test outcomes in ordinary language, never use “AST pass” as a substitute for showing the meaningful semantic distinctions.

## Deliverable and response templates

### A. First response to a fresh lint report

1. **Baseline and evidence:** file/branch/commit/dirty state, Pylint version/flags and counts; clear limitation if some sources are unavailable.
2. **Proposed mechanical package:** grouped items the maintainer can approve together, with any caveats.
3. **Decision docket:** a short table with `warning → evidence → recommendation → maintainer decision requested`; split a warning code into separate cases if their causes differ.
4. **Outstanding investigations:** exact source/test evidence needed and how it will decide the issue; not vague “look more closely.” Include any potential pre-release defect separately from Version 2 design opportunities.
5. **Approval plan:** explain that the three implementation passes and one final patch follow only after decisions close. Do not ask for blanket implementation consent while significant choices remain conditional.

### B. Decision docket entry — example structure

> **C0415 — `Recovery.authenticate()` local `CallerIdentity` import**  
> Current call: credentials are obtained from D-Bus and then wrapped by `CallerIdentity`  
> Checked: importing module, import graph, callers and standalone execution paths **[record exact findings]**  
> Alternatives: move import to module scope / retain lazy import with narrowly justified suppression  
> **Recommendation:** **[specific evidenced choice, not “if intentional”]**  
> **Decision requested:** approve that choice or direct alternative  
> State: `NEEDS_EVIDENCE` until the graph and side effects have actually been checked

The bracketed findings above are a **template**, not a claim that the import graph has already been resolved. For a real response, finish the evidence or explicitly identify the local probe needed before presenting a decision-ready recommendation.

### C. Consolidated approval memo

| Group / anchors | Approved disposition | Why / safety condition | Verification |
|---|---|---|---|
| mechanically safe findings | exact edits authorized by maintainer | source contract unchanged | complete-file AST + lint |
| idiom alternatives | exact representation chosen | accepted admissible inputs and side effects | focused positive/negative cases |
| justified suppressions | statement-specific directive | reviewed import, ownership, handler or state contract | suppression scope + relevant tests |
| deferred functional findings | **no change in this patch** | separately scoped decision | separate follow-up |

**Required gate statement:** “All intended dispositions are decided; no unresolved `if intentional`/`if warranted` remains in the proposed patch. Proceed with passes A–C and one validated delivery?” The maintainer may respond with qualifications; incorporate them before implementation.

### D. Final report after implementation

State: exact changed files and paths; applied decision ledger; warning counts and Pylint result; new/retained suppressions with justification; executable AST findings and approved exceptions; focused/full test results and unrun checks; temporary preflight application and hashes; exact ZIP/patch links and commands; independent functional concerns, highlighting any that warrant Version 1 pre-release investigation; and acceptance still reserved to the maintainer. Do **not** equate “10.00/10” with human source-readability acceptance. Also include, based on our use of this DRAFT guide, recommendations for its improvement.


## Completion criteria

- Every reported finding is accounted for: fixed, specifically and validly suppressed, explicitly deferred, or separately classified as a functional issue; no warning is silently overlooked.
- Every qualitative choice was either approved by the maintainer or excluded from the patch pending decision.
- The resulting code preserves intended safety behavior or contains separately authorized, tested, transparently reported changes.
- Source comments/docstrings remain useful for novice maintainers; no misleading explanation was introduced merely to rationalize a suppression.
- The complete patch, temporary application, output hashes, syntax, and relevant behavioral checks are verified and honestly reported.
- The maintainer, not the assistant or a test fixture, controls final source acceptance, signed commits, pushes and publication.
