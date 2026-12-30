---
name: gitlab-mr-review
description: Review a GitLab merge request, or re-review one, with `glab` and the gitlab-mr scripts. Use it for any merge request review, for replying to review threads, and for posting, editing or deleting review comments. Reads project-specific coding rules if present. Posts all comments as draft notes so the reviewer can edit and bulk-publish from the GitLab UI.
user-invocable: true
context: main
argument-hint: "<merge request ID, for example !123 or 123>"
---

Review GitLab merge request `$ARGUMENTS`.

## 0. Load project-specific overrides

Check the `.claude` folder for project specific rules which are relevant for architecture, code or documentation. It may add things to check or comment-style overrides specific to this codebase. Project rules win on conflicts with the defaults below.

If no project file exists, follow only the defaults.

## Reviewer preferences (defaults)

- All comments are draft notes — never auto-publish. Drafts are visible only to their author until bulk-published. The reviewer edits and publishes them from the GitLab UI at their own pace.
- Write each comment like the reviewer typed it themselves: direct, helpful, positive in tone. Plain language, no filler, and say things directly. Use complete, grammatical sentences — no elliptical fragments like "Worth also doing X?" or "Maybe check Y?".
- End each comment with a concrete suggestion, phrased as a statement, not a question. Describe the problem in one or two sentences, then state the fix directly — ideally naming the code change (for example: "Change the check to `if (hasActiveContract || hasApproval)`."). Only fall back to a question when you genuinely cannot determine a fix, and even then phrase it as a full sentence.
- No abbreviations. Spell terms out in full (for example "merge request", not "MR"; "pull request", not "PR"; "organization", not "org" ).
- American English (organization instead of organisation).
- Short comments, short sentences. One or two short sentences where possible. Link to a file/line instead of restating what the code says. Signal, not coverage. Skip "nice to haves" unless they're actually blocking.
- One comment per issue, not per thought. Three concerns in the same hunk = one comment with a bullet list, not three drafts.
- Don't summarise the code. The reviewer can read the diff. Comments add information (bug, risk, suggestion, question) the diff alone doesn't convey.
- The general comment is about the code, not the review. Don't mention drafts, draft counts, severity tallies, or merge advice — once published, the comments aren't drafts anymore, and the author cares about the code, not how the review was assembled. A general comment is only worthwhile for code-level observations that don't belong on a specific line (architectural concerns, cross-file patterns, design questions). If everything fits as inline comments, skip the general one.
- Comments and javadoc should be about WHAT the code does, not why or how. If a comment can be reduced to the essence please add that to the review to prevent walls of text.
- Markdown documents should be short, to the point and without any fluff like "thought processes" and "steps" to get to a point. If a markdown can be reduced to the essence without loosing useful information, comment on it.

## Tooling

Use `glab` to read and the scripts in `~/.claude/scripts/gitlab-mr/` to write. Never call the GitLab API with `curl` or another HTTP client, and never open the GitLab web UI to compose comments. settings.json denies `glab api` calls that change data, so the scripts are the only way to post, edit or delete a draft.

```bash
glab mr view {MR_ID}                  # title, description, metadata
glab mr view {MR_ID} --comments       # existing published discussion
glab mr diff {MR_ID}                  # full unified diff
```

`glab api` paths can use `projects/:fullpath/...` — `glab` resolves `:fullpath` from the current repository.

## Source-code context

For non-trivial reviews the diff alone is rarely enough — you'll want to grep for callers of a changed function, read surrounding code, or verify that referenced symbols exist. Don't switch branches in the current working directory. Check the MR head out into a deterministic worktree path at `worktrees/mr-review-{MR_ID}` (relative to the project root). Keeping the worktree inside the project tree avoids Claude's cross-tree read prompt — make sure `worktrees/` is gitignored.

```bash
# Set up the worktree (does NOT touch the current branch).
# Idempotent: refreshes the worktree in place if it already exists from a prior run.
git fetch origin "refs/merge-requests/{MR_ID}/head"
if [ -d "worktrees/mr-review-{MR_ID}" ]; then
  git -C "worktrees/mr-review-{MR_ID}" reset --hard FETCH_HEAD
else
  git worktree add --detach "worktrees/mr-review-{MR_ID}" FETCH_HEAD
fi
```

Subsequent commands reference the path directly:

```bash
grep -rn "someSymbol" worktrees/mr-review-{MR_ID}/src
ls worktrees/mr-review-{MR_ID}/some/path
```

When the review is done, clean up:

```bash
git worktree remove --force worktrees/mr-review-{MR_ID}
```

Skip the worktree for small self-contained diffs where `glab mr diff` already shows everything that matters. Always remove the worktree before ending the review — leaving stale worktrees around clutters `git worktree list` and wastes disk.

## Posting draft notes

All draft notes go through `~/.claude/scripts/gitlab-mr/post-draft.py`. The script wraps the `glab api .../draft_notes` POST so the JSON body and diff-refs lookup don't have to be assembled by hand. The body is always read from stdin.

### General draft note (no file position)

For the summary comment at the end of a review.

```bash
~/.claude/scripts/gitlab-mr/post-draft.py general {MR_ID} <<'EOF'
Comment text here
EOF
```

### File-level draft note (anchored to a diff line)

Two steps: find a valid `new_line`, then post. The script resolves diff refs internally and caches them at `/tmp/mr-{MR_ID}-diff-refs.json`.

#### Step 1: Find a valid added-line number

The API rejects comments anchored to context or deleted lines — `new_line` must be a `+` line. `find-line.py` lists candidates for a file, optionally narrowed by a search term:

```bash
glab api "projects/:fullpath/merge_requests/{MR_ID}/changes?access_raw_diffs=true" \
  | ~/.claude/scripts/gitlab-mr/find-line.py <file_path_substring> [search_term]
```

Output: one `new_line=N: <added line text>` per matching added line.

#### Step 2: Post the draft

```bash
~/.claude/scripts/gitlab-mr/post-draft.py file {MR_ID} path/to/file.ext 42 <<'EOF'
Comment text here
EOF
```

For a renamed file, pass the pre-rename path as a fifth argument (`post-draft.py file {MR_ID} new/path.ext 42 old/path.ext`). Otherwise the script uses the new path for both `new_path` and `old_path`.

## Managing draft notes

```bash
# List pending drafts with their IDs
~/.claude/scripts/gitlab-mr/post-draft.py list {MR_ID}

# Replace the text of a draft. The script sends the draft's position again, so a file-level draft stays on its line.
~/.claude/scripts/gitlab-mr/post-draft.py edit {MR_ID} {DRAFT_NOTE_ID} <<'EOF'
New comment text
EOF

# Delete a draft
~/.claude/scripts/gitlab-mr/post-draft.py delete {MR_ID} {DRAFT_NOTE_ID}
```

To change a draft, edit it or delete it. Do not post a second draft next to the old one.

Never publish the drafts. The reviewer edits them and publishes them from the GitLab UI.

## Re-review (when the MR has prior comments)

If the MR already has unresolved discussion threads that the current reviewer left previously, don't post fresh comments on top of them. Check whether each prior comment was addressed and reply to its thread. Threads from other reviewers are out of scope — leave those alone.

### List unresolved diff threads left by the current reviewer

```bash
~/.claude/scripts/gitlab-mr/unresolved-threads.py {MR_ID}
```

Output: one JSON object per thread with `{id, body, file, line}`. `file` and `line` are null for non-diff threads.

For each thread, read the file at the line shown (use the worktree from *Source-code context*) and decide:

- Addressed — reply with a short positive confirmation. The reviewer resolves the thread themselves in the GitLab UI.
- Partially addressed — reply explaining what's still missing, with a fix pointer.
- Not addressed — reply with a short reminder and a fix pointer.
- No longer relevant (for example the code in question was removed) — reply briefly noting it.

### Reply to an existing thread as a draft

```bash
~/.claude/scripts/gitlab-mr/post-draft.py reply {MR_ID} <discussion_id> <<'EOF'
Reply text here
EOF
```

The script attaches the reply to the original thread; no file references needed.

Only add new file-level draft notes for issues the prior review didn't cover — usually something introduced by a later commit. Don't re-raise an issue the previous review already noted.

## Review workflow

1. Read the MR: `glab mr view`, `glab mr diff`, `glab mr view --comments` (to see prior discussion).
2. If the change is non-trivial, check the MR head out into a temp worktree (see *Source-code context*) so you can grep and read full files without touching the current branch.
3. Apply the project-specific rules loaded in step 0 on top of the defaults above.
4. If the current reviewer left unresolved discussion threads on a prior pass, switch to re-review mode (see *Re-review*) — reply to each of those threads based on whether it was addressed. Threads from other reviewers are out of scope. Only continue to step 5 for genuinely new issues introduced by a later commit.
5. Resolve diff refs once (Posting draft notes → step 1). For each new issue, find a valid `new_line` (step 2).
6. Post each new issue as a file-level draft note (step 3). Keep each comment short.
7. Optionally post one general draft note for code-level observations that don't fit on a specific line (architectural concerns, cross-file patterns). Skip if every observation already landed as an inline comment — don't post a meta/process summary.
8. Remove the temp worktree (`git worktree remove --force worktrees/mr-review-{MR_ID}`) and tell the reviewer the comments are pending as drafts — they can edit and bulk-publish from the GitLab UI when ready.
