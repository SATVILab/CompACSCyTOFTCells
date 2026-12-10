#!/usr/bin/env bash
# Run every analysis, then every report, as Slurm jobs. Run from the
# compendium root on a login node, not via sbatch:
#
#   bash scripts/slurm/run-all.sh
#
# 1. Each analysis repository's own launcher, scripts/slurm/dev.sh, submits
#    all of its analyses (one 10-core job each) and any finishing step.
# 2. Each report repository's scripts/slurm/dev.sh then submits a projr dev
#    build with the `computed` profile, reading the fresh analysis outputs.
#    It waits (afterok) only for its own analysis repository.
#
# Pairs: AnalysisPrimary -> ReportPrimary, AnalysisFlowSOM -> ReportFlowSOM.
# CYT_OUTPUT_DIR sets the FlowSOM cytokine input for ReportFlowSOM (default:
# the archived DataTidyCytFlowSOM output in StoreACSCyTOF). Job IDs are logged
# to _tmp/log/run-all/<timestamp>.txt.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." &> /dev/null && pwd)
repos_dir="$root/repos"
cd "$root"
if [[ "${1:-}" == "--help" ]]; then
  sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'
  exit 0
fi
cyt_output_dir="${CYT_OUTPUT_DIR:-$repos_dir/StoreACSCyTOF/DataTidyACSCyTOFCytokinesTCells/_archive/flowsom/output-data/v0.3.4}"
[[ -f "$cyt_output_dir/flowsom_cd4.rds" ]] || {
  echo "ERROR: CYT_OUTPUT_DIR has no flowsom_cd4.rds: $cyt_output_dir" >&2; exit 1; }
for repo in AnalysisPrimary AnalysisFlowSOM ReportPrimary ReportFlowSOM; do
  [[ -x "$repos_dir/$repo/scripts/slurm/dev.sh" ]] || { echo "ERROR: $repos_dir/$repo/scripts/slurm/dev.sh missing" >&2; exit 1; }
done
mkdir -p _tmp/log/run-all
log="_tmp/log/run-all/$(date -u +%Y%m%dT%H%M%SZ).txt"

# Run a repository's launcher, echo its output and return the value of KEY.
launch() {
  local repo="$1" key="$2" out
  shift 2
  echo "== $repo"
  out="$(cd "$repos_dir/$repo" && env "$@" bash scripts/slurm/dev.sh)"
  printf '%s\n' "$out" | sed 's/^/   /'
  printf '%s\n' "$out" | sed -n "s/^${key}=//p" | tail -n 1
}
value() { tail -n 1 <<< "$1"; }

out="$(launch AnalysisPrimary DEV_OUTPUT_JOB_IDS)"; printf '%s\n' "$out" | sed '$d'
primary_jobs="$(value "$out")"
out="$(launch AnalysisFlowSOM DEV_OUTPUT_JOB_IDS)"; printf '%s\n' "$out" | sed '$d'
flowsom_jobs="$(value "$out")"
[[ -n "$primary_jobs" && -n "$flowsom_jobs" ]] || {
  echo "ERROR: could not read the analysis job IDs; reports not submitted" >&2; exit 1; }

out="$(launch ReportPrimary DEV_JOB_IDS PROJR_PROFILE=computed \
  ANALYSIS_PROJECT_DIR="$repos_dir/AnalysisPrimary" DEPENDENCY="afterok:$primary_jobs")"
printf '%s\n' "$out" | sed '$d'
report_primary_job="$(value "$out")"
out="$(launch ReportFlowSOM DEV_JOB_IDS PROJR_PROFILE=computed \
  ANALYSIS_PROJECT_DIR="$repos_dir/AnalysisFlowSOM" CYT_OUTPUT_DIR="$cyt_output_dir" \
  DEPENDENCY="afterok:$flowsom_jobs")"
printf '%s\n' "$out" | sed '$d'
report_flowsom_job="$(value "$out")"

{
  echo "commit_comp=$(git rev-parse HEAD)"
  for repo in AnalysisPrimary AnalysisFlowSOM ReportPrimary ReportFlowSOM; do
    echo "commit_$repo=$(git -C "$repos_dir/$repo" rev-parse HEAD)"
  done
  echo "AnalysisPrimary_output_jobs=$primary_jobs"
  echo "AnalysisFlowSOM_output_jobs=$flowsom_jobs"
  echo "ReportPrimary_job=$report_primary_job"
  echo "ReportFlowSOM_job=$report_flowsom_job"
} > "$log"
echo "Job IDs and commits recorded in $log"
