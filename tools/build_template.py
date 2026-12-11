"""Build the MediaPortalExtension.xml template for TITANIUS 1.8 (MP 1.39).

Reads the reconstructed skin tree and writes packaging/template.xml with one
CopyFile entry per payload file. The serialized UniqueFileList is added
afterwards by tools/MpeIndex (MpeCore), exactly like the Backdrop workflow.
"""
from __future__ import annotations

import os
import uuid
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = os.path.join(ROOT, "tree")
OUT = os.path.join(ROOT, "packaging", "template.xml")
NS = uuid.UUID("57c02e19-815d-4dd1-93f2-fc90d61b5eaf")

DESTINATIONS = [
    ("skin/TITANIUS/", r"%Skin%\TITANIUS"),
    ("fonts/", r"%Fonts%"),
    ("data/thumbs/", r"%Config%\thumbs"),
    ("base/plugins/process/", r"%Base%\plugins\process"),
]


def build() -> list[tuple[str, str]]:
    files: list[tuple[str, str]] = []
    for local_root, destination in DESTINATIONS:
        base = os.path.join(TREE, local_root.replace("/", os.sep))
        for dirpath, _, names in os.walk(base):
            for name in sorted(names):
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, base).replace(os.sep, "\\")
                local = os.path.relpath(full, ROOT).replace(os.sep, "/")
                files.append((local, destination + "\\" + rel))
    return sorted(files, key=lambda x: x[1].lower())


def version(parent: ET.Element, major: int, minor: int, build_no: int, revision: int) -> ET.Element:
    for tag, value in (("Major", major), ("Minor", minor), ("Build", build_no), ("Revision", revision)):
        ET.SubElement(parent, tag).text = str(value)
    return parent


def dependency(items: ET.Element, kind: str, minimum: tuple[int, int, int, int],
               maximum: tuple[int, int, int, int], warn_only: bool, message: str) -> None:
    item = ET.SubElement(items, "DependencyItem")
    ET.SubElement(item, "Type").text = kind
    ET.SubElement(item, "Id")
    version(ET.SubElement(item, "MinVersion"), *minimum)
    version(ET.SubElement(item, "MaxVersion"), *maximum)
    ET.SubElement(item, "WarnOnly").text = "true" if warn_only else "false"
    ET.SubElement(item, "Message").text = message
    ET.SubElement(item, "Name").text = kind
    ET.SubElement(item, "Condition").text = "None"


def main() -> None:
    files = build()
    root = ET.Element("PackageClass")
    ET.SubElement(root, "Version").text = "2.0"

    dependencies = ET.SubElement(root, "Dependencies")
    dep_items = ET.SubElement(dependencies, "Items")
    message = ("TITANIUS targets MediaPortal 1.39. Other MP1 releases are unverified; "
               "continue only if the skin engine is available.")
    dependency(dep_items, "MediaPortal", (1, 4, 0, 0), (1, 999, 999, 999), True, message)
    dependency(dep_items, "Installer", (1, 4, 0, 0), (1, 999, 999, 999), True, message)
    dependency(dep_items, "Skin", (1, 4, 0, 0), (1, 4, 0, 0), False,
               "Requires MP skin engine 1.4.0.0.")

    general = ET.SubElement(root, "GeneralInfo")
    ET.SubElement(general, "Name").text = "TITANIUS 1.8 (MP 1.39)"
    ET.SubElement(general, "Id").text = str(NS)
    ET.SubElement(general, "Author").text = "powermarcel10; 1.39 port by gheitmann"
    ET.SubElement(general, "HomePage").text = "https://github.com/gheitmann/Titanius"
    ET.SubElement(general, "ForumPage").text = "https://forum.team-mediaportal.com/forums/titanius.674/"
    ET.SubElement(general, "UpdateUrl")
    version(ET.SubElement(general, "Version"), 1, 8, 0, 0)
    ET.SubElement(general, "ExtensionDescription").text = (
        "TITANIUS - community skin based on Titan, ported to MediaPortal 1.39 (x86 and x64). "
        "Unofficial compatibility port, original design by powermarcel10.")
    ET.SubElement(general, "VersionDescription").text = (
        "MP 1.39 port: corrected window IDs, added 1.39 core windows, OSD speed indicators, "
        "font definitions and reference cleanup.")
    ET.SubElement(general, "DevelopmentStatus").text = "Stable"
    ET.SubElement(general, "OnlineLocation")
    ET.SubElement(general, "ReleaseDate").text = "2026-12-11T00:00:00"
    ET.SubElement(general, "Tags").text = "skin,hometheater,hd"
    ET.SubElement(general, "Location")
    platforms = ET.SubElement(general, "PlatformCompatibility")
    platforms.text = "AnyCPU"

    groups = ET.SubElement(root, "Groups")
    items = ET.SubElement(groups, "Items")
    group = ET.SubElement(items, "GroupItem", Name="TITANIUS files")
    ET.SubElement(group, "DisplayName").text = "TITANIUS files"
    ET.SubElement(group, "DefaulChecked").text = "true"
    ET.SubElement(group, "Description").text = "Skin, themes, fonts, thumbs and translation plugin"
    file_items = ET.SubElement(ET.SubElement(group, "Files"), "Items")

    for local, destination in files:
        name = os.path.basename(local.replace("/", os.sep))
        item = ET.SubElement(file_items, "FileItem", InstallType="CopyFile",
                             SystemFile="false", Modified="true")
        ET.SubElement(item, "Param1")
        option = "NeverOverwrite" if name.lower() == "skinsettings.xml" else "AlwaysOverwrite"
        ET.SubElement(item, "UpdateOption").text = option
        ET.SubElement(item, "LocalFileName").text = local
        uid = uuid.uuid5(NS, local)
        ET.SubElement(item, "ZipFileName").text = f"Installer{{CopyFile}}\\{{{uid}}}-{name}"
        ET.SubElement(item, "DestinationFilename").text = destination

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    ET.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    print(f"{len(files)} payload entries -> {OUT}")
    for local, destination in files[:3]:
        print("  ", destination)


if __name__ == "__main__":
    main()
