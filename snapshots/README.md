# Dated compendium code snapshots

Each date records the Git commits checked out across the compendium at the
time of capture. Use `repos.lock` to look up the full commit IDs and
`REPO_DEPS.md` or `REPO_DEPS.csv` to inspect the dependency audit. The pins
describe committed code. Data, build outputs and uncommitted edits are
outside the snapshot.

- [2 December 2026](2026-12-02/README.md) · original repository pins and dependency audit.

To record a new snapshot, run this from the compendium checkout after cloning
the repositories listed in the committed `repos.list`:

```bash
python3 scripts/audit-repo-deps.py
```

The command uses the current local date to create a new directory under
`snapshots/`. It reads Git and writes the snapshot files. An existing date is
preserved. Commit the new dated directory to retain it in the compendium.
For snapshots recorded with this command, the dependency audit reads the
files at the pinned commits.
