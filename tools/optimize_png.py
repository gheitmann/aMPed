"""Shrinks every aMPed PNG with pngquant (lossy palette, dithered).

Quality window 88-100 keeps gradients usable; files that would grow are skipped.
Run after the ESRGAN passes, before building the package.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
PNGQUANT = os.path.join(ROOT, "_incoming", "pngquant", "pngquant", "pngquant.exe")
MIN_SIZE = 4096
QUALITY = sys.argv[1] if len(sys.argv) > 1 else "88-100"


def main() -> None:
    total_before = total_after = 0
    changed = skipped = 0
    for base in (os.path.join(SKIN, "Media"), os.path.join(SKIN, "Themes")):
        for dirpath, _, files in os.walk(base):
            for name in sorted(files):
                if not name.lower().endswith(".png"):
                    continue
                path = os.path.join(dirpath, name)
                before = os.path.getsize(path)
                if before < MIN_SIZE:
                    continue
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                    tmp_path = tmp.name
                try:
                    result = subprocess.run(
                        [PNGQUANT, "--quality", QUALITY, "--speed", "1", "--force",
                         "--skip-if-larger", "--output", tmp_path, path],
                        capture_output=True, text=True, errors="replace")
                    after = os.path.getsize(tmp_path) if os.path.exists(tmp_path) else 0
                    if result.returncode == 0 and after and after < before:
                        os.replace(tmp_path, path)
                        total_before += before
                        total_after += after
                        changed += 1
                    else:
                        skipped += 1
                finally:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
    saved = (total_before - total_after) / 1048576 if total_before else 0
    print(f"{changed} PNGs optimiert, {skipped} übersprungen, "
          f"{total_before/1048576:.1f} MB -> {total_after/1048576:.1f} MB (-{saved:.1f} MB)")


if __name__ == "__main__":
    main()
