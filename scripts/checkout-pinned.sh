#!/usr/bin/env bash
# Restore the sub-repository commits from an explicitly selected JSON snapshot.
# Run from a separate CompACSCyTOFTCells checkout after `repos clone`.
set -euo pipefail

if [[ $# != 1 || ! -f "$1" ]]; then
  echo "Usage: $0 .comp/snapshot/YYYY-MM-DDTHHMMSSZ.json" >&2
  exit 1
fi
if [[ ! -f repos.list || "$(git rev-parse --show-toplevel)" != "$(pwd -P)" ]]; then
  echo "Run this command from the compendium checkout root." >&2
  exit 1
fi

root="$(pwd -P)"
directories=()
commits=()
pins="$(
  python3 - "$1" <<'PY'
import json
import re
import sys
from datetime import date, datetime

with open(sys.argv[1], encoding="utf-8") as fh:
    snapshot = json.load(fh)

snapshot_timestamp = snapshot.get("snapshot_timestamp")
snapshot_date = snapshot.get("snapshot_date")
if (snapshot_timestamp is None) == (snapshot_date is None):
    raise SystemExit("Snapshot must contain exactly one capture date or timestamp.")
try:
    if snapshot_timestamp is not None:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", snapshot_timestamp):
            raise ValueError
        datetime.strptime(snapshot_timestamp, "%Y-%m-%dT%H:%M:%SZ")
    else:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", snapshot_date):
            raise ValueError
        date.fromisoformat(snapshot_date)
except (TypeError, ValueError):
    raise SystemExit("Invalid snapshot capture date or timestamp.")

if (
    snapshot.get("schema_version") != 1
    or not isinstance(snapshot.get("repositories"), list)
):
    raise SystemExit("Unsupported or invalid snapshot format.")

for repository in snapshot["repositories"]:
    if not isinstance(repository, dict):
        raise SystemExit("Invalid repository entry.")
    fields = ("local_dir", "github_repo", "branch", "commit")
    if any(not isinstance(repository.get(field), str) for field in fields):
        raise SystemExit("Invalid repository entry.")
    if not re.fullmatch(r"[0-9a-f]{40}", repository["commit"]):
        raise SystemExit(f"Invalid commit SHA for {repository['local_dir']}.")
    print("\t".join(repository[field] for field in fields))
PY
)"

while IFS=$'\t' read -r local_dir _repo _branch sha; do
  # Snapshots record the compendium commit for reference.
  [[ "$local_dir" == "." ]] && continue
  [[ -n "$local_dir" ]] || continue
  # Older snapshots recorded root-level paths for the same checkouts.
  if [[ "$local_dir" != */* && ! -e "$local_dir/.git" && -e "repos/$local_dir/.git" ]]; then
    local_dir="repos/$local_dir"
  fi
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
done <<< "$pins"

if [[ ${#directories[@]} == 0 ]]; then
  echo "The snapshot contains no sub-repository pins." >&2
  exit 1
fi

# Detect ignored local paths that are tracked by a target commit in every
# repository before changing any HEAD.
for i in "${!directories[@]}"; do
  checkout="${directories[$i]}"
  sha="${commits[$i]}"
  conflict="$(
    python3 - "$checkout" "$sha" <<'PY'
import subprocess
import sys

checkout, sha = sys.argv[1:]

def git_bytes(*args):
    return subprocess.check_output(["git", "-C", checkout, *args])

ignored = set(
    path
    for path in git_bytes(
        "ls-files", "--others", "--ignored", "--exclude-standard", "-z"
    ).split(b"\0")
    if path
)
target = set(
    path
    for path in git_bytes("ls-tree", "-r", "--name-only", "-z", sha).split(b"\0")
    if path
)
conflicts = sorted(ignored & target)
if conflicts:
    print(conflicts[0].decode("utf-8", errors="surrogateescape"))
PY
  )"
  if [[ -n "$conflict" ]]; then
    echo "${checkout#"$root/"} has ignored local file '$conflict' tracked by $sha." >&2
    echo "Use a clean checkout to restore this snapshot." >&2
    exit 1
  fi
done

for i in "${!directories[@]}"; do
  checkout="${directories[$i]}"
  sha="${commits[$i]}"
  git -C "$checkout" checkout --quiet --no-overwrite-ignore --detach "$sha"
  printf '%s @ %s\n' "${checkout#"$root/"}" "$sha"
done
