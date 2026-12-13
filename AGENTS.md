# Compendium agent instructions

## Capture and record evidence

- Use `python3 scripts/snapshot.py` from the compendium root to record a
  code snapshot. It commits the snapshot and changed gitlinks when the
  checkouts are clean. Use `--force` to allow other local changes. See
  [the snapshot documentation](.comp/snapshot/README.md) for details.
- For private task notes, use the UTC timestamp of the latest snapshot in the
  checkout when the task starts. In a standalone repository, the convention is
  `.comp/notes/<last-snapshot-date-time>/<task>/notes.md`.
  A compendium has a `repos.list` or a top-level `comp` key in `_projr.yml`.
  In a compendium, add the repository name after the timestamp, giving
  `.comp/notes/<last-snapshot-date-time>/<repo>/<task>/notes.md`.
- In this compendium, start a note with
  `python3 scripts/snapshot.py --agent-note example-task --repo ReportPrimary`
  from the root. Omit `--repo` to use the current Git checkout. The wrapper
  records the exact snapshot file, machine, and matching bucket paths. Use
  `--snapshot PATH` to choose an earlier snapshot or `--machine NAME` to record
  a cluster name. For continuing work, edit the existing note at its original
  snapshot path. Record what was done, why it was done, the results, and the
  paths or links needed to trace them.
- Keep notes and small evidence in `.comp/notes/` and larger files under the
  matching task path in `.comp/artefacts/`. Both trees are Git-ignored. Use the
  corresponding paths in the private Hugging Face bucket rooted at
  `hf://buckets/MiguelRodo/CompACSCyTOFTCells/CompACSCyTOFTCells/`.
- Keep routine working material and intermediate outputs in the project's
  scratch area. Archive only the task record and selected files that someone
  needs to inspect, reproduce, or reuse the result. Check the total upload size
  first. Include large files only when the result requires them.
  Before uploading, check the active Hugging Face account with `hf auth whoami`
  and confirm it is `MiguelRodo` with write access to the intended destination.
  If the account, access, or destination is unclear, ask whether and where to
  upload. Record the full bucket paths in `notes.md`.
- For a separate upload, run `python3 scripts/upload-evidence.py` in a terminal.
  Review the paths and total size before confirming the upload.

## Inspect the Hugging Face bucket

Run the client through `apptainer-run -f compacscytoftcells`. If the image's
bundled `hf` has no `buckets` command, use the same client version as
[`scripts/slurm/backup-comp-to-hf.sbatch`](scripts/slurm/backup-comp-to-hf.sbatch).

```bash
mkdir -p _tmp
hf_bucket_client_dir=$(mktemp -d "$PWD/_tmp/hf-bucket-client.XXXXXXXX")
apptainer-run -f compacscytoftcells python3 -m pip install \
  --quiet --disable-pip-version-check --no-cache-dir \
  --target "$hf_bucket_client_dir" 'huggingface_hub==2.6.0'

apptainer-run -f compacscytoftcells env PYTHONPATH="$hf_bucket_client_dir" \
  python3 -c 'from huggingface_hub.cli.hf import main; main()' \
  buckets ls hf://buckets/MiguelRodo/CompACSCyTOFTCells
```

Append `/CompACSCyTOFTCells/.comp/notes` or `/CompACSCyTOFTCells/.comp/artefacts`
to the bucket URI to list the corresponding prefix. The private bucket requires
an authenticated environment. If the sandbox blocks Apptainer or network
access, use the harness's normal approval mechanism for the read-only command.

## Coding and review

For coding and code review, read `.agents/skills/ponytail/SKILL.md` and use full mode by default. Use ultra only when explicitly requested. Repository-specific requirements for correctness, reproducibility, security and validation take precedence.
