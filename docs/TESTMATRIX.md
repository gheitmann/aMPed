# aMPed 4.0 — Testmatrix

Stand 11. Dezember 2026.

## Statisch (`tools/skin_report.py`)

| Prüfung | Ergebnis |
|---|---|
| XML-Dateien | 444 |
| Parse-Fehler | 0 |
| Fenster-IDs | 291 |
| Unaufgelöste Texturen | 10 (alle plugin-provided: 8 GameMenu-Logos, RSS-Thumb, Wetter-Kanal) |
| Unbekannte Fonts | 0 |
| Fehlende Includes/Imports | 0 |
| Fenster-ID-Abweichungen zu 1.39 | 0 |

## Laufzeit, x64-Testclient

| Test | Ergebnis |
|---|---|
| Fenster 1, 2, 4, 6, 501, 510 | Skin aMPed, 0 Typfehler, 48–52 Engine-Warnungen |
| Themen 14/14 | geladen, 0 Typfehler |
| Layouts Touch / Vintage / revaMPed | geladen, 0 Typfehler |
| Fontgrößen 12 / 15 / 18 pt | geladen, 0 Typfehler |
| Menü-Plugin aMPed Menu (x64) | Fenster 88887 öffnet, PluginManager trägt es ein |

## Echte Installation (elevated, 11.12.2026)

`tools/MpeRealAmped.cs`, x64, gegen `ProgramData\…\MediaPortal` und
`Program Files\…\MediaPortal`:

```
is64=True
install: files=2621 rating=True plugins=39 registered=2744
uninstall: files=0 ampedMenu=False
registration removed
```

| Prüfung | Ergebnis |
|---|---|
| Skin-Dateien | 2.621 |
| `DialogUserRating.xml` | vorhanden |
| Plugin-DLLs (vorher 33) | 39 → 33 nach dem Uninstall |
| Uninstall | Skin-Ordner entfernt, `aMPed Menu.dll` entfernt |
| Registry | GUID-Eintrag entfernt, keine Reste |

## Offen

- Wizard-Durchlauf mit dem MPEI (Sections/Force sind vorbereitet, aber der
  GUI-Weg wurde noch nicht durchgeklickt)
- Theme-Wechsel über die MP-GUI (bisher über `SkinSettings.xml` gesetzt)
- Live-TV/Radio, echte Medienwiedergabe

## Architektur-Bedingung der Plugins (isoliert, 12.12.2026)

Gleiches Paket, zwei Prozessarchitekturen, Ziel = MP-Kopie:

| Lauf | pluginArch | Skin-Dateien | Plugins | Uninstall |
|---|---|---|---|---|
| x86-Prozess | **x86** | 2.621 | 6 | 0 Dateien, Registrierung entfernt |
| x64-Prozess | **x64** | 2.621 | 6 | 0 Dateien, Registrierung entfernt |

Damit ist belegt: `Condition="PlatformTarget_x86|x64"` wählt im Installer das
passende Plugin-Set, und das Paket enthält keine doppelten Ziele.

## 4:3-Varianten (Nachtrag 12.12.2026)

| Variante / Größe | Skin | Skin-Größe | Typfehler |
|---|---|---|---|
| 4x3 / 12, 15, 18 pt | aMPed | 900x720 | 0 |
| True 4x3 / 12, 15, 18 pt | aMPed | 960x720 | 0 |
| 4x3 / 12 pt, Fenster 1 (Home) | aMPed | 900x720 | 0 (48 Engine-Warnungen) |

Statische Prüfung der Varianten-Dateien: keine fehlenden Texturen (nur der
Platzhalter `-` in zwei 16x9-`references.xml`). Am Paket ändert sich nichts —
die 4:3-Dateien waren bereits enthalten, `aMPed-4.0.0.0-MP139.mpe1` bleibt gültig.
