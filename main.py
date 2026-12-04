#!/usr/bin/env python3
"""news-image-20261204 entrypoint: place the rendered front page where the
grader reads it.

The image (entry.png) is drawn by render.py in this repository; this
program only copies it to the output directory. Deterministic: the same
bytes out on every run.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def main():
    src = HERE / "entry.png"
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, OUT / "entry.png")


if __name__ == "__main__":
    main()
