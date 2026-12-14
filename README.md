# aMPed for MediaPortal 1.39

Unofficial port of the **aMPed** skin (upstream 3.6.3.2060 by Dadeo and Migue,
released 3 January 2015) to MediaPortal 1.39, x86 and x64.

Origin, rights and the layout of this repository are described in `NOTICE.md`.
The port plan, baseline and test matrix live in `docs/`.

## Status

| Item | Value |
|---|---|
| Current version | 4.0.5 |
| Package | `aMPed-4.0.5.0-MP139.mpe1`, about 122.8 MB |
| Skin files | 3,000+ (XML, media, themes, layouts, font sizes, sounds) |
| Menu plugins | six, rebuilt against the 1.39 assemblies (AnyCPU) |
| 4:3 variants | kept as files, not maintained |

## What the port changes

- Textures capped at 1920 px: 95 images had grown to 2880/4320/6480 px through
  repeated upscale runs and exceeded the MediaPortal texture limit.
- Missing textures added from Titan, MayaHD and Titanius, placeholders where no
  source exists.
- Font names corrected, broken includes removed, window IDs aligned with 1.39.
- `MailTip.xml` added (plugin support, adapted to the aMPed assets).
- Package indexed through MpeCore, `UniqueFileList` matches the file list.
- Verified in isolation: install writes every file, uninstall returns to zero.

## Installation

MediaPortal Configuration, *Extensions -> File -> Install package*, then pick the
`.mpe1`.

## Package build

`tools/` contains the measurement and packaging scripts taken over from the
Titanius port. `docs/PACKAGING.md` describes the pipeline and the checks.

## Rights

This port is unofficial and not connected to the original authors. All rights to
the design, the graphics and the bundled tools remain with the original rights
holders - see `NOTICE.md`.
