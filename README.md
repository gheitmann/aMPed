# aMPed for MediaPortal 1.39

## Original project

- Original repository: https://www.team-mediaportal.com/extensions/skins/widescreen/aMPed
- Original author(s): Dadeo, Migue
- Licence: No licence file was found in the original package; all rights to the design, graphics and bundled tools remain with the original authors.
- This repository is an unofficial MediaPortal 1.39 port maintained by the
  Mediaportal-Plugin-Team. All credit for the original work remains with its authors.

Unofficial port of the **aMPed** skin (upstream 3.6.3.2060 by Dadeo and Migue,
released 3 January 2015) to MediaPortal 1.39, x86 and x64.

Origin, rights and the layout of this repository are described in `NOTICE.md`.
The port plan, baseline and test matrix live in `docs/`.

## Status

| Item | Value |
|---|---|
| Current version | 4.1.13.3 (1080p layout) |
| Package | `aMPed-4.1.13.3-MP139-1080.mpe1`, 137,535,675 bytes |
| Skin coordinate space | 1920x1080 (4.1.0 and later); the 720p layout is kept in `tree-720/` |
| Skin files | 3,000+ (XML, media, themes, layouts, font sizes, sounds) |
| Menu plugins | six, rebuilt against the 1.39 assemblies (AnyCPU) |
| 4:3 variants | kept as files, not maintained |

## 4.1.4 — MyPrograms layout contract

`myprograms.xml` adapted to the 1.39 MyPrograms layout contract: the Layout and Switch View buttons are menubutton controls (controls 2 and 5), Refresh stays control 4, and the window carries the invisible sort button stub (control 3). MyPrograms no longer logs missing control ids or button type conversion errors for aMPed. P4 sweep after standalone install into both portable clients: MyPrograms window 3 opens on x64 and x86, 0 missing controls, 0 log errors, 0 skin errors.

## 4.1.3 — MyEmulators compatibility stubs

`myEmulators.xml` carries the invisible MyEmulators compatibility stub controls
(9 `headerText`, 40 `text_description`, 101-110 `starimage1-10`) that the
MyEmulators plugin layout defines; the rest of the layout is unchanged.
MyEmulators no longer logs missing control ids for aMPed.

## 4.1.2 — FritzBox Feed label

`FritzManager.xml` carries the FritzBox Feed label control (id 4711, property
`headerLabel`) that the FritzBox plugin layout defines; the rest of the layout
is unchanged. FritzBox no longer logs a missing control id for aMPed. The
FritzBox package itself now ships no `%Skin%` files.

## 4.1.1 — plugin layouts in the skin

Since 4.1.1 the package carries the plugin layouts and media the skin owns:
419 files that plugin packages used to install into the aMPed folder
(VeraControl, MyPipes, Frustration, ClickfinderProgramGuide, MySports, Trakt,
MyFilms, MyHexxagon, MyVideoImporter, MP-TVSeries, DownloadCentral,
MovingPictures and 28 more plugins), plus the plugins' invisible compatibility
stub controls appended to `movingpictures.xml` and `TVSeries.xml`. 74 older
aMPed layouts that differ from the plugin copies stay as they are.

Verified on the MediaPortal 1.39 portable clients x64 and x86: 56/56 plugin
windows open, 0 skin errors. Open: aMPed's older layouts of eight plugins do not
define every control the current plugin builds look up (`FritzManager.xml`,
`MailTip.xml`, `myextensions2.xml`, `myEmulators.xml`, `MyFilms.xml`,
`myprograms.xml`, `ShowTimesGUI.xml`, `WorldClock.xml`); those plugin packages
keep shipping their own layouts until the skin layouts are updated.

## 4.1.0 — full 1080p layout

The skin now works in a 1920x1080 coordinate space instead of 1280x720:

- all 439 skin XML files scaled by 1.5 (positions, sizes, texture sizes, text and
  shadow offsets, list spacing);
- the manual corrections of the community conversion **aMPed HD (1920x1080)** by
  *2BitSculptor* (forum thread 132480, same 3.6.3.2060 base) are included value by
  value - `references.xml`, `fonts.xml`, `imdb+`, `trakt`, `tvseries`, overlays;
  verification: 11,193 geometry values compared, 0 deviations;
- together with the 1.5x upscaled artwork of 4.0.x, layout and textures map 1:1
  to a 1080p screen;
- verified in the 1.39 x64 client: full-width Basic Home, 3x2 tile grid, sharp
  text, nothing clipped.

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

## Forum thread "Fixes for Amped" (reviewed 15 December 2026)

Thread: https://forum.team-mediaportal.com/threads/fixes-for-amped.138246/ (3 pages, 22 posts,
June 2018 - April 2025, no attachments).

- 2018 findings by CyberSimian: (1) Radio Guide panel empty, (2) Radio Guide showed 7 rows with the
  8-row setting, (3) missing XML file warning. All three are addressed in aMPed 4.1.0.0: the include
  typo in `myradioguide.xml` (`myadioguide.8lines.xml`) was fixed in phase P2 and the static check is
  down to 0 missing includes (see `docs/BASELINE.md`).
- 2025 question (tano_grasa, with TLD): extracting fanart frames from a video file only worked with
  aMPed + My Films; the thread ends with "I will look into this, but not immediately" and contains no
  patch. Open upstream (My Films feature question), nothing to merge into the skin.

## Changes

- 4.1.5.0: MPEIPlugin compatibility stub controls added to the Extensions layouts where the skin's older layout lacked the bound control ids (myextensions2.xml 9/10/11, myextensions2settings.xml 3, myextensions2info.xml 9); P4 sweep after standalone install into both portable clients: MPEIPlugin window 801 opens on all 21 complete skins x64 and x86 with 0 missing controls, 0 skin errors.

## ShowTimes layout (4.1.6.0)

The skin now owns the ShowTimes layout: `tree/skin/aMPed/ShowTimesGUI.xml` carries the per-skin layout ShowTimes 1.5.19 shipped, moved into the skin package. The older skin layout lacked the controls the plugin binds (listcontrol 50, headerLabel 51, detailsText 52, statusLabel 53, posterImage 55, fanartImage 56). ShowTimes 1.5.20 no longer ships skin files.

Package 4.1.6.0 rebuilt with the new layout (same payload file set). P4 sweep after standalone install into both portable clients: ShowTimes window 7111992 opens on x64 and x86, 0 missing controls, 0 log errors, 0 skin errors (logs/sweep-showtimes-fix-x64.log, logs/sweep-showtimes-fix-x86.log).

## MyFilms layout (4.1.7.0)

The skin carries the controls the MyFilms plugin binds (MyFilmsGUI.MyFilms [SkinControl] ids): `tree/skin/aMPed/MyFilms.xml` now has invisible compatibility stubs for the bound ids the layout lacked (loadingImage 22, logos 2001, 2002, 2003). The stubs are 1x1 at -10,-10, visible no; no design changes. MyFilms 6.1.5.1 no longer ships skin files.

Package 4.1.7.0 rebuilt with the replaced layout member(s) (tree/skin/aMPed/MyFilms.xml); bytes otherwise identical to the previous package. P4 sweep after standalone install into both portable clients: MyFilms window 7986 opens on x64 and x86, 0 missing controls, 0 skin errors; no MyFilms layout or control type errors in MediaPortal.log (logs/sweep-myfilms-final-x64.log, logs/sweep-myfilms-final-x86.log).

## WorldPlaces layout (4.1.8.0)

WorldPlaces 2.1.22 no longer installs skin files; the skin owns its WorldPlaces layouts. `tree/skin/aMPed/WorldPlaces.xml`, `tree/skin/aMPed/WorldPlacesOverlay.xml` now carry WorldPlaces 2.1.22 layouts from the plugin repository Skins/aMPed: status label id 8, list facade view, map image id 51 (#WorldPlaces.LocationItemMapImage), zoom button id 5 (#WorldPlaces.TranslationZoomMap), overlay #WorldPlaces.OverlayImage/#WorldPlaces.OverlayFooter.

Package 4.1.8.0 rebuilt with the replaced layout member(s); bytes otherwise identical to the previous package. P4 sweep in both portable clients: WorldPlaces window 7981 opens on all 21 selectable skins x64 and x86, 0 missing controls, 0 skin errors (logs/sweep-wp-fix-x64.log, logs/sweep-wp-fix-x86.log).

## WorldClock layout (4.1.9.0)

WorldClock 2.0.4 no longer installs skin files; the skin owns its WorldClock layout. `tree/skin/aMPed/WorldClock.xml` now carry the invisible compatibility stub controls for the WorldClock plugin's [SkinControl] bindings (4 headerLabel, 5 footerLabel, 6 profileLabel).

Package 4.1.9.0 rebuilt with the replaced layout member(s); bytes otherwise identical to the previous package. P4 sweep after tree sync and after standalone install in both portable clients: WorldClock window 7978 opens on x64 and x86, 0 missing controls, 0 log errors, 0 skin errors (logs/sweep-worldclock-fix-x64.log, -x86.log, logs/sweep-worldclock-final-x64.log, -x86.log).

## MediaPortal 1.39 UI plugin layouts (4.1.10.0)

VolumeControl.xml now carries the VolumeControl 1.0.4 layout; MailTip.xml imports aMPed.settings.xml and uses the aMPed font12 for its message list (the undefined TitanLight10 font2 and the missing base font made GUIControlFactory drop the listcontrol); they are the plugin projects' existing 1.39 per-skin layouts, the legacy layouts belonged to the discontinued upstream VolumeControl/PowerControl/ScreenControl/BingImage plugins (old window ids 7971/7983/7975/7974); the 1.39 plugin projects generated per-skin layouts for all maintained skins, the same layouts the other skins already carry. 

Package 4.1.10.0 rebuilt with the replaced layout member(s); bytes otherwise identical to the previous package. P4 sweep after standalone install in both portable clients: VolumeControl (3362), PowerControl (3361), ScreenControl (3359), BingImage (3356) and MailTip (7970) windows open on the 8 rebuilt skins x64 and x86, 0 missing controls, 0 log errors, 0 skin errors (logs/sweep-ui133-x64.log, logs/sweep-ui133-x86.log, logs/sweep-ui133-amped-mailtip-x64.log).

## MyFilms detail layout compatibility (4.1.11.0)

MyFilms 6.1.5.1 no longer installs skin files; the skin owns its MyFilms layouts. `MyFilmsDetail.xml`, `MyFilmsDialogRating.xml` now carry the invisible MyFilms compatibility stubs the plugin binds ([SkinControl] fields of MyFilmsDetail / MyFilmsDialogSetRating: facadePersons 50, facadeMovieThumbs 51, ImgMovieThumbsDir 1002, dummyFacadeMovieThumbsAvailable 45, BtnMaj/BtnFirst/BtnLast 107/106/105, BtnTraktMenu 110, ImgDetFilm/ImgDetFilm2 2024/2023, ImgID2001/2002/2003/2012, ImgDD 2072, m_SearchAnimation 2080, ImgFanart/ImgFanartDir 1000/1001; rating dialog LblRating 5) and the rating heading (id 2) is a fadelabel like the plugin's own layout. Stubs are 1x1 at -10,-10 with `visible no`; no design changes. 

Package 4.1.11.0 rebuilt with the replaced layout member(s); bytes otherwise identical to the previous package. P4 sweep in both portable clients: MyFilmsDetail window 7987 and MyFilmsDialogRating window 7988 open on all 21 selectable skins x64 and x86, 0 missing controls, 0 type errors, 0 skin errors (logs/sweep-myfilms-detail-x64.log, logs/sweep-myfilms-detail-x86.log).


## Invalid image border values and hidden menu artwork (4.1.13.0)

The verification run logged `GUIImage:ParseParameters error while parsing -` for aMPed: eight images in `MyFilms.xml`, `MyFilmsDetail.xml` and `settings_GUI_Skin.xml` carried the invalid value `<border>-</border>`. The element is now empty like in all other 1.39 skins, so the parser no longer fails when those windows load.

`MyVideoImporter.hiddenmenu.xml` needed the hidden menu textures that aMPed never shipped: the five standard 1.39 textures (`hiddenmenu_tab.png`, `hiddenmenu_tab_up.png`, `semi_trans_back_hidden_menu.png`, `menu_bg.png`, `hiddenmenu_separator.png`) are now part of the package.

Package 4.1.13.0 rebuilt with the replaced and added payload files; all other bytes are identical to 4.1.11.0. Portable x64 client: MyFilms, MyFilmsDetail, MyEmulators and MyLyrics open on aMPed with 0 image parse errors, 0 missing textures and 0 skin errors.

## MediaPortal 1.39 REVIEW baseline fixes (4.1.13.1)

MediaPortal 1.39 skin layout fix.

* Add `SkinInfo.xml` (window 7982, MediaPortal.Plugins.mySkinInfo.GUISkinInfo) with the contract controls 0, 1, 2 and 3 (skin info page with Back control). The skin previously had no layout for window 7982, so the plugin window fell back to the missing-skin-file screen.
* Package 4.1.13.1 rebuilt with the added payload member; all other bytes unchanged.
* Retested in both portable MediaPortal 1.39 clients (x64/x86); the SkinInfo window opens with the skin info page and Escape returns to Basic Home.

## MediaPortal 1.39 REVIEW baseline fixes (4.1.13.2)

MediaPortal 1.39 skin fixes.

* MyVideoImporter*.xml: replace fonts that the skin does not define (TitanLight12/16/22/32, fontB12/B16) with existing aMPed fonts; add a media info summary label shown while #importer.hasmediainfo is true.
* Package 4.1.13.2 rebuilt with the replaced/added payload members; all other bytes unchanged.
* Retested in both portable MediaPortal 1.39 clients (x64/x86).

## MyVideoImporter aMPed layout (4.1.13.3)

The aMPed MyVideoImporter layout now imports the aMPed color definitions and uses existing focus textures, so the list row and media-info labels are visible; MyVideoImporter passes on aMPed x64 and x86.
