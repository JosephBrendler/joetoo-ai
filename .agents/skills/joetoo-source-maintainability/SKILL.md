---
name: joetoo-source-maintainability
description: Write, modify, audit and improve Joetoo POSIX shell, Bash, Python, JavaScript, and C++ source comments, function contracts, and extractable metadata using the established script_header_joetoo summarize_header conventions and the joetoo-kwin-stage-upstream explanatory-comment standard. Use for Step 1.9 joetoo-kwin source stabilization and later Joetoo maintainability reviews.
---

# Joetoo source maintainability and structured metadata

## Purpose - make all code readable and maintainable even by a novice human developer

Use this canonical skill for new development, modification and retrospective
source-stabilization/readability audits. Combine (1) concise,
structured contracts that can feed generated references with (2) explanatory
inline comments that clarify *why* non-obvious code exists. The source of truth
is the implementation, not a comment or an anticipated release contract.

For `joetoo-kwin` Step 1.9, audit all curated production source code,
including Bash, Python, JavaScript, C++ implementations and headers,
before source-release transfer and `tarup`. This skill is reusable beyond that
task; do not hard-code its inventory into the skill.

## Applicability to new development
- Apply the explanatory-comment and novice-maintainer comprehension requirements of this skill when writing, modifying or refactoring executable code, not only during retrospective documentation audits.
- Newly introduced compound expressions, regular expressions, JSON filters, shell expansions and subprocess invocations must receive the same adjacent explanatory treatment required during an audit.
- Prefer readable incremental construction where it materially improves comprehension.
- Passing syntax, lint and regression checks does not establish compliance with this requirement.

## Authority and source discovery

1. Read applicable repository/workspace/project `AGENTS.md` and the current
   architecture, task HANDOFF, packaging contract, and current branch. For
   `joetoo-kwin`, enumerate production sources from project-root `MANIFEST`.
   Review actual callers/callees and do not use historical archives as the
   authoritative current implementation.
2. Inspect the **actual installed/checked-out** `script_header_joetoo`,
   especially `summarize_header()`, `_sh_render_buffered_tag()`, `toc()`, and
   several real function metadata blocks. Examples: `summarize_header -f toc`
   and `summarize_header -f j_msg`. Metadata output assists discovery but is
   not a substitute for reading the code.
3. Inspect `tools/joetoo-kwin-stage-upstream` as a model for explanatory
   comments: function purpose, non-obvious language semantics, subprocess
   outcomes, ordering, safety and explicit limits. **Do not** assume it already
   follows the complete structured-metadata declaration layout.
4. Follow the relevant `script-header-joetoo` skill, when present. Confirm
   syntax/extractor behavior against the installed version; if version differs,
   report the differences rather than silently extending the format.
5. Use connected repositories read-only unless expressly authorized. Do not
   modify protected `joetoo-upstream` or `joetoo`, run `tarup`, publish,
   install, change host configuration, commit or push without permission.

## Two complementary documentation layers

- **Structured contracts:** concise purpose/signature, arguments, options,
  outputs/return statuses, external globals/state, dependencies, prerequisites,
  mandatory invariants, notes and warnings. Make these discoverable by tools.
- **Inline explanations:** why mechanisms and ordering matter, non-obvious
  Bash/Python/JS/C++ behavior, security and lifecycle decisions, failure
  classifications, and deliberate tradeoffs. Don't narrate trivial code.

Add documentation only after verifying the actual behavior. Do not assert
unproven guarantees, fabricate error-code meanings, or mask defects with prose.

## Mandatory block-level inline comprehension

A function contract is not a substitute for documenting its implementation.
Inspect **every function** statement by statement, splitting its body into
logical blocks. A block may be one or two lines if a single expression carries
non-obvious behavior; a simple sequence may form a larger block. Comments
should enable a junior developer unfamiliar with the project to understand the
code without reconstructing its meaning from callers, tool manuals or tests.

For **each nontrivial block**, establish and explain the applicable facts:

1. **Purpose:** what it accomplishes and why it is needed here.
2. **Inputs/state:** where important values originate; local, global config,
   caller-local/dynamically scoped, environment, prior command or external state.
3. **Mechanics:** unfamiliar language semantics, short-circuit chains, pipelines,
   command substitutions, file descriptors, subprocess options and ordering.
4. **Data contracts:** input/output framing and types, JSON schemas/filters,
   IPC and helper protocols, process statuses and their verified meanings.
5. **Decisions:** what each meaningful branch permits, prevents or skips.
6. **Failure handling:** reasons for return, continue, retry, fallback, ignored
   failures or deliberately nonblocking reporting.
7. **Invariants:** ownership, lifecycle, security, ordering and resource bounds
   that constrain how this block may safely operate.

Place the explanatory comment **beside the relevant statement or immediately
before its block**. Do not merely summarize the function once at its start or
in post-function metadata. Existing messages (e.g. `j_msg`) can suffice only
when they genuinely explain the decision or operation, not simply its outcome.
Do not narrate self-evident assignments or inflate volume for its own sake;
**brevity is not a reason to leave a nontrivial block opaque**.

Verify claims against the real called helper, caller and implementation. When
code invokes external tools or helpers, explain their purpose, important
options, input framing, outputs and failure interpretation *at the use site*;
the reader should not need to run `--help` or reverse-engineer a JSON filter.
Call out non-obvious pseudo-boolean and variable conventions, dynamic scope,
resource-path assumptions, `|| :` / other status suppression, and differences
between action status and message/reporting status where relevant. Explain
*what the code does*, even if the technique seems awkward; do not justify
questionable implementation as intrinsically necessary without evidence.

When code appears overly complex, inconsistent with Joetoo conventions or
broader best practices, or potentially defective, **record the concern
separately for maintainer-directed refactoring**. Also report places where
following Joetoo convention appears to conflict with established practice.
Do not rename, simplify, reorganize or change executable behavior during the
documentation audit. Document verified behavior; flag uncertainties instead
of inventing contracts or silently fixing defects.

**Coverage is a completion criterion:** after drafting, reread each function
in order. Account for every nontrivial block with an adjacent explanation,
or identify it and justify specifically why its code/message is already clear.
Report material gaps as incomplete; metadata extraction, lint success and
regression parity alone do not establish maintainability or justify `ACCEPTED`.
Only the maintainer may accept an audit. This is part of the existing review,
not a new stage or permission gate.

### Recurring defects and architectural relevance

During initial review, compare relevant resource acquisition, ownership
transfer, cleanup and permission handling with previously demonstrated defects
in the project. Include descriptors, temporary resources, publication modes,
actual permissions, inherited umask and accuracy of cleanup reporting where
applicable. Similar syntax is not proof; use bounded failure injection or mode
probes in disposable fixtures, distinguish demonstrated defects from suspected
concerns and accepted patterns, and assess severity (short-lived utilities
versus persistent services). Investigate comparable patterns before sending a
readability candidate for personal review where practical. Keep functional
fixes separately authorized and qualified; do not reopen unrelated accepted
components or exhaustively audit speculative exceptional paths. See the
[Pylint investigation procedure](../joetoo-pylint-remediation-procedure/SKILL.md).

Before substantial polishing of a development, diagnostic, installation,
migration or maintenance tool, establish its current architectural purpose,
actual callers/operator entry points and continued necessity. Check whether
packaging, user instructions or newer workflows supersede its responsibilities.
Distinguish stale descriptive milestone references from literal compatibility
identifiers and migration contracts. Recommend retention, adaptation or archival
with evidence before investing further; preserve source and tests pending the
maintainer's decision. Apply this principally to development tools. Examine
possible retirement of production components (including `libexec/`) only
when authorized feature or architecture changes make the question relevant;
absence of an obvious caller is not evidence of obsolescence. Trace imports,
dynamic interfaces, subprocesses and compatibility paths before recommending
retirement. Do not change functional scope during a documentation audit.

### Novice-maintainer comprehension and comment conventions

Assume general programming knowledge, not familiarity with the language or
project. Explain sequence unpacking, comprehensions, generators, variable
scope, subprocess input and command-line versus function arguments where
needed. Preserve the practical purpose of algorithms and accurate tutorial
explanations; do not remove them just because experts know the construct.
For inline comments, use lowercase explanatory phrases separated by semicolons,
without terminal periods; avoid awkward one- or two-word continuation lines.
Prefer 80 columns, applying PEP 8 line-length guidance for Python. Identify
project-specific functions or variables rather than unexplained terminology.
Review existing comments against these conventions while preserving meaning;
propose correction of inaccurate comments rather than silently deleting them.
Use idiomatic sentences in Python docstrings. Keep documentation-only changes
separate from refactoring; identify any necessary behavior-preserving Bash
declaration formatting for metadata extraction explicitly.

### Shell readability and ownership

Apply [Joetoo shell development](../joetoo-shell-development/SKILL.md)
for the target dialect and variable lifecycle. Explain the distinction
between scratch, published numeric returns, masks, pseudo-booleans and
caller-owned strings. Explain positional storage at each layout change,
including why nested calls require it. Keep examples consistent with the
function's namespace. Prefer unnumbered comments and retain conventional
acronyms and literal identifiers. Leave blank code lines entirely empty.
Use visible escape sequences such as `printf '\033'` for control bytes in
examples. Avoid invisible paste artifacts. Preserve intentional data.

## Exact current POSIX shell and Bash metadata convention

The source-reviewed `summarize_header()` in
`joetoo-upstream/dev-util/script_header_joetoo/script_header_joetoo`
recognizes a function line at **column one** matching a shell name followed
by `()` and a space. It extracts the top-level description from the `#`
comment on that declaration line; metadata tags are later associated with the
last recognized function. The existing Joetoo layout uses the opening `{`
on the **following line**. The parser recognizes the declaration, not the
brace as a separate metadata field; do not claim that it validates braces.

Prefer this formatting when converting `joetoo-kwin` Bash functions:

```bash
file_parity() # Return success only when release inputs have byte/mode parity
{
    local _fp_src=$1 _fp_dest=$2
    # ... existing implementation, unchanged ...
}
# @usage file_parity SRC DEST
# @args $1: source file path
# @args $2: staged destination path
# @ret 0 when both are safe, regular, byte-identical, and mode-identical
# @ret nonzero otherwise; the current function does not classify causes
# @deps cmp, stat
# @rule do not equate a zero rsync exit with successful file parity
```

This layout **can require rearranging the function opening** from
`name() {` into `name() # description` followed by `{`. That is a small
**executable-syntax/layout edit**, not a literal comment-only change.
Preserve the function body and verify its syntax and behavior. Keep these
formatting changes separately recognizable in the diff and avoid unrelated
code changes. Do not change function declaration styles in Python/JS to mimic
shell metadata.

Tags recognized in the current parser are literal, unindented lines beginning
`# @tag ` (starting at column one), with lowercase tag names. Use preferred
ordering `usage opts args ret deps vars req rule note warn ex`. Include
`@usage` as the baseline for each normal function; add other tags as actually
applicable. Prefer lines shorter than 80 columns. Use these existing tags:

| Tag | Purpose |
| --- | --- |
| `@usage` | Invocation/signature |
| `@opts` | Options or option-like arguments |
| `@args` | Argument meaning |
| `@ret` | Return status, emitted output and/or returned value |
| `@deps` | Called functions, tools, modules or package dependencies |
| `@vars` | External globals required or mutated (not merely local variables) |
| `@req` | Preconditions or required state |
| `@rule` | Required behavior and invariant |
| `@note` | Explanatory/administrative note |
| `@warn` | Important warning |
| `@ex` | Example |
| `@cont` | Manual next display line under the prior tag |
| `@append` | Append to prior tag's buffered payload, then smart-wrap together |

### `@cont` is not `@append`

The actual parser maintains a current tag and text buffer:

- On a primary tag such as `# @rule ...`, it flushes the previous tag and
  starts the new tagged payload in a buffer.
- On `# @append ...`, it **does not flush**. It appends a space and this text
  to the existing buffered payload. The combined text is emitted and
  automatically smart-wrapped as **one tag entry**.
- On `# @cont ...`, it **flushes the buffer first**, then prints this text
  immediately on a **separate, aligned, continuation line**, without a
  repeated tag label. It thus enforces a deliberate displayed line break.

Example:

```bash
# @rule a long logical requirement whose sentence continues
# @append without requesting a forced line break in generated output
# @cont a distinct aligned line intentionally separated from the rule
```

The first two lines become one smart-wrapped `rules:` entry; the `@cont`
text appears beneath it on a new aligned line. Neither tag introduces an
independent new category. Do not use `@cont` merely because the source comment
line was too long; use `@append` for that case. Don't presume `@append` after
an already-flushed `@cont` behaves like continuation of its printed line;
write normal primary-tag / append / cont sequences.

The parser's display implementation and its prose may not agree in every
edge case. Check extraction on representative files rather than inventing
unsupported tag syntax. Avoid metadata text containing a backslash directly
followed by `U` or `u`; prefer `U+` notation, per the existing header's
formatting warning.

### Compatibility and testing caution

The current `summarize_header()` enumerates installed header files under
`JOETOO_HEADER_DIR` and uses name/glob conventions for
`script_header_joetoo*`; it is **not** a general arbitrary-path parser.
Do not claim `summarize_header -f function` can immediately read an arbitrary
`joetoo-kwin` file. A temporary, isolated fixture with the expected directory
and name convention or a separately reviewed adapter may be used for parser
compatibility tests. Do not install/copy into `/usr/sbin` or modify the real
header merely to test extraction.

When measuring compliance, distinguish metadata *parseability* from its
semantic correctness: generated text can look good while describing the code
incorrectly.

## Python conventions

Use module docstrings for responsibilities and boundaries, and idiomatic
function/class docstrings for parameters, return values, exceptions and side
effects. Explain subprocess lifetime, safe filesystem/persistence boundaries,
state changes and error classifications inline when needed. Map these
information categories conceptually to Joetoo tags but do not insert
shell-style post-function tag blocks in Python or claim that the current
`summarize_header` parses docstrings. A Python adapter is separate work.

### Python imports, constants, and operator-facing help

Document each import's actual role with a short comment immediately to its
right, aligning comments within small related groups where useful; use a
preceding explanation if it cannot fit. Preserve normal import grouping and
PEP 8 line-length guidance. Do not relocate imports solely for comment style.

```python
import argparse           # parse command-line options
import json               # decode transition manifests
from pathlib import Path  # construct filesystem paths
```

Prefer readable constant declarations; align assignments and right-hand
comments narrowly within logically related groups when helpful. Explain units,
ranges and contract significance as needed; avoid excessive whitespace or
whole-module alignment. Preserve names, order, types and values in audits.
Use the smallest appropriate lint suppression scope; justify the actual
constraint (including a module-wide line metric only when necessary), rather
than decomposing code merely to reduce physical line count.

Determine whether a module docstring is consumed by `--help` (e.g.
`ArgumentParser(description=__doc__)`). In that case use concise operator-facing
purpose, action categories, prerequisites and safety restrictions; let argparse
supply the generated usage/options list. Put detailed architecture, historical
context and implementation rationale in organized adjacent comments and
function/class docstrings. A second unassigned triple-quoted string is not
another module docstring. `RawDescriptionHelpFormatter` is a possible deliberate
help-presentation change, not a comment-only edit. Check the resulting `--help`
when affected; docstring-excluded AST parity does not prove help output parity.

## JavaScript conventions

Use conventional JavaScript comments to establish a clear distinction between module documentation, function contracts and implementation commentary.

| Purpose | Comment convention |
|---|---|
| Copyright and SPDX header | Preserve existing `//` style |
| Module-level architectural overview | `/** ... */` |
| Function purpose and contract | JSDoc `/** ... */` |
| Named asynchronous callback documentation | JSDoc where useful |
| Substantial algorithmic block | `/* ... */` or consecutive `//` lines |
| Explanation immediately preceding a statement | `//` |
| Short end-of-line clarification | `//` |
| ESLint suppression and rationale | Preserve localized `//` directives |

Function documentation should describe purpose, parameters, return values, side effects, ownership boundaries, asynchronous behavior and failure semantics as applicable. Use conventional JSDoc tags such as `@param`, `@returns` and `@throws` where they materially improve understanding. Verify documented types and contracts against the actual implementation.

Function-level documentation does not replace the mandatory block-level inline comprehension review.

For embedded JavaScript environments such as KWin, explain interpreter-provided globals, externally owned objects, asynchronous callbacks, signal connections, timer lifetimes, positive window identity, and application-specific API behavior. Explain safety invariants adjacent to their enforcement points.

Preserve executable behavior, existing explanatory information, localized lint directives and literal source anchors used by regression tests. Historical milestone references may be replaced with accurate descriptions of current behavior when their original wording is obsolete.

For comment-only changes, prefer exact executable-token and complete AST equivalence, excluding comments and source-position metadata. No executable normalization exceptions should be necessary.

Do not introduce documentation dependencies, lint plugins, runtime syntax changes or test-harness refactoring solely to enforce documentation style.

Do not claim current `summarize_header` parses JSDoc; future extraction/adapters are separately authorized work.

Documentation conventions exist to improve novice-developer comprehension, not to achieve cosmetic uniformity.

## C++ conventions — mandatory maintainability audit

Include every curated C++ implementation and header in the **same mandatory
source-maintainability audit** as Bash, Python and JavaScript. For joetoo-kwin,
derive the current inventory from `MANIFEST`, including
`native/managed-close/adapter.cpp`, `native/managed-close/x11.cpp`, and
`native/managed-close/channel.h`. Review related `CMakeLists.txt` build
comments and installation assumptions. Review `metadata.json` separately
for accuracy/provenance, not as C++ function source.

- Write concise file-level purpose, boundaries, version-sensitive KWin/Qt/X11
  dependencies and relevant build/ABI assumptions.
- Use consistent, Doxygen-compatible `///` or `/** ... */` contracts for
  nontrivial public functions/classes/APIs: parameters, returns, failures,
  ownership/lifetime, requirements and side effects. Document internal helpers
  proportionately; avoid narrating trivial code.
- Explain non-obvious C++ and Qt semantics at their use sites: state and
  cleanup, event-loop or signal/slot assumptions, thread-affinity when
  relevant, X11/XWayland protocol behavior and order-dependent operations.
- Adopt Joetoo's **information categories** without copying Bash `# @tag`
  syntax into C++. The current `summarize_header()` does not parse Doxygen.
- Do not change signatures, ABI, build policy, source behavior or conditional
  compilation under the guise of commenting. Copyright/SPDX provenance remains
  a parallel release audit, not an exclusion from maintainability review.
- Validate via diff and relevant native build/syntax tests when the required
  environment exists; disclose unavailable build validation.

## Audit workflow

1. **Inventory:** derive in-scope production Bash/shell, OpenRC/eselect,
   Python, JS, C++ implementations and headers from the current curated
   source manifest. Include CMake in the related explanatory review; review
   configs/examples and licensing provenance separately. Do not omit imported
   or non-executable source modules.
2. **Inspect:** read the full source and relevant callers, implementations,
   return paths, globals, and actual safety enforcement.
3. **Assess:** identify missing contracts, stale assertions, opaque blocks,
   misleading comments, security implications and unnecessary narration.
   Check the whole function, not just its header or most complex branch.
   Record implementation/design concerns separately from comment changes.
4. **Draft:** add adjacent block-level explanations as well as contracts;
   prepare small reviewable batches. Bash may require declaration formatting
   for parser compatibility; make those changes explicit. Do not refactor.
5. **Validate:** inspect a complete diff; run dialect-appropriate checks for shell, appropriate
   ShellCheck using Joetoo stubs, Python syntax/AST and focused unittests,
   `node --check` and relevant JS tests, plus relevant C++/CMake build or
   syntax checks when available. For metadata, test actual extraction
   in a safe fixture where feasible. Check `git diff --check` and, if useful,
   full regression suites. Do not claim static checks prove equivalence.
6. **Review:** independently reread every edited function for inline coverage
   and factual accuracy, identifying any intentionally uncommented nontrivial
   blocks and why they are sufficiently clear. Present findings, patch, test
   evidence, separate refactoring concerns and proposed ledger disposition.
   Obtain maintainer approval before updating an accepted status.

For the Step 1.9 audit, maintain a ledger under `task_1.9/` with each file's
status: `PENDING`, `INSPECTED`, `DRAFTED`, `VALIDATED`, `ACCEPTED`, or `BLOCKED`.
Include reviewed revision and any separately scoped functional issues.

### Retrospective audit completion and enforcement

For retrospective audits, establish exact scoped sources and current contracts,
including HANDOFF, scope, packaging and architecture as relevant; present the
assessment before drafting. Use the same block-level standard as new code.
Explain relevant Bash dynamic scope, `BASH_SOURCE`, pseudo-booleans, `jq`
flags/filters, and action versus reporting status at use sites. Independently
reread every function after drafting; document coverage exceptions by stable
searchable anchor, not just line number. Classify technically wrong or
materially missing contracts as BLOCKING and wording/formatting refinements
as OPTIONAL; present substantive findings together, not serial optional
revisions. For a blocker-only review report only substantive blockers, or
recommend acceptance when none remain. Never invent evidence or guarantees.
Validate complete-file syntax and structural equivalence when applicable;
report baseline failures and unrun checks separately. Independently document
any authorized functional correction and its evidence even if committed with
readability work. Use the patch-delivery skill for the five separate delivery
phases and exact input custody. Do not expand scope or accept the audit on
behalf of the maintainer. The audit is not provenance, release, packaging,
installation or native acceptance.

**Completion gate for both development and audit:** before delivery, account
for actual contracts, relevant known defects, all nontrivial edited blocks,
source identities and modes, applicable checker coverage and test limitations.
For audits include the full scoped function coverage and proposed ledger
status. If a material requirement is unmet, say exactly which one and why;
never report an unqualified completion as accepted.

## Safety and review gates

- Preserve accepted KWin identity/ownership, non-destructive broker restart,
  distinct local placement versus remote usability, private persistence and
  credential boundaries. Explain actual enforcement, not just requirements.
- Distinguish operation exit status from `handle_result`/presentation status;
  ordinary nonzero exit codes are not a universal cross-function enumeration.
- Do not use unscoped `umask 077` snippets. For private file creation use an
  explicitly scoped subshell, or a local file mode such as `install -m 600`
  when appropriate; do not change the user's interactive shell defaults.
- Do not transfer sources, run `tarup`, create an ebuild, publish or modify
  protected repositories as a consequence of completing comments.
- Avoid new metadata tags unless existing `@req`, `@rule`, `@ret`, `@vars`,
  `@note`, and `@warn` are demonstrably insufficient; propose any extension
  and its parser/test implications separately.

## Required batch deliverables

1. Audited files/functions and concise deficiency assessment.
2. Function metadata coverage and exact `@cont`/`@append` usage rationale.
3. **Per-function inline-block coverage:** explain the important blocks now
   documented; identify and justify any nontrivial blocks left uncommented.
4. Complete patch/diff, with any Bash opening-layout changes identified.
5. Syntax/static/parser/focused test results and their limitations, including
   any baseline failures rather than treating them as new regressions.
6. Verified functional defects, awkward constructs, convention/best-practice
   tensions and potential refactors **separately** from documentation edits.
7. Audit-ledger status proposal and remaining blockers; `ACCEPTED` is reserved
   for the maintainer after examining inline readability and factual accuracy.

Finish only when all designated in-scope sources have been reviewed, qualified
as applicable and accepted by the maintainer; do not silently expand a tool
audit into a production audit. Completing this audit does not certify source
transfer, license provenance, tarball, installed image or native acceptance.

## Verify the reader can trace a report

For each positional rewrite, show the input and output slots, what is
discarded, and which callback can overwrite shared names. Explain how
quoted "$@" preserves each argument. Trace one complete failure, such
as action 42 plus text failure yielding mask 129, detail 256 and final
wrapper status 42. Label injected defensive cases separately from faults
observed in ordinary execution.

After renaming a function, check metadata, examples, dependency lists,
test inventories and expected help text. Exercise the actual extractor
against the final source. Inspect meaningful field contents as well as
headings, including wrapped continuation lines.
