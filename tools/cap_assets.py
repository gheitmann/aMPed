"""Brings every aMPed image back to at most 1920 px width.

Several ESRGAN passes multiplied the size (1280 -> 1920 -> 2880 -> 4320 -> 6480).
MediaPortal tiles textures above its maximum texture size, which showed up as a
mosaic. This resamples anything wider than 1920 down to 1920 (proportional).
"""
from __future__ import annotations

import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
MAX_W = 1920


def main() -> None:
    changed = 0
    for base in (os.path.join(SKIN, "Media"), os.path.join(SKIN, "Themes")):
        for dirpath, _, files in os.walk(base):
            for name in sorted(files):
                if not name.lower().endswith((".png", ".jpg", ".jpeg")):
                    continue
                path = os.path.join(dirpath, name)
                with Image.open(path) as im:
                    im.load()
                    if im.width <= MAX_W:
                        continue
                    height = round(im.height * MAX_W / im.width)
                    resized = im.resize((MAX_W, height), Image.Resampling.LANCZOS)
                    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                if name.lower().endswith((".jpg", ".jpeg")):
                    resized.convert("RGB").save(path, "JPEG", quality=92, optimize=True, progressive=True)
                elif has_alpha:
                    resized.convert("RGBA").save(path, "PNG", compress_level=6)
                else:
                    resized.convert("RGB").save(path, "PNG", compress_level=6)
                changed += 1
                print(f"  {os.path.relpath(path, SKIN)} -> {MAX_W}x{height}", flush=True)
    print(f"{changed} Bilder auf {MAX_W} px begrenzt")


if __name__ == "__main__":
    main()
