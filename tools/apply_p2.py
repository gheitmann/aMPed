"""P2 baseline fixes for the aMPed 1.39 port.

Idempotent: applies the same edits again without changing anything.
- window IDs that 1.39 expects (topbarhome, MyFilmsDialogMultiSelect)
- typo in myradioguide.xml import
- missing font aliases (font9, dingbats)
- missing textures: copy from Titan 1.39 or alias to an existing aMPed texture
"""
from __future__ import annotations

import json
import os
import re
import shutil
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
TITAN = r"C:\ProgramData\Team MediaPortal\MediaPortal\skin\Titan"
MEDIA = os.path.join(SKIN, "Media")

# Name im Skin <- Datei, die als Ersatz dient (aus aMPed selbst oder Titan)
COPY_FROM_TITAN = {
    "list_sub_focus.png": "list_sub_focus.png",
    "logo_stop.png": "logo_stop.png",
}
ALIASES = {
    "folder_focus.png": "DefaultFolderBig.png",
    "list_sub_nofocus.png": "playlist_sub_nofocus.png",
    "logo_gap.png": "logo_play.png",
    "logo_gapless.png": "logo_play.png",
    "logo_crossfade.png": "logo_play.png",
    "osd_progress_back.png": "osd_progress_background.png",
    "button_green_focus_165x32.png": "OSD_Menu_button_focus.png",
    "button_green_nofocus_165x32.png": "OSD_Menu_button_nofocus.png",
    "osd_settings_bookmark_focus.png": "OSD_Menu_button_focus.png",
    "amazonlogo.png": "missing_coverart_music.png",
    "DVDCase.png": "dvd.png",
    "empty.png": "video-empty.png",
}
XML_TEXT_FIXES = [
    ("infoserviceweb.xml", "<texture>background.jpg</texture>", "<texture>background.png</texture>"),
    ("myradioguide.xml", "myadioguide.8lines.xml", "myradioguide.8lines.xml"),
]
XML_ID_FIXES = {
    "topbarhome.xml": ("3004", "3005"),
    "MyFilmsDialogMultiSelect.xml": ("112014", "7993"),
}
FONT_ALIASES = {"font9": "font12", "dingbats": "font12"}


def fix_fonts(path: str, aliases: dict[str, str]) -> int:
    text = open(path, encoding="utf-8-sig").read()
    added = 0
    for name, target in aliases.items():
        if re.search(rf"<name>\s*{re.escape(name)}\s*</name>", text):
            continue
        block = f"\t<alias>\n\t  <name>{name}</name>\n\t  <fontname>{target}</fontname>\n\t</alias>\n"
        text = text.replace("</fonts>", block + "</fonts>")
        added += 1
    if added:
        open(path, "w", encoding="utf-8").write(text)
    return added


def main() -> None:
    mapping = {}

    for name, source in COPY_FROM_TITAN.items():
        src = os.path.join(TITAN, "Media", source)
        dst = os.path.join(MEDIA, name)
        if os.path.isfile(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)
            mapping[name] = f"copy: Titan/Media/{source}"

    for name, source in ALIASES.items():
        src = os.path.join(MEDIA, source)
        dst = os.path.join(MEDIA, name)
        if os.path.isfile(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)
            mapping[name] = f"alias: {source}"

    for filename, old, new in XML_TEXT_FIXES:
        path = os.path.join(SKIN, filename)
        text = open(path, encoding="utf-8-sig").read()
        if old in text:
            open(path, "w", encoding="utf-8").write(text.replace(old, new))
            mapping[f"{filename}: {old}"] = f"-> {new}"

    for filename, (old, new) in XML_ID_FIXES.items():
        path = os.path.join(SKIN, filename)
        root = ET.parse(path).getroot()
        node = root.find("id")
        if node is not None and (node.text or "").strip() == old:
            node.text = new
            tree = ET.ElementTree(root)
            tree.write(path, encoding="utf-8", xml_declaration=True)
            mapping[f"{filename} id"] = f"{old} -> {new}"

    fonts = [os.path.join(SKIN, "fonts.xml")]
    fonts += [os.path.join(SKIN, "Font Sizes", v, p, "fonts.xml")
              for v in os.listdir(os.path.join(SKIN, "Font Sizes"))
              for p in os.listdir(os.path.join(SKIN, "Font Sizes", v))
              if os.path.isdir(os.path.join(SKIN, "Font Sizes", v, p))]
    for path in fonts:
        added = fix_fonts(path, FONT_ALIASES)
        if added:
            mapping[os.path.relpath(path, SKIN)] = f"{added} Font-Alias(e)"

    out = os.path.join(ROOT, "report", "art-mapping.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(mapping, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"{len(mapping)} Änderungen")
    for k, v in mapping.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
