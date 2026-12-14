# aMPed 3.6.3 → MediaPortal 1.39 (x86/x64) — Port Plan

Status: 11 December 2026. Basis: aMPed-3.6.3.2060.mpe1 from
team-mediaportal.com, unpacked and measured (not installed).

## Starting point (measured)

| Item | Value |
|---|---|
| Package | `aMPed-3.6.3.2060.mpe1`, 46.636.436 B (44,48 MB) |
| Version / date | 3.6.3.2060, 3 January 2015 (for MP 1.9+) |
| Author | Dadeo, Migue; submitted by CyberSimian |
| GUID | `2dbc3d05-e7a7-4cc3-b082-a6806dc4c79d` |
| Skin version in `references.xml` | **1.4.0.0** (matches 1.39) |
| Skin files | 2.602 files, 48,3 MB (of which `Media/` 2.051 files, 41,5 MB) |
| XML files | 525, **0 parse errors** |
| Window IDs | 287 (Titanius 263, Titan 167) |
| Duplicate IDs | 29 groups (intentional variants: 4:3/16:9, ARGUS/mytv*, OSD variants) |
| Themes | 14 (`aMPed`, `Arctic Ice`, `Bollywood`, …, `Wine Glass`) |
| Layouts | 3 BasicHome layouts + `Layouts/` 34 files |
| Font sizes | 2 variants, `Font Sizes/` 24 files, only 5 base fonts in `fonts.xml` |
| Bundled plugins | 6 menu DLLs, **all x86**: aMPed/Extra/Game/News/System/Watch Menu.dll |
| Configuration tool | `aMPedConfig.exe` (x86) + `SetRights.exe` |
| Texture references | 571; 66 without a direct file match (mostly `#property`/plugin logos) |

## What is missing compared with 1.39 (same gaps as Titanius)

Not present and to be rebuilt for 1.39:

- `DialogUserRating.xml` (rating dialog, MP 1.13+)
- `PictureExifInfo.xml` (1.16+)
- `myNotifier.xml` (1.19+)
- `settings_Extras.xml`
- `common.default.background.xml` / `common.default.background.overlay.xml`

In addition, 16 window IDs that Titan 1.39 ships are missing:
`18, 702, 706, 707, 761, 1987, 2022, 2345, 3013, 6799, 7969, 7979, 7983, 7991, 8917`
(mostly plugin windows: weather, Gemist, PowerControl, MP1 Studio, Shoutcast).

## Target state (identical to Titanius)

1. aMPed runs fully on MediaPortal 1.39, **x86 and x64**.
2. Own private repo `gheitmann/aMPed`, upstream tag `v3.6.3.2060-upstream`.
3. Installable MPEI **3.6.4.0 (MP 1.39)** with the same GUID (update path from 3.6.3).
4. Tests only in isolated clients, real installation only with explicit approval
   (install → verify → uninstall).
5. Documentation: `docs/PLAN-1.39.md`, `docs/BASELINE.md`, `docs/TESTMATRIX.md`, `report/`.

## Characteristics that make aMPed harder than Titanius

| Topic | Why it matters | Consequence |
|---|---|---|
| **6 menu plugins x86 only** | On MP 1.39 x64, x86 DLLs do not load; without them the aMPed menus are missing (Extra/Game/News/System/Watch) | Highest effort item: find/port the source code, or replicate the x64 variant via skin XML. Must be decided before phase 5 |
| Layout/font-size matrix | 3 layouts × 2 font sizes × 4:3/16:9 via `#define` and includes | Every XML change must be made in all variants; the test matrix multiplies |
| 14 themes | `aMPedColors.xml` per theme controls colors/textures | Load each theme and check for missing textures |
| 29 duplicate window IDs | intentional variants (ARGUS vs. mytv*, OSD variants) | Separate only real conflicts; otherwise the Titanius rule applies: document duplicates, do not "clean them up" |
| `aMPedConfig.exe` | writes skin settings/profiles, x86 | Still runs on x64 Windows; verify that paths (%ProgramData%) are correct |
| 2.051 media files | 41,5 MB, many theme-colored overlays | Texture reconciliation required, aliases instead of recreation (as with Titanius) |

## Phases

### P0 — Import and repo (0,5 h)
- `C:\OpenCode\aMPed` as a git repo, `tree/` reconstructed from the MPEI (target paths
  `%Skin%`, `%Plugins%`, `%Base%`), `.gitattributes`, `.gitignore`, `NOTICE.md`
  (Dadeo/Migue, license notice, "unofficial 1.39 port").
- Commit + tag `v3.6.3.2060-upstream`, private repo `gheitmann/aMPed`, push.

### P1 — Baseline (1 h)
- Take over `tools/skin_report.py` from Titanius and point it at the aMPed paths:
  XML parse, window IDs, fonts, includes/imports, texture references.
- Window matrix in the x64 test client (1, 2, 4, 6, 501, 510, 4587, 30, 600) as the
  reference run; in addition Titan 1.39 as a comparison (as with Titanius).
- Result to `report/skin-report.json` + `docs/BASELINE.md`.

### P2 — Structure port (3–4 h)
- Add the missing 1.39 files (DialogUserRating, PictureExifInfo, myNotifier,
  settings_Extras, common.default.background[.overlay]) — template: Titan 1.39,
  adapt colors/positions to the aMPed themes.
- Separate colliding window IDs (only real conflicts, e.g. Topbar/Volume,
  DialogPreview 2012 → 4587).
- Check the plugin window IDs of the 6 menu plugins against 1.39.

### P3 — Fonts, textures, themes (2–3 h)
- `fonts.xml`: reconcile 5 base fonts + font-size variants against the 1.39 font names.
- Triage the 66 unresolved texture references: `#property` paths (not an error),
  plugin logos (plugin-provided), close real gaps via alias.
- Start all 14 themes once each; add missing theme textures.

### P4 — OSD, TV, radio, playback (2 h)
- Video/TV OSD against 1.39: speed indicators, recording modes, `keepaspectratio`.
- Compare TV guide/radio structurally (with Titanius, radio was unchanged).
- Check music NowPlaying (aMPed has its own views).

### P5 — Plugins x64 (effort open, 2–8 h)
- Search for the source code of the 6 menu DLLs (forum, Google Code archive, Dadeo).
- Variant A: x64 rebuild (preferred if sources are available).
- Variant B: rebuild the menus in the skin as pure XML menus, deactivate the plugins on x64.
- Variant C: document x64 delivery without menu plugins (fallback).
- Test `aMPedConfig.exe` on x64 Windows (writes `%ProgramData%` paths).

### P6 — MPEI package (1–2 h)
- Take over the Titanius pipeline (`build_template.py`, `MpeIndex.cs`, `package.py`).
- Important from Titanius: `<Sections>` (Welcome/Install/Finish) must be present in
  the package, otherwise the wizard closes immediately; `Force to uninstall on update = no`;
  regenerate `UniqueFileList` with MpeCore.
- Keep GUID `2dbc3d05-…`, version **3.6.4.0**, `PlatformCompatibility` depending on the
  P5 decision (AnyCPU for pure skin files, x86/x64-specific for DLLs).

### P7 — Test matrix and real installation (2 h)
- Window matrix, themes, 4:3 variant (if the resolution can be simulated), OSD.
- Wizard installation on the real installation only with approval, then
  uninstallation and residue check (skin, fonts, plugins, registry entries).

### P8 — Release (0,5 h)
- Tag `v3.6.4.0`, release with MPEI + SHA-256, changelog in the forum thread (wait for
  user approval).

## Effort (estimate)

| Phase | Hours |
|---|---|
| P0 Import/repo | 0,5 |
| P1 Baseline | 1 |
| P2 Structure | 3–4 |
| P3 Fonts/textures/themes | 2–3 |
| P4 OSD/TV | 2 |
| P5 Plugins x64 | 2–8 |
| P6 Package | 1–2 |
| P7 Tests | 2 |
| P8 Release | 0,5 |
| **Total** | **14–23 h** |

## Open decisions (before P2/P5)

Decided on 11.12.2026 by the user:

1. **x64 strategy: variant A** — search for the source code of the six menu plugins and
   rebuild for x64. If the code is lost, it is decompiled/ported; XML rebuild only as a
   fallback.
2. **Version: 4.0** — MPEI `4.0.0.0`, skin version remains `1.4.0.0` (API version).
3. **Themes: all 14** — every theme variant is maintained and tested.
4. **4:3: maintain it after all** (addendum 12.12.2026) — the variants `4x3` (900x720)
   and `True 4x3` (960x720) are tested and remain in the package.

## Sources

- Extension page: <https://www.team-mediaportal.com/extensions/skins/widescreen/aMPed>
- Forum subforum: <https://forum.team-mediaportal.com/forums/amped.495/>
- Thread "4:3 skin ::: aMPed 2.0 final": <https://forum.team-mediaportal.com/threads/4-3-skin-amped-2-0-final.55261/>
- Wiki pages on aMPed (custom themes, features) at team-mediaportal.com/wiki
- Package `aMPed-3.6.3.2060.mpe1` (download via `att_download&link_id=3&cf_id=24`)
