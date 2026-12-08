#!/usr/bin/env bash
#SBATCH --job-name=backup-comp-hf
#SBATCH --partition=ada
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=12:00:00
#SBATCH --output=_tmp/slurm-hf-backup-%j.out

# Run from CompACSCyTOFTCells with no writers, including bookmark rehearsals.
# Use a pre-existing private bucket approved for all data in the checkout.
# Export a write-enabled HF_TOKEN, then run:
#   sbatch scripts/slurm/backup-comp-to-hf.sbatch namespace/bucket
#
# Restore only a snapshot with COMPLETE. Download SHA256SUMS and all parts
# for the repo you want. To restore DataTidyCytFlowSOM into a new directory:
#   sha256sum --check --ignore-missing SHA256SUMS
#   cat DataTidyCytFlowSOM.tar.gz.part-* | tar -xzpf - -C /path/to/restore
# For a full restore, check SHA256SUMS without --ignore-missing and repeat
# the extraction for each archive, including __workspace__.tar.gz.

set -euo pipefail
umask 077
export PATH="$HOME/.local/bin:$PATH"
export LC_ALL=C

bucket=${1:-}
if [[ $# -ne 1 || ! $bucket =~ ^[[:alnum:]_.-]+/[[:alnum:]_.-]+$ ]]; then
  echo "Usage: sbatch scripts/slurm/backup-comp-to-hf.sbatch namespace/bucket" >&2
  exit 2
fi
: "${HF_TOKEN:?Export a write-enabled HF_TOKEN before submitting}"

root=$(realpath -- "${SLURM_SUBMIT_DIR:-$PWD}")
if [[ ! -f "$root/DataTidyFAUSTFlowSOM/_projr.yml" || ! -d "$root/StoreACSCyTOF" ]]; then
  echo "Submit from the CompACSCyTOFTCells root." >&2
  exit 2
fi
cd "$root"

# GNU split streams the tar into one part at a time. The active part and its
# verification download use at most about 8 GiB of local disk together.
work_root="$root/_tmp/hf-backup-staging"
mkdir -p -- "$work_root"
if [[ $(realpath -- "$work_root") != "$work_root" ]]; then
  echo "Backup staging must be inside the checkout." >&2
  exit 2
fi
stage=$(mktemp -d -- "$work_root/snapshot-XXXXXXXX")
export HF_HOME="$stage/hf-home"
export HF_HUB_CACHE="$HF_HOME/hub"
export HF_XET_CACHE="$HF_HOME/xet"
export HF_XET_CHUNK_CACHE_SIZE_BYTES=0
snapshot="$(date -u +%Y%m%dT%H%M%SZ)-${SLURM_JOB_ID:-local}-${stage##*-}"
remote="hf://buckets/$bucket/CompACSCyTOFTCells/$snapshot"
client="$stage/client"

cleanup() {
  local status=$?
  if (( status == 0 )); then
    rm -rf -- "$stage"
  else
    printf 'Backup incomplete. Diagnostic files: %s\n' "$stage" >&2
    printf 'Check %s for COMPLETE before attempting a restore.\n' "$remote" >&2
  fi
}
trap cleanup EXIT

# The login node's hf launcher may point to the system Python. Install the
# bucket-capable client in the job's staging directory using container Python.
if [[ -z ${HF_CLI:-} ]]; then
  apptainer-run -f compacscytoftcells python3 -m pip install \
    --quiet --disable-pip-version-check --no-cache-dir --target "$client" \
    'huggingface_hub==2.6.0'
fi

hf_client() {
  if [[ -n ${HF_CLI:-} ]]; then
    "$HF_CLI" "$@"
  else
    apptainer-run -f compacscytoftcells env PYTHONPATH="$client" python3 \
      -c 'from huggingface_hub.cli.hf import main; main()' "$@"
  fi
}

# apptainer-run prints a launch banner, so read the JSON via container Python
# directly when using the bundled client.
if [[ -n ${HF_CLI:-} ]]; then
  hf_client buckets info "$bucket" --json | python3 -c '
import json, sys
if json.load(sys.stdin).get("private") is not True:
    sys.exit("Destination bucket must be private.")
'
else
  apptainer-run -f compacscytoftcells env PYTHONPATH="$client" python3 -c '
from huggingface_hub import HfApi
import sys
if HfApi().bucket_info(sys.argv[1]).private is not True:
    sys.exit("Destination bucket must be private.")
' "$bucket"
fi

upload_part() {
  local part=${FILE##*/}
  cat > "$FILE" || return
  printf 'Uploading %s\n' "$part"
  hf_client buckets cp "$FILE" "$remote/$part" || return
  hf_client buckets cp "$remote/$part" "$stage/verify.part" || return
  if ! cmp -- "$FILE" "$stage/verify.part"; then
    printf 'Downloaded part differs from local archive: %s\n' "$part" >&2
    return 1
  fi
  (cd "$stage" && sha256sum -- "$part" >> SHA256SUMS) || return
  rm -f -- "$FILE" "$stage/verify.part"
}
export -f hf_client upload_part
export client remote stage
export SHELL=/bin/bash

printf 'Backing up %s to %s\n' "$root" "$remote"
compress=(gzip -1)
if command -v pigz >/dev/null 2>&1; then
  compress=(pigz -1 -p "${SLURM_CPUS_PER_TASK:-4}")
fi

archive_tree() {
  local archive=$1
  shift
  printf 'Archiving %s\n' "$archive"
  tar --create --file=- --sparse --one-file-system "$@" |
    "${compress[@]}" |
    split --bytes=4G --numeric-suffixes=0 --suffix-length=4 \
      --filter='upload_part' - "$stage/$archive.tar.gz.part-"
}

workspace_excludes=(
  --exclude='./_tmp/bookmark-rehearsal'
  --exclude='./_tmp/hf-backup-staging'
  --exclude='./_tmp/slurm-hf-backup-*.out'
)
archives=0
shopt -s dotglob nullglob
for directory in ./*; do
  [[ -d $directory && ! -L $directory ]] || continue
  [[ -e $directory/.git || $directory == ./StoreACSCyTOF ]] || continue
  name=${directory#./}
  if [[ ! $name =~ ^[[:alnum:]_.-]+$ || $name == __workspace__ ]]; then
    printf 'Directory has an unsupported archive name: %s\n' "$directory" >&2
    exit 2
  fi
  archive_tree "$name" "$directory"
  workspace_excludes+=("--exclude=$directory")
  archives=$((archives + 1))
done
archive_tree __workspace__ "${workspace_excludes[@]}" .
archives=$((archives + 1))

[[ -s "$stage/SHA256SUMS" ]]
hf_client buckets cp "$stage/SHA256SUMS" "$remote/SHA256SUMS"
hf_client buckets cp "$remote/SHA256SUMS" "$stage/verify.sums"
cmp -- "$stage/SHA256SUMS" "$stage/verify.sums"

printf 'snapshot=%s\narchives=%s\nparts=%s\n' \
  "$snapshot" "$archives" "$(wc -l < "$stage/SHA256SUMS")" > "$stage/COMPLETE"
hf_client buckets cp "$stage/COMPLETE" "$remote/COMPLETE"
printf 'Verified snapshot: %s\n' "$remote"
