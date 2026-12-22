#!/usr/bin/env bash
set -euo pipefail
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'

# Keep a permanent chain of small count records. Only the tip carries the
# large WebP. Never rewrite main, the snake branch or a hand-edited snapshot.
previous=""
parent=()
if [[ -s build/previous ]]; then
  previous=$(cat build/previous)
  test "$(git log -1 --format=%s "$previous")" = "Render Moonwatch"
  test "$(git log -1 --format=%ae "$previous")" = "41898282+github-actions[bot]@users.noreply.github.com"
  files=$(git ls-tree --name-only "$previous")
  [[ "$files" = $'counts.json\nkingdom.webp' || "$files" = $'counts.json\nkingdom.avif\nkingdom.webp\nstats.svg' ]]
  parent=(-p "$(git rev-parse "$previous^")")
fi

export GIT_INDEX_FILE="$RUNNER_TEMP/moonwatch.index"
git read-tree --empty
git update-index --add --cacheinfo 100644 "$(git hash-object -w build/counts.json)" counts.json
record=$(git commit-tree "$(git write-tree)" "${parent[@]}" -m 'Record kingdom growth')
for file in kingdom.webp kingdom.avif stats.svg; do
  if [[ -s "build/$file" ]]; then
    blob=$(git hash-object -w "build/$file")
  else
    blob=$(git rev-parse "$previous:$file")
  fi
  git update-index --add --cacheinfo 100644 "$blob" "$file"
done
image=$(git commit-tree "$(git write-tree)" -p "$record" -m 'Render Moonwatch')
git push --force-with-lease="refs/heads/moonwatch:$previous" origin "$image:refs/heads/moonwatch"
