# aMPed 4.0 — Paketierung (MPEI)

## Pipeline

1. `python tools/build_template.py` — liest `tree/` (Skin, Tools) und
   `dist/plugins/{x86,x64}` und schreibt `packaging/template.xml`.
2. `_incoming/mpe/MpeIndex.exe packaging/template.xml packaging/indexed.xml` —
   regeneriert die serialisierte `UniqueFileList` mit MpeCore.
3. `python tools/package.py --output dist/aMPed-4.0.0.0-MP139.mpe1` — ZIP mit
   `Installer{CopyFile}/…`-Einträgen plus Beschreibung, danach SHA-256.

## Paketdaten

| Feld | Wert |
|---|---|
| Datei | `dist/aMPed-4.0.0.0-MP139.mpe1` |
| Größe | 46.174.391 B |
| SHA-256 | `dca3e4c95b5e7ee77a37724280d92bf856e02bcc1d12a76a4b781b3665306074` |
| Einträge | 2.636 ZIP-Einträge = 2.635 Dateien + Beschreibung |
| GUID | `2dbc3d05-e7a7-4cc3-b082-a6806dc4c79d` (unverändert) |
| Version | 4.0.0.0 |
| Sections | 4 (Welcome Screen, Tree View Selector, Install Section, Setup Complete) — aus 3.6.3 übernommen |
| Force to uninstall on update | `no` |
| PlatformCompatibility | AnyCPU |
| Plugin-Items | 6 × `PlatformTarget_x86` + 6 × `PlatformTarget_x64` |

## Installation (isoliert geprüft)

`MpeLifecycle3.exe` gegen eine MP-Kopie: 2.621 Skin-Dateien und 6 Plugin-DLLs
wurden geschrieben. Der Uninstall-Schritt dieses Tools greift auf eine
`skin\TITANIUS`-Messung zu und ist für aMPed nicht aussagekräftig — die
Deinstallation wird über den echten MPE-Wizard geprüft.

## Stolpersteine aus Titanius, die hier schon berücksichtigt sind

- `<Sections>` müssen im Paket stehen, sonst schließt der Wizard sofort.
- `Force to uninstall on update = no`, sonst versucht der Wizard eine
  Deinstallation mit leerer Liste.
- `ZipFileName` mit **einem** Backslash: `Installer{CopyFile}\{guid}-name`.
  Zwei Backslashes werden im ZIP zu `//` und der Installer findet die Einträge
  nicht.
- `UniqueFileList` immer mit MpeCore erzeugen, nicht von Hand.
