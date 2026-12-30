# GitLab

Claude reads from and writes to GitLab (merge requests, review comments, issues and pipelines) with
`glab` and the scripts in `~/.claude/scripts/gitlab-mr/`.

## Use glab and the gitlab-mr scripts, never raw HTTP

`glab` is installed and logged in, in claude-box as well as on the host. Use it for every GitLab
call. Do not call the GitLab API with `curl`, `wget`, Python `requests` or WebFetch, and do not
read or pass the token yourself, because `glab` already sends it. A hook blocks raw HTTP calls to
GitLab and names the command to use.

Use `glab` subcommands to read, and `glab api` for anything they do not cover. `glab api` paths
can use `projects/:fullpath/...`, and `glab` fills in the project from the current repository.

```bash
glab mr view <MR>               # title, description, metadata
glab mr view <MR> --comments    # published discussion
glab mr diff <MR>               # unified diff
glab api projects/:fullpath/merge_requests/<MR>/changes
```

## Write only through the scripts

settings.json denies every `glab api` call that changes data (`--method POST`, `PUT`, `PATCH`,
`DELETE`, or fields without `--method GET`), and a hook blocks `glab mr note`, which publishes a
comment at once. The scripts in `~/.claude/scripts/gitlab-mr/` make the changes that are allowed.
All of them create or change draft notes, which only their author sees until they publish them.
Pass the note text on stdin, as a heredoc, and run each script by its full path as shown, because
the allow rules in settings.json match that path.

```bash
~/.claude/scripts/gitlab-mr/post-draft.py general <MR>                      # general draft note
~/.claude/scripts/gitlab-mr/post-draft.py file <MR> <path> <new_line>       # draft on an added line of the diff
~/.claude/scripts/gitlab-mr/post-draft.py reply <MR> <discussion_id>        # draft reply to a thread
~/.claude/scripts/gitlab-mr/post-draft.py list <MR>                         # your pending drafts, with their IDs
~/.claude/scripts/gitlab-mr/post-draft.py edit <MR> <draft_id>              # new text for a draft, position kept
~/.claude/scripts/gitlab-mr/post-draft.py delete <MR> <draft_id>            # delete a draft
~/.claude/scripts/gitlab-mr/unresolved-threads.py <MR>                      # your unresolved threads
glab api "projects/:fullpath/merge_requests/<MR>/changes?access_raw_diffs=true" \
  | ~/.claude/scripts/gitlab-mr/find-line.py <path_substring> [search_term] # valid new_line numbers
```

To change a draft, use `edit` or `delete`. Do not post a second draft next to the old one.

Never publish drafts, approve, merge or close a merge request. The user does that from the GitLab
UI. If a task needs another kind of change, ask the user to make it.

## Reviewing a merge request

Use the `gitlab-mr-review` skill. It has the review workflow and the comment style.
