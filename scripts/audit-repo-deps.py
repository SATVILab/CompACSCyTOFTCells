#!/usr/bin/env python3
"""Record the committed compendium code in a dated JSON snapshot.

Generates one file at .comp/snapshot/YYYY-MM-DDTHHMMSSZ.json containing:
  - exact Git commits for the compendium and its repositories
  - cross-repository R package and data dependency records
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

COMP_ROOT = Path(__file__).resolve().parents[1]


def git(repo_dir: Path, *args) -> str:
    return subprocess.check_output(["git", "-C", str(repo_dir), *args]).decode().strip()


def repo_dirty(repo_dir: Path, excluded_dirs=()) -> bool:
    args = ["status", "--porcelain", "--untracked-files=all", "--", "."]
    args.extend(f":(exclude){directory}" for directory in excluded_dirs)
    return bool(git(repo_dir, *args))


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


def main():
    parser = argparse.ArgumentParser(description="Record a dated snapshot of committed code.")
    descriptions = parser.add_mutually_exclusive_group()
    descriptions.add_argument("--description", help="snapshot description text")
    descriptions.add_argument(
        "--description-file", type=Path, help="read the snapshot description from a UTF-8 file",
    )
    args = parser.parse_args()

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
    snapshot_id = snapshot_time.strftime("%Y-%m-%dT%H%M%SZ")
    snapshot_dir = COMP_ROOT / ".comp" / "snapshot"
    snapshot = snapshot_dir / f"{snapshot_id}.json"
    if snapshot.exists():
        raise SystemExit(f"Snapshot already exists: {snapshot}")
    compendium_sha = git(COMP_ROOT, "rev-parse", "HEAD")
    repos_raw = [(".", "SATVILab/CompACSCyTOFTCells", "main")] + parse_repos_list(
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

    snapshot_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=snapshot_dir) as temporary:
        staged = Path(temporary) / snapshot.name
        write_snapshot(
            staged, snapshot_time.isoformat().replace("+00:00", "Z"),
            repo_state, edges, description,
        )
        staged.rename(snapshot)
    print(f"Recorded {len(repo_state)} commits and {len(edges)} dependency links in {snapshot}")


def write_snapshot(
    snapshot: Path, snapshot_timestamp: str, repo_state: dict, edges: list,
    description: str,
):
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
        **({"description": description} if description else {}),
        "repositories": repositories,
        "dependencies": edges,
    }
    snapshot.write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

if __name__ == "__main__":
    main()
