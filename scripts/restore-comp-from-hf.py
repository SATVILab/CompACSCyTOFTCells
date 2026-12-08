#!/usr/bin/env python3
"""Restore a completed CompACSCyTOFTCells backup into a new directory."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


PART = re.compile(r"([A-Za-z0-9_.-]+)\.tar\.gz\.part-([0-9]{4})")
SHA256 = re.compile(r"[0-9a-f]{64}")


def bucket_client(stage):
    override = os.environ.get("HF_CLI")
    if override:
        return [override]
    hf = shutil.which("hf")
    if hf and subprocess.run(
        [hf, "buckets", "--help"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    ).returncode == 0:
        return [hf]
    apptainer = shutil.which("apptainer-run")
    if apptainer is None:
        raise ValueError("Install a bucket-capable Hugging Face CLI or set HF_CLI.")
    runner = [apptainer, "-f", "compacscytoftcells"]
    library = stage / "client"
    subprocess.run(
        runner + [
            "python3", "-m", "pip", "install", "--quiet",
            "--disable-pip-version-check", "--no-cache-dir",
            "--target", str(library), "huggingface_hub==2.6.0",
        ],
        check=True,
    )
    return runner + [
        "env", f"PYTHONPATH={library}", "python3", "-c",
        "from huggingface_hub.cli.hf import main; main()",
    ]


def download(client, remote, destination):
    env = dict(os.environ, HF_XET_CHUNK_CACHE_SIZE_BYTES="0")
    subprocess.run(client + ["buckets", "cp", remote, str(destination)], env=env, check=True)


def inventory(client, remote, stage):
    marker_path = stage / "COMPLETE"
    sums_path = stage / "SHA256SUMS"
    download(client, f"{remote}/COMPLETE", marker_path)
    download(client, f"{remote}/SHA256SUMS", sums_path)
    marker = dict(line.split("=", 1) for line in marker_path.read_text().splitlines())
    if marker.get("snapshot") != remote.rsplit("/", 1)[-1]:
        raise ValueError("COMPLETE does not identify the requested snapshot.")

    archives = {}
    count = 0
    for line in sums_path.read_text().splitlines():
        checksum, filename = line.split(None, 1)
        match = PART.fullmatch(filename)
        if not SHA256.fullmatch(checksum) or match is None:
            raise ValueError("Invalid checksum or part filename in SHA256SUMS.")
        archive, index = match.groups()
        parts = archives.setdefault(archive, [])
        if int(index) != len(parts):
            raise ValueError(f"Missing, repeated, or out-of-order part for {archive}.")
        parts.append((filename, checksum))
        count += 1
    if (
        "__workspace__" not in archives
        or count != int(marker["parts"])
        or len(archives) != int(marker["archives"])
    ):
        raise ValueError("SHA256SUMS does not match the completed snapshot's inventory.")
    return archives


def restore_archive(client, remote, parts, destination, stage):
    with subprocess.Popen(
        ["tar", "-xzpf", "-", "--no-same-owner", "-C", str(destination)],
        stdin=subprocess.PIPE,
    ) as tar:
        try:
            with tar.stdin:
                for filename, expected in parts:
                    part = stage / filename
                    download(client, f"{remote}/{filename}", part)
                    with part.open("rb") as stream:
                        checksum = hashlib.sha256()
                        for block in iter(lambda: stream.read(1024 * 1024), b""):
                            checksum.update(block)
                        if checksum.hexdigest() != expected:
                            raise ValueError(f"Checksum mismatch for {filename}.")
                        stream.seek(0)
                        shutil.copyfileobj(stream, tar.stdin, length=1024 * 1024)
                    part.unlink()
        except BaseException:
            tar.terminate()
            raise
        if tar.wait():
            raise ValueError("tar could not extract the archive.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", help="hf://buckets/… URI or Hugging Face snapshot URL")
    parser.add_argument("destination", type=Path, help="new directory to create")
    parser.add_argument(
        "archives",
        nargs="*",
        help="repository names or __workspace__; omit to restore everything",
    )
    args = parser.parse_args()
    remote = args.snapshot.rstrip("/")
    web_prefix = "https://huggingface.co/buckets/"
    if remote.startswith(web_prefix):
        remote = "hf://buckets/" + remote.removeprefix(web_prefix)
    if not re.fullmatch(
        r"hf://buckets/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/CompACSCyTOFTCells/[A-Za-z0-9_.-]+",
        remote,
    ):
        parser.error("Specify the full backup snapshot path, including its snapshot ID.")
    target = args.destination.absolute()
    if target.exists() or target.is_symlink():
        parser.error("Destination already exists. Choose a new directory.")
    if not target.parent.is_dir():
        parser.error("The destination's parent directory must already exist.")

    try:
        with tempfile.TemporaryDirectory(prefix=".comp-restore-", dir=target.parent) as temp:
            stage = Path(temp)
            client = bucket_client(stage)
            archives = inventory(client, remote, stage)
            chosen = list(dict.fromkeys(args.archives)) or list(archives)
            missing = set(chosen) - archives.keys()
            if missing:
                raise ValueError("Archives absent from the snapshot: " + ", ".join(sorted(missing)))
            restored = stage / "restored"
            restored.mkdir()
            for archive in chosen:
                print(f"Restoring {archive}", flush=True)
                restore_archive(client, remote, archives[archive], restored, stage)
            if target.exists() or target.is_symlink():
                raise ValueError("Destination was created during the restore.")
            restored.rename(target)
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Restore failed: {error}\n")
    print(f"Restored {target}")


if __name__ == "__main__":
    main()
