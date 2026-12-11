"""Tests aMPed layout and font-size variants in the isolated x64 client.

aMPedConfig normally copies the chosen files into the skin root; this script does
the same: Layouts/BasicHome/<layout>/* -> skin root, Font Sizes/16x9/<size>/* ->
skin root, then starts MediaPortal once per combination and reads the log.
Usage: python tools/run_variants.py [seconds]
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tree", "skin", "aMPed")
CLIENT = r"C:\Users\49152\Documents\Codex\Testmedien\MediaPortal\runtime-test"
SKIN = os.path.join(CLIENT, "Data", "Skin", "aMPed")
CONFIG = os.path.join(CLIENT, "Data", "Config", "MediaPortal.xml")
LOG = os.path.join(CLIENT, "Data", "Log", "MediaPortal.log")
SECONDS = int(sys.argv[1]) if len(sys.argv) > 1 else 45


def kill() -> None:
    subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                    "Get-Process MediaPortal -ErrorAction SilentlyContinue | Stop-Process -Force"],
                   capture_output=True, text=True, errors="replace")
    for _ in range(10):
        time.sleep(2)
        out = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                              "(Get-Process MediaPortal -ErrorAction SilentlyContinue | Measure-Object).Count"],
                             capture_output=True, text=True, errors="replace").stdout.strip()
        if out == "0":
            return


def copy_tree(src: str) -> None:
    for name in os.listdir(src):
        path = os.path.join(src, name)
        if os.path.isfile(path):
            shutil.copy2(path, os.path.join(SKIN, name))


def run(label: str) -> None:
    kill()
    if os.path.exists(LOG):
        os.remove(LOG)
    subprocess.Popen([os.path.join(CLIENT, "MediaPortal", "MediaPortal.exe"), "/windowed"],
                     cwd=os.path.join(CLIENT, "MediaPortal"))
    time.sleep(SECONDS)
    data = open(LOG, encoding="utf-8", errors="replace").read() if os.path.exists(LOG) else ""
    skin = (re.search(r"Skin is (\S+)", data) or [None, None])[1]
    print(f"{label:28} -> skin={skin} ex={data.count(' ex:')} lines={data.count(chr(10))}")


def main() -> None:
    backups = os.path.join(CLIENT, "Data", "Skin", "_amped_variant_backup")
    if not os.path.isdir(backups):
        shutil.copytree(SKIN, backups)
    text = open(CONFIG, encoding="utf-8").read()
    open(CONFIG, "w", encoding="utf-8").write(
        re.sub(r'<entry name="name">[^<]*</entry>', '<entry name="name">aMPed</entry>', text, count=1))

    layouts = ["Touch", "Vintage", "revaMPed"]
    for layout in layouts:
        copy_tree(backups)
        copy_tree(os.path.join(SRC, "Layouts", "BasicHome", layout))
        copy_tree(os.path.join(SRC, "Font Sizes", "16x9", "12pt"))
        run(f"Layout {layout} / 12pt")

    for size in ["12pt", "15pt", "18pt"]:
        copy_tree(backups)
        copy_tree(os.path.join(SRC, "Font Sizes", "16x9", size))
        run(f"Layout Standard / {size}")

    copy_tree(backups)
    kill()


if __name__ == "__main__":
    main()
