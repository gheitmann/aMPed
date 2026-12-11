# aMPed — unofficial MediaPortal 1.39 port

Dieses Repository enthält eine portierte Fassung des MediaPortal-1-Skins **aMPed**.

- Original: aMPed 3.6.3.2060 von **Dadeo** und **Migue**, veröffentlicht am 3. Januar 2015
  über team-mediaportal.com (GUID `2dbc3d05-e7a7-4cc3-b082-a6806dc4c79d`).
- Port: Anpassung an MediaPortal 1.39 (x86 und x64), Version 4.0.
- Dieser Port ist **nicht offiziell** und steht in keiner Verbindung zu den
  ursprünglichen Autoren. Alle Rechte am Design, an den Grafiken und an den
  mitgelieferten Werkzeugen liegen bei den ursprünglichen Rechteinhabern.

## Inhalt

| Pfad | Inhalt |
|---|---|
| `tree/skin/aMPed/` | Skin-Dateien (XML, Media, Themes, Layouts, Font Sizes, Sounds) |
| `tree/plugins/windows/` | sechs Menü-Plugins (aMPed, Extra, Game, News, System, Watch Menu) |
| `tree/base/` | `aMPedConfig.exe`, `SetRights.exe` |
| `docs/` | Plan, Baseline, Testmatrix |
| `tools/` | Mess- und Paketierungswerkzeuge (aus dem Titanius-Port übernommen) |

## Status

Port-Plan: `docs/PLAN-1.39.md`. Stand 11.12.2026: Upstream importiert, Portierung
läuft. Die 4:3-Varianten bleiben als Dateien erhalten, werden aber nicht gepflegt.
