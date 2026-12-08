# Repository Versions & Cross-Repository Dependency Matrix

Generated automatically by `scripts/audit-repo-deps.py`.
This file records the exact branch, commit SHA, and package version of every repository in `repos.list`, along with the exact pinned versions/commits consumed by downstream repositories via `renv.lock` and `_projr*.yml`.

## 1. Current repository checkouts

| Local directory | GitHub repo | Branch | Package | Version | HEAD SHA |
|---|---|---|---|---|---|
| `CompACSCyTOFTCells` | `SATVILab/CompACSCyTOFTCells` | `main` | `-` | `-` | `98971d2c44` |
| `DataTidyACSClinical` | `SATVILab/DataTidyACSClinical` | `main` | `DataTidyACSClinical` | `1.1.0` | `ea52f98c61` |
| `DataTidyACSCyTOFPreprocess` | `SATVILab/DataTidyACSCyTOFPreprocess` | `main` | `DataTidyACSCyTOFPreprocess` | `0.1.0` | `bb5e83d367` |
| `DataTidyFAUSTPrimary` | `SATVILab/DataTidyACSCyTOFFAUST` | `primary` | `DataTidyACSCyTOFFAUST` | `0.0.0.9000` | `1428798322` |
| `DataTidyFAUSTFlowSOM` | `SATVILab/DataTidyACSCyTOFFAUST` | `flowsom` | `DataTidyACSCyTOFFAUST` | `0.4.0` | `483e43a363` |
| `PipelineDataACSCytokines` | `SATVILab/PipelineDataACSCytokines` | `primary` | `PipelineDataACSCytokines` | `0.1.3` | `f1ab31916a` |
| `DataTidyCytPrimary` | `SATVILab/DataTidyACSCyTOFCytokinesTCells` | `primary` | `DataTidyACSCyTOFCytokinesTCells` | `0.0.0-3` | `a98664c727` |
| `DataTidyCytFlowSOM` | `SATVILab/DataTidyACSCyTOFCytokinesTCells` | `flowsom` | `DataTidyACSCyTOFCytokinesTCells` | `0.3.4` | `8ee191c122` |
| `PipelineAnalysisACS` | `SATVILab/PipelineAnalysisACS` | `main` | `PipelineAnalysisACS` | `0.2.1.9006` | `e1913fa119` |
| `AnalysisFlowSOM` | `SATVILab/AnalysisACSCyTOFTCells` | `flowsom` | `AnalysisACSCyTOFTCells` | `0.2.1-1` | `6dd31f013a` |
| `AnalysisPrimary` | `SATVILab/AnalysisACSCyTOFTCells` | `primary` | `AnalysisACSCyTOFTCells` | `0.2.1` | `3a15869df8` |
| `ReportPrimary` | `SATVILab/ReportACSCyTOFTCells` | `primary` | `ReportACSCyTOFTCells` | `0.2.0-7` | `dc438e2e5a` |
| `ReportFlowSOM` | `SATVILab/ReportACSCyTOFTCells` | `flowsom` | `ReportACSCyTOFTCells` | `0.1.2-2` | `debbe92374` |
| `outliergatev1` | `SATVILab/outliergatev1` | `primary` | `outliergatev1` | `0.1.0` | `b2f0ee6da7` |
| `stimgate` | `SATVILab/stimgate` | `master` | `stimgate` | `0.2.5.9014` | `1237b872c1` |
| `StoreACSCyTOF` | `SATVILab/StoreACSCyTOF` | `main` | `-` | `-` | `104f0cf06c` |
| `pipeline` | `SATVILab/pipeline` | `main` | `pipeline` | `0.0.0.9006` | `8ea118b58a` |

## 2. Pinned R package dependencies (`renv.lock`)

| Consumer | Dependency | Lockfile | Pinned version | Pinned ref | Pinned SHA | Current HEAD | Status |
|---|---|---|---|---|---|---|---|
| `DataTidyACSClinical` | `SATVILab/projr` | `renv.lock` | `0.0.9-4` | `HEAD` | `c74c38e4da` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTPrimary` | `DataTidyACSClinical` | `renv.lock` | `0.0.0.9000` | `main` | `d7d8aac441` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `DataTidyFAUSTPrimary` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.1.9000` | `main` | `edcd90a3c2` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTPrimary` | `SATVILab/UtilsGGSV` | `renv.lock` | `0.1.0` | `main` | `b07805e033` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTPrimary` | `SATVILab/UtilsReportRSV` | `renv.lock` | `0.1.0.9000` | `main` | `8cefca3ee6` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTFlowSOM` | `DataTidyACSClinical` | `renv.lock` | `1.1.0` | `HEAD` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `DataTidyFAUSTFlowSOM` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.3` | `HEAD` | `d4312bab43` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTFlowSOM` | `SATVILab/UtilsFaustSV` | `renv.lock` | `1.2.0` | `HEAD` | `602d6355f1` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTFlowSOM` | `SATVILab/UtilsGGSV` | `renv.lock` | `0.2.1` | `HEAD` | `0f9823ef05` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTFlowSOM` | `SATVILab/UtilsReportRSV` | `renv.lock` | `0.1.0.9001` | `HEAD` | `8f0a46b8db` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyFAUSTFlowSOM` | `SATVILab/projr` | `renv.lock` | `0.2.18-11` | `main` | `9c315f2137` | `` | `EXTERNAL_SATVILAB` |
| `PipelineDataACSCytokines` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `PipelineDataACSCytokines` | `outliergatev1` | `renv.lock` | `0.1.0` | `primary` | `b2f0ee6da7` | `b2f0ee6da7` | `EXACT_HEAD` |
| `DataTidyCytPrimary` | `SATVILab/DataTidyACSCyTOFCytokinesNKBCells` | `renv.lock` | `0.1.1` | `main` | `8e64e06c0f` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyCytPrimary` | `DataTidyFAUSTPrimary` | `renv.lock` | `0.0.0.9000` | `primary` | `c4918e6c3d` | `1428798322` | `PINNED_OLDER_SHA` |
| `DataTidyCytPrimary` | `PipelineDataACSCytokines` | `renv.lock` | `0.1.3` | `primary` | `f1ab31916a` | `f1ab31916a` | `EXACT_HEAD` |
| `DataTidyCytPrimary` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `DataTidyCytPrimary` | `outliergatev1` | `renv.lock` | `0.1.0` | `primary` | `b2f0ee6da7` | `b2f0ee6da7` | `EXACT_HEAD` |
| `DataTidyCytPrimary` | `SATVILab/projr` | `renv.lock` | `0.2.18-11` | `main` | `9c315f2137` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `DataTidyACSClinical` | `renv.lock` | `1.1.0` | `main` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `AnalysisFlowSOM` | `SATVILab/DataTidyACSCyTOFCytokinesNKBCells` | `renv.lock` | `0.1.1` | `main` | `8e64e06c0f` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `DataTidyCytFlowSOM` | `renv.lock` | `0.3.4` | `flowsom` | `d857eaa755` | `8ee191c122` | `PINNED_OLDER_SHA` |
| `AnalysisFlowSOM` | `DataTidyFAUSTPrimary` | `renv.lock` | `0.4.0` | `main` | `d5508e0595` | `1428798322` | `PINNED_OLDER_SHA` |
| `AnalysisFlowSOM` | `SATVILab/DataTidyACSPepSeq` | `renv.lock` | `0.1.0` | `main` | `0585bac706` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `SATVILab/DataTidyACSRISK6` | `renv.lock` | `1.0.0` | `main` | `1fcb6d73ef` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `SATVILab/DataTidyACSSinghania` | `renv.lock` | `0.1.0` | `main` | `479dac7e9d` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `SATVILab/DataTidyACSSoma` | `renv.lock` | `0.0.0.9000` | `main` | `b5e162af15` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `PipelineAnalysisACS` | `renv.lock` | `0.2.1.9002` | `main` | `892bc0567f` | `e1913fa119` | `PINNED_OLDER_SHA` |
| `AnalysisFlowSOM` | `SATVILab/UtilsCompassSV` | `renv.lock` | `0.1.0` | `master` | `cc412b856a` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `SATVILab/UtilsDataRSV` | `renv.lock` | `0.1.0` | `main` | `c7018542b8` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `SATVILab/UtilsGGSV` | `renv.lock` | `0.5.1` | `main` | `0b3a731c09` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisFlowSOM` | `pipeline` | `renv.lock` | `0.0.0.9006` | `main` | `8ea118b58a` | `8ea118b58a` | `EXACT_HEAD` |
| `AnalysisFlowSOM` | `SATVILab/projr` | `renv.lock` | `0.2.18-11` | `main` | `9c315f2137` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisPrimary` | `DataTidyACSClinical` | `renv.lock` | `1.1.0` | `main` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `AnalysisPrimary` | `DataTidyCytPrimary` | `renv.lock` | `0.0.0-3` | `primary` | `a98664c727` | `a98664c727` | `EXACT_HEAD` |
| `AnalysisPrimary` | `DataTidyFAUSTPrimary` | `renv.lock` | `0.0.0.9000` | `primary` | `1428798322` | `1428798322` | `EXACT_HEAD` |
| `AnalysisPrimary` | `SATVILab/DataTidyACSRISK6` | `renv.lock` | `1.0.0` | `main` | `1fcb6d73ef` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisPrimary` | `SATVILab/DataTidyACSSoma` | `renv.lock` | `0.0.0.9000` | `main` | `b5e162af15` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisPrimary` | `PipelineAnalysisACS` | `renv.lock` | `0.2.1.9003` | `main` | `23c0868068` | `e1913fa119` | `PINNED_OLDER_SHA` |
| `AnalysisPrimary` | `SATVILab/UtilsCompassSV` | `renv.lock` | `0.1.0` | `master` | `cc412b856a` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisPrimary` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisPrimary` | `SATVILab/UtilsDataRSV` | `renv.lock` | `0.1.0` | `main` | `c7018542b8` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisPrimary` | `SATVILab/UtilsGGSV` | `renv.lock` | `0.5.1` | `main` | `0b3a731c09` | `` | `EXTERNAL_SATVILAB` |
| `AnalysisPrimary` | `pipeline` | `renv.lock` | `0.0.0.9006` | `main` | `8ea118b58a` | `8ea118b58a` | `EXACT_HEAD` |
| `AnalysisPrimary` | `SATVILab/projr` | `renv.lock` | `0.2.18-11` | `main` | `9c315f2137` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `DataTidyACSClinical` | `renv.lock` | `1.1.0` | `main` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `ReportPrimary` | `SATVILab/DataTidyACSCyTOFCytokinesNKBCells` | `renv.lock` | `0.1.1` | `main` | `8e64e06c0f` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `DataTidyCytPrimary` | `renv.lock` | `0.0.0-3` | `primary` | `a98664c727` | `a98664c727` | `EXACT_HEAD` |
| `ReportPrimary` | `DataTidyFAUSTPrimary` | `renv.lock` | `0.0.0.9000` | `primary` | `1428798322` | `1428798322` | `EXACT_HEAD` |
| `ReportPrimary` | `SATVILab/DataTidyACSRISK6` | `renv.lock` | `1.0.0` | `main` | `1fcb6d73ef` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `SATVILab/DataTidyACSSOMA` | `renv.lock` | `0.0.0.9000` | `main` | `b5e162af15` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `PipelineAnalysisACS` | `renv.lock` | `0.2.1.9006` | `main` | `e1913fa119` | `e1913fa119` | `EXACT_HEAD` |
| `ReportPrimary` | `PipelineDataACSCytokines` | `renv.lock` | `0.2.0` | `main` | `0ed4ea6c07` | `f1ab31916a` | `PINNED_OLDER_SHA` |
| `ReportPrimary` | `SATVILab/UtilsCompassSV` | `renv.lock` | `0.1.5` | `master` | `3b70c7fbc3` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `SATVILab/UtilsGGSV` | `renv.lock` | `0.5.1` | `main` | `0b3a731c09` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `SATVILab/UtilsReportRSV` | `renv.lock` | `0.1.0.9002` | `main` | `750203da9f` | `` | `EXTERNAL_SATVILAB` |
| `ReportPrimary` | `SATVILab/projr` | `renv.lock` | `0.2.18-11` | `main` | `9c315f2137` | `` | `EXTERNAL_SATVILAB` |
| `ReportFlowSOM` | `DataTidyFAUSTPrimary` | `renv.lock` | `0.4.0` | `main` | `d5508e0595` | `1428798322` | `PINNED_OLDER_SHA` |
| `ReportFlowSOM` | `PipelineAnalysisACS` | `renv.lock` | `0.2.1.9002` | `main` | `892bc0567f` | `e1913fa119` | `PINNED_OLDER_SHA` |
| `ReportFlowSOM` | `PipelineDataACSCytokines` | `renv.lock` | `0.2.0` | `main` | `0ed4ea6c07` | `f1ab31916a` | `PINNED_OLDER_SHA` |
| `ReportFlowSOM` | `SATVILab/UtilsCompassSV` | `renv.lock` | `0.1.0` | `master` | `cc412b856a` | `` | `EXTERNAL_SATVILAB` |
| `ReportFlowSOM` | `SATVILab/UtilsCytoRSV` | `renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `ReportFlowSOM` | `SATVILab/UtilsGGSV` | `renv.lock` | `0.5.1` | `main` | `0b3a731c09` | `` | `EXTERNAL_SATVILAB` |
| `ReportFlowSOM` | `SATVILab/UtilsReportRSV` | `renv.lock` | `0.1.0.9002` | `main` | `750203da9f` | `` | `EXTERNAL_SATVILAB` |
| `ReportFlowSOM` | `SATVILab/projr` | `renv.lock` | `0.2.18-10` | `main` | `e7a3f9d755` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `DataTidyACSClinical` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `1.1.0` | `main` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/DataTidyACSCyTOFCytokinesNKBCells` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.1.1` | `main` | `8e64e06c0f` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `DataTidyCytPrimary` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.3.0-2` | `main` | `e19cf8fd50` | `a98664c727` | `PINNED_OLDER_SHA` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `DataTidyFAUSTPrimary` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.4.0` | `main` | `d5508e0595` | `1428798322` | `PINNED_OLDER_SHA` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/DataTidyACSPepSeq` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.1.0` | `main` | `0585bac706` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/DataTidyACSRISK6` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `1.0.0` | `main` | `1fcb6d73ef` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/DataTidyACSSinghania` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.1.0` | `main` | `479dac7e9d` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/DataTidyACSSoma` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.0.0.9000` | `main` | `b5e162af15` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `PipelineAnalysisACS` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.2.1.9002` | `main` | `892bc0567f` | `e1913fa119` | `PINNED_OLDER_SHA` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/UtilsCompassSV` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.1.0` | `master` | `cc412b856a` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/UtilsCytoRSV` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/UtilsDataRSV` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.1.0` | `main` | `c7018542b8` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/UtilsGGSV` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.5.1` | `main` | `0b3a731c09` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `pipeline` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.0.0.9006` | `main` | `8ea118b58a` | `8ea118b58a` | `EXACT_HEAD` |
| `devcontainer:AnalysisACSCyTOFCytokinesTCells-flowsom_branch` | `SATVILab/projr` | `.devcontainer/renv/AnalysisACSCyTOFCytokinesTCells-flowsom_branch/renv.lock` | `0.1.11-15` | `main` | `122df436ce` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile` | `DataTidyACSClinical` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile/renv.lock` | `1.1.0` | `main` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile` | `SATVILab/DataTidyACSCyTOFCytokinesNKBCells` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile/renv.lock` | `0.1.1` | `main` | `8e64e06c0f` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile` | `DataTidyFAUSTPrimary` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile/renv.lock` | `0.4.0` | `main` | `d5508e0595` | `1428798322` | `PINNED_OLDER_SHA` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile` | `SATVILab/UtilsCompassSV` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile/renv.lock` | `0.1.0` | `master` | `cc412b856a` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile` | `SATVILab/UtilsCytoRSV` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile/renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile` | `SATVILab/projr` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile/renv.lock` | `0.2.18-10` | `main` | `e7a3f9d755` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile` | `stimgate` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-flowsom_renv_profile/renv.lock` | `0.2.5.9014` | `master` | `65494c314b` | `1237b872c1` | `PINNED_OLDER_SHA` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-main_renv_profile` | `DataTidyACSClinical` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-main_renv_profile/renv.lock` | `1.1.0` | `main` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-main_renv_profile` | `SATVILab/DataTidyACSCyTOFCytokinesNKBCells` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-main_renv_profile/renv.lock` | `0.1.1` | `main` | `8e64e06c0f` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-main_renv_profile` | `DataTidyFAUSTPrimary` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-main_renv_profile/renv.lock` | `0.4.0` | `main` | `d5508e0595` | `1428798322` | `PINNED_OLDER_SHA` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-main_renv_profile` | `SATVILab/UtilsCompassSV` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-main_renv_profile/renv.lock` | `0.1.0` | `master` | `cc412b856a` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-main_renv_profile` | `SATVILab/UtilsCytoRSV` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-main_renv_profile/renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-main_renv_profile` | `SATVILab/projr` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-main_renv_profile/renv.lock` | `0.2.18-10` | `main` | `e7a3f9d755` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFCytokinesTCells-main_renv_profile` | `stimgate` | `.devcontainer/renv/DataTidyACSCyTOFCytokinesTCells-main_renv_profile/renv.lock` | `0.2.5.9014` | `master` | `65494c314b` | `1237b872c1` | `PINNED_OLDER_SHA` |
| `devcontainer:DataTidyACSCyTOFFAUST-flowsom_branch` | `DataTidyACSClinical` | `.devcontainer/renv/DataTidyACSCyTOFFAUST-flowsom_branch/renv.lock` | `1.1.0` | `HEAD` | `cfc10d76d1` | `ea52f98c61` | `PINNED_OLDER_SHA` |
| `devcontainer:DataTidyACSCyTOFFAUST-flowsom_branch` | `SATVILab/UtilsCytoRSV` | `.devcontainer/renv/DataTidyACSCyTOFFAUST-flowsom_branch/renv.lock` | `0.1.3` | `HEAD` | `d4312bab43` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFFAUST-flowsom_branch` | `SATVILab/UtilsFaustSV` | `.devcontainer/renv/DataTidyACSCyTOFFAUST-flowsom_branch/renv.lock` | `1.2.0` | `HEAD` | `602d6355f1` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFFAUST-flowsom_branch` | `SATVILab/UtilsGGSV` | `.devcontainer/renv/DataTidyACSCyTOFFAUST-flowsom_branch/renv.lock` | `0.2.1` | `HEAD` | `0f9823ef05` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFFAUST-flowsom_branch` | `SATVILab/UtilsReportRSV` | `.devcontainer/renv/DataTidyACSCyTOFFAUST-flowsom_branch/renv.lock` | `0.1.0.9001` | `HEAD` | `8f0a46b8db` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:DataTidyACSCyTOFFAUST-flowsom_branch` | `SATVILab/projr` | `.devcontainer/renv/DataTidyACSCyTOFFAUST-flowsom_branch/renv.lock` | `0.2.18-11` | `main` | `9c315f2137` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:PipelineDataACSCytokines-primary_branch` | `SATVILab/UtilsCytoRSV` | `.devcontainer/renv/PipelineDataACSCytokines-primary_branch/renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:PipelineDataACSCytokines-primary_branch` | `outliergatev1` | `.devcontainer/renv/PipelineDataACSCytokines-primary_branch/renv.lock` | `0.1.0` | `primary` | `b2f0ee6da7` | `b2f0ee6da7` | `EXACT_HEAD` |
| `devcontainer:ReportACSCyTOFTCells` | `SATVILab/DataTidyACSCyTOFCytokinesNKBCells` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.1.1` | `main` | `8e64e06c0f` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:ReportACSCyTOFTCells` | `DataTidyCytPrimary` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.3.0-2` | `main` | `240042cb6d` | `a98664c727` | `PINNED_OLDER_SHA` |
| `devcontainer:ReportACSCyTOFTCells` | `DataTidyFAUSTPrimary` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.4.0` | `main` | `d5508e0595` | `1428798322` | `PINNED_OLDER_SHA` |
| `devcontainer:ReportACSCyTOFTCells` | `PipelineAnalysisACS` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.2.1.9002` | `main` | `892bc0567f` | `e1913fa119` | `PINNED_OLDER_SHA` |
| `devcontainer:ReportACSCyTOFTCells` | `PipelineDataACSCytokines` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.2.0` | `main` | `0ed4ea6c07` | `f1ab31916a` | `PINNED_OLDER_SHA` |
| `devcontainer:ReportACSCyTOFTCells` | `SATVILab/UtilsCompassSV` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.1.0` | `master` | `cc412b856a` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:ReportACSCyTOFTCells` | `SATVILab/UtilsCytoRSV` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.1.5` | `main` | `d7e3ff298e` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:ReportACSCyTOFTCells` | `SATVILab/UtilsGGSV` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.5.1` | `main` | `0b3a731c09` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:ReportACSCyTOFTCells` | `SATVILab/UtilsReportRSV` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.1.0.9002` | `main` | `750203da9f` | `` | `EXTERNAL_SATVILAB` |
| `devcontainer:ReportACSCyTOFTCells` | `SATVILab/projr` | `.devcontainer/renv/ReportACSCyTOFTCells/renv.lock` | `0.1.11-7` | `main` | `751613927b` | `` | `EXTERNAL_SATVILAB` |

## 3. Data artifact dependencies (`StoreACSCyTOF` via `_projr*.yml`)

| Consumer | Upstream `StoreACSCyTOF` repo | Config | Pinned path / version |
|---|---|---|---|
| `DataTidyFAUSTFlowSOM` | `DataTidyACSCyTOFPreprocess` | `_projr.yml` | `_output/FinalData` |
| `DataTidyCytPrimary` | `DataTidyACSCyTOFFAUST` | `_projr-storeacscytof.yml` | `_output/fcs` |
| `DataTidyCytFlowSOM` | `DataTidyACSCyTOFFAUST` | `_projr-storeacscytof-raw-data.yml` | `_output/fcs` |
| `AnalysisFlowSOM` | `DataTidyACSCyTOFCytokinesTCells` | `_projr-storeacscytof.yml` | `_archive/flowsom/output-data/v0.3.4` |
| `ReportPrimary` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/primary/output-misc/v0.2.0` |
| `ReportPrimary` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/primary/output-cytokines/v0.2.1` |
| `ReportPrimary` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/primary/output-faust_cyt_summed/v0.2.1` |
| `ReportPrimary` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/primary/output-faust_cyt/v0.2.1` |
| `ReportPrimary` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/primary/output-faust/v0.2.1` |
| `ReportPrimary` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/primary/output-hladr/v0.2.1` |
| `ReportPrimary` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/primary/output-inf_markers/v0.2.1` |
| `ReportFlowSOM` | `AnalysisACSCyTOFTCells` | `_projr-storeacscytof.yml` | `_archive/flowsom` |
| `ReportFlowSOM` | `DataTidyACSCyTOFCytokinesTCells` | `_projr-storeacscytof.yml` | `_archive/flowsom/output-data/v0.3.4` |
