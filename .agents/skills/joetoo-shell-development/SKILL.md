---
name: joetoo-shell-development
description: Develop and review Joetoo POSIX sh and Bash functions, header dependencies, result ownership, argument handling and shell portability, including BusyBox ash.
---

# Joetoo shell development

Use this guidance for new shell implementations, behavior changes and
functional reviews. Pair it with [source maintainability](../joetoo-source-maintainability/SKILL.md)
for human-readable explanations and metadata. Follow applicable AGENTS
and protected-repository policies. Read the current
[upstream shell conventions](https://github.com/JosephBrendler/joetoo-upstream/blob/master/doc/shell_coding_conventions.md)
and inspect actual definitions, sourcing order, deployment copies and
callers. Identify versions and local changes. Disclose missing evidence.

## Choose the execution context

Distinguish a Bash application from a shared header sourced by POSIX sh
and BusyBox ash in initramfs. Verify available utilities and shell options.
For header work place one-time initialization in the foundation, shared
validation in the core and feature behavior in UI/layout, messaging/severity
or CLI as appropriate. Reuse established primitives. Confirm actual names
and metadata via the current header and extractor.

## Assign ownership before coding

- POSIX scratch such as `_hr_text_rc` is global shell state by convention
  reserved for this function. Initialize before use and explicitly unset
  it at the bottom and on early exits, preferably via common cleanup.
  A prefix alone does not make a variable invocation-local.
- A function's return variable such as `hr_ret` has a unique function prefix
  and no leading underscore. Initialize it to 0 at the top on every call.
  Assign the final result on every path, including errors. Never unset
  it during cleanup. Return its value explicitly. Keep captured child
  results such as `hr_rs_ret` separately owned and initialized. Document
  which outputs remain visible and how skipped or invalid calls are identified.
- Read caller-owned configuration without resetting or unsetting it.
  Document any intentional mutation. Never clear another function's results.
- In Bash declare function-prefixed scratch with `local` at entry.
  Initialize deliberately. Separate declaration from command substitution
  when status matters. Check dynamic scope and avoid shadowing public outputs.
  Bash locals need no POSIX cleanup. Avoid relying on `local` in POSIX code.
- Joetoo pseudo-booleans use `TRUE=0` and empty `FALSE` from the header.
  Assign only those constants. Use uppercase flag names with an identifying
  lowercase prefix for scratch, e.g. `_hr_REPORT_FAILED=$FALSE`. Test
  nonemptiness with `[ "$_hr_REPORT_FAILED" ]`. Numeric statuses and masks
  use lowercase names and numeric tests. Uppercase usage operands may be
  documentation placeholders. Verify real assignments and consumers.

## Preserve arguments and outcomes

Validate arity before expansion and numeric syntax and range before
arithmetic. Prefer portable tests and `$(( ... ))` expansion. Exercise
multiline arithmetic in ash. Distinguish unset from empty parameters and
quote sentinel values such as `"$no_msg"`. Pass literal command arguments
with `"$@"`. Do not reconstruct a command with eval. Use positional storage
when recursion or callbacks require per-invocation isolation. Explain each
layout, shift, saved status and restoration point beside the code.

Guard expected failures and capture status immediately, before negation,
logging or cleanup can replace it. A function invoked conditionally may
need explicit internal failure propagation. Preserve the original action
status independently of reporting failures. Keep bare return values within
0..255 and retain wider data separately. Prevent diagnostic recursion.
Explain skipped work, fallback policy and how callers consume results.
Never infer a retry from presentation failure.

## Qualification and handoff

Check complete files with the intended interpreter and ShellCheck dialect.
For shared functions exercise actual sh, Bash and BusyBox ash where available.
Use isolated fixtures for initialization, metadata, intentional failures,
early cleanup, nested state, nounset and errexit contexts, and argument
boundaries. Test that results survive cleanup and are reset reliably on
a second invocation. Record unavailable environments and separate failures
of dependencies from those of the candidate. Report changed interfaces,
affected consumers and migration implications. Preserve maintainer control
over acceptance, installation, packaging and publication.

## Retained state and repeated calls

Follow success, failure and invalid arguments with a second call in the
same shell. Check the first result before the second call, then check
that published fields were reset and private scratch was cleared. Test
empty arguments, spaces, literal wildcards and a changed IFS. Exercise
nested actions and diagnostic callbacks separately, checking the outer
result and guard cleanup. Put potentially fatal redirections in disposable
child shells and record whether each child returned or terminated.
