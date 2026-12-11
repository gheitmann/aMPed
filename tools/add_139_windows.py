"""Adds the MediaPortal 1.39 windows that aMPed 3.6.3 does not ship.

Source is the Titan 1.39 skin that ships with MediaPortal. Imports that aMPed
does not have are removed so the files load; textures are left as-is and are
reported by tools/skin_report.py.
"""
from __future__ import annotations

import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "tree", "skin", "aMPed")
TITAN = r"C:\ProgramData\Team MediaPortal\MediaPortal\skin\Titan"

WINDOWS = [
    "DialogUserRating.xml",
    "PictureExifInfo.xml",
    "myNotifier.xml",
    "VolumeOverlay.xml",
    "settings_Extras.xml",
]


def strip_missing_imports(text: str) -> tuple[str, list[str]]:
    removed = []

    def repl(match: re.Match[str]) -> str:
        target = match.group(1).strip()
        if os.path.isfile(os.path.join(SKIN, target)):
            return match.group(0)
        removed.append(target)
        return ""

    return re.sub(r"[ \t]*<import>([^<]+)</import>\s*\n?", repl, text), removed


def main() -> None:
    for name in WINDOWS:
        src = os.path.join(TITAN, name)
        dst = os.path.join(SKIN, name)
        if not os.path.isfile(src):
            print(f"{name}: fehlt in Titan")
            continue
        text = open(src, encoding="utf-8-sig").read()
        text, removed = strip_missing_imports(text)
        if os.path.exists(dst):
            print(f"{name}: existiert bereits, übersprungen")
            continue
        open(dst, "w", encoding="utf-8").write(text)
        extra = f" (Importe entfernt: {', '.join(removed)})" if removed else ""
        print(f"{name}: übernommen{extra}")


if __name__ == "__main__":
    main()
