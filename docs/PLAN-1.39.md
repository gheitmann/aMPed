# aMPed 3.6.3 → MediaPortal 1.39 (x86/x64) — Port-Plan

Stand: 11. Dezember 2026. Grundlage: aMPed-3.6.3.2060.mpe1 von
team-mediaportal.com, entpackt und vermessen (nicht installiert).

## Ausgangslage (gemessen)

| Merkmal | Wert |
|---|---|
| Paket | `aMPed-3.6.3.2060.mpe1`, 46.636.436 B (44,48 MB) |
| Version / Datum | 3.6.3.2060, 3. Januar 2015 (für MP 1.9+) |
| Autor | Dadeo, Migue; eingereicht von CyberSimian |
| GUID | `2dbc3d05-e7a7-4cc3-b082-a6806dc4c79d` |
| Skin-Version in `references.xml` | **1.4.0.0** (passt zu 1.39) |
| Skin-Dateien | 2.602 Dateien, 48,3 MB (davon `Media/` 2.051 Dateien, 41,5 MB) |
| XML-Dateien | 525, **0 Parse-Fehler** |
| Fenster-IDs | 287 (Titanius 263, Titan 167) |
| Doppelte IDs | 29 Gruppen (gewollte Varianten: 4:3/16:9, ARGUS/mytv*, OSD-Varianten) |
| Themes | 14 (`aMPed`, `Arctic Ice`, `Bollywood`, …, `Wine Glass`) |
| Layouts | 3 BasicHome-Layouts + `Layouts/` 34 Dateien |
| Fontgrößen | 2 Varianten, `Font Sizes/` 24 Dateien, nur 5 Basisfonts in `fonts.xml` |
| Mitgelieferte Plugins | 6 Menü-DLLs, **alle x86**: aMPed/Extra/Game/News/System/Watch Menu.dll |
| Konfigurationstool | `aMPedConfig.exe` (x86) + `SetRights.exe` |
| Texturreferenzen | 571; 66 ohne direkten Dateitreffer (überwiegend `#property`-/Plugin-Logos) |

## Was gegenüber 1.39 fehlt (gleiche Lücken wie Titanius)

Nicht vorhanden und für 1.39 nachzubauen:

- `DialogUserRating.xml` (Bewertungsdialog, MP 1.13+)
- `PictureExifInfo.xml` (1.16+)
- `myNotifier.xml` (1.19+)
- `settings_Extras.xml`
- `common.default.background.xml` / `common.default.background.overlay.xml`

Zusätzlich fehlen 16 Fenster-IDs, die Titan 1.39 mitbringt:
`18, 702, 706, 707, 761, 1987, 2022, 2345, 3013, 6799, 7969, 7979, 7983, 7991, 8917`
(überwiegend Plugin-Fenster: Wetter, Gemist, PowerControl, MP1 Studio, Shoutcast).

## Zielbild (identisch zu Titanius)

1. aMPed läuft auf MediaPortal 1.39 vollständig, **x86 und x64**.
2. Eigenes privates Repo `gheitmann/aMPed`, Upstream-Tag `v3.6.3.2060-upstream`.
3. Installierbares MPEI **3.6.4.0 (MP 1.39)** mit derselben GUID (Update-Pfad von 3.6.3).
4. Tests nur in isolierten Clients, echte Installation nur mit ausdrücklicher Freigabe
   (Install → Prüfen → Deinstallieren).
5. Dokumentation: `docs/PLAN-1.39.md`, `docs/BASELINE.md`, `docs/TESTMATRIX.md`, `report/`.

## Besonderheiten, die aMPed schwerer machen als Titanius

| Thema | Warum es zählt | Konsequenz |
|---|---|---|
| **6 Menü-Plugins nur x86** | Auf MP 1.39 x64 laden x86-DLLs nicht; ohne sie fehlen aMPed-Menüs (Extra/Game/News/System/Watch) | Höchster Aufwandspunkt: Quellcode suchen/portieren oder x64-Variante über Skin-XML nachbauen. Muss vor Phase 5 entschieden werden |
| Layout-/Fontgrößen-Matrix | 3 Layouts × 2 Fontgrößen × 4:3/16:9 über `#define` und Includes | Jede XML-Änderung muss in allen Varianten erfolgen; Testmatrix vervielfacht sich |
| 14 Themes | `aMPedColors.xml` je Theme steuert Farben/Texturen | Themes einzeln laden und auf fehlende Texturen prüfen |
| 29 doppelte Fenster-IDs | gewollte Varianten (ARGUS vs. mytv*, OSD-Varianten) | Nur echte Konflikte trennen, sonst Titanius-Regel: Duplikate dokumentieren, nicht „aufräumen“ |
| `aMPedConfig.exe` | schreibt Skin-Settings/Profile, x86 | Läuft auf x64-Windows weiter, prüfen ob Pfade (%ProgramData%) korrekt sind |
| 2.051 Mediendateien | 41,5 MB, viele themenfarbige Overlays | Textur-Abgleich nötig, Aliase statt Neuerstellung (wie Titanius) |

## Phasen

### P0 — Import und Repo (0,5 h)
- `C:\OpenCode\aMPed` als git-Repo, `tree/` aus dem MPEI rekonstruiert (Zielpfade
  `%Skin%`, `%Plugins%`, `%Base%`), `.gitattributes`, `.gitignore`, `NOTICE.md`
  (Dadeo/Migue, Lizenzhinweis, „unofficial 1.39 port“).
- Commit + Tag `v3.6.3.2060-upstream`, privates Repo `gheitmann/aMPed`, Push.

### P1 — Baseline (1 h)
- `tools/skin_report.py` aus Titanius übernehmen und auf aMPed-Pfade zeigen:
  XML-Parse, Fenster-IDs, Fonts, Includes/Imports, Texturreferenzen.
- Fenstermatrix im x64-Testclient (1, 2, 4, 6, 501, 510, 4587, 30, 600) als
  Referenzlauf; zusätzlich Titan 1.39 als Vergleich (wie bei Titanius).
- Ergebnis nach `report/skin-report.json` + `docs/BASELINE.md`.

### P2 — Struktur-Port (3–4 h)
- Fehlende 1.39-Dateien ergänzen (DialogUserRating, PictureExifInfo, myNotifier,
  settings_Extras, common.default.background[.overlay]) — Vorlage: Titan 1.39,
  Farben/Positionen an aMPed-Themes anpassen.
- Kollidierende Fenster-IDs trennen (nur echte Konflikte, z. B. Topbar/Volume,
  DialogPreview 2012 → 4587).
- Plugin-Fenster-IDs der 6 Menü-Plugins gegen 1.39 prüfen.

### P3 — Fonts, Texturen, Themes (2–3 h)
- `fonts.xml`: 5 Basisfonts + Font-Size-Varianten gegen 1.39-Fontnamen abgleichen.
- 66 unaufgelöste Texturreferenzen triagieren: `#property`-Pfade (kein Fehler),
  Plugin-Logos (plugin-provided), echte Lücken per Alias schließen.
- Alle 14 Themes je einmal starten; fehlende Theme-Texturen ergänzen.

### P4 — OSD, TV, Radio, Wiedergabe (2 h)
- Video-/TV-OSD gegen 1.39: Speed-Indikatoren, Aufnahme-Modi, `keepaspectratio`.
- TV-Guide/Radio strukturell vergleichen (bei Titanius war Radio unverändert).
- Musik-NowPlaying (aMPed hat eigene Ansichten) prüfen.

### P5 — Plugins x64 (Aufwand offen, 2–8 h)
- Quellcode der 6 Menü-DLLs suchen (Forum, Google-Code-Archiv, Dadeo).
- Variante A: x64-Rebuild (bevorzugt, wenn Quellen vorhanden).
- Variante B: Menüs im Skin als reine XML-Menüs nachbauen, Plugins auf x64 deaktivieren.
- Variante C: x64-Auslieferung ohne Menü-Plugins dokumentieren (Rückfall).
- `aMPedConfig.exe` auf x64-Windows testen (schreibt `%ProgramData%`-Pfade).

### P6 — MPEI-Paket (1–2 h)
- Titanius-Pipeline übernehmen (`build_template.py`, `MpeIndex.cs`, `package.py`).
- Wichtig aus Titanius: `<Sections>` (Welcome/Install/Finish) müssen im Paket
  stehen, sonst schließt der Wizard sofort; `Force to uninstall on update = no`;
  `UniqueFileList` mit MpeCore regenerieren.
- GUID `2dbc3d05-…` behalten, Version **3.6.4.0**, `PlatformCompatibility` je nach
  P5-Entscheidung (AnyCPU bei reinen Skin-Dateien, x86/x64-spezifisch bei DLLs).

### P7 — Testmatrix und echte Installation (2 h)
- Fenstermatrix, Themes, 4:3-Variante (falls Auflösung simulierbar), OSD.
- Wizard-Installation auf der echten Installation nur mit Freigabe, danach
  Deinstallation und Reste-Prüfung (Skin, Fonts, Plugins, Registry-Einträge).

### P8 — Release (0,5 h)
- Tag `v3.6.4.0`, Release mit MPEI + SHA-256, Changelog im Forum-Thread (Freigabe
  des Nutzers abwarten).

## Aufwand (Schätzung)

| Phase | Stunden |
|---|---|
| P0 Import/Repo | 0,5 |
| P1 Baseline | 1 |
| P2 Struktur | 3–4 |
| P3 Fonts/Texturen/Themes | 2–3 |
| P4 OSD/TV | 2 |
| P5 Plugins x64 | 2–8 |
| P6 Paket | 1–2 |
| P7 Tests | 2 |
| P8 Release | 0,5 |
| **Summe** | **14–23 h** |

## Offene Entscheidungen (vor P2/P5)

Entschieden am 11.12.2026 durch den Nutzer:

1. **x64-Strategie: Variante A** — Quellcode der sechs Menü-Plugins suchen und x64
   neu bauen. Fällt der Code weg, wird dekompiliert/portiert; XML-Nachbau nur als
   Rückfall.
2. **Version: 4.0** — MPEI `4.0.0.0`, Skin-Version bleibt `1.4.0.0` (API-Version).
3. **Themes: alle 14** — jede Theme-Variante wird mitgepflegt und getestet.
4. **4:3: doch mitpflegen** (Nachtrag 12.12.2026) — die Varianten `4x3` (900x720)
   und `True 4x3` (960x720) werden getestet und bleiben im Paket.

## Quellen

- Extension-Seite: <https://www.team-mediaportal.com/extensions/skins/widescreen/aMPed>
- Forum-Unterforum: <https://forum.team-mediaportal.com/forums/amped.495/>
- Thread „4:3 skin ::: aMPed 2.0 final“: <https://forum.team-mediaportal.com/threads/4-3-skin-amped-2-0-final.55261/>
- Wiki-Seiten zu aMPed (Custom Themes, Features) auf team-mediaportal.com/wiki
- Paket `aMPed-3.6.3.2060.mpe1` (Download über `att_download&link_id=3&cf_id=24`)
