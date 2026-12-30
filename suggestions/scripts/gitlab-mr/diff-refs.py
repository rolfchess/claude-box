#!/usr/bin/env python3
"""Extract diff_refs (base_sha, head_sha, start_sha) from `glab api .../changes` JSON.

These three SHAs are required on the `position` payload of a file-level draft note.

Usage:
    glab api projects/:fullpath/merge_requests/<MR_ID>/changes | diff-refs.py
"""
import json
import sys

print(json.dumps(json.load(sys.stdin)["diff_refs"], indent=2))
