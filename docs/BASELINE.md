# aMPed — Baseline gegen MediaPortal 1.39

Stand 11. Dezember 2026, Client `runtime-test` (x64, MP 1.39), Skin aus
`tree/skin/aMPed` (2.621 Dateien im Testclient).

## Statische Prüfung (`tools/skin_report.py`)

| Prüfung | vor P2 | nach P2 |
|---|---|---|
| XML-Dateien | 439 | 444 (+5 Titan-1.39-Fenster) |
| Parse-Fehler | 0 | 0 |
| Fenster-IDs | 287 | 291 |
| Unaufgelöste Texturen | 25 | **10** (alle plugin-provided) |
| Unbekannte Fonts | 2 | **0** |
| Fehlende Includes/Imports | 1 | **0** |
| Fenster-ID-Abweichungen zu 1.39 | 2 | **0** |
| Titan-1.39-Dateien, die aMPed nicht hat | 37 | 32 |

### Behobene Punkte (P2)

- `topbarhome.xml`: ID 3004 → 3005 (3004 ist das Volume-Overlay)
- `MyFilmsDialogMultiSelect.xml`: ID 112014 → 7993
- `myradioguide.xml`: Tippfehler im Include (`myadioguide.8lines.xml`)
- Fonts `font9` und `dingbats` als Alias auf `font12` in allen 7 `fonts.xml`
- 13 Texturen: 2 aus Titan kopiert (`list_sub_focus`, `logo_stop`), 11 auf
  vorhandene aMPed-Texturen gemappt (Details in `report/art-mapping.json`)
- Fünf 1.39-Fenster aus Titan übernommen und auf aMPed-Assets umgestellt:
  `DialogUserRating`, `PictureExifInfo`, `myNotifier`, `VolumeOverlay`,
  `settings_Extras` (Titan-Texturen → aMPed, TitanLight-Fonts → font18/font22,
  fehlende Includes entfernt)

### Verbleibende 10 Texturreferenzen (plugin-provided)

- `hover_*.png` (8, GameMenu-Plugin: Spiele-Logos)
- `thumbs\ars_article.png` (RSS-Plugin)
- `weather_channel.png` (Wetterdaten)

## Laufzeit (x64-Testclient)

| Fenster | Skin | Typfehler | missing control ids |
|---|---|---|---|
| 1 Home | aMPed | 0 | 48 |
| 2 Pictures | aMPed | 0 | 48 |
| 4 Settings | aMPed | 0 | 48 |
| 6 Videos | aMPed | 0 | 50 |
| 501 Music Songs | aMPed | 0 | 52 |
| 510 Now Playing | aMPed | 0 | 48 |

Die 48–52 Warnungen sind Engine-Erwartungen (Video-/Music-/Keyboard-Overlays),
dieselbe Größenordnung wie bei Titan 1.39 (54–60).

## Offen

- Themes (14) einzeln laden und prüfen
- Layouts (3 BasicHome-Varianten) und Fontgrößen (12/15/18 pt) durchtesten
- 32 Titan-Dateien: überwiegend Plugin-Fenster (Wetter, Gemist, PowerControl,
  SleepControl, WorldNews, VideoSearch, Shoutcast, MP1Studio, MyFilmsActorsInfo)
- Menü-Plugins x64 neu bauen (siehe `docs/PLUGINS.md`)
