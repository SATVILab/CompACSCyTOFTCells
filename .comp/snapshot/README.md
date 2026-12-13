# Compendium code snapshots

Each JSON file records one dated snapshot of the committed code across the
compendium. A snapshot contains exact repository commits and the dependency
audit. The dependency audit covers committed `renv` pins and legacy
`StoreACSCyTOF` paths; it does not capture dependencies configured through
Hugging Face or `project` remotes. Data, build outputs, diffs, and untracked
files are outside the record, while a repository-level `dirty` flag indicates
when local work existed at capture time.

Create a snapshot from the compendium root after cloning all repositories
listed in `repos.list` into `repos/`:

```bash
python3 scripts/snapshot.py
```

The command writes `.comp/snapshot/<UTC-timestamp>-<machine>-<uuid>.json`.
The timestamp has the form `YYYY-MM-DDTHHMMSSZ`. The machine defaults to the
short hostname and can be set with `--machine NAME`. The command refuses to
overwrite an existing file. When run interactively, it accepts a multiline
description. Paste or type the text, press Enter after the last line, then
press Ctrl+D. Press Ctrl+D at the empty prompt to skip the description, or
Ctrl+C to cancel the snapshot.

Pass `--description` to supply text directly or `--description-file` to read
it from a UTF-8 file.

```bash
python3 scripts/snapshot.py --description 'Summarize the compendium changes here.'
python3 scripts/snapshot.py --description-file /path/to/description.md
```

The description is stored in the snapshot's `description` field. A
non-interactive run without either option creates a snapshot with no description.

The command automatically makes a local `Snapshot compendium` commit when
the checkouts are clean apart from the new snapshot and changed gitlinks to
clean child repositories. If there are other changes, it saves the snapshot
and reports the paths that prevented the commit. Pass `--force` to commit
the snapshot and captured gitlinks anyway. A path-limited Git commit preserves
unrelated edits and staging. The snapshot records the compendium commit that
was checked out at capture time, before creating the snapshot commit.

Interactive runs review changed files under `.comp/notes/` and `.comp/artefacts/`
for the private Hugging Face bucket. The uploader reports the files and total
size, then waits for confirmation. Run `python3 scripts/upload-evidence.py`
to review and upload the evidence separately. Non-interactive snapshots end
after the local Git step.

Restore the sub-repositories from a snapshot in a separate disposable
compendium checkout after cloning all required repositories:

```bash
bash scripts/checkout-pinned.sh .comp/snapshot/2026-12-02.json
```

The restore command requires clean checkouts. It can find repositories under
`repos/` even when an older snapshot records their root-level locations.
Before changing any repository,
it checks every target for ignored local files that the target commit would
track. It then leaves the repositories at the recorded commits in detached
HEAD. It leaves the compendium itself unchanged; check out the recorded
compendium commit separately when its historical configuration is also
required.

The migrated 2 December 2026 record uses day precision because its original
capture time is unknown. Its compendium pin was reconstructed from the
historical README and is marked accordingly; historical dirty states are
unknown and represented as `null`.

## Restoring historical Singhania scores

The original repository moved to `SATVILab/DataTidyACSSinghania-archive`.
The public package now uses the old name. Dated snapshots record the names
at capture time. After checking out an older snapshot, use this override
in the affected analysis project in place of a plain `renv::restore()`.
It requires read access to the private archive.

```r
lock <- renv::lockfile_read("renv.lock")
pin <- lock$Packages$DataTidyACSSinghania
stopifnot(identical(pin$RemoteSha, "479dac7e9d083c6ca74bbeeb1ecef6f776edb237"))
pin$RemoteRepo <- "DataTidyACSSinghania-archive"
pin$Hash <- NULL
lock$Packages$DataTidyACSSinghania <- pin
renv::restore(lockfile = lock)
```

This leaves the recorded lockfile unchanged. For a historical container
build, apply the same repository change to the copy of the FlowSOM lockfile
used by the build. Current public installs use `SATVILab/DataTidyACSSinghania`.
