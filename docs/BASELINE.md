# aMPed - baseline against MediaPortal 1.39

As of 11 December 2026, client `runtime-test` (x64, MP 1.39), skin from
`tree/skin/aMPed` (2,621 files in the test client).

## Static check (`tools/skin_report.py`)

| Check | before P2 | after P2 |
|---|---|---|
| XML files | 439 | 444 (+5 Titan 1.39 windows) |
| Parse errors | 0 | 0 |
| Window IDs | 287 | 291 |
| Unresolved textures | 25 | **10** (all plugin-provided) |
| Unknown fonts | 2 | **0** |
| Missing includes/imports | 1 | **0** |
| Window ID deviations from 1.39 | 2 | **0** |
| Titan 1.39 files aMPed does not have | 37 | 32 |

### Items fixed (P2)

- `topbarhome.xml`: ID 3004 -> 3005 (3004 is the volume overlay)
- `MyFilmsDialogMultiSelect.xml`: ID 112014 -> 7993
- `myradioguide.xml`: typo in the include (`myadioguide.8lines.xml`)
- Fonts `font9` and `dingbats` aliased to `font12` in all 7 `fonts.xml`
- 13 textures: 2 copied from Titan (`list_sub_focus`, `logo_stop`), 11 mapped to
  existing aMPed textures (details in `report/art-mapping.json`)
- Five 1.39 windows taken over from Titan and switched to aMPed assets:
  `DialogUserRating`, `PictureExifInfo`, `myNotifier`, `VolumeOverlay`,
  `settings_Extras` (Titan textures -> aMPed, TitanLight fonts -> font18/font22,
  missing includes removed)

### Remaining 10 texture references (plugin-provided)

- `hover_*.png` (8, GameMenu plugin: game logos)
- `thumbs\ars_article.png` (RSS plugin)
- `weather_channel.png` (weather data)

## Runtime (x64 test client)

| Window | Skin | Type errors | missing control ids |
|---|---|---|---|
| 1 Home | aMPed | 0 | 48 |
| 2 Pictures | aMPed | 0 | 48 |
| 4 Settings | aMPed | 0 | 48 |
| 6 Videos | aMPed | 0 | 50 |
| 501 Music Songs | aMPed | 0 | 52 |
| 510 Now Playing | aMPed | 0 | 48 |

The 48-52 warnings are engine expectations (video/music/keyboard overlays), the
same order of magnitude as Titan 1.39 (54-60).

## Open

- Load and check the themes (14) individually
- Test the layouts (3 BasicHome variants) and font sizes (12/15/18 pt)
- 32 Titan files: mostly plugin windows (weather, Gemist, PowerControl,
  SleepControl, WorldNews, VideoSearch, Shoutcast, MP1Studio, MyFilmsActorsInfo)
- Rebuild the menu plugins for x64 (see `docs/PLUGINS.md`)

## Graphics refresh 4.0.1 (12 December 2026)

The skin was designed for 1280x720; current skins are 1920x1080. All images were
therefore scaled by 1.5 (target resolution at 1080p = 1:1):

| Group | Files | Method |
|---|---|---|
| Icons/overlays with transparency | 1,873 | Lanczos + unsharp mask, alpha preserved |
| opaque images < 1000 px | 194 | Lanczos + unsharp mask |
| Hero backdrops (7 space motifs + splash) | 8 | Real-ESRGAN x2, then 1920x1080 |

2,075 images in total. Manifest: `report/asset-upscale.json` (from -> to, method).

Why not everything with AI: the 2010-era illustrations (for example Jupiter) have
no higher-resolution source; ESRGAN produces visibly more structure there, but on
flat icons it creates halos. A full ESRGAN run over all 172 large images would
have needed about 1.5 h of GPU time and was dropped.

Package: `aMPed-4.0.1.0-MP139.mpe1`, 125,823,369 B (previously 46 MB; the PNG
share grows with the 1.5x resolution).

## AI pass 4.0.2 (12 December 2026)

After the 1.5x refresh the images were additionally processed with Real-ESRGAN
(`animevideov3`, x2):

| Group | Files | Method |
|---|---|---|
| Icons/overlays with alpha | 1,873 | RGB via ESRGAN, alpha separately via Lanczos, then merged |
| Hero backdrops (space + splash) | 8 | ESRGAN x2 -> 1920x1080 |
| remaining opaque images | 194 | Lanczos (no ESRGAN needed) |

Visual check: icon edges and details are clearer, no halos, clean alpha
(`icons_test.png` in the scratch folder).

Package size: 218,819,704 B. The ESRGAN PNGs are considerably larger than the
originals; palette optimisation (pngquant) could save 40-60 % but has not been
done yet.

The 92 large backdrops outside the hero group only ran through the batch
partially (GPU time about 30 s per image); they stay on Lanczos for now.

### Completion 4.0.4 (12 December 2026)

- The 25 large opaque PNGs (`background.png`, weather `day/night`, 14 theme
  previews among others) were pulled individually through ESRGAN; the batch had
  failed on one of those files.
- Manifest distribution: 1,873 `esrgan-alpha`, 158 `esrgan`, 44 `lanczos`.
- pngquant afterwards: 957 PNGs, 64.7 MB -> 37.2 MB.
- Package `aMPed-4.0.4.0-MP139.mpe1`, 187,439,381 B.
- Isolated lifecycle complete: 2,621 files + 6 x64 plugins, uninstall back to 0
  files, registration removed.
