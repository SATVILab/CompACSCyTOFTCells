#!/usr/bin/env python3
"""Record a compendium code snapshot or start an agent task note.

Snapshots under .comp/snapshot/ contain:
  - exact Git commits for the compendium and its repositories
  - cross-repository R package and data dependency records
"""

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from uuid import uuid4

COMP_ROOT = Path(__file__).resolve().parents[1]
COMPENDIUM_REPO = "SATVILab/CompACSCyTOFTCells"
EVIDENCE_ROOT = "hf://buckets/MiguelRodo/CompACSCyTOFTCells/CompACSCyTOFTCells"
SNAPSHOT_NAME = re.compile(
    r"(?P<date_time>\d{4}-\d{2}-\d{2}(?:T\d{6}Z)?)(?:-[A-Za-z0-9_.-]+-[0-9a-f]{32})?\.json"
)


def git(repo_dir: Path, *args) -> str:
    return subprocess.check_output(["git", "-C", str(repo_dir), *args]).decode(
        errors="surrogateescape"
    ).rstrip("\r\n")


def repo_dirty(repo_dir: Path, excluded_dirs=()) -> bool:
    args = ["status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none", "--", "."]
    args.extend(f":(exclude){directory}" for directory in excluded_dirs)
    return bool(git(repo_dir, *args))


def changed_paths() -> set[str]:
    status = git(
        COMP_ROOT, "status", "--porcelain=v1", "-z", "--no-renames",
        "--untracked-files=all", "--ignore-submodules=none",
    )
    return {entry[3:] for entry in status.split("\0") if entry}


def tracked_gitlinks(sha: str) -> dict[str, str]:
    links = {}
    for entry in git(COMP_ROOT, "ls-tree", "-rz", sha, "--", "repos/").split("\0"):
        if entry:
            metadata, path = entry.split("\t", 1)
            mode, _, commit = metadata.split()
            if mode == "160000":
                links[path] = commit
    return links


def commit_snapshot(snapshot, repo_state, gitlinks, initial_blockers, force):
    compendium = repo_state[COMPENDIUM_REPO.split("/")[-1]]
    snapshot_path = snapshot.relative_to(COMP_ROOT).as_posix()
    children = {s["local_dir"]: s for s in repo_state.values() if s["local_dir"] != "."}
    known_links = gitlinks.keys() & children.keys()
    pending = sorted(path for path in known_links if gitlinks[path] != children[path]["head_sha"])
    other_changes = initial_blockers | (changed_paths() - {snapshot_path, *pending})
    dirty_children = [path for path, state in children.items() if state["dirty"] or repo_dirty(state["path"])]
    if not force and (other_changes or dirty_children):
        print("Snapshot saved without committing. Clean up the changes or rerun with --force.", file=sys.stderr)
        for path in sorted(other_changes | set(dirty_children)):
            print(f"  {path}", file=sys.stderr)
        return

    if git(COMP_ROOT, "rev-parse", "HEAD") != compendium["head_sha"] or any(
        git(state["path"], "rev-parse", "HEAD") != state["head_sha"] for state in children.values()
    ):
        print("Snapshot saved without committing because a checkout moved during capture.", file=sys.stderr)
        return

    for path in pending:
        entries = git(COMP_ROOT, "ls-files", "--stage", "--", path).splitlines()
        allowed = {f"160000 {sha} 0\t{path}" for sha in (gitlinks[path], children[path]["head_sha"])}
        if len(entries) != 1 or entries[0] not in allowed:
            print(f"Snapshot saved without committing because the index differs at {path}.", file=sys.stderr)
            return

    git(COMP_ROOT, "add", "--", snapshot_path)
    subprocess.run(
        ["git", "-C", str(COMP_ROOT), "commit", "--only", "-m", "Snapshot compendium",
         "--", snapshot_path, *pending],
        check=True,
    )


def parse_repos_list(contents: str):
    entries = []
    for raw in contents.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        spec = parts[0]
        if "@" in spec:
            slug, branch = spec.split("@", 1)
        else:
            slug, branch = spec, ""
        local_dir = parts[1] if len(parts) > 1 else slug.split("/")[-1]
        entries.append((local_dir, slug, branch))
    return entries


def read_desc_field(contents: str, field: str) -> str:
    for line in contents.splitlines():
        m = re.match(rf"^{re.escape(field)}:\s*(.+)$", line)
        if m:
            return m.group(1).strip()
    return ""


def path_label(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):
        raise ValueError(f"Expected a name using letters, digits, dots, underscores or hyphens: {value!r}")
    return value


def publish_file(path: Path, contents: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temporary:
        staged = Path(temporary) / path.name
        staged.write_text(contents, encoding="utf-8")
        os.link(staged, path)


def note_repository() -> str:
    cwd = Path.cwd()
    if cwd.is_relative_to(COMP_ROOT):
        checkout = Path(git(cwd, "rev-parse", "--show-toplevel"))
        if checkout != COMP_ROOT and checkout.is_relative_to(COMP_ROOT):
            return checkout.name
    return COMPENDIUM_REPO.split("/")[-1]


def create_agent_note(
    snapshot_dir: Path, snapshot_path: Optional[Path], repository: str,
    task_name: str, machine: str,
):
    if snapshot_path is None:
        snapshot_path = max(
            (path for path in snapshot_dir.glob("*.json")
             if path.is_file() and SNAPSHOT_NAME.fullmatch(path.name)),
            key=lambda path: path.name,
            default=None,
        )
        if snapshot_path is None:
            raise ValueError("No compendium snapshot found. Record a snapshot first.")
    snapshot_path = snapshot_path.resolve()
    match = SNAPSHOT_NAME.fullmatch(snapshot_path.name)
    if snapshot_path.parent != snapshot_dir.resolve() or match is None:
        raise ValueError(f"Expected a snapshot file in {snapshot_dir}: {snapshot_path}")

    date_time = match["date_time"]
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    if not isinstance(snapshot, dict) or snapshot.get("schema_version") != 1:
        raise ValueError(f"Unsupported compendium snapshot: {snapshot_path}")
    recorded_time = snapshot.get("snapshot_timestamp") or snapshot.get("snapshot_date")
    if not isinstance(recorded_time, str) or recorded_time.replace(":", "") != date_time:
        raise ValueError(f"Snapshot capture time does not match its filename: {snapshot_path}")

    task = Path(date_time) / repository / task_name
    notes_dir = Path(".comp") / "notes" / task
    artefacts_dir = Path(".comp") / "artefacts" / task
    note = COMP_ROOT / notes_dir / "notes.md"
    remote_notes = f"{EVIDENCE_ROOT}/{notes_dir.as_posix()}/"
    remote_artefacts = f"{EVIDENCE_ROOT}/{artefacts_dir.as_posix()}/"
    publish_file(
        note,
        "---\n"
        f'snapshot: "{snapshot_path.relative_to(COMP_ROOT).as_posix()}"\n'
        f'machine: "{machine}"\n'
        f'notes_remote: "{remote_notes}"\n'
        f'artefacts_remote: "{remote_artefacts}"\n'
        "---\n\n"
        f"# {task_name.replace('-', ' ')}\n\n"
        "## Work and findings\n\n"
        "## Files and evidence\n",
    )
    print(f"Created {note}\nNotes remote: {remote_notes}\nArtefacts remote: {remote_artefacts}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    operation = parser.add_mutually_exclusive_group()
    operation.add_argument("--description", help="snapshot description text")
    operation.add_argument(
        "--description-file", type=Path, help="read the snapshot description from a UTF-8 file",
    )
    operation.add_argument(
        "--agent-note", metavar="TASK_NAME",
        help="start a task note under the latest snapshot instead of taking a snapshot",
    )
    parser.add_argument("--snapshot", type=Path, help="select an older snapshot for --agent-note")
    parser.add_argument("--repo", help="repository for --agent-note (default: current Git checkout)")
    parser.add_argument("--machine", help="machine or cluster label (default: short hostname)")
    parser.add_argument("--force", action="store_true", help="commit the snapshot and gitlinks with other changes present")
    args = parser.parse_args()

    snapshot_dir = COMP_ROOT / ".comp" / "snapshot"
    try:
        machine = path_label(args.machine or socket.gethostname().split(".", 1)[0])
        if args.agent_note is not None:
            task_name = path_label(args.agent_note)
            repository = path_label(args.repo or note_repository())
            create_agent_note(snapshot_dir, args.snapshot, repository, task_name, machine)
            return
        if args.snapshot is not None or args.repo is not None:
            parser.error("--snapshot and --repo require --agent-note")
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))

    compendium_sha = git(COMP_ROOT, "rev-parse", "HEAD")
    gitlinks = tracked_gitlinks(compendium_sha)
    initial_blockers = set()
    if not args.force:
        changes_before = changed_paths()
        initial_blockers = changes_before - gitlinks.keys()
        initial_blockers.update(
            path for path in changes_before & gitlinks.keys()
            if (COMP_ROOT / path / ".git").exists() and repo_dirty(COMP_ROOT / path)
        )
        if initial_blockers:
            print("The checkout has uncommitted changes. This run will save the snapshot without committing it.", file=sys.stderr)

    description = args.description
    if args.description_file is not None:
        try:
            description = args.description_file.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            parser.error(f"could not read --description-file {args.description_file}: {error}")
    elif description is None and sys.stdin.isatty():
        print(
            "Paste or type a snapshot description. Finish with Enter, then Ctrl+D. "
            "Press Ctrl+D on an empty prompt to skip.",
            file=sys.stderr,
            flush=True,
        )
        try:
            description = sys.stdin.read()
        except KeyboardInterrupt:
            print("\nSnapshot cancelled.", file=sys.stderr)
            raise SystemExit(130) from None
    description = description.rstrip("\r\n") if description and description.strip() else ""

    snapshot_time = datetime.now(timezone.utc).replace(microsecond=0)
    snapshot_date_time = snapshot_time.strftime("%Y-%m-%dT%H%M%SZ")
    snapshot_id = f"{snapshot_date_time}-{machine}-{uuid4().hex}"
    snapshot = snapshot_dir / f"{snapshot_id}.json"
    repos_raw = [(".", COMPENDIUM_REPO, "main")] + parse_repos_list(
        git(COMP_ROOT, "show", f"{compendium_sha}:repos.list")
    )

    # 1. Gather current checkout state for every repo
    repo_state = {}
    pkg_to_dirs = {}
    slug_to_dirs = {}
    for local_dir, slug, _ in repos_raw:
        rpath = COMP_ROOT if local_dir == "." else COMP_ROOT / local_dir
        name = "CompACSCyTOFTCells" if local_dir == "." else Path(local_dir).name
        if not (rpath / ".git").exists():
            raise SystemExit(f"Missing Git checkout: {rpath}")
        branch = git(rpath, "branch", "--show-current") or "detached"
        sha = compendium_sha if local_dir == "." else git(rpath, "rev-parse", "HEAD")
        excluded_dirs = [
            child_dir
            for child_dir, _, _ in repos_raw
            if local_dir == "." and child_dir != "."
        ]
        dirty = repo_dirty(rpath, excluded_dirs)
        files = git(rpath, "ls-tree", "-r", "--name-only", sha).splitlines()
        desc = git(rpath, "show", f"{sha}:DESCRIPTION") if "DESCRIPTION" in files else ""
        pkg = read_desc_field(desc, "Package")
        ver = read_desc_field(desc, "Version")
        repo_state[name] = {
            "local_dir": local_dir,
            "github_repo": slug,
            "branch": branch,
            "head_sha": sha,
            "dirty": dirty,
            "package": pkg,
            "version": ver,
            "path": rpath,
            "files": files,
        }
        if pkg:
            pkg_to_dirs.setdefault(pkg, []).append((name, branch, sha))
        slug_to_dirs.setdefault(slug.lower(), []).append((name, branch, sha))

    # 2. Inspect lockfiles recorded at each pinned commit.
    lock_files = []
    for name, state in repo_state.items():
        for file in state["files"]:
            if file == "renv.lock" or (
                file.startswith(("renv/profiles/", ".devcontainer/renv/"))
                and file.endswith("/renv.lock")
            ):
                lock_files.append((name, file, state))

    edges = []
    for consumer, source_file, state in lock_files:
        data = json.loads(git(state["path"], "show", f"{state['head_sha']}:{source_file}"))
        pkgs = data.get("Packages", {})
        for pkg_name, info in sorted(pkgs.items()):
            remote_user = (info.get("RemoteUsername") or "").lower()
            remote_repo = info.get("RemoteRepo") or ""
            is_ours = (
                pkg_name in pkg_to_dirs
                or remote_user == "satvilab"
                or f"satvilab/{remote_repo.lower()}" in slug_to_dirs
            )
            if not is_ours:
                continue
            pin_ver = info.get("Version", "")
            pin_ref = info.get("RemoteRef", "")
            pin_sha = info.get("RemoteSha", "")
            # Find best matching local checkout (matching branch if multiple)
            candidates = pkg_to_dirs.get(pkg_name) or slug_to_dirs.get(f"satvilab/{remote_repo.lower()}", [])
            matched_dir, matched_sha = "", ""
            if candidates:
                for c_dir, c_br, c_sha in candidates:
                    if pin_ref and c_br == pin_ref:
                        matched_dir, matched_sha = c_dir, c_sha
                        break
                if not matched_dir:
                    matched_dir, _, matched_sha = candidates[0]
            if not matched_sha:
                status = "EXTERNAL_SATVILAB"
            elif pin_sha and matched_sha.startswith(pin_sha[:12]):
                status = "EXACT_HEAD"
            elif pin_sha:
                status = "DIFFERENT_SHA"
            else:
                status = "NO_SHA"

            edges.append({
                "consumer": consumer,
                "dependency": matched_dir or f"SATVILab/{remote_repo or pkg_name}",
                "dep_type": "R_package",
                "source": source_file,
                "pinned_version": pin_ver,
                "pinned_ref": pin_ref,
                "pinned_sha": pin_sha,
                "current_head_sha": matched_sha,
                "status": status,
            })

    # 3. Report legacy StoreACSCyTOF input paths in committed configuration.
    store_re = re.compile(r"\.\./StoreACSCyTOF/([^/\s'\"`]+)/([^\s'\"`]+)")
    for name, state in repo_state.items():
        if name == "CompACSCyTOFTCells":
            continue
        for file in state["files"]:
            if not (
                file == "_targets.yaml"
                or ("/" not in file and file.startswith("_projr") and file.endswith(".yml"))
                or (file.startswith(".projr/config/") and file.endswith((".yml", ".yaml")))
            ):
                continue
            text = git(state["path"], "show", f"{state['head_sha']}:{file}")
            seen = set()
            for m in store_re.finditer(text):
                target_repo, sub_path = m.group(1), m.group(2)
                # Only record lines where key looks like raw-data (input dependency)
                line_start = text.rfind("\n", 0, m.start()) + 1
                prev_block = text[max(0, line_start - 80):m.end()]
                if "raw-data" not in prev_block and "raw_data" not in prev_block:
                    continue
                key = (target_repo, sub_path)
                if key in seen:
                    continue
                seen.add(key)
                ver_m = re.search(r"(v\d+\.\d+\.\d+(?:-\d+)?)", sub_path)
                edges.append({
                    "consumer": name,
                    "dependency": target_repo,
                    "dep_type": "StoreACSCyTOF_data",
                    "source": file,
                    "pinned_version": ver_m.group(1) if ver_m else "",
                    "pinned_ref": sub_path,
                    "pinned_sha": "",
                    "current_head_sha": "",
                    "status": "DATA_PATH",
                })

    contents = snapshot_json(
        snapshot_time.isoformat().replace("+00:00", "Z"), machine, repo_state, edges, description,
    )
    try:
        publish_file(snapshot, contents)
    except OSError as error:
        parser.error(str(error))
    print(f"Recorded {len(repo_state)} commits and {len(edges)} dependency links in {snapshot}", flush=True)
    try:
        commit_snapshot(snapshot, repo_state, gitlinks, initial_blockers, args.force)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Snapshot saved. Git could not commit it: {error}", file=sys.stderr)
        return 1

    if sys.stdin.isatty():
        uploader = Path(__file__).with_name("upload-evidence.py")
        return subprocess.run([sys.executable, str(uploader)]).returncode


def snapshot_json(snapshot_timestamp: str, machine: str, repo_state: dict, edges: list, description: str) -> str:
    repositories = []
    for s in repo_state.values():
        repositories.append({
            "local_dir": s["local_dir"],
            "github_repo": s["github_repo"],
            "branch": s["branch"],
            "package": s["package"],
            "version": s["version"],
            "commit": s["head_sha"],
            "dirty": s["dirty"],
            "reconstructed": False,
        })
    record = {
        "schema_version": 1,
        "snapshot_timestamp": snapshot_timestamp,
        "machine": machine,
        **({"description": description} if description else {}),
        "repositories": repositories,
        "dependencies": edges,
    }
    return json.dumps(record, indent=2, ensure_ascii=False) + "\n"

if __name__ == "__main__":
    raise SystemExit(main())
