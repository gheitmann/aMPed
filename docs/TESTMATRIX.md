# aMPed 4.0 - test matrix

As of 11 December 2026.

## Static (`tools/skin_report.py`)

| Check | Result |
|---|---|
| XML files | 444 |
| Parse errors | 0 |
| Window IDs | 291 |
| Unresolved textures | 10 (all plugin-provided: 8 GameMenu logos, RSS thumb, weather channel) |
| Unknown fonts | 0 |
| Missing includes/imports | 0 |
| Window ID deviations from 1.39 | 0 |

## Runtime, x64 test client

| Test | Result |
|---|---|
| Windows 1, 2, 4, 6, 501, 510 | skin aMPed, 0 type errors, 48-52 engine warnings |
| Themes 14/14 | loaded, 0 type errors |
| Layouts Touch / Vintage / revaMPed | loaded, 0 type errors |
| Font sizes 12 / 15 / 18 pt | loaded, 0 type errors |
| Menu plugin aMPed Menu (x64) | window 88887 opens, PluginManager registers it |

## Real installation (elevated, 11 December 2026)

`tools/MpeRealAmped.cs`, x64, against `ProgramData\...\MediaPortal` and
`Program Files\...\MediaPortal`:

```
is64=True
install: files=2621 rating=True plugins=39 registered=2744
uninstall: files=0 ampedMenu=False
registration removed
```

| Check | Result |
|---|---|
| Skin files | 2,621 |
| `DialogUserRating.xml` | present |
| Plugin DLLs (33 before) | 39 -> 33 after the uninstall |
| Uninstall | skin folder removed, `aMPed Menu.dll` removed |
| Registry | GUID entry removed, no leftovers |

## Open

- Wizard run with the MPEI (sections/force are prepared, but the GUI path has not
  been clicked through)
- Theme switching via the MediaPortal GUI (so far set through `SkinSettings.xml`)
- Live TV/radio, real media playback

## Architecture condition of the plugins (isolated, 12 December 2026)

Same package, two process architectures, target = MediaPortal copy:

| Run | pluginArch | skin files | plugins | uninstall |
|---|---|---|---|---|
| x86 process | **x86** | 2,621 | 6 | 0 files, registration removed |
| x64 process | **x64** | 2,621 | 6 | 0 files, registration removed |

This proves that `Condition="PlatformTarget_x86|x64"` selects the matching plugin
set in the installer and that the package contains no duplicate targets.

## 4:3 variants (addendum 12 December 2026)

| Variant / size | Skin | Skin size | Type errors |
|---|---|---|---|
| 4x3 / 12, 15, 18 pt | aMPed | 900x720 | 0 |
| True 4x3 / 12, 15, 18 pt | aMPed | 960x720 | 0 |
| 4x3 / 12 pt, window 1 (Home) | aMPed | 900x720 | 0 (48 engine warnings) |

Static check of the variant files: no missing textures (only the placeholder `-`
in two 16x9 `references.xml`). Nothing changes for the package - the 4:3 files
were already included, `aMPed-4.0.0.0-MP139.mpe1` stays valid.
