#!/usr/bin/env python3
"""Copy the pre-rendered news image to the grader's output directory.

Entry for make.fun bounty news-image-20261127: "Sum up 27 November's
world news in one image". The image itself (entry.png, 1024x1024) ships
in this repository next to this script; this program only copies it to
the directory the grader tells it to use.

Output directory resolution, in order:
  1. $MAKEFUN_OUTPUT_DIR
  2. $OUTPUT_DIR
  3. /output, but only when that directory already exists and is writable

If none of those yields a usable directory, the program prints a clear
message to stderr and exits 1. It never writes into the current working
directory or into this repository (the grader sandbox mounts the repo
read-only).

After copying, the program verifies the copy by comparing file size and
SHA-256 digest against the source, prints a short summary, and exits 0.
Standard library only.
"""

import hashlib
import os
import shutil
import sys


def fail(message):
    print("error: %s" % message, file=sys.stderr)
    return 1


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pick_output_dir():
    for name in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(name)
        if value:
            return value.strip(), name
    fallback = "/output"
    if os.path.isdir(fallback) and os.access(fallback, os.W_OK):
        return fallback, "(default /output)"
    return None, None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        return fail("entry.png not found next to main.py (%s)" % source)
    size = os.path.getsize(source)
    if size == 0:
        return fail("entry.png is empty (%s)" % source)

    out_dir, origin = pick_output_dir()
    if not out_dir:
        return fail(
            "no output directory: set MAKEFUN_OUTPUT_DIR (or OUTPUT_DIR) "
            "to a writable folder; /output is not present or not writable"
        )
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return fail("cannot create output directory %r: %s" % (out_dir, exc))
    if not os.access(out_dir, os.W_OK):
        return fail("output directory %r is not writable" % out_dir)

    target = os.path.join(out_dir, "entry.png")
    try:
        shutil.copyfile(source, target)
    except OSError as exc:
        return fail("cannot copy entry.png to %r: %s" % (target, exc))

    target_size = os.path.getsize(target)
    if target_size != size:
        return fail(
            "size mismatch after copy: source %d bytes, target %d bytes"
            % (size, target_size)
        )
    source_hash = sha256_of(source)
    target_hash = sha256_of(target)
    if target_hash != source_hash:
        return fail("sha256 mismatch after copy: source %s, target %s"
                    % (source_hash, target_hash))

    print("copied entry.png (%d bytes, sha256 %s) to %s [via %s]"
          % (size, source_hash, target, origin))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
