# The six menu plugins (P5, variant A)

## Findings

All six DLLs in `tree/plugins/windows/` are **8,704 bytes**, .NET, x86, and each
contains a single class: `GUIWindow` + `ISetupForm` with a fixed window ID and
embedded icons. No code of their own, no dependency beyond
`MediaPortal.GUI.Library`, `MediaPortal.Configuration` and
`MediaPortal.Common.Utils`.

| DLL | Window ID | PluginName | Assembly GUID |
|---|---|---|---|
| aMPed Menu.dll | 88887 | aMPed Menu | `27F5A82F-3EAE-4159-931A-97AA7A440CC0` |
| Extra Menu.dll | 88884 | Extra Menu | `2aaa77f1-6631-4549-b602-a73607d2396c` |
| Game Menu.dll | 888811 | Game Menu | `bb23e3c6-cab0-44ce-8756-d1c72f26410c` |
| News Menu.dll | 88885 | News Menu | `0D0CF476-6275-4815-9367-546637B1F8BE` |
| System Menu.dll | 88886 | System Menu | `DD504C28-8FBC-47E2-9A30-07D1603A4C0C` |
| Watch Menu.dll | (see source) | Watch Menu | (see source) |

## Result (11 December 2026)

Rebuilt: `src/AmpedMenus/*.cs` (plain C# 5, one file per plugin), build via
`tools/build_menus.py` with `csc` against the 1.39 `Core.dll`:

| Platform | Result |
|---|---|
| x86 | 6 x 7,680 B, `art=0x14c` |
| x64 | 6 x 7,168 B, `art=0x8664` |

Loaded in the x64 test client: `PluginManager` reports "not found in
Mediaportal.xml so adding it now", window 88887 opens, 0 type errors.

Two pitfalls:

- **`PluginIcons`** can no longer be resolved publicly in 1.39 (the attribute is
  gone from `Core.dll`/`Utils.dll`) - the attribute was removed, the icons remain
  as resources in `src/AmpedMenus/res/` but are no longer declared.
- **`CompatibleVersion` is mandatory:** without
  `[assembly: CompatibleVersion("1.39.0.0")]` MediaPortal refuses to load the
  plugin ("tagged as incompatible"), even though the DLL itself loads.

## Consequence for x64

Because the code is a stub, variant A is cheap: **rewrite instead of hunting for
sources.** The decompiled sources are in `src/plugins/*.cs` (ILSpy,
ICSharpCode.Decompiler 8.2 resolved against the 1.39 `Core.dll`).

Procedure:

1. Build one shared C# project from the six decompilates (`src/AmpedMenus`), one
   file per plugin, window ID and GUID unchanged.
2. Compile against **MediaPortal 1.39 Core**, `PlatformTarget=AnyCPU` or two
   outputs (`x86` and `x64`) - MediaPortal loads the DLLs as plugins into the
   same process.
3. Set the `CompatibleVersion` attribute to 1.4.0.0 / 1.39 (original:
   1.1.6.27644).
4. Take the icons (`aMPedMenuPlugin.Images.aMPedLogo.png`) over as an embedded
   resource.
5. Test: plugin list in the MediaPortal configuration, open the windows
   (IDs 88884-88887, 888811).

## Origin and rights

The DLLs come from aMPed 3.6.3.2060 (Dadeo/Migue, 2015). The sources are not
public; the files kept here are decompilates for interoperability with
MediaPortal 1.39. They are not published as a standalone product, only rebuilt as
part of this port.
