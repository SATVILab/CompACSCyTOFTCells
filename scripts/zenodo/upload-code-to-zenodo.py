#!/usr/bin/env python3
"""Package CompACSCyTOFTCells + all 16 repos in repos.list into:
  1. A single self-contained CompACSCyTOFTCells-code.zip (exact CompACSCyTOFTCells/<local-dir>/ layout)
  2. Individual <repo>-<branch>.zip archives for each of the 17 repositories
  3. REPOS_MANIFEST.csv (GitHub URL, branch, exact commit SHA, commit date)
and upload to Zenodo draft 18402521 (with optional --containers-only / --include-containers).

Uses `git archive` for every repository and skips any file whose remote MD5 already matches.
"""

import argparse
import csv
import hashlib
import io
import os
import subprocess
import zipfile
from pathlib import Path
from urllib.parse import quote

import requests

DEPOSIT_ID = 18402521
DEPOSIT_URL = f"https://zenodo.org/api/deposit/depositions/{DEPOSIT_ID}"
EXPECTED_TITLE = "ACS CyTOF T Cells"
BUNDLE_NAME = "CompACSCyTOFTCells-code.zip"
MANIFEST_NAME = "REPOS_MANIFEST.csv"

# Stale individual CyTOF code zips in draft 18402521 superseded by BUNDLE_NAME.
# Keeps DataTidyACSRISK6-main.zip, DataTidyACSRNASeq-main.zip, and DataTidyACSSoma-main.zip intact.
STALE_ZIPS = {
    "CompACSCyTOFTCells-main.zip",
    "DataTidyACSClinical-main.zip",
    "DataTidyACSCyTOFPreprocess-main.zip",
    "DataTidyACSCyTOFFAUST-primary.zip",
    "DataTidyACSCyTOFFAUST-flowsom.zip",
    "DataTidyACSCyTOFCytokinesTCells-primary.zip",
    "DataTidyACSCyTOFCytokinesTCells-flowsom.zip",
}


def git(repo_dir: Path, *args) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo_dir), *args])


def parse_repos_list(repos_list_path: Path):
    """Return list of (local_dir, github_slug, expected_branch)."""
    entries = []
    for raw in repos_list_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        spec = parts[0]
        if "@" in spec:
            repo_slug, branch = spec.split("@", 1)
        else:
            repo_slug, branch = spec, None
        local_dir = parts[1] if len(parts) > 1 else repo_slug.split("/")[-1]
        entries.append((local_dir, repo_slug, branch))
    return entries


def check_clean(repo_dir: Path) -> bool:
    out = git(repo_dir, "status", "--porcelain", "--untracked-files=no").decode().strip()
    return out == ""


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_archives(comp_root: Path, stage_dir: Path, allow_dirty: bool, individual: bool = True):
    stage_dir.mkdir(parents=True, exist_ok=True)
    repos = [(".", "SATVILab/CompACSCyTOFTCells", None)] + parse_repos_list(comp_root / "repos.list")

    dirty = []
    manifest_rows = []
    repo_meta = []
    for local_dir, repo_slug, _ in repos:
        rpath = comp_root if local_dir == "." else comp_root / local_dir
        if not (rpath / ".git").exists():
            raise RuntimeError(f"Missing git checkout: {rpath}")
        if not check_clean(rpath):
            dirty.append(local_dir)
        branch = git(rpath, "branch", "--show-current").decode().strip()
        sha = git(rpath, "rev-parse", "HEAD").decode().strip()
        date = git(rpath, "show", "-s", "--format=%cI", "HEAD").decode().strip()
        repo_name = repo_slug.split("/")[-1]
        indiv_zip_name = f"{repo_name}-{branch}.zip"
        manifest_rows.append({
            "local_dir": "CompACSCyTOFTCells" if local_dir == "." else f"CompACSCyTOFTCells/{local_dir}",
            "github_repo": f"https://github.com/{repo_slug}",
            "branch": branch,
            "commit_sha": sha,
            "commit_date": date,
            "individual_zip": indiv_zip_name if individual else "",
        })
        repo_meta.append((local_dir, rpath, repo_name, branch, indiv_zip_name))

    if dirty and not allow_dirty:
        raise RuntimeError(
            "Uncommitted tracked changes in: " + ", ".join(dirty) +
            "\nCommit your changes first, or pass --allow-dirty to archive current HEAD anyway."
        )

    manifest_path = stage_dir / MANIFEST_NAME
    with manifest_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=["local_dir", "github_repo", "branch", "commit_sha", "commit_date", "individual_zip"],
        )
        w.writeheader()
        w.writerows(manifest_rows)

    bundle_path = stage_dir / BUNDLE_NAME
    tmp_bundle = stage_dir / f".{BUNDLE_NAME}.part"
    indiv_paths = []
    print(f"Building {BUNDLE_NAME}" + (" + 17 individual repo ZIPs" if individual else "") + " ...", flush=True)

    with zipfile.ZipFile(tmp_bundle, "w", compression=zipfile.ZIP_DEFLATED, allowZip64=True) as out_zf:
        out_zf.write(manifest_path, arcname=f"CompACSCyTOFTCells/{MANIFEST_NAME}")

        for local_dir, rpath, repo_name, branch, indiv_zip_name in repo_meta:
            prefix = "CompACSCyTOFTCells/" if local_dir == "." else f"CompACSCyTOFTCells/{local_dir}/"
            raw_zip = git(rpath, "archive", "--format=zip", f"--prefix={prefix}", "HEAD")
            with zipfile.ZipFile(io.BytesIO(raw_zip), "r") as sub_zf:
                count = 0
                for info in sub_zf.infolist():
                    if info.is_dir():
                        continue
                    out_zf.writestr(info, sub_zf.read(info.filename))
                    count += 1

            if individual:
                indiv_path = stage_dir / indiv_zip_name
                tmp_indiv = stage_dir / f".{indiv_zip_name}.part"
                indiv_prefix = f"{repo_name}-{branch}/"
                raw_indiv = git(rpath, "archive", "--format=zip", f"--prefix={indiv_prefix}", "HEAD")
                tmp_indiv.write_bytes(raw_indiv)
                tmp_indiv.replace(indiv_path)
                indiv_paths.append(indiv_path)

            print(f"  Packed {prefix} ({count} tracked files)" + (f" -> {indiv_zip_name}" if individual else ""), flush=True)

    tmp_bundle.replace(bundle_path)
    print(f"Built {BUNDLE_NAME}: {bundle_path.stat().st_size / 1e6:.2f} MB | md5={file_md5(bundle_path)}", flush=True)
    return [bundle_path, manifest_path] + indiv_paths


def upload_file(session, bucket_url: str, path: Path, existing_files: dict):
    md5_local = file_md5(path)
    size_local = path.stat().st_size
    existing = existing_files.get(path.name)
    if existing:
        remote_md5 = (existing.get("checksum") or "").lower().removeprefix("md5:")
        if remote_md5 == md5_local and existing.get("filesize") == size_local:
            print(f"Skip {path.name} (remote MD5 matched: {md5_local}).", flush=True)
            return
    url = f"{bucket_url}/{quote(path.name, safe='')}"
    headers = {"Content-Type": "application/octet-stream", "Content-Length": str(size_local)}
    print(f"Uploading {path.name} ({size_local / 1e6:.2f} MB) ...", flush=True)
    with path.open("rb") as fh:
        r = session.put(url, data=fh, headers=headers, timeout=(180, 1200))
    r.raise_for_status()
    data = r.json()
    remote_md5 = (data.get("checksum") or "").lower().removeprefix("md5:")
    if remote_md5 != md5_local or data.get("size") != size_local:
        raise RuntimeError(f"Checksum/size mismatch for {path.name}: local={md5_local}, remote={remote_md5}")
    print(f"Verified {path.name} (md5={md5_local})", flush=True)


def main():
    comp_root = Path(__file__).resolve().parents[2]
    user = os.environ.get("USER", "01463748")
    default_containers = [
        Path(f"/scratch/{user}/.cache/apptainer/compacscytoftcells.sif"),
    ]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage-dir", type=Path, default=comp_root / "_tmp" / "zenodo-code")
    parser.add_argument("--allow-dirty", action="store_true", help="Archive HEAD even if repos have uncommitted edits")
    parser.add_argument("--include-individual", action="store_true", help="Also upload 17 individual <repo>-<branch>.zip files")
    parser.add_argument("--remove-stale-zips", action="store_true", help="Delete superseded per-repo CyTOF zips from draft")
    parser.add_argument("--check-only", action="store_true", help="Build archives and check Zenodo draft without uploading")
    parser.add_argument("--include-containers", action="store_true", help="Also upload Apptainer SIF container images")
    parser.add_argument("--containers-only", action="store_true", help="Upload only the Apptainer SIF container images (skip code archives)")
    parser.add_argument("--containers", type=Path, nargs="+", default=default_containers, help="Override SIF container paths")
    args = parser.parse_args()

    token = os.environ.get("ZENODO_TOKEN", "").strip()
    if not token:
        parser.exit(1, "Error: ZENODO_TOKEN is not set.\n")

    code_paths = []
    if not args.containers_only:
        code_paths = build_archives(
            comp_root,
            args.stage_dir,
            allow_dirty=args.allow_dirty,
            individual=args.include_individual,
        )

    container_paths = []
    if args.include_containers or args.containers_only:
        for cp in args.containers:
            if not cp.is_file():
                parser.exit(1, f"Error: container image not found: {cp}\n")
            container_paths.append(cp)
            print(f"Container queued: {cp.name} ({cp.stat().st_size / 1e9:.2f} GB)", flush=True)

    with requests.Session() as session:
        session.headers["Authorization"] = f"Bearer {token}"
        session.headers["Accept"] = "application/json"
        draft = session.get(DEPOSIT_URL, timeout=30)
        draft.raise_for_status()
        d = draft.json()
        if d.get("submitted") is not False or (d.get("metadata") or {}).get("title") != EXPECTED_TITLE:
            raise RuntimeError(f"Deposition {DEPOSIT_ID} is not the expected unpublished draft.")
        bucket_url = d["links"]["bucket"].rstrip("/")
        files_in_draft = {f["filename"]: f for f in d.get("files", [])}
        stale_present = sorted(STALE_ZIPS & set(files_in_draft))
        print(f"Draft {DEPOSIT_ID} OK ({len(files_in_draft)} existing files; {len(stale_present)} stale CyTOF code zips).", flush=True)

        if args.check_only:
            print("Check-only mode complete; no changes made on Zenodo.", flush=True)
            return

        for path in code_paths + container_paths:
            upload_file(session, bucket_url, path, files_in_draft)

        if args.remove_stale_zips and stale_present:
            for fname in stale_present:
                fid = files_in_draft[fname]["id"]
                print(f"Deleting stale zip {fname} (id={fid}) ...", flush=True)
                del_r = session.delete(f"{DEPOSIT_URL}/files/{fid}", timeout=30)
                del_r.raise_for_status()
            print(f"Deleted {len(stale_present)} stale zip(s).", flush=True)

    print(f"Done. Deposition {DEPOSIT_ID} remains unpublished.", flush=True)


if __name__ == "__main__":
    main()
