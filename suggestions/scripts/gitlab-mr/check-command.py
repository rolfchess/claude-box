#!/usr/bin/env python3
"""Block a Bash command that reaches GitLab without glab or the gitlab-mr scripts.

bash/check-bash-command.py calls check() for every Bash call, with the command
already split into its skeleton and its heredoc bodies.

The block message names the gitlab-mr script to use. It blocks:

    curl, wget, httpie or a Python HTTP call to a GitLab URL or /api/v4/
    glab api with POST, PUT, PATCH or DELETE, or with fields and no --method GET
    glab mr note and glab mr comment, which publish at once and skip the drafts

The scripts call glab themselves, outside the Bash tool, so this check never
sees their calls.
"""

import re

SCRIPTS = "~/.claude/scripts/gitlab-mr"

HTTP_CLIENT = re.compile(
    r"(?:^|[\s|;&(`])(?:curl|wget|http|https|xh)\s"
    r"|\b(?:requests\.(?:get|post|put|patch|delete|request)|urllib\.request|urlopen|httpx)\b",
    re.MULTILINE,
)
GITLAB_TARGET = re.compile(r"gitlab|/api/v4/|PRIVATE-TOKEN|GITLAB_TOKEN", re.IGNORECASE)

GLAB_API = re.compile(r"\bglab\s+api\b(?P<args>[^|;&\n]*)")
METHOD = re.compile(r"(?:-X|--method)[=\s]*['\"]?(\w+)", re.IGNORECASE)
FIELD = re.compile(r"\s(?:-f|-F|--field|--raw-field|--form)\b")

GLAB_MR_NOTE = re.compile(r"\bglab\s+mr\s+(?:note|comment)\b")

# A heredoc body is code only when the command feeds it to an interpreter.
INTERPRETER = re.compile(r"\b(?:python3?|node|ruby|perl|bash|sh|zsh)\b")

USE_INSTEAD = f"""Use one of these:

    glab mr view <MR> [--comments]      read a merge request and its discussion
    glab mr diff <MR>                   read its diff
    glab api <path>                     any other read (GET)
    post-draft.py general <MR>          post a general draft note (text on stdin)
    post-draft.py file <MR> <path> <line>   post a draft on a diff line (stdin)
    post-draft.py reply <MR> <discussion_id>  reply to a thread as a draft (stdin)
    post-draft.py list <MR>             list your drafts
    post-draft.py edit <MR> <draft_id>  change a draft's text (stdin)
    post-draft.py delete <MR> <draft_id>  delete a draft
    unresolved-threads.py <MR>          list your unresolved threads

The scripts are in {SCRIPTS}/. Run them by that path.
Any other change to GitLab is for the user to make. Ask them."""


def write_method(args):
    """Returns the HTTP method a `glab api` call would use if it changes data, else None."""
    match = METHOD.search(args)
    if match:
        method = match.group(1).upper()
        return None if method in ("GET", "HEAD") else method
    return "POST" if FIELD.search(" " + args) else None


def check(skeleton, bodies):
    """Returns a message that blocks the command, or None to let it run."""
    text = skeleton + "\n" + bodies if INTERPRETER.search(skeleton) else skeleton

    if HTTP_CLIENT.search(text) and GITLAB_TARGET.search(text) and "glab" not in skeleton:
        return (
            "Blocked: this calls the GitLab API without glab. glab is installed and "
            "logged in, so use it and do not handle the token yourself.\n\n" + USE_INSTEAD
        )

    if GLAB_MR_NOTE.search(skeleton):
        return (
            "Blocked: glab mr note publishes a comment at once. Review comments are "
            "drafts that the user publishes from the GitLab UI.\n\n" + USE_INSTEAD
        )

    for match in GLAB_API.finditer(skeleton):
        args = match.group("args")
        method = write_method(args)
        if method is None:
            continue
        if "bulk_publish" in args:
            return (
                "Blocked: only the user publishes drafts, from the GitLab UI. "
                "Tell them the drafts are ready."
            )
        return (
            f"Blocked: glab api with {method} changes GitLab, and settings.json denies "
            "that. The gitlab-mr scripts make the changes that are allowed.\n\n" + USE_INSTEAD
        )

    return None
