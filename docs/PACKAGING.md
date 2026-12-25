# aMPed 4.0 - packaging (MPEI)

## Pipeline

1. `python tools/build_template.py` - reads `tree/` (skin, tools) and
   `dist/plugins/{x86,x64}` and writes `packaging/template.xml`.
2. `_incoming/mpe/MpeIndex.exe packaging/template.xml packaging/indexed.xml` -
   regenerates the serialized `UniqueFileList` with MpeCore.
3. `python tools/package.py --output dist/aMPed-4.1.2.0-MP139-1080.mpe1` - ZIP with
   `Installer{CopyFile}/...` entries plus the manifest, then SHA-256.

## Package data

| Field | Value |
|---|---|
| File | `dist/aMPed-4.1.2.0-MP139-1080.mpe1` |
| Size | 134,081,061 B |
| SHA-256 | `61f585deb4a9e9a99413a60cf0520439540d560d2a1bd26f012cb9b2a039a063` |
| Entries | 3,060 ZIP entries = 3,059 files + manifest |
| GUID | `2dbc3d05-e7a7-4cc3-b082-a6806dc4c79d` (unchanged) |
| Version | 4.1.2.0 |
| Sections | 4 (Welcome Screen, Tree View Selector, Install Section, Setup Complete) - taken over from 3.6.3 |
| Force to uninstall on update | `no` |
| PlatformCompatibility | AnyCPU |
| Plugin items | 6 x `PlatformTarget_x86` + 6 x `PlatformTarget_x64` |

## Installation (verified in isolation)

`MpeLifecycle3.exe` against a MediaPortal copy: 2,621 skin files and 6 plugin
DLLs were written. The uninstall step of that tool relies on a
`skin\TITANIUS` measurement and is not meaningful for aMPed - uninstallation is
verified through the real MPE wizard.

## Titanius pitfalls already handled here

- `<Sections>` must be present in the package, otherwise the wizard closes
  immediately.
- `Force to uninstall on update = no`, otherwise the wizard tries an
  uninstallation with an empty list.
- `ZipFileName` with **one** backslash: `Installer{CopyFile}\{guid}-name`.
  Two backslashes become `//` inside the ZIP and the installer cannot find the
  entries.
- Always generate `UniqueFileList` with MpeCore, never by hand.
