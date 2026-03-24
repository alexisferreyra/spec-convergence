#!/usr/bin/env bash
# reset_coder_branches.sh
# Resets coder-1, coder-2, coder-3 branches to main HEAD.
# Wipes all implementation files so the next iteration starts clean.
#
# Usage: bash scripts/reset_coder_branches.sh
# Run from the repo root.

set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
MAIN_SHA="$(git -C "$ROOT" rev-parse main)"

echo "Resetting coder branches to main @ $MAIN_SHA"

for i in 1 2 3; do
  BRANCH="coder-$i"
  WORKTREE_PATH="$ROOT/implementations/coder-$i"

  if [ ! -d "$WORKTREE_PATH" ]; then
    echo "ERROR: Worktree $WORKTREE_PATH not found. Run setup_worktrees.sh first."
    exit 1
  fi

  echo ""
  echo "--- Resetting $BRANCH ---"

  # Hard reset to main SHA
  git -C "$WORKTREE_PATH" checkout "$BRANCH"
  git -C "$WORKTREE_PATH" reset --hard "$MAIN_SHA"

  # Remove all tracked files (they will be from the reset, not coder output)
  # The worktree now matches main, which has no coder-specific files — clean.
  # Also remove any untracked files left over
  git -C "$WORKTREE_PATH" clean -fd --exclude='.gitkeep'

  echo "Reset $BRANCH to main HEAD ($MAIN_SHA)"
done

echo ""
echo "All coder branches reset. Ready for next iteration."
