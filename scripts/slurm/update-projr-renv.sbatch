#!/usr/bin/env bash
#SBATCH --job-name=update-projr-renv
#SBATCH --partition=ada
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --array=0-8
#SBATCH --output=_tmp/slurm-%x-%A_%a.out

set -euo pipefail

COMP_ROOT="/scratch/01463748/projects/ProjectACSCyTOFTCells/CompACSCyTOFTCells"
REPOS=(
  "DataTidyACSCyTOFPreprocess"
  "DataTidyFAUSTPrimary"
  "DataTidyFAUSTFlowSOM"
  "DataTidyCytPrimary"
  "DataTidyCytFlowSOM"
  "AnalysisPrimary"
  "AnalysisFlowSOM"
  "ReportPrimary"
  "ReportFlowSOM"
)
# Repos whose local renv library is complete and safe to snapshot:
SNAPSHOT_REPOS=" DataTidyACSCyTOFPreprocess DataTidyFAUSTPrimary DataTidyFAUSTFlowSOM DataTidyCytPrimary "
# Repos already built & pushed where we should commit & push the updated renv.lock:
PUSH_REPOS=" DataTidyACSCyTOFPreprocess DataTidyFAUSTPrimary "

TASK_ID="${SLURM_ARRAY_TASK_ID:-0}"
REPO="${REPOS[$TASK_ID]}"
REPO_DIR="$COMP_ROOT/$REPO"

export PATH="$HOME/.local/bin:$PATH"

# Load GitHub / proxy tokens on compute nodes if not already exported
if [[ -z "${GITHUB_PAT:-}" && -z "${GH_TOKEN:-}" ]]; then
  if [[ -f "$HOME/.bashrc.d/login.sh" ]]; then
    # shellcheck disable=SC1091
    source "$HOME/.bashrc.d/login.sh"
  elif [[ -f "$HOME/.bashrc" ]]; then
    # shellcheck disable=SC1091
    source "$HOME/.bashrc"
  fi
fi

if [[ -z "${GITHUB_PAT:-}" && -n "${GH_TOKEN:-}" ]]; then
  export GITHUB_PAT="$GH_TOKEN"
fi

run_in_container() {
  if command -v apptainer-run >/dev/null 2>&1; then
    apptainer-run -f compacscytoftcells "$@"
    return
  fi

  local rt image dir
  rt="$(command -v apptainer || command -v singularity || true)"
  : "${rt:?Neither apptainer nor singularity found on PATH}"

  image="${COMP_SIF:-}"
  if [[ -z "$image" ]]; then
    for dir in \
      "${APPTAINER_CACHE_DIR:-}" \
      "/scratch/$USER/.cache/apptainer" \
      "/scratch/$USER/.local/share/apptainer/sif" \
      "$HOME/.local/share/apptainer/sif" \
      "."; do
      if [[ -n "$dir" && -f "$dir/compacscytoftcells.sif" ]]; then
        image="$dir/compacscytoftcells.sif"
        break
      fi
    done
  fi
  : "${image:=docker://ghcr.io/satvilab/compacscytoftcells:latest}"

  echo "Running inside container ($image): $*"
  "$rt" exec "$image" "$@"
}

DO_SNAPSHOT="false"
if [[ "$SNAPSHOT_REPOS" == *" $REPO "* ]]; then
  DO_SNAPSHOT="true"
fi
export DO_SNAPSHOT

echo "=== Task $TASK_ID ($REPO) starting on $(hostname) at $(date) (snapshot=$DO_SNAPSHOT) ==="
cd "$REPO_DIR"

# Ensure renv/activate.R matches the container's renv version before loading .Rprofile
if [[ -f "renv/activate.R" ]]; then
  run_in_container Rscript --vanilla -e 'if (requireNamespace("renv", quietly = TRUE)) renv::activate(project = ".")'
fi

run_in_container Rscript -e '
  cat("Working dir:", getwd(), "\n")
  cat("R version:", R.version.string, "\n")

  # 1. Install latest SATVILab/projr from main (force reinstall to pick up main commits)
  cat("\n--- Installing SATVILab/projr from main ---\n")
  renv::install("SATVILab/projr", prompt = FALSE, rebuild = FALSE)
  desc <- utils::packageDescription("projr")
  cat("Installed projr:", desc$Version, "SHA:", desc$RemoteSha, "\n")

  # 2. Check and fix any Depends / Imports / LinkingTo version mismatches
  find_unsatisfied <- function() {
    ip <- as.data.frame(utils::installed.packages(), stringsAsFactors = FALSE)
    ver_map <- stats::setNames(ip$Version, ip$Package)
    bad <- character()
    for (field in c("Depends", "Imports", "LinkingTo")) {
      vals <- ip[[field]]
      for (i in seq_along(vals)) {
        v <- vals[[i]]
        if (is.na(v) || !nzchar(v)) next
        entries <- trimws(strsplit(v, ",")[[1]])
        for (e in entries) {
          m <- regmatches(e, regexec("^([A-Za-z0-9.]+)\\s*\\((>=|>)\\s*([0-9.-]+)\\)$", e))[[1]]
          if (length(m) == 4L) {
            dep_pkg <- m[2]; op <- m[3]; req_ver <- m[4]
            if (dep_pkg == "R" || !(dep_pkg %in% names(ver_map))) next
            cur_ver <- ver_map[[dep_pkg]]
            cmp <- utils::compareVersion(cur_ver, req_ver)
            if ((op == ">=" && cmp < 0L) || (op == ">" && cmp <= 0L)) {
              cat(sprintf("  Mismatch: %s (%s) requires %s %s %s, installed: %s\n",
                          ip$Package[[i]], field, dep_pkg, op, req_ver, cur_ver))
              bad <- c(bad, dep_pkg)
            }
          }
        }
      }
    }
    unique(bad)
  }

  for (pass in 1:3) {
    bad <- find_unsatisfied()
    if (!length(bad)) {
      cat("No version mismatches found (pass", pass, ").\n")
      break
    }
    cat("Updating unsatisfied dependencies (pass", pass, "):", paste(bad, collapse = ", "), "\n")
    renv::update(bad, prompt = FALSE)
  }

  # 3. Snapshot only for repos with complete local renv libraries
  if (identical(Sys.getenv("DO_SNAPSHOT"), "true") && file.exists("renv.lock")) {
    cat("\n--- Snapshotting renv.lock ---\n")
    renv::snapshot(prompt = FALSE)
    cat("\n--- renv::status() ---\n")
    renv::status()
  } else {
    cat("\n--- Skipping renv::snapshot() to preserve pinned lockfile ---\n")
  }

  cat("\n--- projr::projr_yml_check() ---\n")
  print(projr::projr_yml_check())
'

if [[ "$PUSH_REPOS" == *" $REPO "* ]]; then
  if ! git diff --quiet -- renv.lock; then
    echo "Committing and pushing updated renv.lock for $REPO..."
    git add renv.lock
    git commit -m "Update projr to latest main in renv.lock"
    git push
  else
    echo "No renv.lock changes to commit for $REPO."
  fi
fi

echo "=== Task $TASK_ID ($REPO) finished at $(date) ==="
