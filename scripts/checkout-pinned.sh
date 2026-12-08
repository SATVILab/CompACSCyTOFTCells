#!/usr/bin/env bash
# Restore the sub-repository commits from an explicitly selected snapshot.
# Run from a separate CompACSCyTOFTCells checkout after `repos clone`.
set -euo pipefail

if [[ $# != 1 || ! -f "$1" ]]; then
  echo "Usage: $0 snapshots/YYYY-MM-DD/repos.lock" >&2
  exit 1
fi
if [[ ! -f repos.list || "$(git rev-parse --show-toplevel)" != "$(pwd -P)" ]]; then
  echo "Run this command from the compendium checkout root." >&2
  exit 1
fi

root="$(pwd -P)"
directories=()
commits=()
while read -r local_dir _repo _branch sha extra || [[ -n "$local_dir" ]]; do
  [[ -z "$local_dir" || "$local_dir" == \#* ]] && continue
  if [[ -n "$extra" || ! "$sha" =~ ^[0-9a-f]{40}$ ]]; then
    echo "Invalid snapshot pin for $local_dir (expected a full commit SHA)." >&2
    exit 1
  fi
  # New snapshots also record the compendium commit.
  [[ "$local_dir" == "." ]] && continue
  if ! checkout="$(cd -- "$local_dir" 2>/dev/null && pwd -P)" ||
    [[ "$checkout" != "$root/"* || ! -e "$checkout/.git" ]]; then
    echo "Expected a cloned repository inside the compendium at $local_dir." >&2
    exit 1
  fi
  if [[ -n "$(git -C "$checkout" status --porcelain)" ]]; then
    echo "$local_dir has uncommitted changes. Use a clean checkout to restore this snapshot." >&2
    exit 1
  fi
  if ! git -C "$checkout" cat-file -e "$sha^{commit}" 2>/dev/null; then
    git -C "$checkout" fetch --quiet origin "$sha"
    git -C "$checkout" cat-file -e "$sha^{commit}"
  fi
  directories+=("$checkout")
  commits+=("$sha")
done < "$1"

if [[ ${#directories[@]} == 0 ]]; then
  echo "The snapshot contains no sub-repository pins." >&2
  exit 1
fi

for i in "${!directories[@]}"; do
  checkout="${directories[$i]}"
  sha="${commits[$i]}"
  git -C "$checkout" checkout --quiet --detach "$sha"
  printf '%s @ %s\n' "${checkout#"$root/"}" "$sha"
done
