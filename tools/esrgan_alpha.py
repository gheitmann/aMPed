"""ESRGAN pass for images with transparency.

For each alpha image: RGB goes through Real-ESRGAN (x2), the alpha channel is
resized with Lanczos to the same target, both are merged at 1.5x and saved.
Batch mode per folder keeps the model load amortised.
"""
from __future__ import annotations

import json
import os
import shutil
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


def alpha_images():
    out = []
    for base in (os.path.join(SKIN, "Media"), os.path.join(SKIN, "Themes")):
        for dirpath, _, files in os.walk(base):
            for name in sorted(files):
                if not name.lower().endswith((".png", ".jpg", ".jpeg")):
                    continue
                path = os.path.join(dirpath, name)
                with Image.open(path) as im:
                    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                        out.append(path)
    return out


def process(folder_files: list[str]) -> int:
    work = tempfile.mkdtemp(prefix="amped-alpha-")
    src_dir = os.path.join(work, "in")
    out_dir = os.path.join(work, "out")
    os.makedirs(src_dir)
    os.makedirs(out_dir, exist_ok=True)
    mapping = {}
    for index, path in enumerate(folder_files):
        with Image.open(path) as im:
            im.load()
            rgba = im.convert("RGBA")
        name = f"{index:04d}.png"
        rgb = rgba.convert("RGB")
        rgb.save(os.path.join(src_dir, name))
        mapping[name] = (path, rgba.split()[-1], rgba.size)
    result = subprocess.run([ESRGAN, "-i", src_dir, "-o", out_dir, "-n", "realesr-animevideov3", "-s", "2"],
                            capture_output=True, text=True, errors="replace")
    done = 0
    for name, (path, alpha, size) in mapping.items():
        produced = os.path.join(out_dir, os.path.splitext(name)[0] + ".png")
        if not os.path.exists(produced):
            continue
        target = (round(size[0] * SCALE), round(size[1] * SCALE))
        with Image.open(produced) as big:
            big.load()
            rgb = big.convert("RGB").resize(target, Image.Resampling.LANCZOS)
        a = alpha.resize(target, Image.Resampling.LANCZOS)
        Image.merge("RGBA", (*rgb.split(), a)).save(path, "PNG", compress_level=6)
        done += 1
    shutil.rmtree(work, ignore_errors=True)
    return done


def main() -> None:
    files = alpha_images()
    by_dir = {}
    for path in files:
        by_dir.setdefault(os.path.dirname(path), []).append(path)
    data = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    total = 0
    for folder, items in sorted(by_dir.items()):
        items = [p for p in items if data.get(os.path.relpath(p, SKIN), {}).get("how") != "esrgan-alpha"]
        if not items or total >= LIMIT:
            continue
        done = process(items[: max(1, LIMIT - total)])
        total += done
        for path in items[:done]:
            data[os.path.relpath(path, SKIN)] = {"how": "esrgan-alpha", "status": "ok",
                                                 "to": list(Image.open(path).size)}
        json.dump(data, open(MANIFEST, "w", encoding="utf-8"), indent=1)
        print(f"{os.path.relpath(folder, SKIN)}: {done}/{len(items)} ({total} gesamt)", flush=True)
    print(f"fertig: {total} Alpha-Bilder per ESRGAN")


if __name__ == "__main__":
    main()
