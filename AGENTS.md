# Compendium agent instructions

## Capture and record evidence

- Use `python3 scripts/snapshot.py` from the compendium root to record a
  code snapshot. See [the snapshot documentation](.comp/snapshot/README.md)
  for descriptions and restore instructions.
- For permanent Git notes, use the UTC timestamp of the latest snapshot in the
  checkout when the task starts. In a standalone repository, the convention is
  `.comp/agent/<last-snapshot-date-time>/<task-type>/<task-name>/notes.md`.
  A compendium has a `repos.list` or a top-level `comp` key in `_projr.yml`.
  In a compendium, add the repository name after the timestamp, giving
  `.comp/agent/<last-snapshot-date-time>/<repo>/<task-type>/<task-name>/notes.md`.
- In this compendium, start a note with
  `python3 scripts/snapshot.py --agent-note maintenance example-task --repo ReportPrimary`
  from the root. Omit `--repo` to use the current Git checkout. The wrapper
  records the exact snapshot file, machine, and matching bucket path. Use
  `--snapshot PATH` to choose an earlier snapshot or `--machine NAME` to record
  a cluster name. For continuing work, edit the existing note at its original
  snapshot path. Summarise the work and key findings, and give paths or links
  to the code, inputs and outputs needed to trace them.
- Store large evidence files for a task under the matching path in the private
  Hugging Face bucket, rooted at
  `hf://buckets/MiguelRodo/CompACSCyTOFTCells/CompACSCyTOFTCells/.comp/agent/`.
  Record the full bucket paths in `notes.md`.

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

Append `/CompACSCyTOFTCells/.comp/agent` to the bucket URI to list the agent
evidence prefix. The private bucket requires an authenticated environment. If
the sandbox blocks Apptainer or network access, use the harness's normal
approval mechanism for the read-only command.
