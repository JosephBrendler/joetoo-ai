---
name: joetoo-patch-delivery
description: Produce, verify, package, and explain reviewable Git patches for Joetoo projects, especially a project nested inside a larger Git repository. Use whenever delivering a .patch, ZIP containing a patch, or patch-application instructions.
---

# Joetoo: reliable Git patch delivery

## Purpose and non-negotiable result

Deliver a patch the maintainer can **download, locate, apply from their actual working directory, inspect, and validate**. A successful `git apply` exit status alone is **not** proof of application: Git may skip patches whose paths are outside the current directory and still return success.

**Success requires evidence that every intended file changed, appeared, or was removed as designed.** A patch with correct content but incorrect Git paths, missing new files, a misleading ZIP layout, or unusable instructions is **not ready for delivery**.

This skill supplements, but never overrides, repository `AGENTS.md`, active `HANDOFF.md`, the user's authorization, and other relevant skill instructions. Produce review artifacts only; do not commit, push, deploy, edit protected repositories, or alter the maintainer's checkout without explicit authorization.

## 1. Establish the actual repository and recipient context

Before making a patch, record and report:

- Repository **top-level root**, project-relative subdirectory, branch, and exact baseline commit; distinguish the pushed snapshot from uncommitted local work you cannot see.
- Recipient's **intended directory for running `git apply`** (often *not* the repository root).
- Exact intended file list, including new, renamed, or deleted files; note unrelated dirty files that must be preserved.
- Requested output: a standalone `.patch` by default, or a ZIP **only when requested or genuinely useful** for multiple deliverables.

When the checkout is available, inspect it using:

```bash
pwd
git rev-parse --show-toplevel
git rev-parse --show-prefix
git branch --show-current
git rev-parse HEAD
git status --short

# End of commands

```

For `joetoo-ai`, `workspace/projects/joetoo-kwin/` is a **project folder inside the Git root**. A patch for `libexec/foo.py` must usually name `a/workspace/projects/joetoo-kwin/libexec/foo.py` and `b/workspace/projects/joetoo-kwin/libexec/foo.py`, even when the maintainer runs `git apply` while standing in the project folder.

**Never** generate a project-root-relative patch and assume Git will locate it correctly from a nested working directory. Do not rely on `-pN` strip-count guesses to repair this at delivery time. Generate correct paths at the source.

If only GitHub sources are accessible, fetch files at the **exact identified commit**, not a moving branch when a pinned baseline is available. Treat any local uncommitted differences as unknown and disclose that limit.

## 2. Build the complete patch against the exact baseline

- Prepare baseline and proposed versions in an isolated staging area preserving the *full Git-root-relative directory structure*.
- Prefer a disposable Git repository mirroring the real repository's root layout, with baseline files staged as one snapshot and proposed files staged separately; generate a real Git unified diff (`git diff --cached --binary`).
- Preserve file content, modes, line endings, copyright notices, comments, and user-owned changes unless the task explicitly authorizes changes.
- Include **new files**: plain `git diff` ignores untracked files. Stage new files **in the disposable repository** before generating the patch.
- Avoid constructing diff headers by hand or renaming the patch's path prefixes after generation unless the rewritten patch is retested in the true layout.
- Keep unrelated files out. If documentation is added, ensure the new file is included in the patch and counted in the expected outputs.
- For a comment-only audit, compare behavior-bearing code separately from comments. For Python, adding docstrings changes the raw AST: compare ASTs **after deliberately removing docstrings** or use another justified semantic check; never claim unchanged raw AST if docstrings changed. Syntax/AST checks do not prove runtime equivalence.

**Mandatory patch inspection:**

```bash
head -n 8 "$patch_file"
git apply --stat "$patch_file"
git apply --numstat "$patch_file"
git apply --check --whitespace=error "$patch_file"

# End of commands

```

Verify the `diff --git a/... b/...` headers and filenames against the Git-root-relative **expected file list**, not just the file count. The diff must list each promised file **exactly once** (apart from legitimate renames). Treat unexpected paths as a release blocker.

## 3. Prove the patch actually applies and changes files

**Never stop at `git apply --check` or a zero `git apply` exit code.** To validate delivery, create an **isolated throwaway checkout/repository** with:

1. The pinned baseline files under the same root-relative directories as the recipient.
2. The same *nested current working directory* from which the recipient will apply the patch.
3. The same untracked-new-file situation where applicable.

From that nested directory, execute `git apply --check`, then an **actual** `git apply --verbose` in the isolated copy. Require explicit `Applied patch ... cleanly` entries for all expected files; **any `Skipped patch` is a failure even when exit status is zero**.

After applying, independently verify all of these:

- `git status --short` lists the expected modified/deleted/added paths; new files may be marked `??` and omitted by unstaged `git diff --stat`.
- Each expected output file has the intended contents (prefer byte-for-byte comparison or SHA-256 with the prepared candidate).
- No unexpected file changed; existing unrelated dirty files are unaffected.
- `git diff --check` passes on tracked changes, and any new text files receive their own whitespace check if needed.
- The resulting implementation passes applicable syntax, lint, and focused tests in the available environment. Report unrun tests separately; don't attribute previous human results to this patch.

If a realistic nested-layout apply test is unavailable, **say it is unverified**. Do not label it “verified” merely because it applied in a simplified project-as-Git-root fixture.

## 4. Package files with one consistent contract

**Preferred deliverable:** a single, directly downloadable `.patch`. A `.patch` is plain text; **do not unzip it**.

If delivering a ZIP, do not confuse it with the patch itself:

- Give the archive a distinctive filename and use **one documented archive layout** (prefer files directly at ZIP root): `actual-name.patch`, `APPLY_INSTRUCTIONS.md`, optional `SHA256SUMS`.
- Inspect `unzip -l archive.zip` and perform a real extraction into an empty temporary directory. Confirm exact extracted filenames and byte parity with the source files.
- Include patch-file SHA-256 in `APPLY_INSTRUCTIONS.md`. If supplying `SHA256SUMS`, use it only for files **inside** the ZIP (not a self-referential ZIP checksum).
- Do not give a raw-patch `~/Downloads/*.patch` path to users who downloaded only a ZIP; first instruct them to unzip and set the path to the **extracted** patch.
- If offering both raw and ZIP formats, present **two complete, separate, tested paths** from download through apply. Don't require users to infer which commands to skip or what filename to substitute.
- Verify each offered download link corresponds to a file that actually exists. Never invent a sandbox path or silently reuse a previous session's artifact.

### Example: standalone patch delivery

State explicitly: “Download `example.patch` to `~/Downloads` **as a file**. No unzip step.” Then:

```bash
project_dir="$HOME/joetoo-ai/workspace/projects/joetoo-kwin"
patch_file="$HOME/Downloads/example.patch"
if [[ -f $patch_file ]] && cd "$project_dir"; then
    git apply --stat "$patch_file" &&
    git apply --check --whitespace=error "$patch_file" &&
    git apply --verbose --whitespace=error "$patch_file" &&
    git status --short
else
    printf 'Missing patch or project directory: %s ; %s\n' "$patch_file" "$project_dir" >&2
fi

# End of commands

```

This is a **template**: replace `example.patch` with the exact delivered basename before publishing. Commands must never reference a hypothetical filename in final instructions.

### Example: ZIP delivery

State explicitly: “Download `example.zip` to `~/Downloads`. It is an archive; unzip it **before** running `git apply`.” Then:

```bash
archive="$HOME/Downloads/example.zip"
extract_dir="$HOME/Downloads/example-extracted"
if [[ -f $archive ]] && unzip -t "$archive" >/dev/null; then
    mkdir -p "$extract_dir"
    unzip -l "$archive"
    if unzip "$archive" -d "$extract_dir" &&
       (cd "$extract_dir" && sha256sum -c SHA256SUMS); then
        patch_file="$extract_dir/example.patch"
        if [[ -f $patch_file ]]; then
            project_dir="$HOME/joetoo-ai/workspace/projects/joetoo-kwin"
            if cd "$project_dir"; then
                git apply --stat "$patch_file" &&
                git apply --check --whitespace=error "$patch_file" &&
                git apply --verbose --whitespace=error "$patch_file" &&
                git status --short
            else
                printf 'Project directory missing: %s\n' "$project_dir" >&2
            fi
        else
            printf 'Extracted patch missing: %s\n' "$patch_file" >&2
        fi
    fi
else
    printf 'Archive missing or corrupt: %s\n' "$archive" >&2
fi

# End of commands

```

Also a **template**; replace the names, confirm extraction layout, and omit the checksum step if no `SHA256SUMS` is included. Do not embed instructions that the actual archive does not support. A unique extraction directory prevents accidental use of stale contents.

## 5. Recipient-side postconditions and preservation

Instructions must list the **specific files** expected to appear in `git status`, including `??` new evidence files, and distinguish already-modified unrelated files. When safe and practical, include a command to confirm that every expected path changed.

The recipient must be told to stop and report output if:

- `git apply --stat` lists zero files or unexpected paths;
- `git apply --verbose` says `Skipped patch`, even if `echo $?` says `0`;
- `git status` shows none of the expected changes;
- the branch or baseline differs, hunks conflict, or the patch may already be applied;
- the archive is missing files, checksums fail, or instructions refer to a nonexistent location.

**Never** suggest `git reset --hard`, `git clean -fd`, blind force/reject application, or deleting dirty files as the default fix. Stop and reconcile with the maintainer's existing work. Don't silently apply a patch twice. Where rollback is needed, examine the patch and pre-existing changes before considering `git apply -R`; a reverse operation is not automatically harmless.

## 6. Required final delivery report

A patch response is incomplete unless it contains, in this order:

1. **Exact artifact link(s):** standalone patch first; ZIP separately and explicitly labeled **requires unzip**.
2. **Applicability:** repository, project path, branch, pinned commit, and known uncommitted-state limitations.
3. **Exact contents:** intended modified/new/deleted files, no vague “includes docs.”
4. **Copy-and-run instructions:** one complete workflow for the format the recipient chooses, with real filenames and paths; include extraction before apply for ZIP.
5. **Verification actually performed:** test fixture root/cwd, `git apply` output result, post-apply file list and content parity, relevant tests, and unrun checks. Never claim a check you did not run.
6. **Expected observable result:** precise `git status --short` entries; explain untracked-new-file behavior; state that unrelated modifications remain intact.
7. **Stop conditions and disposition:** what to do on divergence; identify maintainer review/commit/push responsibility.

### Pre-send gate: all must be YES

- [ ] Baseline commit and recipient's nested working directory identified.
- [ ] Patch headers use **Git-root-relative** paths and include all new files.
- [ ] File list in the patch matches the promised file list.
- [ ] Checked *actual application* in a faithful isolated nested layout, with no skipped hunks.
- [ ] Verified each target's post-apply bytes/content and no extra paths.
- [ ] Tested appropriate syntax/focused regressions, or explicitly reported limits.
- [ ] If ZIP: tested the archive listing, extraction, paths, and checksums.
- [ ] Every delivered path/link exists and matches the written instructions.
- [ ] Response clearly distinguishes raw `.patch` (**no unzip**) from ZIP (**unzip first**).
- [ ] Unrelated local changes are preserved; acceptance and publication remain with the maintainer.

**If any required item is NO, repair it before delivery. If it cannot be completed, label the deliverable unverified and explain the precise limitation.**

## Why this skill exists — concrete failure modes

A previously delivered joetoo-kwin patch used project-relative paths, so Git skipped all edits while returning status `0`. The producer had tested it only in a simplified Git-root layout, then claimed verification. A later delivery offered both a ZIP and standalone patch but did not make extraction/path selection unambiguous to the recipient. The repairs are process checks above, not extra development phases: **test in the actual directory layout and validate observable results, then provide format-specific commands**.
