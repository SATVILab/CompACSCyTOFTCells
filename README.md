# Compendium of ACS CyTOF T Cells

This compendium coordinates the repositories, data archives, and execution
environment for the Adolescent Cohort Study (ACS) CyTOF T cell analysis.

## Contents

- [1. Data Access](#1-data-access) — download preprocessed FCS files, per-lineage FCS files, model outputs, figures, and containers from Zenodo or Hugging Face.
- [2. Repository Map & Architecture](#2-repository-map--architecture) — how the 16 checkouts and two analysis tracks fit together.
- [3. Reproducing the Analyses](#3-reproducing-the-analyses) — prerequisites, cloning, execution environment (container or native R), and running the pipelines.
  - [3.1 Required host tools & Git authentication](#31-required-host-tools--git-authentication)
  - [3.2 Cloning all project repositories](#32-cloning-all-project-repositories)
    - [Taking a code snapshot](#taking-a-code-snapshot)
  - [3.3 Execution environment](#33-execution-environment)
  - [3.4 Running the pipelines](#34-running-the-pipelines)
- [Citation](#citation)
- [License](#license)

---

## 1. Data Access

Hugging Face and Zenodo hold preprocessed CyTOF files and intermediate
results. The SATVI Researchdata server holds the upstream acquisition and
bead-normalised files. [Zenodo archive](https://doi.org/10.5281/zenodo.18402521)

### Zenodo archive (browser download)

The Zenodo record [`10.5281/zenodo.18402521`](https://doi.org/10.5281/zenodo.18402521) holds:

- The 740 preprocessed live, debarcoded singlet FCS files (`preprocessed-cytof-data-01.zip` … `20.zip`, ~24 GB).
- Per-lineage T-cell FCS files from FAUST for `cd4`, `cd8`, and `tcrgd` (`faust-fcs-{cd4,cd8,tcrgd}-*.zip`, ~12 GB).
- Archived Apptainer container image (`compacscytoftcells.sif`, 3.0 GB).
- The code compendium snapshot (`CompACSCyTOFTCells-code.zip` + `REPOS_MANIFEST.csv`) and processed RNA-seq / RISK6 / SomaScan datasets.

### Hugging Face datasets (browser or CLI download)

| Pipeline stage | Available inputs or outputs | Hugging Face location |
| --- | --- | --- |
| CyTOF preprocessing | 740 live, debarcoded singlet FCS files used by FAUST. | [Preprocessed FCS v0.2.0](https://huggingface.co/datasets/MiguelRodo/CompACSCyTOFTCells/tree/main/DataTidyACSCyTOFPreprocess/output-processed-data/v0.2.0) |
| FAUST | 740 lineage FCS files each for CD4, CD8, and TCRγδ. | [Lineage FCS v0.7.0](https://huggingface.co/datasets/MiguelRodo/CompACSCyTOFTCells/tree/main/DataTidyFAUSTFlowSOM/output-fcs/v0.7.0) |
| Cytokine gating and FlowSOM | FlowSOM objects and cytokine count tables. | [Cytokine outputs v0.4.0](https://huggingface.co/datasets/MiguelRodo/CompACSCyTOFTCells/tree/main/DataTidyCytFlowSOM/output-data/v0.4.0) |
| Primary models | Original model bundles and checksums. Versioned AnalysisPrimary releases use the compendium bucket. | [Original Primary archive](https://huggingface.co/datasets/MiguelRodo/AnalysisACSCyTOFTCells/tree/e844005ada16704af175f49863547203884d1ca9/_archive/primary) · [Compendium bucket](https://huggingface.co/buckets/MiguelRodo/CompACSCyTOFTCells) |
| FlowSOM models | Fitted models and report inputs for clusters 1, 2, and 5. | [FlowSOM report inputs v0.3.0](https://huggingface.co/datasets/MiguelRodo/CompACSCyTOFTCells/tree/main/AnalysisFlowSOM/output-report/v0.3.0) |
| Manuscript figures and documents | Published figures, tables, and rendered documents for both tracks. | [Primary reports](https://huggingface.co/datasets/MiguelRodo/CompACSCyTOFTCells/tree/main/ReportPrimary) · [FlowSOM report](https://huggingface.co/datasets/MiguelRodo/CompACSCyTOFTCells/tree/main/ReportFlowSOM) |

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

See the repository READMEs for input profiles and local paths. [Running the pipelines](#34-running-the-pipelines)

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

### Build & Publication Status

*All timestamps in SAST (UTC+2).*

| Repo | Bookmark version & date, time | Dev build & date, time | Output build & date, time | Comment |
|---|---|---|---|---|
| `DataTidyACSCyTOFPreprocess` | `v0.2.0` (2026-12-05 01:00) | — | — | Legacy (no runnable end-to-end code); outputs published on HF dataset & Zenodo |
| `DataTidyFAUSTPrimary` | `v0.2.0` (2026-12-06 22:01) | Completed (2026-12-07 09:57, `1732428`) | — | Exports packaged FAUST tables; historical R 3.6.3 workflow archived |
| `DataTidyFAUSTFlowSOM` | `v0.7.0` (2026-12-07 06:19) | Failed (2026-12-07 11:00, `1732514`) | — | Bookmark includes 2,220 lineage FCS files (740 each CD4/CD8/TCRγδ) on HF dataset & Zenodo; full dev run needs retry |
| `DataTidyCytPrimary` | `v0.1.0` (2026-12-07 06:35) | Completed (2026-12-07 11:12, `1733069`) | — | Exports packaged cytokine counts used by `AnalysisPrimary`/`ReportPrimary`; historical Quarto workflow archived |
| `DataTidyCytFlowSOM` | `v0.4.0` (2026-12-07 06:57) | Completed (2026-12-08 09:20, `1736771`) | — | Bookmark on HF dataset & Zenodo; full `targets` + Quarto dev run verified (`1-Pipeline.html`, `2-Save.html`) |
| `AnalysisPrimary` | `v0.5.0` (2026-12-07 15:13) | Not yet run | — | Published via native `projr 0.22.0` HF Storage Bucket (`hf://buckets/MiguelRodo/CompACSCyTOFTCells/AnalysisPrimary`, ~143k files) & Zenodo; ready for parallelised dev run |
| `AnalysisFlowSOM` | `v0.3.0` (2026-12-07 08:36) | Completed (2026-12-07 11:35, `1733130`) | — | Bookmark on HF dataset & Zenodo; full dev run verified |
| `ReportPrimary` | `v0.3.0` (2026-12-07 08:50) | Completed (2026-12-07 10:26, `1732648`) | — | Bookmark on HF dataset & Zenodo; full dev run verified; configured to pull `AnalysisPrimary` from HF bucket |
| `ReportFlowSOM` | `v0.2.0` (2026-12-07 08:57) | Completed (2026-12-07 10:19, `1732626`) | — | Bookmark on HF dataset & Zenodo; full dev run & archived wiring checks verified |

### All repositories in `repos.list`

| Local directory | GitHub repository & branch | Role | Reproducibility |
|---|---|---|---|
| `DataTidyACSClinical` | `SATVILab/DataTidyACSClinical` (`main`) | Packages ACS clinical metadata extracted from `FredHutch/TuberculomicsCompendium` (`data_tidy_clinical`, `data_tidy_acs_participants`). | Rebuilds from the cleaned clinical snapshot |
| `DataTidyACSCyTOFPreprocess` | `SATVILab/DataTidyACSCyTOFPreprocess` (`main`) | Documents preprocessing of bead-normalised CyTOF data to 740 live, debarcoded singlet FCS files. | Post-hoc partial record (not runnable end-to-end); outputs on HF & Zenodo |
| `DataTidyFAUSTPrimary` | `SATVILab/DataTidyACSCyTOFFAUST@primary` | Original FAUST run producing subset counts (`data_tidy_faust`) and lineage FCS files for the primary track. | Exports packaged results. The historical workflow used R 3.6.3 and `bookdown`. |
| `DataTidyFAUSTFlowSOM` | `SATVILab/DataTidyACSCyTOFFAUST@flowsom` | Re-run of FAUST (identical parameters) regenerating lineage FCS files for FlowSOM. | Reproducible (`targets` + `projr`) |
| `DataTidyCytPrimary` | `SATVILab/DataTidyACSCyTOFCytokinesTCells@primary` | Cytokine-positive cell counts (CD4, CD8, γδ T cells) used in `AnalysisPrimary`. | Exports packaged results. The historical Quarto workflow is archived. |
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
| `stimgate` | `SATVILab/stimgate` (`acs-cytof-tcells`) | Updated cytokine-gating R package used in `DataTidyCytFlowSOM`. | Helper R package |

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
GIT_CEILING_DIRECTORIES="$(pwd -P)/repos" repos clone
```

The Git ceiling keeps `repos clone` from treating an empty checkout directory
under `repos/` as part of the parent repository.

All child repositories are cloned into `CompACSCyTOFTCells/repos/`:

```text
CompACSCyTOFTCells/
  └─ repos/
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

#### Taking a code snapshot

After cloning the child repositories, run this command in a terminal from the
`CompACSCyTOFTCells` root.

```bash
python3 scripts/snapshot.py
```

At the prompt, type or paste your description. It can span multiple lines.
Press **Enter** after the last line, then **Ctrl+D** to finish. The command
prints the path to the new JSON file under `.comp/snapshot/`.

If the compendium and child checkouts are clean apart from updated gitlinks,
the command commits the snapshot and those pointers as `Snapshot compendium`.
With other changes present, it saves the snapshot and explains why it skipped
the commit. Run `python3 scripts/snapshot.py --force` to commit just the
snapshot and captured gitlinks while keeping other edits and staged files.

In a terminal, the command also offers to upload changed private notes and
artefacts. It shows the paths and total size before asking for confirmation.
To review and upload them separately, run `python3 scripts/upload-evidence.py`.

Each snapshot records the Git commits and dependency audit for the compendium
and its child repositories. See the [snapshot documentation](.comp/snapshot/README.md)
for restore instructions. The [2 December 2026 snapshot](.comp/snapshot/2026-12-02.json)
preserves the original pins and dependency audit.

---

### 3.3 Execution environment

A pre-built container image (`ghcr.io/satvilab/compacscytoftcells:latest`, based on `bioconductor/bioconductor_docker:RELEASE_3_16`) provides a reproducible Linux environment with R 4.2.3, Bioconductor 3.16, a pre-populated `renv` cache, Quarto, TinyTeX, pandoc, `fit-sne`, `git-lfs`, and `repos`.

Choose one of the three options below:

#### Option A: VS Code Dev Container (Docker) or GitHub Codespaces *(recommended)*

Local VS Code Dev Container (Linux, macOS, Windows with WSL2 + Docker Desktop):

1. Clone `CompACSCyTOFTCells` and its child repositories as described in [Section 3.2](#32-cloning-all-project-repositories).
2. Open `CompACSCyTOFTCells` in VS Code.
3. When prompted, select “Reopen in Container” (VS Code pulls `ghcr.io/satvilab/compacscytoftcells:latest` automatically).
4. Open one of the `.code-workspace` files listed below (`EntireProject.code-workspace` includes every repo; the others open a subset).

GitHub Codespaces:

1. Open `SATVILab/CompACSCyTOFTCells` on GitHub and launch a Codespace (uses `.devcontainer/devcontainer.json`, which installs `setupmjr` automatically after container creation).
2. Inside the Codespace terminal, authenticate with your read-only `SATVILab` PAT using the session-only commands in [Section 3.1](#git-authentication-for-private-access--peer-review) (or `setupmjr git auth text` inside the Codespace — required because the default Codespaces token only covers the compendium repo itself), then clone the child repositories as described in [Section 3.2](#32-cloning-all-project-repositories).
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

# Run the full FlowSOM report from its pinned inputs
cd repos/ReportFlowSOM
apptainer exec ../../sif/compacscytoftcells.sif Rscript -e 'projr::projr_build_dev(project = ".", profile = "archived")'
```

*(Optional HPC convenience)*: If you installed `setupmjr` on Linux HPC, `setupmjr hpc apptainer` installs wrapper helpers (`apptainer-pull`, `apptainer-rscript`, etc.) used by the SLURM scripts in several sub-repositories.

Archived `.sif` image on Zenodo: For long-term reproducibility or offline HPC use without pulling from GHCR, an archival copy of `compacscytoftcells.sif` (3.0 GB) is deposited on Zenodo ([`10.5281/zenodo.18402521`](https://doi.org/10.5281/zenodo.18402521)).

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

All commands below assume your working directory is inside the relevant sub-repository under `CompACSCyTOFTCells/repos/` and that you are running inside the project container (or an equivalent R 4.2.3 + `renv` environment).
In each sub-repository, run `renv::restore(prompt = FALSE)` once if its library is not yet restored.
A `projr::projr_build_dev()` build runs the scripts selected by the active
profile and skips publication. Use the `archived` or `computed` profiles
documented by the FlowSOM analysis and the reports to work from pinned
Hugging Face inputs or a specific local upstream build. The legacy local
profiles use the shared compendium directories. [StoreACSCyTOF layout](repos/StoreACSCyTOF/README.md)

#### Reduced Slurm tests

From the repository root, run `mkdir -p _tmp` and
`sbatch scripts/slurm/build-test.sh` in one of these three repositories.

| Repository | Test workload |
| --- | --- |
| `DataTidyFAUSTFlowSOM` | FAUST on the first 50 preprocessed FCS files |
| `DataTidyCytFlowSOM` | Gating and FlowSOM on 50 archived FCS files per lineage |
| `AnalysisFlowSOM` | Negative-binomial fits for the three report clusters |

The reports use `sbatch scripts/slurm/build-dev.sh` for a full render. The
clinical rebuild and the FAUST Primary, CytPrimary, and CyTOF Preprocess
export workflows are documented in their respective READMEs.

#### Track A: FlowSOM pipeline

1. Start from the archived preprocessed CyTOF FCS files. The default FAUST
   build fetches these inputs from the compendium dataset.

2. FAUST clustering & lineage FCS extraction (`DataTidyFAUSTFlowSOM`):
   Runs FAUST on the configured preprocessed inputs and writes lineage FCS files.
   In R (with working directory `repos/DataTidyFAUSTFlowSOM/`), run:

   ```r
   projr::projr_build_dev(project = ".")
   ```

   *(On HPC, see the full build and resource settings in `repos/DataTidyFAUSTFlowSOM/README.md`.)*

3. Cytokine gating & FlowSOM clustering (`DataTidyCytFlowSOM`):
   Runs both notebooks for CD4, CD8 and TCRγδ using the pinned FAUST lineage files.
   In R (with working directory `repos/DataTidyCytFlowSOM/`), run:

   ```r
   projr::projr_build_dev(project = ".", profile = "archived")
   ```

   See `repos/DataTidyCytFlowSOM/README.md` for passing a specific local FAUST build.

4. Statistical modelling of FlowSOM clusters (`AnalysisFlowSOM`):
   Fits models using the pinned CytFlowSOM outputs. See `repos/AnalysisFlowSOM/README.md` for passing a specific local CytFlowSOM build.
   In R (with working directory `repos/AnalysisFlowSOM/`), run:

   ```r
   projr::projr_build_dev(project = ".", profile = "archived")
   ```

5. FlowSOM manuscript figure (`ReportFlowSOM`):
   Reads pinned `AnalysisFlowSOM` and `DataTidyCytFlowSOM` outputs from Hugging Face with the `archived` profile and generates the manuscript figure.
   In R (with working directory `repos/ReportFlowSOM/`), run:

   ```r
   projr::projr_build_dev(project = ".", profile = "archived")
   ```

#### Track B: Primary pipeline (all other manuscript analyses & figures)

CyTOF preprocessing starts from archived preprocessed FCS files.
FAUST Primary and CytPrimary export existing R datasets. The statistical
analysis uses those packages and the packaged clinical metadata.

1. (Optional) Clinical metadata (`DataTidyACSClinical`):
   Already packaged as `data_tidy_clinical` and `data_tidy_acs_participants`.
   To rebuild, in R (with working directory `repos/DataTidyACSClinical/`), run:

   ```r
   projr::projr_build_dev()
   ```

2. Statistical modelling (`AnalysisPrimary`):
   Consumes the packaged datasets from `DataTidyACSClinical`, `DataTidyACSCyTOFFAUST@primary`, and `DataTidyACSCyTOFCytokinesTCells@primary` (installed via `renv`) plus `_raw_data/clinical_data.rds`.
   In R (with working directory `repos/AnalysisPrimary/`), run:

   ```r
   Sys.setenv(PROJR_PROFILE = "storeacscytof")
   projr::projr_build_dev()
   ```

   See `repos/AnalysisPrimary/README.md` for its output directories and publication configuration.

3. Manuscript figures & tables (`ReportPrimary`):
   Restores the original `AnalysisPrimary` model bundles from Hugging Face with the `archived` profile. See `repos/ReportPrimary/README.md` for the latest published and local computed input options.
   In R (with working directory `repos/ReportPrimary/`), run:

   ```r
   projr::projr_build_dev(project = ".", profile = "archived")
   ```

---

## Citation

Use the repository citation metadata when citing the compendium software. [CITATION.cff](CITATION.cff)

## License

This code is licensed under the Apache version 2.0 license to the University of Cape Town.
See the [LICENSE](LICENSE) file for details.
