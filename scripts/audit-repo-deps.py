#!/usr/bin/env python3
"""Record the committed compendium code in a dated snapshot.

Generates under snapshots/YYYY-MM-DD/:
  - repos.lock   : exact Git commits for the compendium and its repositories
  - REPO_DEPS.csv : machine-readable dependency table (consumer -> dependency, type, version, ref, sha)
  - REPO_DEPS.md  : human-readable summary of current repo states and pinned cross-repo dependencies
"""

import csv
import json
import re
import subprocess
import tempfile
from datetime import date
from pathlib import Path

COMP_ROOT = Path(__file__).resolve().parents[1]


def git(repo_dir: Path, *args) -> str:
    return subprocess.check_output(["git", "-C", str(repo_dir), *args]).decode().strip()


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
    snapshot_date = date.today().isoformat()
    snapshot = COMP_ROOT / "snapshots" / snapshot_date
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
        name = "CompACSCyTOFTCells" if local_dir == "." else local_dir
        if not (rpath / ".git").exists():
            raise SystemExit(f"Missing Git checkout: {rpath}")
        branch = git(rpath, "branch", "--show-current") or "detached"
        sha = compendium_sha if local_dir == "." else git(rpath, "rev-parse", "HEAD")
        files = git(rpath, "ls-tree", "-r", "--name-only", sha).splitlines()
        desc = git(rpath, "show", f"{sha}:DESCRIPTION") if "DESCRIPTION" in files else ""
        pkg = read_desc_field(desc, "Package")
        ver = read_desc_field(desc, "Version")
        repo_state[name] = {
            "github_repo": slug,
            "branch": branch,
            "head_sha": sha,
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

    snapshot.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=snapshot.parent) as temporary:
        staged = Path(temporary) / snapshot_date
        staged.mkdir()
        write_snapshot(staged, repo_state, edges)
        staged.rename(snapshot)
    print(f"Recorded {len(repo_state)} commits and {len(edges)} dependency links in {snapshot}")


def write_snapshot(snapshot: Path, repo_state: dict, edges: list):
    snapshot_date = snapshot.name
    csv_path = snapshot / "REPO_DEPS.csv"
    fieldnames = [
        "consumer", "dependency", "dep_type", "source",
        "pinned_version", "pinned_ref", "pinned_sha", "current_head_sha", "status",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(edges)

    # 5. Write REPO_DEPS.md
    md_lines = [
        f"# Compendium code snapshot · {snapshot_date}",
        "",
        "Generated automatically by `scripts/audit-repo-deps.py`.",
        "The dependency tables read the committed files at the recorded SHAs. The data table covers legacy StoreACSCyTOF paths. See [repos.lock](repos.lock) for full commit IDs.",
        "",
        "## 1. Recorded Git commits",
        "",
        "| Local directory | GitHub repo | Branch | Package | Version | HEAD SHA |",
        "|---|---|---|---|---|---|",
    ]
    for name, s in repo_state.items():
        md_lines.append(
            f"| `{name}` | `{s['github_repo']}` | `{s['branch']}` | `{s['package'] or '-'}` | `{s['version'] or '-'}` | `{s['head_sha'][:10]}` |"
        )

    md_lines += [
        "",
        "## 2. Pinned R package dependencies (`renv.lock`)",
        "",
        "| Consumer | Dependency | Lockfile | Pinned version | Pinned ref | Pinned SHA | Current HEAD | Status |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for e in edges:
        if e["dep_type"] != "R_package":
            continue
        md_lines.append(
            f"| `{e['consumer']}` | `{e['dependency']}` | `{e['source']}` | `{e['pinned_version']}` | `{e['pinned_ref']}` | `{e['pinned_sha'][:10]}` | `{e['current_head_sha'][:10]}` | `{e['status']}` |"
        )

    md_lines += [
        "",
        "## 3. Data artifact dependencies (`StoreACSCyTOF` via `_projr*.yml`)",
        "",
        "| Consumer | Upstream `StoreACSCyTOF` repo | Config | Pinned path / version |",
        "|---|---|---|---|",
    ]
    for e in edges:
        if e["dep_type"] != "StoreACSCyTOF_data":
            continue
        md_lines.append(
            f"| `{e['consumer']}` | `{e['dependency']}` | `{e['source']}` | `{e['pinned_ref']}` |"
        )

    md_path = snapshot / "REPO_DEPS.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # 6. Record full commit IDs, including the compendium itself.
    lock_path = snapshot / "repos.lock"
    lock_lines = [f"# Compendium code snapshot recorded on {snapshot_date} (local date)."]
    lock_lines.append("# Format: local_dir github_repo branch commit_sha")
    for name, s in repo_state.items():
        local_dir = "." if name == "CompACSCyTOFTCells" else name
        lock_lines.append(f"{local_dir} {s['github_repo']} {s['branch']} {s['head_sha']}")
    lock_path.write_text("\n".join(lock_lines) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
