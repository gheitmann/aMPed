"""Build an .mpe1 from a skin tree using aMPed's proven description skeleton.

Usage:
  python tools/build_mpe1_from_template.py --skin-dir <dir> --name Apollo \
    --guid <guid> --version 1.2.0.0 --output dist/Apollo-1.2.0.0-MP139.mpe1 \
    [--extra "<local>=<dest>" ...]

The skeleton (FileItem attributes, GroupItem, Sections) is cloned from
packaging/template.xml so MpeCore accepts the description; only values change.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import os
import subprocess
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

SKELETON = Path(__file__).resolve().parents[1] / "packaging" / "template.xml"
INDEXER = Path(__file__).resolve().parents[1] / "_incoming" / "mpe" / "MpeIndex.exe"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skin-dir", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--guid", required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--author", default="")
    ap.add_argument("--homepage", default="")
    ap.add_argument("--forum", default="")
    ap.add_argument("--description", default="")
    ap.add_argument("--version-notes", default="")
    ap.add_argument("--release-date", default="")
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    skin_dir = Path(args.skin_dir).resolve()
    repo = skin_dir.parent
    for candidate in skin_dir.parents:
        if (candidate / ".git").exists():
            repo = candidate
            break

    tree = ET.parse(SKELETON)
    root = tree.getroot()

    # GeneralInfo
    gen = root.find("GeneralInfo")
    gen.find("Name").text = args.name
    gen.find("Id").text = args.guid
    gen.find("Author").text = args.author
    gen.find("HomePage").text = args.homepage
    gen.find("ForumPage").text = args.forum
    gen.find("ExtensionDescription").text = args.description
    gen.find("VersionDescription").text = args.version_notes
    gen.find("ReleaseDate").text = args.release_date
    version = gen.find("Version")
    for key, value in zip(("Major", "Minor", "Build", "Revision"), args.version.split(".")):
        version.find(key).text = value

    # Sections: eigenes Paket, keine aMPed-Texte
    for param in root.iter("SectionParam"):
        name = param.get("Name")
        if name == "Header text":
            param.find("Value").text = f"Welcome to the [{args.name}] Installer."
        elif name == "Description":
            param.find("Value").text = (
                f"This will install {args.name} version {args.version} for MediaPortal 1.39.\n"
                "Close MediaPortal before continuing."
            )

    files = []
    for path in sorted(skin_dir.rglob("*")):
        if path.is_file():
            rel = path.relative_to(skin_dir).as_posix()
            update = "NeverOverwrite" if rel.lower() == "skinsettings.xml" else "AlwaysOverwrite"
            files.append((os.path.relpath(path, repo).replace(os.sep, "/"),
                          f"%Skin%\\{args.name}\\{rel.replace('/', chr(92))}", update))
    for spec in args.extra:
        local, dest = spec.split("=", 1)
        files.append((os.path.relpath(local, repo).replace(os.sep, "/"), dest, "AlwaysOverwrite"))

    groups_items = root.find("./Groups/Items")
    group = groups_items.find("GroupItem")
    for other in list(groups_items):
        if other is not group:
            groups_items.remove(other)
    group.set("Name", "Skin files")
    if group.find("DisplayName") is not None:
        group.find("DisplayName").text = f"{args.name} skin"
    if group.find("Description") is not None:
        group.find("Description").text = f"{args.name} skin files"
    container = group.find("./Files/Items")
    base_item = copy.deepcopy(container.find("FileItem"))
    for child in list(container):
        container.remove(child)

    for local, dest, update in files:
        item = copy.deepcopy(base_item)
        item.find("UpdateOption").text = update
        item.find("LocalFileName").text = local
        archive_name = "{CopyFile}\\" + "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, local)) + "}-" + os.path.basename(local)
        item.find("ZipFileName").text = "Installer" + archive_name
        item.find("DestinationFilename").text = dest
        container.append(item)

    work = Path(tempfile.mkdtemp(prefix="mpe1-"))
    template = work / "template.xml"
    tree.write(template, encoding="utf-8", xml_declaration=True)
    indexed = work / "indexed.xml"
    result = subprocess.run([str(INDEXER), str(template), str(indexed)], capture_output=True, text=True, cwd=str(repo))
    if not indexed.exists():
        sys.exit(f"MpeIndex fehlgeschlagen rc={result.returncode} {result.stdout} {result.stderr}")

    final = ET.parse(indexed).getroot()
    entries = final.findall("./Groups/Items/GroupItem/Files/Items/FileItem")
    unique = final.findall("./UniqueFileList/Items/FileItem")
    if len(entries) != len(unique) or not unique:
        sys.exit(f"Index unvollständig: {len(entries)} Dateien, {len(unique)} indiziert")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for entry in entries:
            local = entry.findtext("LocalFileName")
            source = repo / local
            if not source.is_file():
                sys.exit(f"fehlt: {local}")
            name = (entry.findtext("ZipFileName") or "").replace("\\", "/")
            archive.writestr(name, source.read_bytes())
        archive.writestr("MediaPortalExtension.xml", ET.tostring(final, encoding="utf-8", xml_declaration=True))

    with zipfile.ZipFile(output) as archive:
        if len(archive.namelist()) != len(entries) + 1:
            sys.exit("Zip passt nicht zur Dateiliste")
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    Path(str(output) + ".sha256").write_text(f"{digest}  {output.name}\n", encoding="utf-8")
    print(f"{output} | {output.stat().st_size} B | {len(entries)} Dateien | UniqueFileList {len(unique)}")
    print(f"SHA256 {digest}")


if __name__ == "__main__":
    main()
