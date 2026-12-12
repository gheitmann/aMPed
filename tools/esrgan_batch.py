"""Second pass: re-do the large opaque images with Real-ESRGAN instead of Lanczos.

Batch mode (one model load per group) keeps it fast. Results are resized to 1.5x
and written back with the same file name/format. Run after tools/upscale_assets.py.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
MANIFEST = os.path.join(ROOT, "report", "asset-upscale.json")
ESRGAN = os.path.join(ROOT, "_incoming", "esrgan", "realesrgan-ncnn-vulkan.exe")
SCALE = 1.5


def collect():
    groups = {"jpg": [], "png": []}
    for base in (os.path.join(SKIN, "Media"), os.path.join(SKIN, "Themes")):
        for dirpath, _, files in os.walk(base):
            for name in files:
                path = os.path.join(dirpath, name)
                low = name.lower()
                if not low.endswith((".png", ".jpg", ".jpeg")):
                    continue
                with Image.open(path) as im:
                    alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
                    big = max(im.size) >= 1000
                if alpha or not big:
                    continue
                groups["jpg" if low.endswith((".jpg", ".jpeg")) else "png"].append(path)
    return groups


def run_group(kind: str, files: list[str], model: str) -> int:
    if not files:
        return 0
    work = tempfile.mkdtemp(prefix=f"amped-{kind}-")
    src_dir = os.path.join(work, "in")
    out_dir = os.path.join(work, "out")
    os.makedirs(src_dir)
    os.makedirs(out_dir, exist_ok=True)
    mapping = {}
    for index, path in enumerate(files):
        name = f"{index:04d}{os.path.splitext(path)[1].lower()}"
        shutil.copy2(path, os.path.join(src_dir, name))
        mapping[name] = path
    result = subprocess.run([ESRGAN, "-i", src_dir, "-o", out_dir, "-n", model, "-s", "2"],
                            capture_output=True, text=True, errors="replace")
    done = 0
    for name, path in mapping.items():
        produced = os.path.join(out_dir, os.path.splitext(name)[0] + ".png")
        if not os.path.exists(produced):
            print(f"  fehlt: {os.path.basename(path)}")
            continue
        with Image.open(path) as original:
            original.load()
            target = (round(original.size[0] * SCALE), round(original.size[1] * SCALE))
        with Image.open(produced) as big:
            big.load()
            resized = big.convert("RGB").resize(target, Image.Resampling.LANCZOS)
        if path.lower().endswith((".jpg", ".jpeg")):
            resized.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        else:
            resized.save(path, "PNG", compress_level=6)
        done += 1
    shutil.rmtree(work, ignore_errors=True)
    return done


def main() -> None:
    data = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    groups = collect()
    for kind in groups:
        groups[kind] = [p for p in groups[kind]
                        if data.get(os.path.relpath(p, SKIN), {}).get("how") != "esrgan"]
    print(f"ESRGAN: {len(groups['jpg'])} JPG, {len(groups['png'])} PNG")
    done = run_group("jpg", groups["jpg"], "realesrgan-x4plus")
    done += run_group("png", groups["png"], "realesrgan-animevideov3")
    for path in groups["jpg"] + groups["png"]:
        rel = os.path.relpath(path, SKIN)
        entry = data.setdefault(rel, {})
        entry["how"] = "esrgan"
        entry["status"] = "ok"
        with Image.open(path) as img:
            entry["to"] = list(img.size)
    json.dump(data, open(MANIFEST, "w", encoding="utf-8"), indent=1)
    print(f"fertig: {done} Bilder mit ESRGAN")


if __name__ == "__main__":
    main()
