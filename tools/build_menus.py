"""Builds the six aMPed menu plugins for MediaPortal 1.39 (x86 and x64).

Each plugin is a single C# file in src/plugins, the icons were extracted from the
original DLLs into src/AmpedMenus/res/<plugin>. Output: dist/plugins/<platform>/.
"""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "AmpedMenus")
RES = os.path.join(ROOT, "src", "AmpedMenus", "res")
DIST = os.path.join(ROOT, "dist", "plugins")
MP = r"C:\Program Files\Team MediaPortal\MediaPortal"
CSC = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"

# Datei -> (Ausgabename, Ressourcenordner, Namespace für die Resource-Namen)
PLUGINS = {
    "aMPedMenu.cs": ("aMPed Menu.dll", "aMPedMenu", "aMPedMenuPlugin"),
    "ExtraMenu.cs": ("Extra Menu.dll", "ExtraMenu", "ExtraMenuPlugin"),
    "GameMenu.cs": ("Game Menu.dll", "GameMenu", "GameMenuPlugin"),
    "NewsMenu.cs": ("News Menu.dll", "NewsMenu", "NewsMenuPlugin"),
    "SystemMenu.cs": ("System Menu.dll", "SystemMenu", "SystemMenuPlugin"),
    "WatchMenu.cs": ("Watch Menu.dll", "WatchMenu", "WatchMenuPlugin"),
}


def build(source: str, name: str, res_dir: str, ns: str, platform: str) -> bool:
    out_dir = os.path.join(DIST, platform)
    os.makedirs(out_dir, exist_ok=True)
    args = [CSC, "/nologo", "/target:library", f"/platform:{platform}",
            f"/out:{os.path.join(out_dir, name)}",
            f"/r:{os.path.join(MP, 'Core.dll')}",
            f"/r:{os.path.join(MP, 'Utils.dll')}",
            f"/r:{os.path.join(MP, 'Common.Utils.dll')}",
            "/r:System.Windows.Forms.dll", "/r:System.Drawing.dll",
            f"/resource:{os.path.join(RES, res_dir, 'aMPedLogo.png')},{ns}.Images.aMPedLogo.png",
            f"/resource:{os.path.join(RES, res_dir, 'aMPedLogoDim.png')},{ns}.Images.aMPedLogoDim.png",
            os.path.join(SRC, source)]
    result = subprocess.run(args, capture_output=True, text=True, errors="replace")
    if result.returncode != 0:
        print(result.stdout + result.stderr)
        return False
    print(f"  {platform:4} {name:18} {os.path.getsize(os.path.join(out_dir, name)):>6} B")
    return True


def main() -> None:
    ok = True
    for platform in ("x86", "x64"):
        print(f"{platform}:")
        for source, (name, res_dir, ns) in PLUGINS.items():
            ok &= build(source, name, res_dir, ns, platform)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
