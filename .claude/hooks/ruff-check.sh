#!/bin/bash
# PostToolUse: lint the backend Python file that was just edited. Exit 2 shows Claude the findings.
# F401 is skipped because an import often lands one edit before its first use; bin/check.sh catches it.
file=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("file_path",""))')
root=$(cd "$(dirname "$0")/../.." && pwd)
case "$file" in
  "$root"/backend/*.py) ;;
  *) exit 0 ;;
esac
ruff="$root/backend/.venv/bin/ruff"
[ -x "$ruff" ] && [ -f "$file" ] || exit 0
cd "$root/backend" && "$ruff" check --quiet --extend-ignore F401 --output-format concise "$file" >&2 || exit 2
