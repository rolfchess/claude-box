#!/usr/bin/env python3
"""List added-line numbers for a file in a GitLab MR diff.

The GitLab API rejects draft notes whose `new_line` references a context line or
a deleted line — only added lines (those starting with `+` in the diff) are valid.
This script walks the diff and prints `new_line=N: <text>` for each added line in
files whose `new_path` contains the given substring.

Usage:
    glab api 'projects/:fullpath/merge_requests/<MR_ID>/changes?access_raw_diffs=true' \
        | find-line.py <file_path_substring> [search_term]

    <file_path_substring>  substring match against each change's new_path
    [search_term]          optional; only print added lines containing this substring
"""
import json
import re
import sys

if not 2 <= len(sys.argv) <= 3:
    sys.exit("Usage: find-line.py <file_path_substring> [search_term]")

file_path = sys.argv[1]
search = sys.argv[2] if len(sys.argv) == 3 else None

data = json.load(sys.stdin)
hunk_re = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")

for change in data["changes"]:
    if file_path not in change["new_path"]:
        continue
    new_line = 0
    for line in change["diff"].split("\n"):
        hunk = hunk_re.match(line)
        if hunk:
            new_line = int(hunk.group(2))
            continue
        if line.startswith("+"):
            if search is None or search in line:
                print(f"new_line={new_line}: {line.strip()[:80]}")
            new_line += 1
        elif line.startswith("-"):
            pass
        else:
            new_line += 1
