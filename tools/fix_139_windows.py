"""Adapts the Titan 1.39 windows added by add_139_windows.py to aMPed assets.

Titan textures and fonts are replaced by the closest aMPed equivalent so the
windows load with aMPed's palette. Idempotent.
"""
from __future__ import annotations

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")

FILES = ["DialogUserRating.xml", "PictureExifInfo.xml", "myNotifier.xml",
         "VolumeOverlay.xml", "settings_Extras.xml"]

TEXTURES = {
    "starblack_rating.png": "UserRatingStarOff.png",
    "starblue_rating.png": "UserRatingStarOn.png",
    "volume_back.png": "osd_slider_volume_bg.png",
    "volume_overlay.png": "volume.states.png",
    "volume_states.png": "volume.states.png",
    "fanart_overlay_top.png": "Fanart_overlay.png",
    "myNotifier/panel_myhome_wide.png": "background_glass_overlay.png",
    "icon_pictures.png": "hover_my pictures.png",
    "list_lines_wide.png": "list_sub_nofocus.png",
    "listcontrol_item_selected_wide.png": "list_sub_focus.png",
    "listscroller_bg.png": "background_textbox.png",
    "panel_list_music.png": "background_glass_menu_area.png",
    "panel_settings_left.png": "background_glass_menu_area.png",
    "background_settings.png": "background.png",
}
FONTS = {"TitanLight20": "font18", "TitanLight32": "font22"}
DROP_IMPORTS = ["myNotifier.facade.xml"]


def main() -> None:
    changed = 0
    for name in FILES:
        path = os.path.join(SKIN, name)
        if not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8-sig").read()
        original = text
        for old, new in TEXTURES.items():
            text = text.replace(old, new)
        for old, new in FONTS.items():
            text = re.sub(rf"<font>{re.escape(old)}</font>", f"<font>{new}</font>", text)
        for drop in DROP_IMPORTS:
            text = re.sub(rf"[ \t]*<(import|include)>\s*{re.escape(drop)}\s*</\1>\s*\n?", "", text)
        if text != original:
            open(path, "w", encoding="utf-8").write(text)
            changed += 1
            print(f"{name}: angepasst")
    print(f"{changed} Dateien geändert")


if __name__ == "__main__":
    main()
