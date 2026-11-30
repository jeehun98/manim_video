"""Build the radical operation short with the shared chapter renderer."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from chapter_01.build import main

if __name__ == "__main__":
    main(ROOT, "algebraic_numbers_radical_short", (ROOT.parent / "chapter_01" / "scene.py",))
