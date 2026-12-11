#!/usr/bin/env python3
"""Review and upload private compendium notes and artefacts."""

import argparse
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

from snapshot import COMP_ROOT, EVIDENCE_ROOT

EVIDENCE_DIRS = (Path(".comp/notes"), Path(".comp/artefacts"))
BUCKET_OWNER, BUCKET_NAME, BUCKET_PREFIX = EVIDENCE_ROOT.removeprefix("hf://buckets/").split("/", 2)
BUCKET_ID = f"{BUCKET_OWNER}/{BUCKET_NAME}"


def run_in_container() -> int:
    runner = shutil.which("apptainer-run")
    if runner is None or os.environ.get("COMPENDIUM_HF_CONTAINER"):
        raise ValueError("Install a bucket-capable huggingface_hub client to upload evidence.")
    apptainer = [runner, "-q", "-f", "compacscytoftcells", "--"]
    scratch = COMP_ROOT / "_tmp"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hf-evidence-", dir=scratch) as temporary:
        subprocess.run(
            apptainer + ["python3", "-m", "pip", "install", "--quiet",
                         "--disable-pip-version-check", "--no-cache-dir",
                         "--target", temporary, "huggingface_hub==2.6.0"],
            check=True,
        )
        return subprocess.run(
            apptainer + ["env", f"PYTHONPATH={temporary}", "COMPENDIUM_HF_CONTAINER=1",
                         "python3", str(Path(__file__).resolve())],
        ).returncode


def file_state(path: Path):
    info = path.lstat()
    if path.resolve() != path or not stat.S_ISREG(info.st_mode):
        raise ValueError(f"Expected a regular evidence file at {path}")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def upload(api, directories):
    account = api.whoami()
    if account.get("name") != BUCKET_OWNER:
        raise ValueError(f"Evidence uploads require the Hugging Face account {BUCKET_OWNER}.")
    if account.get("auth", {}).get("accessToken", {}).get("role") != "write":
        raise ValueError("Could not confirm write access with the active Hugging Face token.")
    if api.bucket_info(BUCKET_ID).private is not True:
        raise ValueError(f"The destination bucket {BUCKET_ID} must be private.")

    uploads = []
    with tempfile.TemporaryDirectory(prefix="compendium-upload-plan-") as temporary:
        plan_file = str(Path(temporary) / "plan.jsonl")
        for directory in directories:
            source = COMP_ROOT / directory
            plan = api.sync_bucket(str(source), f"{EVIDENCE_ROOT}/{directory.as_posix()}",
                                   plan=plan_file, quiet=True)
            for operation in plan.operations:
                if operation.action != "upload":
                    continue
                relative = Path(operation.path)
                if relative.is_absolute() or ".." in relative.parts:
                    raise ValueError(f"Invalid evidence path in upload plan: {operation.path!r}")
                local = source / relative
                state = file_state(local)
                remote = f"{BUCKET_PREFIX}/{directory.as_posix()}/{relative.as_posix()}"
                uploads.append((local, remote, state))

    if not uploads:
        print("The private bucket is up to date for the local evidence files.")
        return

    total = sum(state[2] for _, _, state in uploads)
    count = len(uploads)
    files = "file" if count == 1 else "files"
    print(f"Evidence upload to {BUCKET_ID} ({count} {files}, {total:,} bytes total).")
    for local, _, state in uploads:
        print(f"  {state[2]:>15,} bytes  {str(local.relative_to(COMP_ROOT))!r}")
    try:
        answer = input("Upload these notes and artefacts? [y/N] ")
    except (EOFError, KeyboardInterrupt):
        answer = ""
    if answer.strip().lower() not in {"y", "yes"}:
        print("\nUpload skipped.")
        return

    for local, _, planned in uploads:
        if file_state(local) != planned:
            raise ValueError(f"Evidence changed after review. Run the uploader again for {local}.")
    api.batch_bucket_files(BUCKET_ID, add=[(local, remote) for local, remote, _ in uploads])
    print(f"Uploaded {count} {files} to {EVIDENCE_ROOT}.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        directories = []
        for directory in EVIDENCE_DIRS:
            source = COMP_ROOT / directory
            if source.resolve() != source:
                raise ValueError(f"Evidence directory must be local to the compendium: {directory}")
            if source.is_dir() and any(files for _, _, files in os.walk(source)):
                directories.append(directory)
        if not directories:
            print("No local notes or artefacts to upload.")
            return 0
        if not sys.stdin.isatty():
            raise ValueError("Run the uploader in a terminal to review and confirm the upload.")

        try:
            from huggingface_hub import HfApi, get_token
            from huggingface_hub.errors import HfHubHTTPError
        except ImportError:
            return run_in_container()
        if not all(hasattr(HfApi, method) for method in ("sync_bucket", "bucket_info", "batch_bucket_files")):
            return run_in_container()

        token = get_token()
        if not token:
            raise ValueError("Sign in to Hugging Face to upload evidence.")
        try:
            upload(HfApi(endpoint="https://huggingface.co", token=token), directories)
        except HfHubHTTPError as error:
            raise ValueError(f"Hugging Face request failed: {error}") from None
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Evidence upload failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
