#!/usr/bin/env bash
# setup_worktrees.sh
# Creates git worktrees for coder-1, coder-2, coder-3.
# Idempotent: safe to run multiple times.
#
# Usage: bash scripts/setup_worktrees.sh

set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"

for i in 1 2 3; do
  BRANCH="coder-$i"
  WORKTREE_PATH="$ROOT/implementations/coder-$i"

  # Create branch if it doesn't exist
  if git -C "$ROOT" show-ref --verify --quiet "refs/heads/$BRANCH"; then
    echo "Branch $BRANCH already exists — skipping branch creation"
  else
    git -C "$ROOT" branch "$BRANCH"
    echo "Created branch: $BRANCH"
  fi

  # Create worktree if it doesn't exist
  if [ -d "$WORKTREE_PATH/.git" ] || git -C "$ROOT" worktree list | grep -q "$WORKTREE_PATH"; then
    echo "Worktree $WORKTREE_PATH already exists — skipping"
  else
    git worktree add "$WORKTREE_PATH" "$BRANCH"
    echo "Created worktree: $WORKTREE_PATH -> $BRANCH"
  fi
done

echo ""
echo "Worktree setup complete."
git worktree list
