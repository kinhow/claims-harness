"""PreToolUse hook: block destructive commands and reading secrets. Exit 2 = blocked."""

import json
import re
import sys

event = json.load(sys.stdin)
tool_input = event.get("tool_input", {})
target = tool_input.get("command") or tool_input.get("file_path") or ""

BLOCKED = [
    (r"\brm\s+-rf?\s+(/|~|\.)(\s|$)", "deleting the repo or home folder"),
    (r"git\s+push\s+.*--force", "force push"),
    (r"git\s+push\s+\S+\s+main\b", "pushing straight to main"),
    (r"(^|/)\.env(\.|$)|secrets\.toml", "reading secrets"),
    (r"pytest\s+.*-m\s+['\"]?llm.*--count|while true", "runaway model spend"),
]

for pattern, why in BLOCKED:
    if re.search(pattern, target):
        print(f"Blocked by harness hook: {why}.", file=sys.stderr)
        sys.exit(2)
