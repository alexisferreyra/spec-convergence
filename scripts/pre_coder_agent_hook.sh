#!/usr/bin/env bash
# Pre-coder-agent workspace cleanup hook.
#
# Triggered by Claude Code's PreToolUse hook before every Agent tool call.
# Reads the tool input JSON from stdin, detects whether this is a coder agent
# invocation, and if so deterministically wipes the relevant workspace.
#
# Detection: coder agent prompts always contain the exact marker
#   "Coder ID: coder-N"
# which does not appear in comparator, feedback, or spec agent prompts.
#
# Usage (configured in .claude/settings.local.json):
#   {
#     "hooks": {
#       "PreToolUse": [{
#         "matcher": "Agent",
#         "hooks": [{ "type": "command", "command": "bash scripts/pre_coder_agent_hook.sh" }]
#       }]
#     }
#   }

set -euo pipefail

# Resolve project root (one level up from scripts/)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

# Read the full tool-input JSON from stdin
input="$(cat)"

# Check for each coder marker and clean its workspace
cleaned=0
for n in 1 2 3; do
  marker="Coder ID: coder-${n}"
  if echo "$input" | grep -qF "$marker"; then
    target="${ROOT_DIR}/implementations/coder-${n}"

    # Deterministic wipe: remove everything, recreate empty dir
    rm -rf "${target}"
    mkdir -p "${target}"

    echo "[pre-hook] Cleaned workspace: implementations/coder-${n}" >&2
    cleaned=1
    # Only one coder per agent invocation — stop after first match
    break
  fi
done

if [ "$cleaned" -eq 0 ]; then
  # Not a coder agent invocation — nothing to do
  exit 0
fi
