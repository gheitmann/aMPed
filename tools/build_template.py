"""Build the MediaPortalExtension.xml template for aMPed 4.0 (MP 1.39).

Payload: the aMPed skin tree, aMPedConfig/SetRights, and the six menu plugins as
separate items for x86 and x64 (Condition PlatformTarget_*). Sections, icon and
the "force uninstall" flag are taken from the original 3.6.3 package.
"""
from __future__ import annotations

import copy
import os
import uuid
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = os.path.join(ROOT, "tree")
DIST = os.path.join(ROOT, "dist", "plugins")
ORIGINAL = os.path.join(ROOT, "_incoming", "aMPed-3.6.3.2060.mpe1")
OUT = os.path.join(ROOT, "packaging", "template.xml")
NS = uuid.UUID("2dbc3d05-e7a7-4cc3-b082-a6806dc4c79d")

SKIN_DEST = r"%Skin%\aMPed"
BASE_DEST = r"%Base%"
PLUGIN_DEST = r"%Plugins%\windows"


def payload() -> list[tuple[str, str, str | None]]:
    """(local file, destination, condition)"""
    files: list[tuple[str, str, str | None]] = []
    skin = os.path.join(TREE, "skin", "aMPed")
    for dirpath, _, names in os.walk(skin):
        for name in sorted(names):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, skin)
            files.append((relpath(full), SKIN_DEST + "\\" + rel, None))

    base = os.path.join(TREE, "base")
    for name in sorted(os.listdir(base)):
        full = os.path.join(base, name)
        if os.path.isfile(full):
            files.append((relpath(full), BASE_DEST + "\\" + name, None))

    for platform, condition in (("x86", "PlatformTarget_x86"), ("x64", "PlatformTarget_x64")):
        folder = os.path.join(DIST, platform)
        for name in sorted(os.listdir(folder)):
            files.append((relpath(os.path.join(folder, name)),
                          PLUGIN_DEST + "\\" + name, condition))
    return sorted(files, key=lambda item: (item[1].lower(), item[2] or ""))


def relpath(path: str) -> str:
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def version(parent: ET.Element, major: int, minor: int, build_no: int, revision: int) -> ET.Element:
    for tag, value in (("Major", major), ("Minor", minor), ("Build", build_no), ("Revision", revision)):
        ET.SubElement(parent, tag).text = str(value)
    return parent


def dependency(items: ET.Element, kind: str, minimum, maximum, warn_only: bool, message: str) -> None:
    item = ET.SubElement(items, "DependencyItem")
    ET.SubElement(item, "Type").text = kind
    ET.SubElement(item, "Id")
    version(ET.SubElement(item, "MinVersion"), *minimum)
    version(ET.SubElement(item, "MaxVersion"), *maximum)
    ET.SubElement(item, "WarnOnly").text = "true" if warn_only else "false"
    ET.SubElement(item, "Message").text = message
    ET.SubElement(item, "Name").text = kind
    ET.SubElement(item, "Condition").text = "None"


def original_sections() -> ET.Element:
    with zipfile.ZipFile(ORIGINAL) as archive:
        root = ET.fromstring(archive.read("MediaPortalExtension.xml"))
    return copy.deepcopy(root.find("Sections"))


def main() -> None:
    files = payload()
    root = ET.Element("PackageClass")
    ET.SubElement(root, "Version").text = "2.0"

    dependencies = ET.SubElement(root, "Dependencies")
    dep_items = ET.SubElement(dependencies, "Items")
    message = ("aMPed 4.1.5 targets MediaPortal 1.39. Other MP1 releases are unverified; "
               "continue only if the skin engine is available.")
    dependency(dep_items, "MediaPortal", (1, 4, 0, 0), (1, 999, 999, 999), True, message)
    dependency(dep_items, "Installer", (1, 4, 0, 0), (1, 999, 999, 999), True, message)
    dependency(dep_items, "Skin", (1, 4, 0, 0), (1, 4, 0, 0), False,
               "Requires MP skin engine 1.4.0.0.")

    root.append(original_sections())

    general = ET.SubElement(root, "GeneralInfo")
    ET.SubElement(general, "Name").text = "aMPed 4.1.5 (MP 1.39, 1080p)"
    ET.SubElement(general, "Id").text = str(NS)
    ET.SubElement(general, "Author").text = "Dadeo, Migue; 1.39 port by gheitmann"
    ET.SubElement(general, "HomePage").text = "https://github.com/gheitmann/aMPed"
    ET.SubElement(general, "ForumPage").text = "https://forum.team-mediaportal.com/forums/amped.495/"
    ET.SubElement(general, "UpdateUrl")
    version(ET.SubElement(general, "Version"), 4, 1, 5, 0)
    ET.SubElement(general, "ExtensionDescription").text = (
        "aMPed - the alternative skin with multiple layouts, font sizes and 14 themes. "
        "Unofficial MediaPortal 1.39 port (x86 and x64), original design by Dadeo and Migue.")
    ET.SubElement(general, "VersionDescription").text = (
        "4.1.5: myextensions2.xml carries the invisible MPEIPlugin compatibility stub controls (10 Show Only Stable, 11 Show Only Compatible, 9 Check for Updates where missing). 4.1.4: myprograms.xml adapted to the 1.39 MyPrograms layout contract: the layout and views menu buttons are menubuttons (controls 2 and 5), refresh is control 4 and the window carries the invisible sort button stub (control 3). "
        "4.1.3: myEmulators.xml carries the invisible compatibility stub controls (9 headerText, "
        "40 text_description, 101-110 starimage1-10) that the MyEmulators plugin layout defines. "
        "4.1.2: FritzManager.xml carries the FritzBox Feed label control (4711) that the plugin layout "
        "defines. "
        "4.1.1: ships the plugin layouts and media the skin owns - 419 files from the plugin "
        "packages (VeraControl, MyPipes, Frustration, ClickfinderProgramGuide, MySports, Trakt, "
        "MyFilms, MyHexxagon, MyVideoImporter, MP-TVSeries, DownloadCentral, MovingPictures and "
        "28 more), plus compatibility stub controls in movingpictures.xml and TVSeries.xml. "
        "4.1.0: full 1080p layout. The skin coordinate space was moved from 1280x720 to "
        "1920x1080, based on the aMPed HD layout conversion posted by 2BitSculptor in the "
        "forum (all 439 xml files, including his manual corrections in references, fonts, "
        "imdb+, trakt and tvseries settings); combined with the 1.5x upscaled artwork of "
        "4.0.x this now maps 1:1 to a 1080p screen. "
        "4.0.5: textures capped at 1920 px (mosaic fix). 4.0.4: the last 25 large PNGs via ESRGAN. "
        "4.0.3: pngquant optimisation (66 MB saved) and backdrop ESRGAN. "
        "4.0.2: all graphics via Real-ESRGAN. 4.0.1: 1080p asset refresh. "
        "4.0: MediaPortal 1.39 port, added 1.39 core windows (DialogUserRating, PictureExifInfo, "
        "myNotifier, VolumeOverlay, settings_Extras), fixed window IDs, fonts and textures, "
        "rebuilt the six menu plugins for x86 and x64.")
    ET.SubElement(general, "DevelopmentStatus").text = "Stable"
    ET.SubElement(general, "OnlineLocation")
    ET.SubElement(general, "ReleaseDate").text = "2026-12-25T00:00:00"
    ET.SubElement(general, "Tags").text = "skin,hometheater,4themes"
    ET.SubElement(general, "Location")
    ET.SubElement(general, "PlatformCompatibility").text = "AnyCPU"

    params = ET.SubElement(general, "Params")
    param_items = ET.SubElement(params, "Items")
    for name, value, kind in (("Icon", "", "File"),
                              ("Online Icon", "", "String"),
                              ("Configuration file", "", "Template"),
                              ("Online Screenshots", "", "String"),
                              ("Force to uninstall on update", "no", "Bool")):
        param = ET.SubElement(param_items, "SectionParam", Name=name)
        ET.SubElement(param, "Value").text = value
        ET.SubElement(param, "ValueType").text = kind

    groups = ET.SubElement(root, "Groups")
    items = ET.SubElement(groups, "Items")
    for group_name, description in (
        ("Skin files", "Skin, themes, layouts, fonts and media"),
        ("Plugins", "Six menu plugins, architecture selected by installer condition"),
        ("Tools", "aMPedConfig and SetRights"),
    ):
        group = ET.SubElement(items, "GroupItem", Name=group_name)
        ET.SubElement(group, "DisplayName").text = group_name
        ET.SubElement(group, "DefaulChecked").text = "true"
        ET.SubElement(group, "Description").text = description
        file_items = ET.SubElement(ET.SubElement(group, "Files"), "Items")
        for local, destination, condition in files:
            if group_name == "Skin files" and not destination.startswith(SKIN_DEST):
                continue
            if group_name == "Plugins" and not destination.startswith(PLUGIN_DEST):
                continue
            if group_name == "Tools" and not destination.startswith(BASE_DEST):
                continue
            name = os.path.basename(local)
            attrs = {"InstallType": "CopyFile", "SystemFile": "false", "Modified": "true"}
            if condition:
                attrs["Condition"] = condition
            item = ET.SubElement(file_items, "FileItem", **attrs)
            ET.SubElement(item, "Param1")
            option = "NeverOverwrite" if name.lower() in ("skinsettings.xml", "amped.settings.xml") else "AlwaysOverwrite"
            ET.SubElement(item, "UpdateOption").text = option
            ET.SubElement(item, "LocalFileName").text = local
            uid = uuid.uuid5(NS, local)
            ET.SubElement(item, "ZipFileName").text = f"Installer{{CopyFile}}\\{{{uid}}}-{name}"
            ET.SubElement(item, "DestinationFilename").text = destination

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    ET.ElementTree(root).write(OUT, encoding="utf-8", xml_declaration=True)
    print(f"{len(files)} payload entries -> {OUT}")


if __name__ == "__main__":
    main()
