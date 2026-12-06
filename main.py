#!/usr/bin/env python3
"""Entry program for the make.fun bounty
"Sum up 6 December's world news in one image".

The artwork (entry.png, 1024x1024, drawn locally with Pillow) sits next to
this file. This program only uses the Python standard library: it reads the
bundled image, checks that it is a valid PNG of the required size, and
writes the exact same bytes to /output/entry.png. No network access, no
randomness, no timestamps in the output, so repeated runs are byte-identical.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
TARGET_DIR = "/output"
TARGET = os.path.join(TARGET_DIR, "entry.png")
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_source():
    with open(SOURCE, "rb") as handle:
        return handle.read()


def check_png(data):
    if len(data) > MAX_BYTES:
        raise SystemExit("entry.png is larger than 1 MiB: %d bytes" % len(data))
    if not data.startswith(PNG_MAGIC):
        raise SystemExit("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise SystemExit("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit("entry.png must be 1024x1024, got %dx%d" % (width, height))


def main():
    data = read_source()
    check_png(data)
    os.makedirs(TARGET_DIR, exist_ok=True)
    with open(TARGET, "wb") as handle:
        handle.write(data)
    # Read the file back and confirm the bytes on disk match the source
    # exactly; a silent short write must never pass as success.
    with open(TARGET, "rb") as handle:
        written = handle.read()
    if written != data:
        raise SystemExit("verification failed: /output/entry.png differs from entry.png")
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (TARGET, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
