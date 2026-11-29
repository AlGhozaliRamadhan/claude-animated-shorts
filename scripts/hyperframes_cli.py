#!/usr/bin/env python3
"""Run the pinned HyperFrames CLI with cache and temp on a big drive.

HyperFrames keeps its headless browser, extracted source frames and render
segments under ~/.cache/hyperframes and the system temp by default. On this
machine the system drive is small, so this wrapper points everything at D:
before calling the CLI. It also calls node directly against the install in
engine-hyperframes/, because the Windows npx shim does not propagate exit
codes (LESSONS 1.2) and an unversioned npx fetch can silently change the
renderer between runs.

Environment defaults (already-set variables win):
    HYPERFRAMES_CACHE_DIR          D:\\hyperframes-cache
    HYPERFRAMES_EXTRACT_CACHE_DIR  D:\\hyperframes-extract-cache
    TEMP / TMP                     D:\\hyperframes-tmp
    HYPERFRAMES_NO_UPDATE_CHECK=1  pinned CLI, no background self-update
    HYPERFRAMES_NO_AUTO_INSTALL=1
    HYPERFRAMES_NO_TELEMETRY=1     this workspace holds private material
    HYPERFRAMES_AGENT=1            never prompt; fail with the missing flag

Usage (any HyperFrames command, arguments pass through unchanged):
    python scripts/hyperframes_cli.py doctor --json
    python scripts/hyperframes_cli.py lint projects/my-video/video
    python scripts/hyperframes_cli.py check projects/my-video/video --at 0.5,4,7.5 --snapshots
    python scripts/hyperframes_cli.py snapshot projects/my-video/video --at 1,4,7 --output projects/my-video/render/qa
    python scripts/hyperframes_cli.py render projects/my-video/video --output projects/my-video/render/final.mp4
    python scripts/hyperframes_cli.py preview projects/my-video/video

Relative paths resolve against the directory you run the command from.
To check for a newer CLI deliberately: set HYPERFRAMES_NO_UPDATE_CHECK=0 and
run `python scripts/hyperframes_cli.py update --check`.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HF_ENGINE = ROOT / "engine-hyperframes"


def big_drive_dir(name: str, env_var: str) -> Path:
    configured = os.environ.get(env_var)
    if configured:
        path = Path(configured)
    elif Path("D:/").exists():
        path = Path("D:/") / name
    else:
        path = Path(tempfile.gettempdir()) / name
    path.mkdir(parents=True, exist_ok=True)
    return path


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2

    node = shutil.which("node")
    cli = HF_ENGINE / "node_modules" / "hyperframes" / "dist" / "cli.js"
    if not node:
        print("node not found on PATH", file=sys.stderr)
        return 1
    if not cli.is_file():
        print(
            "HyperFrames CLI missing. Run: cd engine-hyperframes && npm install",
            file=sys.stderr,
        )
        return 1

    cache = big_drive_dir("hyperframes-cache", "HYPERFRAMES_CACHE_DIR")
    extract = big_drive_dir("hyperframes-extract-cache", "HYPERFRAMES_EXTRACT_CACHE_DIR")
    tmp = big_drive_dir("hyperframes-tmp", "HYPERFRAMES_TMP")

    environment = os.environ.copy()
    environment.setdefault("HYPERFRAMES_CACHE_DIR", str(cache))
    environment.setdefault("HYPERFRAMES_EXTRACT_CACHE_DIR", str(extract))
    # Windows always pre-sets TEMP/TMP to the small system drive; override them
    # unconditionally, exactly like scripts/render_remotion.py does.
    environment["TEMP"] = str(tmp)
    environment["TMP"] = str(tmp)
    environment.setdefault("HYPERFRAMES_NO_UPDATE_CHECK", "1")
    environment.setdefault("HYPERFRAMES_NO_AUTO_INSTALL", "1")
    environment.setdefault("HYPERFRAMES_NO_TELEMETRY", "1")
    environment.setdefault("HYPERFRAMES_AGENT", "1")

    # Static ffmpeg/ffprobe from scripts/fetch_ffmpeg.py, kept off the system
    # PATH. An explicit HYPERFRAMES_FFMPEG_DIR wins.
    configured_bin = os.environ.get("HYPERFRAMES_FFMPEG_DIR")
    if configured_bin:
        ffmpeg_bin = Path(configured_bin)
    else:
        from fetch_ffmpeg import default_dest

        ffmpeg_bin = default_dest() / "ffmpeg" / "bin"
    if (ffmpeg_bin / "ffmpeg.exe").is_file():
        environment["PATH"] = str(ffmpeg_bin) + os.pathsep + environment.get("PATH", "")

    command = [node, str(cli), *sys.argv[1:]]
    print(f"cache: {environment['HYPERFRAMES_CACHE_DIR']}")
    print(f"temp:  {environment['TEMP']}")
    print(" ".join(command))
    return subprocess.run(command, env=environment).returncode


if __name__ == "__main__":
    raise SystemExit(main())