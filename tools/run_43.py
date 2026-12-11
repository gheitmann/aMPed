"""Tests the 4:3 variants of aMPed (900x720 and "True 4x3" 960x720).

Copies Font Sizes/<group>/<size>/* into the skin root of the isolated client and
starts MediaPortal once per combination.
Usage: python tools/run_43.py [seconds]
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
BACKUP = os.path.join(CLIENT, "Data", "Skin", "_amped_variant_backup")
CONFIG = os.path.join(CLIENT, "Data", "Config", "MediaPortal.xml")
LOG = os.path.join(CLIENT, "Data", "Log", "MediaPortal.log")
SECONDS = int(sys.argv[1]) if len(sys.argv) > 1 else 50


def kill() -> None:
    subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                    "Get-Process MediaPortal -ErrorAction SilentlyContinue | Stop-Process -Force"],
                   capture_output=True, text=True, errors="replace")
    for _ in range(10):
        time.sleep(2)
        count = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                                "(Get-Process MediaPortal -ErrorAction SilentlyContinue | Measure-Object).Count"],
                               capture_output=True, text=True, errors="replace").stdout.strip()
        if count == "0":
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
    size = re.search(r"Original skin size: (\S+)", data)
    skinname = (re.search(r'Skin is (\S+)', data) or [None, None])[1]
    print(f"{label:26} -> skin={skinname} "
          f"size={size.group(1) if size else '?'} ex={data.count(' ex:')}")


def main() -> None:
    if not os.path.isdir(BACKUP):
        shutil.copytree(SKIN, BACKUP)
    text = open(CONFIG, encoding="utf-8").read()
    open(CONFIG, "w", encoding="utf-8").write(
        re.sub(r'<entry name="name">[^<]*</entry>', '<entry name="name">aMPed</entry>', text, count=1))

    for group in ("4x3", "True 4x3"):
        for size in ("12pt", "15pt", "18pt"):
            copy_tree(BACKUP)
            copy_tree(os.path.join(SRC, "Font Sizes", group, size))
            run(f"{group} / {size}")

    copy_tree(BACKUP)
    kill()


if __name__ == "__main__":
    main()
