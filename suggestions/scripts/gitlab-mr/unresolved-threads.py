#!/usr/bin/env python3
"""List unresolved discussion threads on a GitLab MR left by the current user.

Used during re-review: find the threads from the previous pass that the author
hasn't resolved yet, so each can be replied to instead of re-raising the issue
as a fresh comment.

Output is one JSON object per thread with the fields needed to drive a reply:
{id, body, file, line}. `file` and `line` are null for non-diff threads.

Usage:
    unresolved-threads.py <MR_ID>
"""
import json
import subprocess
import sys


def glab_api(path: str) -> str:
    result = subprocess.run(
        ["glab", "api", path],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        sys.exit(f"glab api {path} failed:\n{result.stderr.strip()}")
    return result.stdout


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit("usage: unresolved-threads.py <MR_ID>")
    mr_id = sys.argv[1]

    me = json.loads(glab_api("user"))["username"]
    discussions = json.loads(
        glab_api(f"projects/:fullpath/merge_requests/{mr_id}/discussions")
    )

    for d in discussions:
        first = d["notes"][0]
        if first["author"]["username"] != me:
            continue
        if not first.get("resolvable"):
            continue
        if first.get("resolved"):
            continue
        position = first.get("position") or {}
        print(json.dumps({
            "id": d["id"],
            "body": first["body"],
            "file": position.get("new_path"),
            "line": position.get("new_line"),
        }, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
