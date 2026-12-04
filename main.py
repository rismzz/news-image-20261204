#!/usr/bin/env python3
"""Entrypoint for news-image-20261204: stage entry.png for the harness.

The front page is pre-rendered by render_frontpage.py from stories.json
(25 verified 4 Dec 2026 stories). This program only verifies the PNG
and copies it to the harness output directory. Stdlib only, no network.
"""
import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
MAX_BYTES = 1_048_576


def inspect(path):
    """Read the PNG header and return (width, height, size, sha256)."""
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", raw[16:24])
    return width, height, len(raw), hashlib.sha256(raw).hexdigest()


def stage(src, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(src, dest)
    return dest


def run():
    if not SRC.exists():
        print(f"missing {SRC}", file=sys.stderr)
        return 1
    width, height, size, digest = inspect(SRC)
    if (width, height) != (1024, 1024):
        print(f"bad size {width}x{height}, want 1024x1024", file=sys.stderr)
        return 1
    if size > MAX_BYTES:
        print(f"too big: {size} > {MAX_BYTES}", file=sys.stderr)
        return 1
    # Re-verify the staged copy byte-for-byte before reporting success.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest = stage(SRC, out_dir)
    _, _, staged_size, staged_digest = inspect(dest)
    if staged_digest != digest or staged_size != size:
        print("staged copy mismatch", file=sys.stderr)
        return 1
    print(f"staged {dest} ({width}x{height}, {size} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
