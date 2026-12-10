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
python3 scripts/audit-repo-deps.py
```

The command uses the current UTC time, refuses to overwrite an existing file,
and writes `.comp/snapshot/YYYY-MM-DDTHHMMSSZ.json`. When run interactively,
it prompts for an optional description of the current compendium state and
stores it in the snapshot's `description` field. Press Enter to skip it.
Non-interactive runs do not prompt.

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
