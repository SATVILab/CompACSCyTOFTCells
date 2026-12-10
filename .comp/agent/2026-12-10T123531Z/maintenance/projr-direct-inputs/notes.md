# Upgrade projr and enable direct report inputs

The latest snapshot available when this work started was
`.comp/snapshot/2026-12-10T123531Z.json`. The installations and checks ran on
UCT HPC in the Slurm `ada` partition using `compacscytoftcells.sif`.

Installed and verified projr 0.23.1 at
`95f978b47dcbac50654afb4b9598bad57e59f815` in 13 active renv environments
across 12 child repositories. Stimgate needed `ps` 1.8.1 and `curl` 6.0.1 to
satisfy the package minimums. The other lockfile package records were
identical before and after. The compendium container workflow loads the
updated DataTidyFAUSTFlowSOM environment.

ReportPrimary and ReportFlowSOM set `mode: direct` under their computed
`build.source` entries. Their Slurm launchers bind the completed producer
checkouts read-only. Upstream model inputs were read from the adjacent
AnalysisPrimary and AnalysisFlowSOM dev output directories. The FlowSOM
report also used the CD4 cytokine object from the StoreACSCyTOF v0.3.4
archive.

| Check | Slurm job | Result |
| --- | --- | --- |
| Package installs | `1751585`, `1751587_1`–`1751587_11`, `1751615` | Verified the installed projr SHA in every target environment |
| ReportPrimary computed profile | `1751597` | Five direct input labels, two documents rendered, two tables byte-identical to copy mode |
| ReportFlowSOM computed profile | `1751599` | Direct analysis input and the full FlowSOM report rendered |
| Compendium package and configuration | `1751601` | Verified the upgraded package and configuration without running a build |

Both report checks used fresh checkouts and produced no duplicate analysis
input tree. The target manifest, install logs and report logs are under
`_tmp/projr-upgrade.p6E9qg2L/`. ReportPrimary's retained copy-mode comparison
files are under `_tmp/projr-1305-hpc.FXa3zKRe/copy-mode-results/`.

A failed Stimgate activation in job `1751606` caused a restore to run in the
shared user R library. Recovery restored and checked the 13 recorded prior
versions, rebuilt the previous projr commit, and moved the two new package
directories out of the shared library. The displaced package copies and
version manifest are under `_tmp/projr-upgrade.p6E9qg2L/global-restore/`.
The final Stimgate job installed its pinned dependencies from the renv cache
into its own library and verified the loaded projr SHA there.
