#!/bin/bash
set -e

export TZ=Asia/Shanghai

commit_count="${1:-10}"
branch="${GITHUB_REF_NAME:-$(git branch --show-current)}"

for ((index = 1; index <= commit_count; index++)); do
  timestamp="$(date '+%Y-%m-%d %H:%M:%S')"
  printf '%s\n' "${timestamp}" > .activity
  git add -A
  git commit -m "update: ${timestamp}"

  if ((index < commit_count)); then
    sleep 1
  fi
done

git fetch origin "${branch}"
git rebase -X theirs "origin/${branch}"
git push origin "HEAD:${branch}"
