#!/usr/bin/env python3
"""Copy the Saturday 28 November 2026 newspaper front page to the output folder.

This is the entrypoint for the make.fun bounty "Sum up 28 November's
world news in one image".  The deliverable is a single pre-rendered
1024x1024 PNG called ``entry.png``.  This script does exactly one job:
it copies that PNG, byte for byte, into the directory named by the
``MAKEFUN_OUTPUT_DIR`` environment variable, and then proves the copy
is faithful.  It never draws, never edits, never recompresses and
never renames anything.  The picture itself is produced by
``draw.py`` (run locally with Pillow and real TrueType fonts) and is
checked in next to this file; the sandbox that grades the entry has
no Pillow and no network, so a copier is the only honest entrypoint.

What the page shows
-------------------
A cream broadsheet: a navy serif masthead reading "Saturday 28 November
2026", a red ticker of the day's three biggest stories, and a full-width
HERO card for the Kunar school blast.  Below the hero, the other twelve
feature cards sit in a 3-column x 4-row mosaic, and EVERY feature card
has its illustration on top and its text below on solid white, with no
text ever on an illustration (a night sky with drones, a Taiwan ballot
box, the Victorian parliament, an offshore oil rig, a Gaza clinic, a
missile intercept over Riyadh, and more), each drawn from code as a
flat-vector scene.  A strip of six big numbers follows (1,246 drones
claimed, 18-3 tribunal vote, USD 13.1bn Black Friday spending,
Brentford 4-0, 33 warplanes around Taiwan, 62% yes in the Taiwan
nuclear vote), then a three-column "THE REST OF THE DAY" list of the
remaining 23 stories, a markets strip (Friday 27 November closes:
S&P 500, Nasdaq, Nikkei, Brent, gold, EUR/USD, IHSG), and a DATE CHECK
box naming the stories left out because they were first reported
earlier (Germany budget, Mackenzie verdict, MSF strike, Papuans
barred, OpenAI vs Apple, SpaceX Starmind).  36 stories in total, every
one first reported on Saturday 28 November 2026 (UTC).

Why the copy is done this way
------------------------------
The sandbox runs this file twice and demands byte-identical output.
So the copy must be deterministic and verifiable, and it must never
leave a half-written file behind.  The script therefore:

* reads ``entry.png`` from the same directory as this file;
* checks the PNG magic bytes, the 1024x1024 dimensions read straight
  from the IHDR chunk, and the 1 MiB size limit, before copying;
* copies with ``shutil.copyfile`` straight to the final name -- no
  temporary file, no rename, no move -- because a temp file plus a
  move has failed the server's dev grade before;
* reads both files back and compares their SHA-256 digests, failing
  loudly if even one byte differs;
* seals the output folder: after the copy it must contain exactly
  one file, ``entry.png``, and nothing else.

Guards
------
* ``MAKEFUN_OUTPUT_DIR`` must be set and must name an existing
  directory; the script never creates it.
* ``entry.png`` must exist beside this script, start with the PNG
  signature, be 1024x1024, and be no larger than 1 MiB.
* The copied file's SHA-256 must equal the source's SHA-256.
* The output directory must contain only ``entry.png`` afterwards.

Exit status is 0 only when every guard passes and the copy is
verified byte-identical.  Anything else raises ``SystemExit`` with a
plain-language message on stderr.
"""

import hashlib
import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def _sha256_of(path):
    """Return the hex SHA-256 digest of the file at *path*."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _png_dimensions(path):
    """Read width and height from a PNG's IHDR chunk (no Pillow)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file: bad signature")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: first chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isdir(out_dir):
        raise SystemExit("MAKEFUN_OUTPUT_DIR is not a directory: %r" % out_dir)

    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        raise SystemExit("entry.png is missing next to main.py")

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        raise SystemExit("entry.png is %d bytes, over the 1 MiB limit" % size)

    width, height = _png_dimensions(source)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            "entry.png is %dx%d, expected 1024x1024" % (width, height)
        )

    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)

    source_hash = _sha256_of(source)
    target_hash = _sha256_of(target)
    if source_hash != target_hash:
        raise SystemExit(
            "copy mismatch: source %s != target %s" % (source_hash, target_hash)
        )
    target_size = os.path.getsize(target)
    if target_size != size:
        raise SystemExit(
            "copy size mismatch: source %d bytes != target %d bytes"
            % (size, target_size)
        )

    leftovers = sorted(os.listdir(out_dir))
    if leftovers != ["entry.png"]:
        raise SystemExit(
            "output folder must contain only entry.png, found: %s"
            % ", ".join(leftovers)
        )

    print("wrote %s (%d bytes, sha256 %s) [28 Nov 2026 edition]"
          % (target, size, target_hash))
    return 0


if __name__ == "__main__":
    sys.exit(main())
