# Compendium of ACS CyTOF T Cells

This repository is the compendium and entry point for the Adolescent Cohort Study (ACS) CyTOF T cell analysis.
It does not contain all analysis code directly; instead, it coordinates the collection of repositories, container environment, workspace definitions, and execution order that together implement the full data-processing, modelling, and reporting workflow.

## Contents

- [1. Data Access](#1-data-access) — download preprocessed FCS files, per-lineage FCS files, model outputs, figures, and containers from Zenodo or Hugging Face.
- [2. Repository Map & Architecture](#2-repository-map--architecture) — how all 17 repositories and the `primary` / `flowsom` tracks fit together.
- [3. Reproducing the Analyses](#3-reproducing-the-analyses) — prerequisites, cloning, execution environment (container or native R), and running the pipelines.
  - [3.1 Required host tools & Git authentication](#31-required-host-tools--git-authentication)
  - [3.2 Cloning all project repositories](#32-cloning-all-project-repositories)
  - [3.3 Execution environment](#33-execution-environment)
  - [3.4 Running the pipelines](#34-running-the-pipelines)
- [Citation](#citation)
- [License](#license)

---

## 1. Data Access

Raw CyTOF FCS files and large intermediate artifacts are too large for GitHub and are hosted on Hugging Face (under the `MiguelRodo` namespace), with archival deposit on Zenodo ([`10.5281/zenodo.18402521`](https://doi.org/10.5281/zenodo.18402521)).
Upstream raw/bead-normalised CyTOF files (~210 GB normalised) are kept on the SATVI Researchdata server and are not hosted publicly due to size.

### Zenodo archive (browser download)

The Zenodo record [`10.5281/zenodo.18402521`](https://doi.org/10.5281/zenodo.18402521) holds:

- The 740 preprocessed live, debarcoded singlet FCS files (`preprocessed-cytof-data-01.zip` … `20.zip`, ~24 GB).
- Per-lineage T-cell FCS files from FAUST for `cd4`, `cd8`, and `tcrgd` (`faust-fcs-{cd4,cd8,tcrgd}-*.zip`, ~12 GB).
- Archived Apptainer container images (`compacscytoftcells.sif`, 3.0 GB; `bioc316-v1.sif`, 1.6 GB).
- The code compendium snapshot (`CompACSCyTOFTCells-code.zip` + `REPOS_MANIFEST.csv`) and processed RNA-seq / RISK6 / SomaScan datasets.

### Hugging Face datasets (browser or CLI download)

| Pipeline stage | Hugging Face dataset | What it provides |
|---|---|---|
| Preprocessed CyTOF FCS | [`MiguelRodo/DataTidyACSCyTOFPreprocess`](https://huggingface.co/datasets/MiguelRodo/DataTidyACSCyTOFPreprocess) | 740 live, debarcoded singlet FCS files (`_output/FinalData/`, ~24 GB; also on Zenodo `10.5281/zenodo.18402521`) — input to FAUST. |
| FAUST lineage FCS | [`MiguelRodo/DataTidyACSCyTOFFAUST`](https://huggingface.co/datasets/MiguelRodo/DataTidyACSCyTOFFAUST) | Lineage-level FCS files (`_output/fcs/{b,cd4,cd8,nk,nk_pre,tcrgd}/`, 740 files each = 4,440 files; `cd4`, `cd8`, and `tcrgd` also on Zenodo `10.5281/zenodo.18402521`) — input to cytokine gating / FlowSOM. |
| Cytokine & FlowSOM outputs | [`MiguelRodo/DataTidyACSCyTOFCytokinesTCells`](https://huggingface.co/datasets/MiguelRodo/DataTidyACSCyTOFCytokinesTCells) | Gated cytokine-positive FCS files & FlowSOM outputs (`_archive/flowsom/` and `_archive/manual/`). |
| Model fits | [`MiguelRodo/AnalysisACSCyTOFTCells`](https://huggingface.co/datasets/MiguelRodo/AnalysisACSCyTOFTCells) | Fitted statistical models (`_archive/primary/*.tar.gz` and `_archive/flowsom/`). |
| Manuscript figures & docs | [`MiguelRodo/ReportACSCyTOFTCells`](https://huggingface.co/datasets/MiguelRodo/ReportACSCyTOFTCells) | Final figures and rendered reports for both tracks (`_archive/primary/` and `_archive/flowsom/`). |

#### Installing the Hugging Face CLI (`hf`)

The `hf` CLI is available via standalone installer or Python 3.8+:

- Linux / macOS (standalone installer, no Python setup needed):

  ```bash
  curl -LsSf https://hf.co/cli/install.sh | bash
  ```

- Windows (PowerShell standalone installer, no Python setup needed):

  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://hf.co/cli/install.ps1 | iex"
  ```

- Any OS with Python (`pip` / `pipx`):

  ```bash
  pip install --user -U huggingface_hub
  # or, if your system Python is externally managed:
  # pipx install huggingface_hub
  ```

#### Authenticating with Hugging Face (while datasets are private)

If the datasets are currently private (e.g. during peer review), set your provided read-only Hugging Face token as a session-only environment variable (so any personal Hugging Face login on your machine is not overwritten):

Linux / macOS / WSL2 / Git Bash:

```bash
export HF_TOKEN="hf_..."
```

Windows (PowerShell):

```powershell
$env:HF_TOKEN = "hf_..."
```

*(Inside an isolated Codespace or container, you can alternatively run `hf auth login` to persist the token across terminals.)*

See each individual repository's `README.md` (and [Section 3.4](#34-running-the-pipelines) below) for exact `hf download` commands and target directories.

---

## 2. Repository Map & Architecture

The canonical list of required repositories and branches is defined in [`repos.list`](repos.list).
The project is organized into two parallel analysis tracks:

- `primary` track: Generates all main manuscript analyses and figures (everything except the FlowSOM analysis/figure).
- `flowsom` track: Re-runs FAUST with identical parameters to regenerate lineage FCS files, applies `stimgate` and FlowSOM clustering, fits FlowSOM models, and produces the FlowSOM manuscript figure.

```mermaid
graph TD
    Raw["Raw CyTOF FCS"] --> Pre["DataTidyACSCyTOFPreprocess<br/>(legacy; outputs on HF)"]

    Pre --> FP["DataTidyFAUSTPrimary<br/>(primary, legacy)"]
    Pre --> FF["DataTidyFAUSTFlowSOM<br/>(flowsom, targets + projr)"]

    FP --> CP["DataTidyCytPrimary<br/>(primary, legacy)"]
    FF --> CF["DataTidyCytFlowSOM<br/>(flowsom, targets + projr)"]

    OG["outliergatev1"] -.-> CP
    SG["stimgate"] -.-> CF
    PDC["PipelineDataACSCytokines"] -.-> CP
    PDC -.-> CF

    Clin["DataTidyACSClinical"] --> AP["AnalysisPrimary<br/>(primary, projr)"]
    FP --> AP
    CP --> AP
    Clin --> AF["AnalysisFlowSOM<br/>(flowsom, projr)"]
    CF --> AF

    PAA["PipelineAnalysisACS"] -.-> AP
    PAA -.-> AF
    Pipe["pipeline"] -.-> AP
    Pipe -.-> AF

    AP --> RP["ReportPrimary<br/>(primary, projr)"]
    AF --> RF["ReportFlowSOM<br/>(flowsom, projr)"]
    CF --> RF

    Store[("StoreACSCyTOF<br/>(shared folder for large files)")]
    FF <--> Store
    CF <--> Store
    AP <--> Store
    AF <--> Store
    RP <--> Store
    RF <--> Store
```

### All repositories in `repos.list`

| Local directory | GitHub repository & branch | Role | Reproducibility |
|---|---|---|---|
| `DataTidyACSClinical` | `SATVILab/DataTidyACSClinical` (`main`) | Packages ACS clinical metadata extracted from `FredHutch/TuberculomicsCompendium` (`data_tidy_clinical`, `data_tidy_acs_participants`). | Reproducible (`projr`) |
| `DataTidyACSCyTOFPreprocess` | `SATVILab/DataTidyACSCyTOFPreprocess` (`main`) | Documents preprocessing of bead-normalised CyTOF data to 740 live, debarcoded singlet FCS files. | Post-hoc partial record (not runnable end-to-end); outputs on HF & Zenodo |
| `DataTidyFAUSTPrimary` | `SATVILab/DataTidyACSCyTOFFAUST@primary` | Original FAUST run producing subset counts (`data_tidy_faust`) and lineage FCS files for the primary track. | Legacy (R 3.6.3 / `bookdown`); outputs packaged in repo |
| `DataTidyFAUSTFlowSOM` | `SATVILab/DataTidyACSCyTOFFAUST@flowsom` | Re-run of FAUST (identical parameters) regenerating lineage FCS files for FlowSOM. | Reproducible (`targets` + `projr`) |
| `DataTidyCytPrimary` | `SATVILab/DataTidyACSCyTOFCytokinesTCells@primary` | Cytokine-positive cell counts (CD4, CD8, γδ T cells) used in `AnalysisPrimary`. | Legacy (`Quarto`); outputs packaged in repo |
| `DataTidyCytFlowSOM` | `SATVILab/DataTidyACSCyTOFCytokinesTCells@flowsom` | Applies `stimgate` and FlowSOM clustering to FAUST lineage FCS files. | Reproducible (`targets` + `projr`) |
| `AnalysisPrimary` | `SATVILab/AnalysisACSCyTOFTCells@primary` | Fits statistical models for all non-FlowSOM manuscript analyses. | Reproducible (`projr`) |
| `AnalysisFlowSOM` | `SATVILab/AnalysisACSCyTOFTCells@flowsom` | Fits statistical models to FlowSOM cytokine-positive clusters. | Reproducible (`projr`) |
| `ReportPrimary` | `SATVILab/ReportACSCyTOFTCells@primary` | Generates all non-FlowSOM manuscript figures and tables. | Reproducible (`projr`) |
| `ReportFlowSOM` | `SATVILab/ReportACSCyTOFTCells@flowsom` | Generates the FlowSOM manuscript figure. | Reproducible (`projr`) |
| `StoreACSCyTOF` | `SATVILab/StoreACSCyTOF` (`main`) | Placeholder repo creating the shared local data directory for large files passed between repos or downloaded from Hugging Face. | Data folder |
| `PipelineDataACSCytokines` | `SATVILab/PipelineDataACSCytokines` (`primary`) | Shared R package for cytokine gating and FlowSOM processing. | Helper R package |
| `PipelineAnalysisACS` | `SATVILab/PipelineAnalysisACS` (`main`) | Shared R package for ACS statistical modelling workflows. | Helper R package |
| `pipeline` | `SATVILab/pipeline` (`main`) | Generic structured statistical analysis runner used by `PipelineAnalysisACS`. | Helper R package |
| `outliergatev1` | `SATVILab/outliergatev1` (`primary`) | Cytokine-gating R package used in `DataTidyCytPrimary`. | Helper R package |
| `stimgate` | `SATVILab/stimgate` (`master`) | Updated cytokine-gating R package used in `DataTidyCytFlowSOM`. | Helper R package |

---

## 3. Reproducing the Analyses

### 3.1 Required host tools & Git authentication

Install the following tools on your machine:

1. Git — standard command-line Git.
2. `repos` (via `setupmjr`, recommended) — [`MiguelRodo/repos`](https://github.com/MiguelRodo/repos) clones and manages all repositories listed in `repos.list`.
   Installing [`MiguelRodo/setupmjr`](https://github.com/MiguelRodo/setupmjr) installs `repos` automatically and also provides Git authentication and HPC Apptainer helpers.
3. Hugging Face CLI (`hf`) — see [Section 1](#installing-the-hugging-face-cli-hf).
4. Execution environment (see [Section 3.3](#33-execution-environment)) — either a container (recommended for exact reproducibility) or a native R installation:
   - Windows: WSL2 + Docker Desktop + VS Code (Dev Containers extension), GitHub Codespaces in a browser, or native R 4.2.3 + Quarto (with `renv::restore()`).
   - macOS: Docker Desktop + VS Code (Dev Containers extension), GitHub Codespaces, or native R 4.2.3 + Quarto.
   - Linux / HPC: Docker (with VS Code Dev Containers), Apptainer / Singularity, or native R 4.2.3 + Quarto.

#### Installing `setupmjr` and `repos` by operating system

<details>
<summary>Ubuntu / Debian (Linux)</summary>

Via APT (installs both `setupmjr` and `repos`):

```bash
sudo apt-get install -y curl gpg
curl -fsSL https://miguelrodo.github.io/apt-miguelrodo/KEY.gpg \
  | sudo gpg --dearmor -o /usr/share/keyrings/apt-miguelrodo.gpg
echo "deb [signed-by=/usr/share/keyrings/apt-miguelrodo.gpg] https://miguelrodo.github.io/apt-miguelrodo stable main" \
  | sudo tee /etc/apt/sources.list.d/apt-miguelrodo.list >/dev/null
sudo apt-get update
sudo apt-get install -y setupmjr
```

Or without `sudo` (user-local release installer, works on Linux HPCs too):

```bash
git clone https://github.com/MiguelRodo/setupmjr.git
cd setupmjr
bash install-local.sh
```

</details>

<details>
<summary>macOS</summary>

Via Homebrew (installs both `setupmjr` and `repos`):

```bash
brew tap MiguelRodo/tap
brew trust MiguelRodo/tap
brew install MiguelRodo/tap/setupmjr
```

Or using the user-local installer (`bash install-local.sh`) shown under Linux above.

</details>

<details>
<summary>Windows</summary>

Via Scoop (PowerShell; installs both `setupmjr` and `repos`):

```powershell
scoop bucket add MiguelRodo https://github.com/MiguelRodo/scoop-bucket
scoop install setupmjr
```

Or via the PowerShell release installer:

```powershell
git clone https://github.com/MiguelRodo/setupmjr.git
cd setupmjr
.\install.ps1
```

> Note for Windows users running containers: Docker Desktop on Windows requires WSL2 (Windows Subsystem for Linux 2).
> You can also run all Linux commands directly inside WSL2.

</details>

*(If you only want the standalone `repos` binary without `setupmjr`, see installation instructions at [MiguelRodo/repos](https://github.com/MiguelRodo/repos).)*

#### Git authentication (for private access / peer review)

If all repositories are public and you are only reading/running code, no GitHub authentication is required.

If repositories are private (e.g. during peer review using a provided read-only fine-grained GitHub Personal Access Token scoped to `SATVILab`), use session-only environment variables so your personal GitHub configuration (`~/.gitconfig`, `gh`, SSH keys) is not modified:

Linux / macOS / WSL2 / Git Bash:

```bash
export SATVILAB_PAT="github_pat_..."
export GITHUB_PAT="$SATVILAB_PAT"   # used by R's renv / remotes
export GIT_CONFIG_COUNT=1
export GIT_CONFIG_KEY_0="url.https://x-access-token:${SATVILAB_PAT}@github.com/SATVILab/.insteadOf"
export GIT_CONFIG_VALUE_0="https://github.com/SATVILab/"
```

Windows (PowerShell):

```powershell
$env:SATVILAB_PAT = "github_pat_..."
$env:GITHUB_PAT = $env:SATVILAB_PAT
$env:GIT_CONFIG_COUNT = "1"
$env:GIT_CONFIG_KEY_0 = "url.https://x-access-token:$($env:SATVILAB_PAT)@github.com/SATVILab/.insteadOf"
$env:GIT_CONFIG_VALUE_0 = "https://github.com/SATVILab/"
```

This applies only to `https://github.com/SATVILab/` for the current terminal session (covering `git clone`, `repos clone`, and R's `renv::restore()`) and disappears when you close the terminal.

> Optional (isolated environments such as GitHub Codespaces only): If you want credentials to persist across terminals inside a disposable Codespace or container, you can instead run `setupmjr git auth text` (and `setupmjr git profile` if committing).
> Avoid running global `setupmjr git auth` on your personal host machine if you already have your own GitHub login configured there.

---

### 3.2 Cloning all project repositories

First, clone this compendium repository:

```bash
git clone https://github.com/SATVILab/CompACSCyTOFTCells.git
cd CompACSCyTOFTCells
```

Then, from inside `CompACSCyTOFTCells`, clone all required repositories and branches defined in [`repos.list`](repos.list):

```bash
repos clone
```

All repositories are cloned directly inside `CompACSCyTOFTCells/`:

```text
CompACSCyTOFTCells/
  ├─ DataTidyACSClinical/
  ├─ DataTidyACSCyTOFPreprocess/
  ├─ DataTidyFAUSTPrimary/
  ├─ DataTidyFAUSTFlowSOM/
  ├─ DataTidyCytPrimary/
  ├─ DataTidyCytFlowSOM/
  ├─ AnalysisPrimary/
  ├─ AnalysisFlowSOM/
  ├─ ReportPrimary/
  ├─ ReportFlowSOM/
  ├─ StoreACSCyTOF/
  ├─ PipelineDataACSCytokines/
  ├─ PipelineAnalysisACS/
  ├─ pipeline/
  ├─ outliergatev1/
  └─ stimgate/
```

---

### 3.3 Execution environment

A pre-built container image (`ghcr.io/satvilab/compacscytoftcells:latest`, based on `bioconductor/bioconductor_docker:RELEASE_3_16`) provides a reproducible Linux environment with R 4.2.3, Bioconductor 3.16, a pre-populated `renv` cache, Quarto, TinyTeX, pandoc, `fit-sne`, `git-lfs`, and `repos`.

Choose one of the three options below:

#### Option A: VS Code Dev Container (Docker) or GitHub Codespaces *(recommended)*

Local VS Code Dev Container (Linux, macOS, Windows with WSL2 + Docker Desktop):

1. Clone `CompACSCyTOFTCells` and run `repos clone` as described in [Section 3.2](#32-cloning-all-project-repositories).
2. Open `CompACSCyTOFTCells` in VS Code.
3. When prompted, select “Reopen in Container” (VS Code pulls `ghcr.io/satvilab/compacscytoftcells:latest` automatically).
4. Open one of the `.code-workspace` files listed below (`EntireProject.code-workspace` includes every repo; the others open a subset).

GitHub Codespaces:

1. Open `SATVILab/CompACSCyTOFTCells` on GitHub and launch a Codespace (uses `.devcontainer/devcontainer.json`, which installs `setupmjr` automatically after container creation).
2. Inside the Codespace terminal, authenticate with your read-only `SATVILab` PAT using the session-only commands in [Section 3.1](#git-authentication-for-private-access--peer-review) (or `setupmjr git auth text` inside the Codespace — required because the default Codespaces token only covers the compendium repo itself), then run `repos clone`.
3. Optionally open one of the `.code-workspace` files below.

Available VS Code workspaces (all assume the nested layout created by `repos clone`):

- `EntireProject.code-workspace` — all 16 repositories from `repos.list`.
- `Primary.code-workspace` — repositories and branches for the primary analysis track.
- `FlowSOM.code-workspace` — repositories and branches for the FlowSOM track.
- `Analysis.code-workspace`, `DataTidy.code-workspace`, `DataTidyCyt.code-workspace` — focused subsets for modelling or data tidying.

#### Option B: Apptainer on Linux / HPC *(recommended for FAUST and large `targets` runs)*

On HPC systems where Docker is unavailable, pull the same image as an Apptainer `.sif` file:

```bash
mkdir -p sif
apptainer pull sif/compacscytoftcells.sif \
  docker://ghcr.io/satvilab/compacscytoftcells:latest
```

Run an interactive shell or R command inside the container:

```bash
# Interactive shell
apptainer exec sif/compacscytoftcells.sif bash

# Run an R expression inside a sub-repository
apptainer exec sif/compacscytoftcells.sif Rscript -e 'projr::projr_build_dev()'
```

*(Optional HPC convenience)*: If you installed `setupmjr` on Linux HPC, `setupmjr hpc apptainer` installs wrapper helpers (`apptainer-pull`, `apptainer-rscript`, etc.) used by the SLURM scripts in several sub-repositories.

Archived `.sif` images on Zenodo: For long-term reproducibility or offline HPC use without pulling from GHCR, archival copies of both Apptainer images are deposited on Zenodo ([`10.5281/zenodo.18402521`](https://doi.org/10.5281/zenodo.18402521)):
- `compacscytoftcells.sif` (3.0 GB) — main compendium environment (used by `DataTidyCytFlowSOM`, `Analysis*`, `Report*`, and `DataTidyFAUSTFlowSOM`).
- `bioc316-v1.sif` (1.6 GB) — lighter Bioconductor 3.16 image used by `DataTidyFAUSTFlowSOM/scripts/slurm/full.sh`.

#### Option C: Native installation (no container)

Running outside the container is possible (Ubuntu Linux recommended; macOS and Windows may require additional system library setup):

- R 4.2.3 with Bioconductor 3.16 (note: re-running `DataTidyFAUSTPrimary` originally used R 3.6.3).
- Quarto (with pandoc and TinyTeX for PDF outputs).
- In each sub-repository, restore its R package library with:

  ```r
  renv::restore(prompt = FALSE)
  ```

---

### 3.4 Running the pipelines

All commands below assume your working directory is inside the relevant sub-repository under `CompACSCyTOFTCells/` and that you are running inside the project container (or an equivalent R 4.2.3 + `renv` environment).
In each sub-repository, run `renv::restore(prompt = FALSE)` once if its library is not yet restored.
Setting `PROJR_PROFILE="storeacscytof"` connects each `projr` repository to the shared `CompACSCyTOFTCells/StoreACSCyTOF/` directory so upstream outputs (or downloaded Hugging Face archives) are found automatically without copying files (see [`StoreACSCyTOF/README.md`](StoreACSCyTOF/README.md) for the directory layout).

> Note on `projr_build_dev()` vs archiving into `StoreACSCyTOF`: `projr::projr_build_dev()` runs the pipeline and writes outputs to `_tmp/projr/v<version>` without modifying `StoreACSCyTOF/` (ideal for standalone/verification runs).
> To archive outputs into `../StoreACSCyTOF/.../_archive/` so that downstream steps consume your newly generated outputs, use `projr::projr_build_output()` or `projr::projr_build_patch()` instead (or download the pre-built upstream archives from Hugging Face into `StoreACSCyTOF/`).

> Tip — starting from intermediate archives: You do not need to re-run FAUST or cytokine gating (which take hours to days on HPC) to reproduce the statistical models or manuscript figures.
> You can jump straight to the Analysis or Report step in either track by downloading the upstream Hugging Face archive into `StoreACSCyTOF/` as described in that repository's `README.md`.

#### Track A: FlowSOM pipeline (fully reproducible end-to-end)

This track chains outputs automatically through `StoreACSCyTOF/`.

1. Download preprocessed CyTOF FCS files — in the shell (from `CompACSCyTOFTCells/`), run:

   ```bash
   mkdir -p StoreACSCyTOF/DataTidyACSCyTOFPreprocess
   hf download MiguelRodo/DataTidyACSCyTOFPreprocess \
     --repo-type dataset \
     --include "_output/FinalData/**/*" \
     --local-dir "StoreACSCyTOF/DataTidyACSCyTOFPreprocess"
   ```

2. FAUST clustering & lineage FCS extraction (`DataTidyFAUSTFlowSOM`):
   Reads `../StoreACSCyTOF/DataTidyACSCyTOFPreprocess/_output/FinalData` and writes lineage FCS files to `../StoreACSCyTOF/DataTidyACSCyTOFFAUST/_output/fcs`.
   In R (with working directory `DataTidyFAUSTFlowSOM/`), run:

   ```r
   Sys.setenv(TAR_PROJECT = "full")
   targets::tar_make()
   ```

   *(On HPC, see `DataTidyFAUSTFlowSOM/scripts/slurm/full.sh`.)*

3. Cytokine gating & FlowSOM clustering (`DataTidyCytFlowSOM`):
   Reads `../StoreACSCyTOF/DataTidyACSCyTOFFAUST/_output/fcs` and archives outputs to `../StoreACSCyTOF/DataTidyACSCyTOFCytokinesTCells/_archive/flowsom`.
   In R (with working directory `DataTidyCytFlowSOM/`), run:

   ```r
   for (proj in c("full_cd4", "full_cd4_flowsom", "full_cd8", "full_cd8_flowsom")) {
     Sys.setenv(TAR_PROJECT = proj)
     targets::tar_make()
   }
   Sys.unsetenv("TAR_PROJECT")
   projr::projr_build_dev(profile = "storeacscytof-raw-data;storeacscytof-generate")
   ```

   *(Use `projr::projr_build_output(...)` or `projr::projr_build_patch(...)` to archive versioned outputs to `StoreACSCyTOF`; see `DataTidyCytFlowSOM/scripts/slurm/projr-build-output.sh`.)*

4. Statistical modelling of FlowSOM clusters (`AnalysisFlowSOM`):
   Reads FlowSOM outputs from `../StoreACSCyTOF/DataTidyACSCyTOFCytokinesTCells/_archive/flowsom/...` and writes model fits to `../StoreACSCyTOF/AnalysisACSCyTOFTCells/_archive/flowsom`.
   In R (with working directory `AnalysisFlowSOM/`), run:

   ```r
   Sys.setenv(PROJR_PROFILE = "storeacscytof")
   projr::projr_build_dev()
   ```

5. FlowSOM manuscript figure (`ReportFlowSOM`):
   Reads `AnalysisFlowSOM` and `DataTidyCytFlowSOM` outputs from `StoreACSCyTOF` and generates the manuscript figure.
   In R (with working directory `ReportFlowSOM/`), run:

   ```r
   Sys.setenv(PROJR_PROFILE = "storeacscytof")
   projr::projr_build_dev()
   ```

#### Track B: Primary pipeline (all other manuscript analyses & figures)

The earliest data-generation steps for the primary track (`DataTidyACSCyTOFPreprocess`, `DataTidyFAUSTPrimary`, and `DataTidyCytPrimary`) are legacy runs whose tidy outputs are already packaged inside their respective R packages (`DataTidyACSClinical`, `DataTidyACSCyTOFFAUST@primary`, `DataTidyACSCyTOFCytokinesTCells@primary`) and archived on Hugging Face and Zenodo.

1. (Optional) Clinical metadata (`DataTidyACSClinical`):
   Already packaged as `data_tidy_clinical` and `data_tidy_acs_participants`.
   To rebuild, in R (with working directory `DataTidyACSClinical/`), run:

   ```r
   projr::projr_build_dev()
   ```

2. Statistical modelling (`AnalysisPrimary`):
   Consumes the packaged datasets from `DataTidyACSClinical`, `DataTidyACSCyTOFFAUST@primary`, and `DataTidyACSCyTOFCytokinesTCells@primary` (installed via `renv`) plus `_raw_data/clinical_data.rds`.
   In R (with working directory `AnalysisPrimary/`), run:

   ```r
   Sys.setenv(PROJR_PROFILE = "storeacscytof")
   projr::projr_build_dev()
   ```

   *(Outputs are written to `_tmp/projr/v<version>` for dev builds, or archived to `../StoreACSCyTOF/AnalysisACSCyTOFTCells/_archive/primary` on output/patch builds.)*

3. Manuscript figures & tables (`ReportPrimary`):
   Consumes `AnalysisPrimary` outputs from `../StoreACSCyTOF/AnalysisACSCyTOFTCells/_archive/primary/` (either produced by step 2 above, or downloaded and extracted from `MiguelRodo/AnalysisACSCyTOFTCells/_archive/primary/*.tar.gz` — see `ReportPrimary/README.md`).
   In R (with working directory `ReportPrimary/`), run:

   ```r
   Sys.setenv(PROJR_PROFILE = "storeacscytof")
   projr::projr_build_dev()
   ```

---

## Citation

If you use the methodology, code, or biological findings from this work, please cite the accompanying publication:

> Rozot V, Rodo MJ, Young C, Musvosvi M, et al. "Dynamics of peripheral T cell phenotype and function during tuberculosis disease progression." *[Journal Name]* (2026). DOI: [Insert DOI]

```bibtex
@article{rozot_rodo_2026,
  title = {Dynamics of peripheral T cell phenotype and function during tuberculosis disease progression},
  author = {Rozot, Virginie and Rodo, Miguel J and Young, Carly and Musvosvi, Munyaradzi and others},
  journal = {[Journal Name]},
  year = {2026},
  doi = {[Insert DOI]}
}
```

## License

This code is licensed under the Apache version 2.0 license to the University of Cape Town.
See the [LICENSE](LICENSE) file for details.
