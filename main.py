#!/usr/bin/env python3
"""Entrypoint for the 4 December 2026 news-image entry.

render.py has already drawn the day's front page into entry.png beside
this file. This script's only job is to hand that image to the grader:
it copies entry.png into the output directory. The copy is exact, so
every run produces identical bytes.
"""

import os
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
TARGET = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
NAME = "entry.png"


def main() -> None:
    TARGET.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BASE / NAME, TARGET / NAME)


if __name__ == "__main__":
    main()
