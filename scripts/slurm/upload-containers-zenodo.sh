#!/usr/bin/env bash
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --mem=4G
#SBATCH --job-name="zenodo-sif"
#SBATCH --mail-user=$EMAIL
#SBATCH --mail-type=BEGIN,END,FAIL
#SBATCH --partition=ada
#SBATCH --output=_tmp/slurm-zenodo-containers-%j.out

set -euo pipefail

echo "HOSTNAME: $HOSTNAME"
date

if [ -d "$HOME/.bashrc.d" ]; then
  for rc in "$HOME/.bashrc.d"/*; do
    [ -r "$rc" ] && source "$rc"
  done
fi

python3 scripts/zenodo/upload-code-to-zenodo.py --containers-only "$@"

date
echo "Done."
