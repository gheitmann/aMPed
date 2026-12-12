"""Registers installed skins in MediaPortal's InstalledExtensions.xml.

The installer API used by tools/MpeInstall.cs copies files and writes the
per-extension folder, but does not persist the extension entry. This script adds
the package description (as the MPE wizard does) so the skins appear as installed
and can be uninstalled through the Extensions Manager.
"""
from __future__ import annotations

import copy
import os
import shutil
import time
import xml.etree.ElementTree as ET
import zipfile

ROOT = r"C:\ProgramData\Team MediaPortal\MediaPortal\Installer (x64)\V2"
TARGET = os.path.join(ROOT, "InstalledExtensions.xml")
PACKAGES = [
    (r"C:\OpenCode\aMPed\dist\aMPed-4.0.4.0-MP139.mpe1", "2dbc3d05-e7a7-4cc3-b082-a6806dc4c79d"),
    (r"C:\OpenCode\Titanius\dist\TITANIUS-1.8.0.2-MP139.mpe1", "57c02e19-815d-4dd1-93f2-fc90d61b5eaf"),
]


def main() -> None:
    shutil.copy2(TARGET, TARGET + ".bak-register-" + time.strftime("%Y%m%d-%H%M%S"))
    tree = ET.parse(TARGET)
    root = tree.getroot()
    items = root.find("Items")
    if items is None:
        items = ET.SubElement(root, "Items")
    existing = {gi.findtext("Id") for gi in items.iter("GeneralInfo")}

    added = 0
    for package, guid in PACKAGES:
        if guid in existing:
            print(f"{guid}: schon eingetragen")
            continue
        with zipfile.ZipFile(package) as archive:
            description = ET.fromstring(archive.read("MediaPortalExtension.xml"))
        node = copy.deepcopy(description)
        node.tag = "PackageClass"
        general = node.find("GeneralInfo")
        if general is not None:
            location = general.find("Location")
            if location is None:
                location = ET.SubElement(general, "Location")
            location.text = package
        items.append(node)
        added += 1
        print(f"{guid}: hinzugefügt ({general.findtext('Name') if general is not None else '?'})")

    tree.write(TARGET, encoding="utf-8", xml_declaration=True)
    check = ET.parse(TARGET).getroot()
    names = [gi.findtext("Name") for gi in check.iter("GeneralInfo")]
    print(f"{added} Einträge ergänzt, jetzt {len(names)}: {names}")


if __name__ == "__main__":
    main()
