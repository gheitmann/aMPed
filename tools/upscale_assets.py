"""Upscales every aMPed image to 1.5x for 1080p screens.

Strategy per file:
- opaque and at least 256 px: Real-ESRGAN x2 (photo model for .jpg, anime model
  for .png), then Lanczos down to 1.5x -> keeps details, same motif.
- everything else (transparency, icons, overlays): Lanczos to 1.5x plus a mild
  unsharp mask -> transparency is preserved, edges stay clean.

Originals are copied once to _work/assets-720p-backup. Idempotent in the sense
that it skips files whose manifest entry already matches.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
BACKUP = os.path.join(ROOT, "_work", "assets-720p-backup")
MANIFEST = os.path.join(ROOT, "report", "asset-upscale.json")
ESRGAN = os.path.join(ROOT, "_incoming", "esrgan", "realesrgan-ncnn-vulkan.exe")
SCALE = 1.5
EXTS = (".png", ".jpg", ".jpeg")
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9


def images():
    out = []
    for base in (os.path.join(SKIN, "Media"), os.path.join(SKIN, "Themes")):
        for dirpath, _, files in os.walk(base):
            for name in sorted(files):
                if name.lower().endswith(EXTS):
                    out.append(os.path.join(dirpath, name))
    return out


def has_alpha(img: Image.Image) -> bool:
    return img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)


def target(size):
    return max(1, round(size[0] * SCALE)), max(1, round(size[1] * SCALE))


def lanczos(path: str, img: Image.Image) -> None:
    t = target(img.size)
    if has_alpha(img):
        base = img.convert("RGBA").resize(t, Image.Resampling.LANCZOS)
        r, g, b, a = base.split()
        rgb = Image.merge("RGB", (r, g, b))
        if max(t) >= 96:
            rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.0, percent=55, threshold=3))
        r, g, b = rgb.split()
        result = Image.merge("RGBA", (r, g, b, a))
    else:
        result = img.convert("RGB").resize(t, Image.Resampling.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=1.2, percent=45, threshold=4))
    save(path, result, img)


def save(path: str, img: Image.Image, original: Image.Image) -> None:
    if path.lower().endswith(".jpg") or path.lower().endswith(".jpeg"):
        img.convert("RGB").save(path, "JPEG", quality=92, optimize=True, progressive=True)
    else:
        img.save(path, "PNG", compress_level=6)


def esrgan(path: str, img: Image.Image) -> bool:
    model = "realesrgan-x4plus" if path.lower().endswith((".jpg", ".jpeg")) else "realesr-animevideov3"
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "in.png")
        img.save(src)
        try:
            result = subprocess.run([ESRGAN, "-i", src, "-o", os.path.join(tmp, "out.png"),
                                     "-n", model, "-s", "2"], capture_output=True, text=True,
                                    errors="replace", timeout=90)
        except subprocess.TimeoutExpired:
            print("   ESRGAN Timeout, Lanczos:", os.path.basename(path), flush=True)
            return False
        out = os.path.join(tmp, "out.png")
        if result.returncode != 0 or not os.path.exists(out):
            print("   ESRGAN fehlgeschlagen, Lanczos:", os.path.basename(path))
            return False
        big = Image.open(out).convert("RGB")
        save(path, big.resize(target(img.size), Image.Resampling.LANCZOS), img)
        return True


def main() -> None:
    if not os.path.isdir(BACKUP):
        shutil.copytree(SKIN, BACKUP)
    manifest = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    todo = images()[:LIMIT]
    done = 0
    for path in todo:
        rel = os.path.relpath(path, SKIN)
        if manifest.get(rel, {}).get("status") == "ok":
            continue
        with Image.open(path) as handle:
            handle.load()
            img = handle.copy()
        size = img.size
        if has_alpha(img):
            lanczos(path, img)
            how = "lanczos+alpha"
        elif max(size) >= 1000 and not os.environ.get("AMPED_NO_ESRGAN"):
            if esrgan(path, img):
                how = "esrgan"
            else:
                lanczos(path, img)
                how = "lanczos"
        else:
            lanczos(path, img)
            how = "lanczos"
        with Image.open(path) as check:
            new_size = list(check.size)
        manifest[rel] = {"from": size, "to": new_size, "how": how, "status": "ok"}
        done += 1
        if done % 25 == 0:
            json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"), indent=1)
            print(f"{done}/{len(todo)} ...", flush=True)
    json.dump(manifest, open(MANIFEST, "w", encoding="utf-8"), indent=1)
    kinds = {}
    for entry in manifest.values():
        kinds[entry["how"]] = kinds.get(entry["how"], 0) + 1
    print(f"fertig: {len(manifest)} Dateien, {kinds}")


if __name__ == "__main__":
    main()
