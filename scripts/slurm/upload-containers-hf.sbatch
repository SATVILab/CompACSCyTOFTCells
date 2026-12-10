#!/usr/bin/env bash
#SBATCH --job-name=projr-containers-hf
#SBATCH --partition=ada
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=04:00:00
#SBATCH --output=_tmp/slurm-%x-%j.out

set -euo pipefail

export BUILD_TYPE="${BUILD_TYPE:-minor}"
export BUILD_MSG="${BUILD_MSG:-Publish Apptainer SIF container image to Hugging Face}"
export PATH="$HOME/.local/bin:$PATH"

if [[ -z "${HF_TOKEN:-}" ]]; then
  if [[ -f "$HOME/.bashrc.d/login.sh" ]]; then
    # shellcheck disable=SC1091
    source "$HOME/.bashrc.d/login.sh"
  elif [[ -f "$HOME/.bashrc" ]]; then
    # shellcheck disable=SC1091
    source "$HOME/.bashrc"
  fi
fi

: "${HF_TOKEN:?HF_TOKEN must be set for Hugging Face publishing}"

SIF_SRC="${COMP_SIF:-/scratch/$USER/.cache/apptainer/compacscytoftcells.sif}"
if [[ ! -f "$SIF_SRC" ]]; then
  echo "Error: SIF not found at $SIF_SRC" >&2
  exit 1
fi

mkdir -p _output/containers
ln -f "$SIF_SRC" _output/containers/compacscytoftcells.sif 2>/dev/null \
  || cp -f "$SIF_SRC" _output/containers/compacscytoftcells.sif

apptainer-run -f compacscytoftcells Rscript -e '
  compendium <- getwd()
  renv::load(file.path(compendium, "repos", "DataTidyFAUSTFlowSOM"))
  setwd(compendium)
  projr::projr_yml_check()
  build_type <- Sys.getenv("BUILD_TYPE", "minor")
  build_msg  <- Sys.getenv("BUILD_MSG", "Publish Apptainer SIF container image to Hugging Face")
  switch(
    build_type,
    dev   = projr::projr_build_dev(project = "."),
    patch = projr::projr_build_patch(msg = build_msg, project = "."),
    minor = projr::projr_build_minor(msg = build_msg, project = "."),
    major = projr::projr_build_major(msg = build_msg, project = "."),
    stop("Unknown BUILD_TYPE: ", build_type, call. = FALSE)
  )
'
