---
name: joetoo-patch-delivery
description: Produce, preflight, verify, bundle, and explain reviewable Git patches for Joetoo projects, especially nested Git projects. Prefer a tested, checksum-verified ZIP when delivering a patch with a preflight or other companion files; use a standalone .patch for simple one-file deliveries.
---

# Joetoo: reliable Git patch delivery

## Purpose and non-negotiable result

Deliver patches the maintainer can **download, locate, safely preflight, apply from the actual working directory, inspect, and validate**. A successful `git apply` exit status alone is **not** proof of application: Git may skip patches whose paths are outside the current directory and still return success.

**Success requires evidence that every intended file changed, appeared, or was removed as designed, and that the resulting complete files pass the appropriate checks.** A patch with correct content but incorrect Git paths, missing new files, a misleading ZIP layout, a syntactically invalid result, or unusable instructions is **not ready for delivery**.

This skill supplements, but never overrides, repository `AGENTS.md`, the active task `HANDOFF.md`, the user's authorization, and other applicable skills. Produce review artifacts only; do not commit, push, deploy, edit protected repositories, or alter the maintainer's checkout without explicit authorization.

**Safety distinction:** an isolated *preflight* modifies only a disposable copy; a subshell confines `exit` to that shell but **does not provide rollback or atomicity**. If patch 1 applies to the real checkout and patch 2 fails, patch 1 remains applied. Use the complete preflight **before** applying any patch to the real checkout.

**Commit and signature boundary:** preflights, patch generators, and test
fixtures must **never run `git commit`**, even in a disposable repository.
Every commit requires explicit maintainer authorization, a sign-off by the
responsible person (`-s`), and that person's cryptographic signature (`-S`).
Never disable required signing with `commit.gpgsign=false`, `--no-gpg-sign`,
or other workarounds; do not invent an identity to make a fixture commit.
An uncommitted Git fixture is sufficient: use `git init`, stage the exact
baseline *only in the fixture's index* with `git add`, edit the working copy,
then use `git diff --binary` and a separate `git apply` fixture for validation.
No Git commit, signature, sign-off, push, or change to the real checkout is
necessary to create and test a patch.

**Noninteractive Git output:** always use `git --no-pager` in runnable
commands, including producer fixtures and recipient instructions. Do not rely
on an interactive shell alias, Git configuration, or output redirection to
prevent paging. Preflight subprocesses must explicitly invoke
`["git", "--no-pager", ...]` and supply an environment copied from the
existing process with `GIT_PAGER=cat` and `PAGER=cat`. Apply these overrides
also to child scripts that may invoke Git. Do not change the maintainer's
persistent Git configuration. An interactive pager must not block a preflight.

## 1. Establish the repository and recipient context

Before making a patch, record and report:

- Repository **top-level root**, project-relative subdirectory, branch, and exact baseline commit. Do not mistake an older handoff checkpoint for the latest pushed commit.
- Recipient's **intended directory for running `git apply`** (which may not be the Git root).
- Exact intended files, including new, renamed, and deleted files; note unrelated dirty files that must be preserved.
- Any **known uncommitted working-tree changes** on which this patch depends. A commit SHA alone is insufficient if the patch targets a file the maintainer has already modified.
- Requested format: a single `.patch` for a simple one-file delivery; **one checksum-verified ZIP** when the patch has a preflight, multiple patches, or other companion files, unless the maintainer prefers another format. This avoids distributing multiple files through independently failing download links.

When the checkout is available, inspect it:

```bash
pwd
git --no-pager rev-parse --show-toplevel
git --no-pager rev-parse --show-prefix
git --no-pager branch --show-current
git --no-pager rev-parse HEAD
git --no-pager status --short

# End of commands
```

For `joetoo-ai`, directories directly under `workspace/projects/` such as joetoo-kwin are each a **project directory within a larger Git repository**. A patch for `libexec/foo.py` must normally use `a/workspace/projects/<project>/libexec/foo.py` and `b/workspace/projects/<project>/libexec/foo.py`, including when the maintainer runs `git apply` from the project directory.

For a patch that touches **both** the project and root-level paths such as
`.agents/skills/`, apply from the **Git repository root**. Applying that patch
from the nested project directory can silently skip the root-level files;
validate from the exact directory prescribed to the maintainer.

**Never** generate a project-relative patch and assume Git will find the file from a nested working directory. Do not rely on guessed `-pN` strip counts. Generate correct Git-root-relative paths at the source.

If only GitHub files are accessible, fetch the exact known commit, not a moving branch. Explicitly distinguish the remotely retrieved committed file from the local file after already-applied but uncommitted patches. Where the patch depends on the latter, specify the exact prerequisite patch(es), sequence, and preferably the SHA-256 of the full expected source file.

**Validate externally retrieved source identities before using them.** Do not
assume that a commit ID, Git blob ID or checksum returned by a remote tool is
complete or correct.

- Require full-length hexadecimal identifiers appropriate to the repository's
  Git object format (40 characters for SHA-1, 64 for SHA-256); require 64
  hexadecimal characters for SHA-256 file checksums.
- Where complete source bytes are available, independently compute their Git
  blob IDs and/or file checksums and compare them against the expected identities.
- Prefer independently verified committed bytes or maintainer-confirmed full-file
  checksums over unverified remote metadata. A checksum of retrieved bytes alone
  does not establish that those bytes match the intended committed source.
- Never guess, pad, truncate or otherwise repair an invalid identifier. Re-fetch
  or independently establish the correct identity before proceeding.
- Record the identity's origin and verification method. Stop on malformed
  identifiers or unresolved discrepancies; do not weaken the preflight to
  accommodate them. If complete verification must occur in the maintainer's
  checkout, disclose that limitation and require it before real application.

### Exact source and permission custody

Before producing a patch, establish the complete exact bytes of each existing
target that will be modified, removed or relocated. A known clean committed
target at the pinned revision is sufficient; a reported or reasonably suspected
local edit to a target requires its complete actual contents (uploaded file,
accessible checkout, or reconstruction verified against its full identity).
Unknown changed target contents are a blocking prerequisite, not an invitation
to guess hunks. Use existing conversation evidence to avoid redundant status
requests; ask only for missing target identities or bytes. Unrelated dirty files
may remain if their custody and exclusion are established. A generator may
construct the candidate locally from complete pinned sources if producer bytes
cannot be transferred; do not claim the generated patch has already passed.

Record separately: (1) Git blob ID (content), (2) Git tree/index mode (file type
and executable classification), and (3) actual filesystem permission bits.
Neither blob IDs nor content checksums encode permissions. Git mode 100755
can describe a file with actual mode 0700; a shebang does not establish mode.
Inspect actual permission bits, not just Git status. Preserve them on content
edits, temporary replacement, copies and relocations; preserve Git mode
independently. Never normalize to 0644/0755 or change permissions to silence
lint. Pin and qualify intentional mode changes separately. If actual recipient
permissions are unknown, obtain or record them at preflight and verify that the
real application preserves them; do not assert unobserved permissions. Git
application may recreate files under umask; if qualification demonstrates
mode drift, explicitly preserve/restore the recorded prior modes for only
the authorized targets, checking their content identities first.

### Maintainer refinements after delivery

The original expected-output manifest and PASS record describe the exact
candidate qualified at delivery. Retain them unchanged. A later intentional
maintainer edit is a new source state, not a retroactive failure of that record.
Compare the actual complete refined source with the qualified candidate;
classify documentation, executable and permission differences separately,
perform proportionate qualification, and record new identities and acceptance.
Do not overwrite refinements or rewrite the old verifier to accept new bytes.
An unexplained mismatch before initial verification remains a delivery failure.
The exact-source prerequisite above applies to every subsequent patch.

## 2. Construct the complete patch against the correct source state

- Prepare **complete baseline and candidate files** in an isolated staging area preserving full Git-root-relative directory structure.
- Prefer a disposable Git repository mirroring the real repository layout. Stage the *exact pre-patch source state* in the fixture's Git index **without committing it**, modify only the working files, and generate a genuine `git diff --binary`. The index supplies the comparison baseline; creating a commit is unnecessary and prohibited for preflights.
- Preserve file content, modes, line endings, copyright, comments, and user-owned changes outside authorized scope.
- For executable scripts and scripts selected by `validate_scripts`, verify
  that the required shebang begins at byte zero (`#!`), both before and after
  the edit. A leading blank line or byte-order mark can silently prevent the
  validator from selecting a script even when Python compilation succeeds.
  Report a preexisting violation and obtain or record authorization for its
  repair; do not silently change unrelated files or require a shebang in
  ordinary modules/data files that do not use this script contract.
- Include **new files** explicitly. Untracked files do not appear in ordinary `git diff`; stage them inside the disposable repository.
- Avoid hand-constructing diff headers or rewriting prefixes unless the final output is retested in the true nested layout.
- Keep unrelated files out. If documentation is added, ensure it is included in both the patch and the expected output manifest.
- For multiple patches, **pin their order and source states**. Patch B must be generated and tested against the *result of patch A*, not independently against the starting baseline. Distinct filenames (including `v2` for a correction) prevent accidental use of stale versions.

**Mandatory patch inspection:**

```bash
head -n 8 "$patch_file"
git --no-pager apply --stat "$patch_file"
git --no-pager apply --numstat "$patch_file"
git --no-pager apply --check --whitespace=error "$patch_file"

# End of commands
```

Compare all `diff --git a/... b/...` paths against the exact expected file list. Treat missing, extra, or incorrectly rooted paths as release blockers. For sequential patches, perform this inspection **at each applicable state**.

## 3. Prove each patch applies to the actual nested layout

**Never stop at `git apply --check` or zero exit status.** Use an isolated throwaway Git repository containing:

1. The **full** relevant pre-patch file contents, not just changed hunks; preserve the same Git-root-relative paths.
2. The same nested current working directory from which the recipient will apply the patch.
3. The relevant already-applied but uncommitted changes, if the recipient's expected state includes them.
4. The same untracked-new-file situation where relevant.

From the **recipient's actual apply directory** (Git root for mixed root/project patches; nested project directory for project-only patches), run `git apply --check`, then **actually apply** with `git apply --verbose`. Require affirmative `Applied patch ... cleanly` messages for every intended path. **Any `Skipped patch` is failure, even when the command exits with status 0.** Do not count merely printing that message or receiving an exit code as proof.

After each application, independently verify:

When the test fixture stages its baseline before applying a patch, `git status`
may report `AM` (staged baseline plus working-tree modification). Compare the
**working-tree diff** and final hashes to the expected paths rather than
mistaking that intentional fixture state for an unexpected real-checkout edit.

- `git status --short` shows the expected modified/deleted/added paths; new files may appear as `??` and be omitted by unstaged `git diff --stat`.
- Each expected output file has the intended bytes, preferably by SHA-256; preserve unrelated dirty files.
- No unexpected paths changed or appeared.
- `git diff --check` passes on tracked edits; check new text files separately as needed.
- All applicable syntax, parsing, focused regression, and lint checks succeed, or each unrun check is explicitly reported.
  For `validate_scripts`, require the per-file checking/result output and actual
  applicable lint diagnostics or score; an ingested filename, rapid completion
  or zero shell exit alone does not prove that the script was checked.

For multi-patch work, check these postconditions **after each stage**, not only after the final patch. A final valid file does not excuse an invalid intermediate stage if the maintainer is expected to review or apply stages independently.

If only a simplified fixture or partial-file context is available, say so. **Do not call a partial fixture a full-file verification.** A successful nested application of changed hunks cannot detect a broken parenthesis elsewhere in the complete resulting module.

## 4. Prefer full-source preflight for sequential or behavior-preserving edits

A **preflight validator** is strongly recommended for multi-patch deliveries, large mechanical edits, security-sensitive code, or cases where the user must apply changes atop uncommitted local modifications. It is not mandatory boilerplate for a small standalone documentation patch.

The validator should be included as a companion script in the delivery bundle when appropriate. It must run **before any real-checkout application** and perform all modifications inside a temporary directory that it creates and cleans up. Its contract should include:

1. **Input identity:** locate the repository/project and source files; verify expected branch/commit and exact *working-file* SHA-256 if known. Refuse an unexpected source state instead of forcing, replacing, or resetting it.
2. **Realistic fixture:** create a complete temporary Git repository with correct root-relative paths, preserving original bytes, executable modes where relevant, and nested application cwd; use an **unborn HEAD** with a staged baseline, not a test commit. Never invoke `git commit` or turn off GPG signing to make the preflight run.
3. **Stage-by-stage application:** for each ordered patch, show its basename, stat, `--check` result, actual `--verbose` result, and required applied-path messages. Fail on any skipped hunk/path, mismatched file list, nonzero exit, or unexpected file.
4. **Immediate validation:** after *each* stage, parse/compile changed Python modules (or invoke language-appropriate syntax checks), before proceeding to the next stage. For Python, in-memory `compile(source, filename, 'exec')` avoids creating `__pycache__` in the fixture.
5. **Behavior-preserving claim:** for Python formatting-only edits, compare **complete-module ASTs** with source positions omitted (`ast.dump(..., include_attributes=False)`). Parentheses and whitespace generally vanish in the AST. If the user approved an intentionally different but equivalent structure (such as `elif` to `if` after an unconditional `return`), enumerate that exact exception and check it **narrowly**; never normalize away arbitrary `If` nodes, entire methods, or other unexpected differences.
6. **Documentation/comment audits:** added comments normally leave Python AST intact; added docstrings change AST, so compare with docstrings deliberately removed or apply another justified code-behavior check. Do not claim identical raw AST when docstrings changed.
7. **Result and custody:** verify expected source and candidate SHA-256 values, only intended fixture paths changed, and the real working-tree file hashes/status remain unchanged; print a prominent `PASS` or `FAILED` and say explicitly that the preflight did not modify the checkout.

For nontrivial validation, test that the preflight itself rejects a known-bad syntax edit or incorrect source hash. A missing-closing-parenthesis failure caught before checkout modification is **evidence that the guard worked**, not evidence that the patch is ready. Repair the patch, issue a distinct versioned filename, and rerun all verification.

**Test the identity-validation mechanism itself.** Where a preflight validator
is supplied, producer tests must exercise the same identity-verification code
used by the recipient's complete-source preflight. Include rejection controls
for malformed identifiers, valid-length but incorrect identifiers, unexpected
file bytes and incorrect executable modes. Where synthetic fixtures substitute
for complete source files, explicitly disclose that limitation; successful
transformation-anchor and patch-application tests do not independently establish
the correctness of production source pins.

On identity mismatch, report the affected path, expected identity, observed
identity and identity type (and expected/observed mode if applicable). Preserve
the fail-closed behavior and leave the real checkout unchanged.

**Interpretation limits:** AST identity is stronger than syntax validity for formatting work but is **not a proof of full runtime equivalence** (for example, execution environment or reflection may matter). If comparing ASTs while allowing intentional differences, disclose those differences; supplement with focused tests when justified. Preflight may not import or run the broker if that would modify the host or require an unsafe live environment.

**Preflight output must distinguish temporary application from actual application.** For example, label output `TEMPORARY PREFLIGHT FIXTURE` and state `Real checkout unchanged`. `Applied patch ... cleanly` printed by the preflight is not an indication that the user's real file has been modified.

### Select the actual language checker (`validate_scripts`)

The current published Joetoo validator accepts at most one positional target,
a file or directory (default: invocation directory). Directory targets walk
recursively. Examples (run from a directory that contains the intended stub
or use an explicit stub):

```bash
validate_scripts ./path/to/script
validate_scripts ./path/to/directory/
validate_scripts -s ./path/to/script
validate_scripts -l ./path/to/script
validate_scripts -l ./path/to/directory/
validate_scripts -lC ./path/to/shell_library
validate_scripts -lC ./path/to/directory/
validate_scripts -l -C=./script_header_joetoo.shellcheck_filtered_stub ./path/to/shell_library

# End of commands

```

Without a mode flag the normal default is syntax checking; `-s` explicitly
selects syntax, `-l` selects lint (last `-s`/`-l` wins). For recognized shell
scripts lint uses ShellCheck; for recognized Python 3 scripts it uses Pylint
(syntax mode parses the Python AST). Perl uses `perl -c` in both modes.
`-C` requires lint mode and adds static ShellCheck context only. With `-C`,
search from the target directory toward the physical invocation directory for
`script_header_joetoo.shellcheck_filtered_stub`; `-C=FILE` selects an explicit
readable context file. Missing required context is a failure. The stub is not
executed. This is useful for shell scripts sourcing `script_header_joetoo`,
and especially for function libraries using its functions, variables and
conventions whose caller, rather than the library, sources the header.

For recognized Python and Perl scripts, `-C` adds no context and is unnecessary
but harmless with `-l`. This does not mean arbitrary shebang-less inputs are
safe: directory traversal skips shebang-less files; the special explicit
single-file `-lC` path treats a shebang-less file as Bash. Use that exception
only for an actual compatible shell library. Explicitly qualify other
shebang-less sources with appropriate language tools (e.g. Python AST/Pylint,
shell syntax/ShellCheck); do not add a shebang or misclassify a module solely
for validator coverage. `validate_scripts` is not a C/C++ or JavaScript
checker: use Cppcheck and real build/syntax qualification for C/C++, ESLint
and appropriate Node/embedded-JS syntax/tests for JS. Apply the same evidence,
decision, scoped-remediation and validation paradigm. Verify installed tool
versions/help and actual per-file checking; ingestion or exit zero alone does
not establish coverage.

### Permission-sensitive fixtures and integrated invocation

Explicitly establish and verify a test fixture's required actual mode after
creation when its permissions are part of the test. Creation-mode arguments
are affected by umask; a deliberately insecure directory requested as 0755
may actually be 0700. Use disposable test resources, not real production
paths. Qualify relevant cases under representative inherited masks (for
example 0022 and 0077), without changing the interactive shell's umask.
Qualify the real integrated wrapper's parent environment: cwd, umask,
exports, interpreter, resource paths and prerequisites. A passing independent
child invocation is not proof of success under its actual caller. Reproduce
relevant conditions safely; do not weaken production policy or test expectations
merely to pass. Record what ran and what remains unrun.

### Progress and complete evidence

Stream long-running qualification output while retaining full logs where
practical. For silent work, provide stage announcements, periodic elapsed-time
reports, or actual completed-work progress; never invent percentages. In
suitable interactive shell workflows already using `script_header_joetoo`,
consider `progress_inline CURRENT TOTAL` (positive total, valid completed
step); inspect the installed contract and `/usr/bin/demonstrate_header`.
Keep terminal controls out of noninteractive evidence logs and restore any
modified terminal state on failure or interruption. No new header dependency
is needed for a Python preflight. Preserve action exit status independently
of logging and progress presentation.

## 5. Bundle related deliverables in one verified ZIP

**Default for a patch + preflight, several ordered patches, or other companion files: ONE versioned ZIP download.** A single verified archive gives the maintainer one file to download, one extraction directory, one checksum check, and one consistent set of relative paths. This workflow succeeded when separately linked Python preflight downloads were unreliable. It is an **observed workflow improvement**, not a guarantee that ZIP downloads are always more reliable.

**Default for a simple standalone patch with no companion script: directly downloadable `.patch`.** A `.patch` is plain text and is **not** unzipped. Honor an explicit format preference. Avoid offering multiple redundant download formats when one is sufficient.

### Required bundle contents and archive layout

For a preflight-enabled source patch, prefer files directly at ZIP root:

- `actual-name.patch` (or explicitly numbered/versioned patches)
- `actual-preflight.py` (complete working-tree preflight, when supplied)
- `README.txt` or `APPLY_INSTRUCTIONS.md` (exact filenames, prerequisites, sequence, checks, stop conditions)
- `SHA256SUMS` (checksum lines for **every other bundle file**, including README; do not include the ZIP or checksum file itself)

The README must identify which script is **preflight-only**, the exact checkout/apply cwd, patch order, expected source state, expected changed paths, and the five separate phases in section 6 (preflight, preview, apply, verify, optional detailed review). Preflight output must explicitly identify any `git apply` as occurring in a disposable fixture.

**Version replacements unambiguously.** If a bad patch, validator, or ZIP is corrected, publish a distinct basename (`_v2`, `-revised`, etc.) for the replacement bundle. State which older bundle is obsolete. Avoid `*.zip` or `*.patch` wildcards that might accidentally choose stale content. Do not overwrite an existing extraction directory: choose a new versioned directory or stop and reconcile.

### Producer-side verification is mandatory

Before delivering the ZIP:

1. Assemble files from the **final tested** versions and generate `SHA256SUMS` from those exact bytes. Paths in the manifest must be relative to ZIP root, with no external or absolute targets.
2. Inspect the archive file list and run `unzip -t`. Reject missing, unexpected, duplicate, absolute-path, `..` traversal, or symlink entries when they are not explicitly required. Ordinary patch bundles should contain only plain regular files.
3. Extract into a **fresh empty directory** and run `sha256sum -c SHA256SUMS` there. Confirm all expected entries report `OK`.
4. Compare extracted files byte-for-byte with the files used to create the ZIP; do not rely solely on ZIP creation succeeding.
5. Verify the README's exact commands, filenames, ZIP name, extraction directory, prerequisite source hashes, and patch ordering against the delivered archive. Test the embedded preflight in the supported environment when possible.
6. Verify that the **ZIP file itself exists** and the final download link names that exact file. Never infer an artifact path from a prior turn or session.

A `SHA256SUMS` check detects corrupted or mismatched bundle contents; it does not authenticate the author of an untrusted download. Archive checks do not replace actual Git application and complete-file syntax/semantic validation.

If offering a standalone patch as an alternative, use a separately complete, tested path from that download to application. **Never** tell a ZIP-only recipient to run `git apply` on a hypothetical standalone download path, and do not refer to a bundled Python script as if it were already in `~/Downloads` outside the extraction directory.

## 6. Maintainer workflow

Deliver all five applicable, independently runnable command blocks **in one
response**, in order, and mirror them in bundled `APPLY_INSTRUCTIONS.md`:

1. **Preflight:** integrity/extraction, exact input checks, isolated application
   and applicable qualification; no changes to the actual checkout.
2. **Preview:** full proposed diff, including new/deleted files; no checkout
   changes. Inspect the proposed content before authorizing application.
3. **Apply:** only after a successful preflight and deliberate maintainer review;
   reconfirm identities, check/apply verbosely, detect every skipped or missing
   path. No automatic application after preflight.
4. **Verify:** independently check actual output bytes, modes, paths, whitespace
   and applicable qualification; no reapplication. Exact candidate parity may
   carry forward tests already established in preflight when the relevant
   environment and dependencies are unchanged; explain any remaining checks.

5. **Detailed review (optional to run):** show the complete resulting diff
   in a separate block, including new files. Use a temporary index or handle
   the expected difference exit status from no-index comparisons explicitly.
   Compare against the preview. Leave the real index untouched.

Keep phase 4 concise enough to paste back. Include short test results,
status with untracked paths and a summary. Keep full evidence dumps and
unbounded logs separate. Exercise all five blocks against the delivery.
Do not print full diffs in phases 1, 3 or 4 (including from companion scripts).
Summary stats, pathname lists, whitespace checks and concise error excerpts
are appropriate. For a small standalone patch, phase 1 may be a lightweight
read-only applicability check; preserve the five phases unless the maintainer
explicitly approves the existing small-patch exception in section 6.3.

### 6.1 Mandatory conversational delivery of runnable commands

Provide the artifact link first, then all five complete copy/paste blocks in
the same response. Do not substitute “see the bundled README”, wait for a
second response or combine the preview into preflight. The maintainer may
return outputs at any gate but need not request subsequent snippets. Each
block uses its own explicit paths, intended cwd, pager overrides, explanatory
failure diagnostics and a subshell where appropriate. End shell blocks with
`# End of commands` and a blank line before the closing fence. Honor the
repository's no-signing/no-publication boundary. Check every actual path,
filename and checksum against the delivered bundle.

### 6.2 Five-phase ZIP workflow and preflight receipt

Lead with the ZIP link and require extraction into a fresh directory. Verify
ZIP integrity, listing and SHA256SUMS before running any companion code.
For a companion qualification preflight, publish a small durable PASS receipt
beside the extracted delivery only after all required checks succeed. Remove
or invalidate a stale receipt before a new preflight; write the new receipt
atomically. Bind it to the pinned revision/branch, exact patch or generated
patch checksum, relevant input bytes and modes, expected outputs, and the
applicable qualification contract. Phase 3 must verify the receipt and
reconfirm current input identities; missing, stale, changed or failed evidence
blocks application. Do not rely on a shell variable exported inside a prior
subshell; it cannot persist into the next snippet. A receipt is local custody
evidence, not a signature or a substitute for human preview. Keep validation
proportionate and do not make a new confirmation turn mandatory.

Use exact verified names in real deliveries. The following illustrates the
command responsibilities for a companion script (its CLI is delivery-specific,
not a universal interface); adapt to the implemented companion:

```bash
(
    set -euo pipefail
    export LC_ALL=C GIT_PAGER=cat PAGER=cat
    archive="$HOME/Downloads/actual-bundle.zip"
    dest="$HOME/Downloads/actual-bundle"
    [[ -f $archive && ! -e $dest && ! -L $dest ]] || { echo 'STOP: archive or destination'; exit 1; }
    unzip -t "$archive"
    unzip -l "$archive"
    mkdir "$dest"
    unzip "$archive" -d "$dest"
    (cd "$dest" && sha256sum -c SHA256SUMS)
    cd "$HOME/joetoo-ai"
    python3 -B "$dest/preflight.py"
)

# End of commands

```

```bash
(
    set -euo pipefail
    dest="$HOME/Downloads/actual-bundle"
    [[ -f $dest/actual.patch ]] || { echo 'STOP: patch missing'; exit 1; }
    (cd "$dest" && sha256sum -c SHA256SUMS)
    cat "$dest/actual.patch"
)

# End of commands

```

```bash
(
    set -euo pipefail
    export LC_ALL=C GIT_PAGER=cat PAGER=cat
    dest="$HOME/Downloads/actual-bundle"
    cd "$HOME/joetoo-ai"
    (cd "$dest" && sha256sum -c SHA256SUMS)
    python3 -B "$dest/preflight.py" --check-input
    git --no-pager apply --check --whitespace=error "$dest/actual.patch"
    output=$(git --no-pager apply --verbose --whitespace=error "$dest/actual.patch" 2>&1) || {
        printf '%s\n' "$output" >&2; exit 1;
    }
    printf '%s\n' "$output"
    [[ $output != *'Skipped patch'* && $output == *'Applied patch actual/path cleanly.'* ]] || {
        echo 'STOP: expected application messages absent'; exit 1;
    }
)

# End of commands

```

```bash
(
    set -euo pipefail
    export LC_ALL=C GIT_PAGER=cat PAGER=cat
    dest="$HOME/Downloads/actual-bundle"
    cd "$HOME/joetoo-ai"
    (cd "$dest" && sha256sum -c SHA256SUMS)
    python3 -B "$dest/preflight.py" --verify
    git --no-pager diff --check
    git --no-pager status --short --untracked-files=all
)

# End of commands

```

```bash
(
    set -euo pipefail
    export LC_ALL=C GIT_PAGER=cat PAGER=cat
    dest="$HOME/Downloads/actual-bundle"
    cd "$HOME/joetoo-ai"
    (cd "$dest" && sha256sum -c SHA256SUMS)
    python3 -B "$dest/preflight.py" --review
)

# End of commands

```

The illustrated `--review` verifies actual outputs and displays their diff.
The companion's `--check-input` in this illustration must actually enforce
its PASS receipt; `--verify` must independently establish output parity.
For generated patches, preview and apply the exact generated artifact and
verify its receipt-bound hash; bundle checksums alone do not cover it.
Use the actual expected path messages for every patch and prescribed cwd,
including nested project paths. For ordered patches verify each stage before
continuing. A subshell protects the interactive shell but is not rollback.
Never overwrite an extraction directory or blindly retry a partial apply.

### 6.3 Small-patch interactive review and application

The normal workflow separates preflight, maintainer preview, deliberate application and subsequent validation. A single interactive review-and-application command block may be offered for a small, localized patch when every eligibility criterion is satisfied and the maintainer has explicitly approved this workflow.

| Criterion | Eligibility requirement |
| --- | --- |
| Number of patches | Exactly one |
| Modified files | Exactly one existing file |
| Change size | No more than 100 added plus deleted lines |
| Number of hunks | No more than five |
| New, deleted or renamed files | None |
| File-mode changes | None |
| Source identity | Complete pre- and post-patch identities established |
| Producer verification | Actual isolated application to complete source |
| Behavioral scope | Localized and readily understood |
| Sensitive behavior | No changes to authentication, security, ownership, persistence, concurrency, IPC protocols or resource lifecycle |
| Authorization | Explicit maintainer approval of the abbreviated procedure |

- All eligibility requirements must be satisfied. Numerical limits are upper bounds, not sufficient evidence of low risk. The maintainer may require the normal workflow for any otherwise eligible patch.
- This abbreviated workflow does not waive producer-side verification. Verify the complete pre-patch and candidate files, actual application from the intended directory, output identities, relevant syntax and applicable focused tests.
- Before displaying the command block, state that it can modify the real checkout after interactive approval. Verify the patch checksum, branch, prerequisite source identity and file mode. Display the complete patch and request a deliberate affirmative response, such as typing yes.
- Any other response must terminate without modifying the checkout. After approval, verify successful application messages, reject skipped paths, verify resulting source identities and run applicable validation.
- The subshell and interactive approval mechanism do not provide rollback.
- Do not use this exception for sequential patches, incomplete source fixtures, unresolved identity discrepancies or changes to sensitive behavior. When uncertain about eligibility, use the normal separate-phase workflow.

## 7. Preservation, failures, and expected postconditions

Instructions must list the **exact paths** expected in `git status --short`, including `??` newly created evidence files, and distinguish preexisting local modifications. If the target was already dirty before application, its continuing `M` status by itself does not prove the patch was applied; verify its content or checksum as well.

The recipient must stop and report the output if:

- Preflight fails, reports any syntax/AST discrepancy, or indicates unexpected source hashes.
- `git apply --stat` lists zero files or unexpected paths.
- `git apply --verbose` reports `Skipped patch`, even with exit code zero.
- Expected files fail the post-apply hash/content check, or unrelated files change unexpectedly.
- The branch/working source state differs, hunks conflict, or the patch may already be applied.
- A ZIP is missing files, fails extraction/checksums, or commands refer to nonexistent paths.

**Never** suggest `git reset --hard`, `git clean -fd`, blind force/reject application, or deletion of dirty files as a default remedy. Stop and reconcile with the maintainer's current work. Do not apply twice. A reverse `git apply -R` is not automatically harmless when changes may already be present.

Do not commit or push as part of patch delivery, **even in temporary
repositories**. Every authorized commit must be signed off and
cryptographically signed by the responsible person; the maintainer controls
authorization, attribution, and signing. Never override Git signing policy
for test convenience. Acceptance and publication belong to the maintainer.

## 8. Required final delivery report

A patch response is incomplete unless it contains, in this order:

1. **Exact artifact links:** ZIP **first** when it is the selected delivery format (explicitly **requires unzip**); standalone `.patch` first for a patch-only delivery. Link companion files separately only when actually offered and supported by their own instructions.
2. **Applicability:** repository, nested project path, branch, pinned commit, *expected working-file source state*, required patch order, and known uncommitted-state limitations.
3. **Exact contents:** modified/new/deleted files and targeted categories; no vague “includes docs.”
4. **Copy-and-run instructions:** all five separate phases in one response (preflight, preview, apply, verify, optional detailed review), with exact filenames and paths. Include unzip before use if relevant.
5. **Verification actually performed:** fixture root/cwd, sequential apply result, complete-file syntax/AST or focused-test results, post-apply output parity, and explicit unrun checks. Distinguish local preflight from human-side validation.
6. **Expected observable results:** precise `git status --short` entries, content-check result, lint changes if known, and whether unrelated modifications remain intact.
7. **Stop conditions and disposition:** what to do on divergence, what files supersede old versions, and maintainer responsibility for review/commit/push.

### Pre-send gate: all applicable items must be YES

- [ ] Baseline commit, any prerequisite uncommitted patches, and recipient nested cwd identified.
- [ ] All pinned commit IDs, Git blob IDs and file checksums have valid formats and lengths; complete source identities are independently verified wherever possible, and remaining verification limitations are disclosed.
- [ ] Where a preflight validator is supplied, producer tests exercise its actual identity-validation mechanism, including rejection of malformed and incorrect source pins.
- [ ] Patch headers use Git-root-relative paths; patch includes every intended new file.
- [ ] Every patch's path list exactly matches its documented manifest.
- [ ] Actual apply completed in a faithful isolated nested fixture, with no skipped patches.
- [ ] Sequential patches were applied and checked in the promised order.
- [ ] Complete resulting files (not merely changed hunks) passed appropriate syntax checks; any unavailable tests are explicitly labeled.
- [ ] Required script shebangs remain at byte zero; any preexisting violation/authorized repair is recorded, and lint evidence confirms each applicable file was actually checked.
- [ ] Every runnable Git command disables paging; preflight subprocesses also explicitly set `GIT_PAGER=cat` and `PAGER=cat`, without changing persistent Git configuration.
- [ ] Where behavior preservation is claimed, full-file AST comparison or a justified equivalent check was performed; any intended AST differences are precisely identified.
- [ ] Expected output bytes/hashes and changed paths were confirmed; unrelated paths are unchanged.
- [ ] Companion preflight, if supplied, was tested and cannot modify the real checkout.
- [ ] Every temporary Git fixture stays commit-free (`HEAD` is unborn); no script invokes `git commit`, tampers with signing policy, or requests a GPG passphrase.
- [ ] If ZIP: archive layout, regular-file/path safety, listing, extraction into a fresh directory, each checksum, README filenames, and extracted byte parity were verified.
- [ ] All download links point to files that exist now; replacement versions and the exact extracted relative paths are unambiguous.
- [ ] Exact complete bytes of every affected existing target are known; unknown local edits block production; unrelated dirty files are preserved.
- [ ] Git blob, Git mode and actual filesystem permissions are accounted for independently; intentional changes are recorded.
- [ ] All five runnable phases appear in order in one response and in the bundle instructions; full diff display is confined to preview and optional detailed review (unless the explicit small-patch exception applies).
- [ ] Companion preflight PASS receipt binds the exact patch, inputs, outputs and qualification; application reconfirms inputs and rejects absent/stale receipts. Verification is independently runnable without reapplying.
- [ ] Actual checker selection/coverage, relevant fixture modes and parent environment are established; progress is visible and logs retained for long operations. Do not rerun already established exact-candidate qualification without reason.
- [ ] Acceptance, commit, and publication remain with the maintainer.

If a required check cannot be completed, **label the deliverable unverified and state the precise limitation**. Do not upgrade a partial-fixture result into a full-source or behavioral guarantee.

## Why this skill exists — observed failure modes

- A joetoo-kwin patch used project-relative paths. Git skipped the edits while returning success. **Fix:** Git-root-relative headers, actual application from the recipient's nested cwd, and explicit postconditions.
- Another delivery mixed ZIP and raw `.patch` instructions. **Fix:** one unambiguous packaging contract, tested extraction, and exact filenames. When separate patch/preflight links failed in the maintainer’s browser, a single ZIP with checksums and README succeeded; prefer that bundle for related deliverables without claiming universal download reliability.
- A two-stage mechanical formatting series applied cleanly in a partial fixture but created an unmatched parenthesis in the **complete** Python module. A locally run **full-source preflight** caught it before modifying the maintainer's checkout. **Fix:** syntax/compile after each patch, full-file AST comparison for formatting, and a preflight-first delivery sequence.
- A subshell `exit 1` protected the interactive session after preflight failure. **Important limitation:** the subshell is *not a transaction*; actual changes already applied to the real checkout persist after later failures.
- A documentation preflight made an **unauthorized temporary Git commit**;
  inherited `commit.gpgsign` prompted for the maintainer's GPG passphrase.
  **Fix:** create patches using an uncommitted, staged-index fixture and test
  application in a second uncommitted fixture; never bypass signatures or
  create commits during validation, even when the temporary data is discarded.
- On 2026-12-01 the F1–F3 preflight briefly displayed a black screen. A Git
  pager is the likely explanation, not a confirmed diagnosis. The maintainer
  uses an interactive `git='git --no-pager'` alias; Python subprocesses do
  not inherit it. **Fix:** explicit `--no-pager` and pager environment
  overrides in preflight/recipient commands, as above.
- On the same date, `validate_scripts` ingested the managed-close Python
  filename but skipped its actual lint check because a blank line preceded
  its shebang (already present at baseline `72f9c1c`). Removing the blank
  line restored a real 10.00/10 result. **Fix:** validate script headers and
  require actual per-file lint evidence; compilation alone is insufficient.

- On 2026-12-04 the BI runtime administrative closure v1 bundle passed its
  synthetic producer tests but failed complete-source preflight because a
  remotely retrieved `HANDOFF.md` Git blob identifier contained only 38
  hexadecimal characters instead of 40. The v2 bundle used independently
  verified maintainer-supplied SHA-256 identities, added identifier-format
  validation and tested rejection of malformed pins. Complete-source preflight,
  all nine patch paths and exact post-application byte/mode checks then passed.
  A subsequent duplicate application attempt was correctly refused because
  the checkout was no longer clean. No accepted production source was altered.

  **Fix:** validate all source pins before bundling, test the actual
  identity-verification mechanism, provide informative mismatch diagnostics
  and preserve separate preflight, application and post-application gates.

The central procedure is **correct paths → complete-file isolated application → per-stage syntax and semantic checks → verified single-bundle delivery where applicable → extracted checksum check → preflight PASS → deliberate real application → observable postconditions**.

## Reconcile the final candidate

Compare the pushed tree with the verified output before reusing earlier
results. Recheck manual edits, regenerate affected checksums and rerun
the relevant tests. Derive published statistics from the extracted final
archive. Restrict fixture exclusions to generated directories such as
`evidence/run.*`. Confirm that `tests/run.sh` remains in the inventory.

Keep all five phases separate. Verify the unstaged candidate in phase 4
before any staging. Preserve detailed logs and summarize passes, blocked
dependencies, unavailable tools and failures separately. Reserve complete
diff output for phases 2 and 5.
