"""Entry point for the news-image-20261126 bounty (account b183).

This program is deliberately tiny and uses only the Python standard
library, because the grader runs it with no third-party packages
installed: importing Pillow or NumPy here would fail the run.

All of the drawing work happens at build time in gen.py, which renders
the finished newspaper front page into entry.png and commits that file
into this repository. At grade time this program only has to place a
copy of that image at the path the grader reads.

The destination is taken from the MAKEFUN_OUTPUT_DIR environment
variable when it is set, and defaults to a local "out" directory so
the same command also works for a quick local check:

    MAKEFUN_OUTPUT_DIR=out python3 main.py

The copy is byte-for-byte: no re-encoding, no resize, no metadata
changes. The grader runs this program twice and requires both runs to
produce identical bytes, so a plain file copy is the safest possible
implementation. Nothing is read from the network and nothing outside
this repository is touched. The build-time renderer (gen.py) is
deterministic, so the shipped entry.png is itself byte-stable across
renders, and this copy preserves those exact bytes.

Layout of the repository:

    entry.png   the rendered front page (1024 x 1024, under 1 MiB)
    gen.py      the build-time renderer (Pillow, run by the builder)
    main.py     this file: copies entry.png to the output directory
    README.md   what the image shows, with live make.fun badges
    LICENSE     MIT licence for the repository

If entry.png is missing next to this file, the program fails loudly
with a clear message instead of writing a partial or empty output,
because a silent failure would be far worse than a loud one.
"""

import os
import shutil
import sys


# Name of the rendered image shipped in this repository.
ENTRY_NAME = "entry.png"

# Fallback output directory used when MAKEFUN_OUTPUT_DIR is unset.
DEFAULT_OUTPUT_DIR = "out"


def repository_dir():
    """Return the directory that holds this file (the repo root)."""
    return os.path.dirname(os.path.abspath(__file__))


def output_path():
    """Return the full destination path for the copied image.

    The grader sets MAKEFUN_OUTPUT_DIR to a writable directory; the
    default keeps local runs working without any extra setup.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)
    return os.path.join(out_dir, ENTRY_NAME)


def main():
    """Copy entry.png from the repository into the output directory."""
    source = os.path.join(repository_dir(), ENTRY_NAME)
    if not os.path.isfile(source):
        print("error: %s not found next to main.py" % ENTRY_NAME,
              file=sys.stderr)
        return 1
    destination = output_path()
    parent = os.path.dirname(destination)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(source, destination)
    size = os.path.getsize(destination)
    if size != os.path.getsize(source):
        print("error: copied size %d != source size %d"
              % (size, os.path.getsize(source)), file=sys.stderr)
        return 1
    print("wrote %s (%d bytes)" % (destination, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
