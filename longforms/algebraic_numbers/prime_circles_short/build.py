"""Render and assemble the prime circles short."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from chapter_01.build import main

if __name__ == "__main__":
    main(ROOT, "prime_circles_short", (ROOT.parent / "chapter_01" / "scene.py",))
