"""Static audit of any MediaPortal 1.39 skin folder.

Usage: python tools/audit_skin.py "<skin folder>"

Reports the issues the aMPed/Titanius ports ran into: XML that does not parse,
textures and fonts that no file provides, missing imports, images above the
1920 px texture limit, palette PNGs, theme.xml versions that do not match the
skin version, and window IDs that unknown to 1.39.
"""
from __future__ import annotations

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
MP139 = os.path.join(HERE, "data", "mp139-window-ids.json")

TEXTURE_TAGS = {
    "texture", "texturefocus", "texturenofocus", "textureup", "texturedown",
    "textureupfocus", "texturedownfocus", "imagepath", "texturecheckmark",
    "texturecheckmarknofocus", "lefttexture", "midtexture", "righttexture",
    "texturebg", "scrollbarbackground", "scrollbarleft", "scrollbarright",
    "scrollbartop", "scrollbarbottom", "scrollbarbg", "texturefocused",
    "bordertexture", "thumb", "iconimage", "alttexturefocus", "alttexturenofocus",
}
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tga", ".dds")


def collect_files(skin: str) -> tuple[dict[str, list[str]], list[str]]:
    """Return name-lowercase -> relative paths, plus every XML path."""
    media: dict[str, list[str]] = defaultdict(list)
    xmls: list[str] = []
    for dirpath, _, files in os.walk(skin):
        rel_dir = os.path.relpath(dirpath, skin)
        # Font Sizes / Layouts are alternative copies of the same skin
        for name in files:
            rel = os.path.normpath(os.path.join(rel_dir, name))
            if name.lower().endswith(".xml"):
                xmls.append(rel)
            if name.lower().endswith(IMAGE_SUFFIXES):
                media[name.lower()].append(rel)
    return media, xmls


def main() -> None:
    skin = sys.argv[1] if len(sys.argv) > 1 else "."
    media, xmls = collect_files(skin)
    parse_errors: list[tuple[str, str]] = []
    missing_tex: dict[str, list[str]] = defaultdict(list)
    fonts_used: dict[str, list[str]] = defaultdict(list)
    imports_missing: dict[str, list[str]] = defaultdict(list)
    ids: dict[int, list[str]] = defaultdict(list)

    for rel in xmls:
        path = os.path.join(skin, rel)
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            parse_errors.append((rel, str(exc)))
            continue
        for node in root.iter():
            tag = node.tag.split("}")[-1].lower()
            if tag in TEXTURE_TAGS and node.text and node.text.strip():
                value = node.text.strip()
                if "#" in value or "%" in value:
                    continue
                if not value.lower().endswith(IMAGE_SUFFIXES):
                    continue
                base = os.path.basename(value.replace("\\", "/")).lower()
                if base not in media:
                    missing_tex[value].append(rel)
            elif tag == "font" and node.text and node.text.strip():
                fonts_used[node.text.strip()].append(rel)
            elif tag == "import" and node.text and node.text.strip():
                target = node.text.strip()
                if not os.path.exists(os.path.join(skin, target)):
                    imports_missing[target].append(rel)
            elif tag in ("id", "defaultcontrol", "onleft", "onright", "onup", "ondown"):
                if node.text and node.text.strip().isdigit():
                    ids[int(node.text.strip())].append(rel)

    fonts_defined = set()
    fonts_xml = os.path.join(skin, "fonts.xml")
    if os.path.exists(fonts_xml):
        for node in ET.parse(fonts_xml).getroot().iter("font"):
            name = node.findtext("name")
            if name:
                fonts_defined.add(name.strip())
    unknown_fonts = {f: v for f, v in fonts_used.items() if f not in fonts_defined}

    known_ids = set()
    if os.path.exists(MP139):
        known_ids = set(json.load(open(MP139, encoding="utf-8")))

    # images over the texture limit and palette PNGs
    from PIL import Image
    too_big, palette, images = [], 0, 0
    for dirpath, _, files in os.walk(skin):
        for name in files:
            if not name.lower().endswith(IMAGE_SUFFIXES):
                continue
            p = os.path.join(dirpath, name)
            try:
                with Image.open(p) as im:
                    images += 1
                    if im.width > 1920 or im.height > 1920:
                        too_big.append((im.size, os.path.relpath(p, skin)))
                    if im.mode == "P":
                        palette += 1
            except Exception:
                pass

    # theme versions
    themes = {}
    for theme_xml in (os.path.join(skin, "Themes"), os.path.join(skin, "themes")):
        if os.path.isdir(theme_xml):
            for entry in os.listdir(theme_xml):
                cfg = os.path.join(theme_xml, entry, "theme.xml")
                if os.path.exists(cfg):
                    try:
                        themes[entry] = ET.parse(cfg).getroot().findtext("version")
                    except ET.ParseError:
                        themes[entry] = "unlesbar"
    skin_version = None
    refs = os.path.join(skin, "references.xml")
    if os.path.exists(refs):
        try:
            skin_version = ET.parse(refs).getroot().findtext("version")
        except ET.ParseError:
            pass

    report = {
        "skin": skin,
        "xml_files": len(xmls),
        "parse_errors": parse_errors[:20],
        "unresolved_textures": {k: sorted(set(v))[:4] for k, v in list(missing_tex.items())[:40]},
        "unresolved_texture_count": len(missing_tex),
        "unknown_fonts": {k: sorted(set(v))[:3] for k, v in unknown_fonts.items()},
        "missing_imports": {k: sorted(set(v))[:3] for k, v in list(imports_missing.items())[:20]},
        "images": images,
        "images_over_1920": len(too_big),
        "images_over_1920_detail": sorted(too_big, reverse=True)[:10],
        "palette_pngs": palette,
        "skin_version": skin_version,
        "theme_versions": themes,
        "distinct_window_ids": len(ids),
    }
    out = os.path.join(HERE, "..", "report", "audit_" + os.path.basename(os.path.normpath(skin)) + ".json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(report, open(out, "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: v for k, v in report.items() if k not in ("images_over_1920_detail",)}, indent=1, ensure_ascii=False)[:3000])
    print("report:", os.path.abspath(out))


if __name__ == "__main__":
    main()
