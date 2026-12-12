"""Fill missing skin textures and fonts with assets from other skins.

Usage: python tools/fix_skin.py "<skin folder>" [--apply]

For every texture a core window references but no file provides, the first
matching file from the donor skins is copied in under the referenced name (same
stem with another extension, and a few explicit fallbacks). Unknown font names
are rewritten to the closest font the skin's fonts.xml defines. Without --apply
the script only reports what it would do.
"""
from __future__ import annotations

import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

DONORS = [
    r"C:\ProgramData\Team MediaPortal\MediaPortal\skin\Titan",
    r"C:\OpenCode\aMPed\tree\skin\aMPed",
    r"C:\OpenCode\Titanius\tree\skin\TITANIUS",
    r"C:\OpenCode",
]
CORE_REF = r"C:\ProgramData\Team MediaPortal\MediaPortal\skin\Titan"
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".bmp")
TEXTURE_TAGS = {
    "texture", "texturefocus", "texturenofocus", "textureup", "texturedown",
    "textureupfocus", "texturedownfocus", "imagepath", "texturecheckmark",
    "texturecheckmarknofocus", "lefttexture", "midtexture", "righttexture",
    "texturebg", "scrollbarbackground", "scrollbarleft", "scrollbarright",
    "scrollbartop", "scrollbarbottom", "scrollbarbg", "texturefocused",
    "bordertexture", "thumb", "iconimage", "alttexturefocus", "alttexturenofocus",
}
FALLBACKS = {
    "background_02.jpg": "background.jpg",
    "nowplaying_background.png": "background.png",
    "osd_progress_bh music.jpg": "osd_progress_background.jpg",
    "smallart_shadow.png": "smallart.png",
    "music_logo.png": "logo_music.png",
    "backgroundtop.png": "backgroundtop.jpg",
    "dvd cover.png": "dvd cover.jpg",
    "bg_left.png": "bg_left.jpg",
    "thumbs\\\\ars_article.png": "thumbs\\\\ars_article.jpg",
}


def _blank(path: str) -> None:
    """Schreibt ein vollständig transparentes PNG als Platzhalter."""
    from PIL import Image
    Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(path, "PNG")


def image_index() -> dict[str, str]:
    index: dict[str, str] = {}
    for root in DONORS:
        for dirpath, dns, files in os.walk(root):
            if dirpath[len(root):].count(os.sep) >= 4:
                dns[:] = []
            for f in files:
                if f.lower().endswith(IMAGE_SUFFIXES):
                    index.setdefault(f.lower(), os.path.join(dirpath, f))
    return index


def skin_images(skin: str) -> dict[str, str]:
    found = {}
    for dirpath, _, files in os.walk(skin):
        for f in files:
            if f.lower().endswith(IMAGE_SUFFIXES):
                found[f.lower()] = os.path.join(dirpath, f)
    return found


def main() -> None:
    skin = sys.argv[1]
    apply = "--apply" in sys.argv
    placeholders = "--placeholders" in sys.argv
    placeholders_written: list[str] = []
    core = {f.lower() for f in os.listdir(CORE_REF) if f.lower().endswith(".xml")}
    index = image_index()
    local = skin_images(skin)

    referenced: dict[str, set[str]] = defaultdict(set)
    font_refs: dict[str, set[str]] = defaultdict(set)
    for dirpath, _, files in os.walk(skin):
        for name in files:
            if not name.lower().endswith(".xml"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), skin)
            try:
                root = ET.parse(os.path.join(dirpath, name)).getroot()
            except ET.ParseError:
                continue
            for node in root.iter():
                tag = node.tag.split("}")[-1].lower()
                if tag in TEXTURE_TAGS and node.text and node.text.strip():
                    value = node.text.strip()
                    if "#" in value or "%" in value or not value.lower().endswith(IMAGE_SUFFIXES):
                        continue
                    referenced[value].add(rel)
                elif tag == "font" and node.text and node.text.strip():
                    font_refs[node.text.strip()].add(rel)

    copied, missing = [], []
    for value, users in referenced.items():
        base = os.path.basename(value.replace("\\", "/"))
        if base.lower() in local:
            continue
        if not any(os.path.basename(u).lower() in core for u in users):
            continue  # nur Plugin-Fenster, Plugin bringt seine Assets selbst mit
        src = index.get(base.lower())
        if src is None:
            alt = os.path.splitext(base)[0].lower()
            src = next((p for k, p in index.items() if os.path.splitext(k)[0] == alt), None)
        if src is None:
            fb = FALLBACKS.get(value.replace("/", "\\").lower())
            if fb:
                src = local.get(os.path.basename(fb).lower()) or index.get(os.path.basename(fb).lower())
        if src is None:
            if placeholders:
                target = os.path.join(skin, value.replace("\\", os.sep).replace("/", os.sep))
                if apply:
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    if any(k in value.lower() for k in ("background", "bg_", "cover", "backdrop")):
                        donor = local.get("background.png") or index.get("background.png")
                        if donor:
                            shutil.copy2(donor, target)
                        else:
                            _blank(target)
                    else:
                        _blank(target)
                    local[base.lower()] = target
                placeholders_written.append(value)
                continue
            missing.append(value)
            continue
        target = os.path.join(skin, value.replace("\\", os.sep).replace("/", os.sep))
        copied.append((value, os.path.relpath(src, "C:\\"), os.path.exists(target)))
        if apply:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(src, target)
            local[base.lower()] = target

    # Fonts
    fonts_xml = os.path.join(skin, "fonts.xml")
    defined = set()
    if os.path.exists(fonts_xml):
        for node in ET.parse(fonts_xml).getroot().iter("font"):
            name = node.findtext("name")
            if name:
                defined.add(name.strip())
    numbers = sorted(int(m.group(1)) for n in defined if (m := re.fullmatch(r"font(\d+)", n)))
    font_map = {}
    for name in font_refs:
        if name in defined:
            continue
        target = None
        m = re.fullmatch(r"font(\d+)", name)
        if m and numbers:
            target = f"font{min(numbers, key=lambda n: abs(n - int(m.group(1))))}"
        elif name.endswith("bold") and name[:-4] in defined:
            target = name[:-4]
        elif name == "-":
            target = "font12" if "font12" in defined else (f"font{numbers[0]}" if numbers else None)
        else:
            base = re.sub(r"[^A-Za-z0-9]", "", name).lower()
            target = next((d for d in defined if re.sub(r"[^A-Za-z0-9]", "", d).lower() == base), None)
        if target:
            font_map[name] = target

    if apply and font_map:
        for dirpath, _, files in os.walk(skin):
            for name in files:
                if not name.lower().endswith(".xml"):
                    continue
                path = os.path.join(dirpath, name)
                text = open(path, encoding="utf-8-sig", errors="surrogateescape").read()
                new = text
                for old, newfont in font_map.items():
                    new = re.sub(rf"<font>{re.escape(old)}</font>", f"<font>{newfont}</font>", new)
                if new != text:
                    open(path, "w", encoding="utf-8", errors="surrogateescape").write(new)

    print(f"{os.path.basename(os.path.normpath(skin))}: {len(copied)} Texturen kopiert"
          f"{'' if apply else ' (Probelauf)'}, {len(missing)} weiterhin ohne Quelle")
    for value, src, existed in copied[:30]:
        print(f"   {value} <- {src}" + (" (überschrieben)" if existed else ""))
    if placeholders_written:
        print(f"   Platzhalter geschrieben: {len(placeholders_written)} {placeholders_written[:10]}")
    if missing:
        print("   ohne Quelle:", missing)
    print(f"   Fonts umgeschrieben: {font_map}")


if __name__ == "__main__":
    main()
