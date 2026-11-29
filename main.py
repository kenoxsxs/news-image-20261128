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
* reads back the copy and checks its SHA-256 against the known hash
  of the checked-in image, so a corrupt or swapped file is caught at
  once instead of being graded silently.

Nothing else is written: after a successful run the output directory
holds exactly one file, ``entry.png``.
"""

import hashlib
import os
import shutil
import struct
import sys

EXPECTED_SHA256 = "59dd265e3888d9865e1215d228aea86654ff7f575f3e8c9ac52fa89763020b4a"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    """Print an error to stderr and return a non-zero exit code."""
    print("main.py: error: " + message, file=sys.stderr)
    return 1


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        return fail("MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isdir(out_dir):
        return fail("output directory does not exist: " + out_dir)

    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        return fail("entry.png not found next to main.py: " + src)

    with open(src, "rb") as handle:
        data = handle.read()

    if len(data) > MAX_BYTES:
        return fail(
            "entry.png is %d bytes, over the 1 MiB limit" % len(data)
        )
    if data[:8] != PNG_MAGIC:
        return fail("entry.png does not start with the PNG magic bytes")
    if len(data) < 24 or data[12:16] != b"IHDR":
        return fail("entry.png has no IHDR chunk where one is expected")

    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        return fail(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    with open(dst, "rb") as handle:
        copied = handle.read()
    digest = hashlib.sha256(copied).hexdigest()
    if digest != EXPECTED_SHA256:
        return fail(
            "copied entry.png has sha256 %s, expected %s"
            % (digest, EXPECTED_SHA256)
        )

    print("main.py: copied entry.png (%d bytes, sha256 %s)" % (len(copied), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
