"""Start the isolated x64 client directly in one window and collect skin metrics.

Usage: python tools/run_window.py <window-id> [seconds]
Prints one JSON line: skin name, type errors, missing-control count for the
target window, and whether the window failed to open. Restores the original
MediaPortal.xml afterwards.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time

CLIENT = os.environ.get(
    "MP_TEST_CLIENT",
    r"C:\Users\49152\Documents\Codex\Testmedien\MediaPortal\runtime-test",
)
CONFIG = os.path.join(CLIENT, "Data", "Config", "MediaPortal.xml")
BACKUP = os.path.join(CLIENT, "Data", "Config", "MediaPortal.xml.windowtest")
LOG = os.path.join(CLIENT, "Data", "Log", "MediaPortal.log")


def close_client() -> None:
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command",
         "Get-Process MediaPortal -ErrorAction SilentlyContinue | Stop-Process -Force; "
         "Start-Sleep -Seconds 3; (Get-Process MediaPortal -ErrorAction SilentlyContinue | Measure-Object).Count"],
        capture_output=True, text=True, errors="replace")


def main() -> None:
    window = sys.argv[1]
    wait = int(sys.argv[2]) if len(sys.argv) > 2 else 75
    close_client()
    if not os.path.exists(BACKUP):
        shutil.copy2(CONFIG, BACKUP)
    text = open(BACKUP, encoding="utf-8").read()
    skin = os.environ.get("MP_SKIN", "TITANIUS")
    text = re.sub(r'<entry name="name">[^<]*</entry>',
                  f'<entry name="name">{skin}</entry>', text, count=1)
    text = re.sub(r'<entry name="startbasichome">[^<]*</entry>',
                  '<entry name="startbasichome">no</entry>', text)
    text = re.sub(r'<entry name="lastactivemodule">[^<]*</entry>',
                  f'<entry name="lastactivemodule">{window}</entry>', text)
    open(CONFIG, "w", encoding="utf-8").write(text)

    if os.path.exists(LOG):
        os.remove(LOG)
    subprocess.Popen([os.path.join(CLIENT, "MediaPortal", "MediaPortal.exe"), "/windowed"],
                     cwd=os.path.join(CLIENT, "MediaPortal"))
    time.sleep(wait)

    data = open(LOG, encoding="utf-8", errors="replace").read() if os.path.exists(LOG) else ""
    missing = re.findall(r"OnWindowLoaded: '([^']+)' is missing control id", data)
    target = [name for name in missing if name.lower().endswith(f"{window}.xml")]
    result = {
        "window": window,
        "skin": (re.search(r"Main: Skin is ([^ ]+)", data) or [None, None])[1],
        "type_errors": data.count(" ex:"),
        "missing_total": len(missing),
        "not_found": f"Could not find window {window}" in data,
        "log_lines": data.count("\n"),
    }
    close_client()
    shutil.copy2(BACKUP, CONFIG)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
