#!/usr/bin/env python3
"""Deliver the 4 December 2026 news image to the output folder.

The picture ships beside this script as entry.png. Running the script
copies those bytes into the directory named by the MAKEFUN_OUTPUT_DIR
environment variable (falling back to /output) and then proves the copy
is intact by comparing SHA-256 digests of source and copy.
"""

import hashlib
import os
import sys
from pathlib import Path

PICTURE_NAME = "entry.png"
FALLBACK_OUTPUT = "/output"


def sha256_hex(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            hasher.update(block)
    return hasher.hexdigest()


def main():
    script_dir = Path(__file__).resolve().parent
    source = script_dir / PICTURE_NAME
    if not source.is_file():
        print(f"cannot find {source}", file=sys.stderr)
        return 1

    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    output_dir = Path(configured or FALLBACK_OUTPUT)
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / PICTURE_NAME

    payload = source.read_bytes()
    target.write_bytes(payload)
    print(f"wrote {len(payload)} bytes to {target}")

    source_digest = sha256_hex(source)
    if source_digest != sha256_hex(target):
        print("SHA-256 mismatch: copy differs from source", file=sys.stderr)
        return 1
    print(f"SHA-256 verified, copy is byte-identical ({source_digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
