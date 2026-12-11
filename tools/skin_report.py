"""Read-only diagnosis of the TITANIUS 1.7.0.0 skin against MediaPortal 1.39.

Checks textures, fonts, imports and window IDs and compares the file set with the
bundled Titan skin that MediaPortal 1.39 ships (Titanius is derived from Titan).
No file is modified.
"""
from __future__ import annotations

import glob
import json
import os
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "TITANIUS")
REF = os.environ.get("MP_SKIN_DIR", r"C:\ProgramData\Team MediaPortal\MediaPortal\skin")
MP139 = os.path.join(ROOT, "tools", "data", "mp139-window-ids.json")

TEXTURE_TAGS = {
    "texture", "texturefocus", "texturenofocus", "textureup", "texturedown",
    "textureupfocus", "texturedownfocus", "image", "imagepath", "texturecheckmark",
    "texturecheckmarknofocus", "lefttexture", "midtexture", "righttexture",
    "texturebg", "scrollbarbackground", "scrollbarleft", "scrollbarright",
    "scrollbartop", "scrollbarbottom", "scrollbarbg", "texturefocused",
}
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".bmp")


def parse(path):
    try:
        return ET.parse(path).getroot()
    except ET.ParseError as exc:
        return ("PARSE_ERROR", str(exc))


def media_index():
    index = set()
    for base in [os.path.join(SKIN, "Media")] + glob.glob(os.path.join(SKIN, "Themes", "*", "Media")):
        for dirpath, _, files in os.walk(base):
            for name in files:
                rel = os.path.relpath(os.path.join(dirpath, name), os.path.join(SKIN, "Media")).replace(os.sep, "/")
                index.add(rel.lower())
                index.add(name.lower())
    return index


def defined_fonts():
    names = set()
    root = parse(os.path.join(SKIN, "fonts.xml"))
    for node in root:
        if node.tag in ("font", "alias"):
            name = node.findtext("name")
            if name:
                names.add(name.strip())
    return names


def win_ids(base):
    out = {}
    for path in glob.glob(os.path.join(base, "*.xml")):
        root = parse(path)
        if not isinstance(root, ET.Element) or root.tag != "window":
            continue
        out[os.path.basename(path).lower()] = (root.findtext("id") or "").strip()
    return out


def main():
    report = {"skin": SKIN}
    baseline_path = os.path.join(ROOT, "report", "reference-baseline.json")
    baseline = {}
    if os.path.isfile(baseline_path):
        baseline = json.load(open(baseline_path, encoding="utf-8")).get("unresolved_textures", {})
    index = media_index()
    fonts = defined_fonts()

    unresolved, unknown_fonts, missing_imports = {}, {}, {}
    xmls = sorted(glob.glob(os.path.join(SKIN, "*.xml")))
    for path in xmls:
        name = os.path.basename(path)
        root = parse(path)
        if not isinstance(root, ET.Element):
            report.setdefault("parse_errors", []).append([name, root[1]])
            continue
        for node in root.iter():
            if not isinstance(node.tag, str):
                continue
            refs = []
            if node.tag.lower() in TEXTURE_TAGS:
                refs.append((node.text or "").strip())
            for attr, value in node.attrib.items():
                if attr.lower() == "mask":
                    refs.append((value or "").strip())
            for ref in refs:
                low = ref.lower()
                if not ref or "#" in ref or ref.startswith("..") or ":" in ref:
                    continue
                if not low.endswith(IMAGE_SUFFIXES):
                    continue
                if low.replace("\\", "/") in index or os.path.basename(low) in index:
                    continue
                unresolved.setdefault(ref, set()).add(name)
        for node in root.iter("font"):
            fname = (node.text or "").strip()
            if fname and fname != "-" and fname not in fonts:
                unknown_fonts.setdefault(fname, set()).add(name)

    imports = []
    for path in xmls:
        root = parse(path)
        if not isinstance(root, ET.Element):
            continue
        for node in root.iter():
            if isinstance(node.tag, str) and node.tag.lower() in ("import", "include"):
                target = (node.text or "").strip()
                imports.append((os.path.basename(path), target))
                if target and not os.path.isfile(os.path.join(SKIN, target)):
                    missing_imports.setdefault(target, set()).add(os.path.basename(path))

    own = win_ids(SKIN)
    titan = win_ids(os.path.join(REF, "Titan"))
    dw = win_ids(os.path.join(REF, "DefaultWideHD"))
    mp139 = json.load(open(MP139, encoding="utf-8"))["windows"]

    id_mismatch = []
    for name, ident in sorted(own.items()):
        expected = mp139.get(name)
        if expected is not None and expected != ident:
            id_mismatch.append({"file": name, "titanius": ident, "mp139": expected})

    dw_ids = {v for v in dw.values() if v}
    own_ids = {v for v in own.values() if v}
    missing_core = []
    for name, ident in sorted(titan.items()):
        if ident in ("", None):
            continue
        if name not in own:
            missing_core.append({"file": os.path.basename(name), "id": ident,
                                 "mp139_name": next((k for k, v in mp139.items() if v == ident), None)})

    report.update({
        "xml_count": len(xmls),
        "unresolved_textures": {k: sorted(v) for k, v in sorted(unresolved.items())},
        "baseline_textures": {k: baseline[k] for k in sorted(unresolved) if k in baseline},
        "unexpected_textures": {k: sorted(unresolved[k]) for k in sorted(unresolved) if k not in baseline},
        "unknown_fonts": {k: sorted(v) for k, v in sorted(unknown_fonts.items())},
        "missing_imports": {k: sorted(v) for k, v in sorted(missing_imports.items())},
        "id_mismatch": id_mismatch,
        "titan_files_missing_in_titanius": missing_core,
        "titanius_ids_not_in_mp139_defaultwidehd": sorted(own_ids - dw_ids),
    })
    out = os.path.join(ROOT, "report", "skin-report.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)

    print(f"XML files: {len(xmls)}")
    print(f"parse errors: {len(report.get('parse_errors', []))}")
    print(f"unresolved textures: {len(unresolved)} (baseline {len(report['baseline_textures'])}, unexpected {len(report['unexpected_textures'])})")
    print(f"unknown fonts: {len(unknown_fonts)}")
    print(f"missing imports: {len(missing_imports)}")
    print(f"window ID mismatches vs 1.39: {len(id_mismatch)}")
    print(f"Titan 1.39 window files missing in Titanius: {len(missing_core)}")
    print("report:", out)


if __name__ == "__main__":
    main()
