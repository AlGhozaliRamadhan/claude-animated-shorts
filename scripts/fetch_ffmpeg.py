#!/usr/bin/env python3
"""Fetch a static FFmpeg + FFprobe build for HyperFrames, off the system PATH.

HyperFrames needs ffmpeg AND ffprobe on PATH to render. imageio-ffmpeg ships
only ffmpeg, so this downloads the gyan.dev release-essentials build and
extracts just the two executables into D:\\hyperframes-tools\\ffmpeg\\bin
(override with --dest). scripts/hyperframes_cli.py prepends that folder to
PATH for every CLI call; nothing is installed system-wide.

Usage:
    python scripts/fetch_ffmpeg.py
    python scripts/fetch_ffmpeg.py --dest D:\\hyperframes-tools --force
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
WANTED = ("ffmpeg.exe", "ffprobe.exe")


def default_dest() -> Path:
    if Path("D:/").exists():
        return Path("D:/hyperframes-tools")
    return Path(tempfile.gettempdir()) / "hyperframes-tools"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", default=None, help="tools root (default: D:\\hyperframes-tools)")
    parser.add_argument("--force", action="store_true", help="re-download even if present")
    args = parser.parse_args()

    dest = Path(args.dest) if args.dest else default_dest()
    bin_dir = dest / "ffmpeg" / "bin"
    if not args.force and all((bin_dir / name).is_file() for name in WANTED):
        print(f"already present: {bin_dir}")
        return 0

    bin_dir.mkdir(parents=True, exist_ok=True)
    zip_path = dest / "ffmpeg-essentials.zip"
    print(f"downloading {URL}")
    urllib.request.urlretrieve(URL, zip_path)  # noqa: S310 - fixed https URL
    print(f"extracting to {bin_dir}")
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.namelist():
            name = os.path.basename(member)
            if name in WANTED and member.endswith(f"/bin/{name}"):
                with archive.open(member) as src, open(bin_dir / name, "wb") as out:
                    shutil.copyfileobj(src, out)
    zip_path.unlink(missing_ok=True)

    missing = [name for name in WANTED if not (bin_dir / name).is_file()]
    if missing:
        print(f"FAILED: missing {missing} after extract", file=sys.stderr)
        return 1
    for name in WANTED:
        print(f"ok: {bin_dir / name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())