#!/usr/bin/env python3
"""Post, list, edit or delete draft notes on a GitLab merge request.

A draft note is visible only to its author until they publish it from the
GitLab UI. This script is the only way Claude writes to GitLab: settings.json
denies `glab api` calls that change data, and this script runs them itself.

The note body is read from stdin, so it can be passed as a heredoc, a pipe or a
file redirect. The script builds the JSON and, for file-level notes, looks up
the diff refs, so callers do not assemble the position payload by hand.

Subcommands:
  general <MR_ID>                                     general comment, no file position
  file    <MR_ID> <new_path> <new_line> [<old_path>]  comment on a line of the diff
  reply   <MR_ID> <discussion_id>                     reply to an existing discussion thread
  list    <MR_ID>                                     list your pending drafts
  edit    <MR_ID> <draft_id>                          replace a draft's text, keeping its position
  delete  <MR_ID> <draft_id>                          delete a draft

Examples:
  echo "Looks good." | post-draft.py general 78
  post-draft.py file 78 src/Foo.kt 42 <<'EOF'
  Use a sealed class here so the compiler checks every case.
  EOF
  echo "Addressed, thanks." | post-draft.py reply 78 abc123def
  post-draft.py list 78
  post-draft.py edit 78 1234 <<'EOF'
  New text for the draft.
  EOF
  post-draft.py delete 78 1234

Notes:
  - new_line must be an added line in the diff (a `+` line). Use find-line.py
    to find valid line numbers.
  - edit sends the draft's position again. A PUT with only the note would drop
    the position, and the draft would no longer show on its line in the diff.
  - diff_refs are cached at /tmp/mr-<MR_ID>-diff-refs.json so repeat posts
    on the same merge request do not fetch them again.
"""
import json
import subprocess
import sys
from pathlib import Path

POSITION_FIELDS = (
    "position_type", "base_sha", "head_sha", "start_sha",
    "new_path", "old_path", "new_line", "old_line",
)


def glab_api(path: str, *, method: str = "GET", body: str | None = None) -> str:
    cmd = ["glab", "api", path, "--method", method]
    if body is not None:
        cmd.extend(["--input", "-", "-H", "Content-Type: application/json"])
    result = subprocess.run(
        cmd,
        input=body,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        sys.exit(f"glab api {method} {path} failed:\n{result.stderr.strip()}")
    return result.stdout


def drafts_path(mr_id: str) -> str:
    return f"projects/:fullpath/merge_requests/{mr_id}/draft_notes"


def get_diff_refs(mr_id: str) -> dict:
    cache = Path(f"/tmp/mr-{mr_id}-diff-refs.json")
    if cache.exists():
        return json.loads(cache.read_text())
    out = glab_api(f"projects/:fullpath/merge_requests/{mr_id}/changes")
    refs = json.loads(out)["diff_refs"]
    cache.write_text(json.dumps(refs))
    return refs


def post_draft(mr_id: str, payload: dict) -> None:
    out = glab_api(drafts_path(mr_id), method="POST", body=json.dumps(payload))
    sys.stdout.write(out)


def read_note() -> str:
    note = sys.stdin.read().strip()
    if not note:
        sys.exit("draft note body must be provided on stdin (use a heredoc or a pipe)")
    return note


def usage(text: str, argc: tuple[int, ...]) -> None:
    if len(sys.argv) not in argc:
        sys.exit(f"usage: post-draft.py {text}")


def list_drafts(mr_id: str) -> None:
    drafts = json.loads(glab_api(drafts_path(mr_id)))
    if not drafts:
        print("no pending drafts")
    for draft in drafts:
        position = draft.get("position") or {}
        where = position.get("new_path") or "(general)"
        if position.get("new_line"):
            where += f":{position['new_line']}"
        if draft.get("discussion_id"):
            where += f" reply to {draft['discussion_id']}"
        first_line = (draft.get("note") or "").strip().splitlines()[:1]
        print(f"{draft['id']}  {where}  {first_line[0][:80] if first_line else ''}")


def edit_draft(mr_id: str, draft_id: str, note: str) -> None:
    current = json.loads(glab_api(f"{drafts_path(mr_id)}/{draft_id}"))
    payload: dict = {"note": note}
    position = current.get("position") or {}
    if position.get("new_path") or position.get("old_path"):
        payload["position"] = {
            key: position[key] for key in POSITION_FIELDS if position.get(key) is not None
        }
    out = glab_api(f"{drafts_path(mr_id)}/{draft_id}", method="PUT", body=json.dumps(payload))
    sys.stdout.write(out)


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sub = sys.argv[1]

    if sub == "general":
        usage("general <MR_ID>", (3,))
        post_draft(sys.argv[2], {"note": read_note()})

    elif sub == "file":
        usage("file <MR_ID> <new_path> <new_line> [<old_path>]", (5, 6))
        mr_id, new_path = sys.argv[2], sys.argv[3]
        try:
            new_line = int(sys.argv[4])
        except ValueError:
            sys.exit(f"new_line must be an integer, got: {sys.argv[4]!r}")
        old_path = sys.argv[5] if len(sys.argv) == 6 else new_path
        note = read_note()
        refs = get_diff_refs(mr_id)
        post_draft(mr_id, {
            "note": note,
            "position": {
                "position_type": "text",
                "base_sha": refs["base_sha"],
                "head_sha": refs["head_sha"],
                "start_sha": refs["start_sha"],
                "new_path": new_path,
                "old_path": old_path,
                "new_line": new_line,
            },
        })

    elif sub == "reply":
        usage("reply <MR_ID> <discussion_id>", (4,))
        post_draft(sys.argv[2], {
            "note": read_note(),
            "in_reply_to_discussion_id": sys.argv[3],
        })

    elif sub == "list":
        usage("list <MR_ID>", (3,))
        list_drafts(sys.argv[2])

    elif sub == "edit":
        usage("edit <MR_ID> <draft_id>", (4,))
        edit_draft(sys.argv[2], sys.argv[3], read_note())

    elif sub == "delete":
        usage("delete <MR_ID> <draft_id>", (4,))
        glab_api(f"{drafts_path(sys.argv[2])}/{sys.argv[3]}", method="DELETE")
        print(f"deleted draft {sys.argv[3]}")

    else:
        sys.exit(f"unknown subcommand: {sub!r}\n\n{__doc__}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
