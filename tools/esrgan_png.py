"""ESRGAN pass for the large opaque PNGs that the batch job skipped.

Each file is converted to 8-bit RGB, upscaled individually (so one bad file
cannot abort the whole group) and written back at 1.5x.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
MANIFEST = os.path.join(ROOT, "report", "asset-upscale.json")
ESRGAN = os.path.join(ROOT, "_incoming", "esrgan", "realesrgan-ncnn-vulkan.exe")
SCALE = 1.5
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9


def collect(data: dict) -> list[str]:
    out = []
    for base in (os.path.join(SKIN, "Media"), os.path.join(SKIN, "Themes")):
        for dirpath, _, files in os.walk(base):
            for name in sorted(files):
                if not name.lower().endswith(".png"):
                    continue
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, SKIN)
                if data.get(rel, {}).get("how") == "esrgan":
                    continue
                with Image.open(path) as im:
                    alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                    big = max(im.size) >= 1000
                if alpha or not big:
                    continue
                out.append(path)
    return out


def main() -> None:
    data = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    files = collect(data)[:LIMIT]
    print(f"{len(files)} große PNGs", flush=True)
    done = 0
    for path in files:
        with Image.open(path) as im:
            im.load()
            rgb = im.convert("RGB")
            target = (round(im.width * SCALE), round(im.height * SCALE))
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "in.png")
            dst = os.path.join(tmp, "out.png")
            rgb.save(src)
            try:
                result = subprocess.run([ESRGAN, "-i", src, "-o", dst, "-n", "realesr-animevideov3",
                                         "-s", "2"], capture_output=True, text=True,
                                        errors="replace", timeout=150)
            except subprocess.TimeoutExpired:
                print(f"  Timeout: {os.path.basename(path)}", flush=True)
                continue
            if not os.path.exists(dst):
                print(f"  fehlgeschlagen: {os.path.basename(path)}", flush=True)
                continue
            with Image.open(dst) as big:
                big.load()
                resized = big.convert("RGB").resize(target, Image.Resampling.LANCZOS)
        resized.save(path, "PNG", compress_level=6)
        data[os.path.relpath(path, SKIN)] = {"how": "esrgan", "status": "ok", "to": list(target)}
        done += 1
        json.dump(data, open(MANIFEST, "w", encoding="utf-8"), indent=1)
        print(f"  {done}/{len(files)} {os.path.basename(path)}", flush=True)
    kinds = {}
    for entry in data.values():
        kinds[entry.get("how")] = kinds.get(entry.get("how"), 0) + 1
    print(f"fertig: {done}, Verteilung: {kinds}")


if __name__ == "__main__":
    main()
