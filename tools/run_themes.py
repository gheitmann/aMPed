"""Starts the isolated x64 client once per aMPed theme and reports what the skin
engine actually loaded.

Themes live in <skin>/Themes/<name>/ with theme.xml + aMPed.colors.xml; MP reads
the active theme from the skin's SkinSettings.xml (section "theme").
Usage: python tools/run_themes.py [seconds] [name-filter]
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time

CLIENT = r"C:\Users\49152\Documents\Codex\Testmedien\MediaPortal\runtime-test"
SKIN_DIR = os.path.join(CLIENT, "Data", "Skin", "aMPed")
SKIN_SETTINGS = os.path.join(SKIN_DIR, "SkinSettings.xml")
CONFIG = os.path.join(CLIENT, "Data", "Config", "MediaPortal.xml")
LOG = os.path.join(CLIENT, "Data", "Log", "MediaPortal.log")
SECONDS = int(sys.argv[1]) if len(sys.argv) > 1 else 40
FILTER = sys.argv[2].lower() if len(sys.argv) > 2 else ""
START = int(sys.argv[3]) if len(sys.argv) > 3 else 0
END = int(sys.argv[4]) if len(sys.argv) > 4 else 99


def kill() -> None:
    subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                    "Get-Process MediaPortal -ErrorAction SilentlyContinue | Stop-Process -Force"],
                   capture_output=True, text=True, errors="replace")
    time.sleep(3)


def set_theme(text: str, theme: str) -> str:
    if '<section name="theme">' in text:
        return re.sub(r'(<section name="theme">\s*<entry name="name">)[^<]*(</entry>)',
                      lambda m: m.group(1) + theme + m.group(2), text, count=1)
    return text.replace("</profile>",
                        f'  <section name="theme">\n    <entry name="name">{theme}</entry>\n  </section>\n</profile>', 1)


def main() -> None:
    themes = sorted(d for d in os.listdir(os.path.join(SKIN_DIR, "Themes"))
                    if os.path.isdir(os.path.join(SKIN_DIR, "Themes", d)))
    if FILTER and FILTER != "-":
        themes = [t for t in themes if FILTER in t.lower()]
    themes = themes[START:END]
    if not os.path.exists(SKIN_SETTINGS):
        raise SystemExit("SkinSettings.xml fehlt im Testclient")
    shutil.copy2(SKIN_SETTINGS, SKIN_SETTINGS + ".themetest")
    shutil.copy2(CONFIG, CONFIG + ".themetest")
    config_text = re.sub(r'<entry name="name">[^<]*</entry>', '<entry name="name">aMPed</entry>',
                         open(CONFIG, encoding="utf-8").read(), count=1)
    open(CONFIG, "w", encoding="utf-8").write(config_text)
    original = open(SKIN_SETTINGS + ".themetest", encoding="utf-8").read()
    for theme in themes:
        kill()
        open(SKIN_SETTINGS, "w", encoding="utf-8").write(set_theme(original, theme))
        if os.path.exists(LOG):
            os.remove(LOG)
        subprocess.Popen([os.path.join(CLIENT, "MediaPortal", "MediaPortal.exe"), "/windowed"],
                         cwd=os.path.join(CLIENT, "MediaPortal"))
        time.sleep(SECONDS)
        data = open(LOG, encoding="utf-8", errors="replace").read() if os.path.exists(LOG) else ""
        used = re.search(r"Skin is (\S+) using theme (.+)", data)
        print(f"{theme:16} -> {used.group(2).strip() if used else 'KEINE ZEILE'} | ex={data.count(' ex:')}")
    kill()
    shutil.copy2(SKIN_SETTINGS + ".themetest", SKIN_SETTINGS)
    shutil.copy2(CONFIG + ".themetest", CONFIG)


if __name__ == "__main__":
    main()
