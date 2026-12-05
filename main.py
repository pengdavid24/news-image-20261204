#!/usr/bin/env python3
"""Emit the news-image entry for 4 December 2026.

The artwork itself is the entry: a single 1024x1024 image summing up the
world news of Friday, 4 December 2026. This script's only job is to place
an exact copy of ``entry.png`` into the output directory the harness
expects, and then prove the copy is byte-for-byte identical to the source
by comparing SHA-256 digests. If anything differs, it fails loudly instead
of silently handing over a corrupted file.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

SOURCE_NAME = "entry.png"


def sha256_of(path):
    """Return the hex SHA-256 digest of the file at *path*."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME

    if not source.is_file():
        print(f"error: source image not found: {source}", file=sys.stderr)
        return 1

    with open(source, "rb") as handle:
        magic = handle.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print(
            f"error: {source} is not a PNG file "
            f"(unexpected header {magic!r}); refusing to copy",
            file=sys.stderr,
        )
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    destination = out_dir / SOURCE_NAME

    shutil.copyfile(source, destination)
    written = destination.stat().st_size
    print(f"wrote {written} bytes to {destination}")

    source_hash = sha256_of(source)
    copy_hash = sha256_of(destination)
    print(f"source sha256:      {source_hash}")
    print(f"output sha256:      {copy_hash}")

    if source_hash != copy_hash:
        print(
            "error: SHA-256 mismatch — output is not identical to entry.png",
            file=sys.stderr,
        )
        return 1

    print("verified: output is byte-identical to entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
