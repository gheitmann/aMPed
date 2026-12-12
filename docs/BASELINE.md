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

## Grafik-Refresh 4.0.1 (12.12.2026)

Der Skin war auf 1280x720 ausgelegt; aktuelle Skins sind 1920x1080. Alle Bilder
wurden deshalb auf das 1,5-fache gebracht (Zielauflösung bei 1080p = 1:1):

| Gruppe | Dateien | Verfahren |
|---|---|---|
| Icons/Overlays mit Transparenz | 1.873 | Lanczos + Unscharfmaskierung, Alpha erhalten |
| opake Bilder < 1000 px | 194 | Lanczos + Unscharfmaskierung |
| Hero-Backdrops (7 Raumfahrt-Motive + Splash) | 8 | Real-ESRGAN x2, dann 1920x1080 |

Gesamt 2.075 Bilder. Manifest: `report/asset-upscale.json` (von → nach, Verfahren).

Warum nicht alle per KI: die 2010er Illustrationen (z. B. Jupiter) haben keine
höher aufgelöste Quelle; ESRGAN liefert dort sichtbar mehr Struktur, bei flachen
Icons erzeugt es dagegen Halos. Ein vollständiger ESRGAN-Lauf über alle 172
großen Bilder hätte ~1,5 h GPU-Zeit gebraucht und wurde verworfen.

Paket: `aMPed-4.0.1.0-MP139.mpe1`, 125.823.369 B (vorher 46 MB, PNG-Anteil
wächst durch die 1,5-fache Auflösung).

## KI-Pass 4.0.2 (12.12.2026)

Nach dem 1,5x-Refresh wurden die Bilder zusätzlich per Real-ESRGAN
(`animevideov3`, x2) verarbeitet:

| Gruppe | Dateien | Verfahren |
|---|---|---|
| Icons/Overlays mit Alpha | 1.873 | RGB per ESRGAN, Alpha separat per Lanczos, dann zusammengeführt |
| Hero-Backdrops (Raumfahrt + Splash) | 8 | ESRGAN x2 → 1920x1080 |
| übrige opake Bilder | 194 | Lanczos (kein ESRGAN nötig) |

Sichtprüfung: Kanten und Details der Icons sind klarer, keine Halos, Alpha sauber
(`icons_test.png` im Scratch-Ordner).

Paketgröße: 218.819.704 B. Die ESRGAN-PNGs sind deutlich größer als die
Originale; eine Paletten-Optimierung (pngquant) könnte 40-60 % sparen, wurde
aber noch nicht gemacht.

Die 92 großen Backdrops außerhalb der Hero-Gruppe liefen im Batch nur teilweise
durch (GPU-Zeit ~30 s/Bild); sie bleiben vorerst bei Lanczos.

### Abschluss 4.0.4 (12.12.2026)

- Die 25 großen opaken PNGs (u. a. `background.png`, Wetter `day/night`,
  14 Theme-Previews) wurden einzeln per ESRGAN nachgezogen; der Batch war an
  einem dieser Dateien gescheitert.
- Verteilung im Manifest: 1.873 `esrgan-alpha`, 158 `esrgan`, 44 `lanczos`.
- pngquant danach: 957 PNGs, 64,7 MB -> 37,2 MB.
- Paket `aMPed-4.0.4.0-MP139.mpe1`, 187.439.381 B.
- Isolierter Lebenszyklus vollständig: 2.621 Dateien + 6 x64-Plugins, Uninstall
  auf 0 Dateien, Registrierung entfernt.
