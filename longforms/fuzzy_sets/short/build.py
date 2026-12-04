"""Render the fuzzy sets short."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
COMMON = ROOT.parents[1] / "algebraic_numbers"
sys.path.insert(0, str(COMMON))
from chapter_01.build import main

if __name__ == "__main__":
    main(ROOT, "fuzzy_sets_short", (COMMON / "chapter_01" / "scene.py",))
