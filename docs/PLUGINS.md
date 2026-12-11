# Die sechs Menü-Plugins (P5, Variante A)

## Befund

Alle sechs DLLs in `tree/plugins/windows/` sind **8.704 Bytes** groß, .NET, x86 und
enthalten jeweils nur eine Klasse: `GUIWindow` + `ISetupForm` mit einer festen
Fenster-ID und eingebetteten Icons. Kein eigener Code, keine Abhängigkeit außer
`MediaPortal.GUI.Library`, `MediaPortal.Configuration` und
`MediaPortal.Common.Utils`.

| DLL | Fenster-ID | PluginName | Assembly-GUID |
|---|---|---|---|
| aMPed Menu.dll | 88887 | aMPed Menu | `27F5A82F-3EAE-4159-931A-97AA7A440CC0` |
| Extra Menu.dll | 88884 | Extra Menu | `2aaa77f1-6631-4549-b602-a73607d2396c` |
| Game Menu.dll | 888811 | Game Menu | `bb23e3c6-cab0-44ce-8756-d1c72f26410c` |
| News Menu.dll | 88885 | News Menu | `0D0CF476-6275-4815-9367-546637B1F8BE` |
| System Menu.dll | 88886 | System Menu | `DD504C28-8FBC-47E2-9A30-07D1603A4C0C` |
| Watch Menu.dll | (siehe Quelle) | Watch Menu | (siehe Quelle) |

## Ergebnis (11.12.2026)

Neu gebaut: `src/AmpedMenus/*.cs` (klassisches C# 5, eine Datei je Plugin),
Build über `tools/build_menus.py` mit `csc` gegen die 1.39-`Core.dll`:

| Plattform | Ergebnis |
|---|---|
| x86 | 6 × 7.680 B, `art=0x14c` |
| x64 | 6 × 7.168 B, `art=0x8664` |

Im x64-Testclient geladen: `PluginManager` meldet „not found in Mediaportal.xml
so adding it now“, Fenster 88887 öffnet, 0 Typfehler.

Zwei Stolpersteine:

- **`PluginIcons`** ist in 1.39 nicht mehr öffentlich auflösbar (Attribut fehlt in
  `Core.dll`/`Utils.dll`) — Attribut entfernt, Icons liegen weiter als Resource
  in `src/AmpedMenus/res/`, werden aber nicht mehr deklariert.
- **`CompatibleVersion` ist Pflicht:** ohne `[assembly: CompatibleVersion("1.39.0.0")]`
  lädt MP das Plugin nicht („tagged as incompatible“), obwohl die DLL lädt.

## Konsequenz für x64

Weil der Code ein Stub ist, ist Variante A billig: **neu schreiben statt Quellen
suchen.** Die dekompilierten Quellen liegen in `src/plugins/*.cs` (ILSpy,
ICSharpCode.Decompiler 8.2 gegen die 1.39-Core.dll aufgelöst).

Vorgehen:

1. Aus den sechs Dekompilaten ein gemeinsames C#-Projekt bauen (`src/AmpedMenus`),
   pro Plugin eine Datei, Fenster-ID und GUID unverändert.
2. Gegen **MediaPortal 1.39 Core** kompilieren, `PlatformTarget=AnyCPU` oder zwei
   Ausgaben (`x86` und `x64`) — MP lädt die DLLs als Plugins in denselben Prozess.
3. `CompatibleVersion`-Attribut auf 1.4.0.0 / 1.39 setzen (Original: 1.1.6.27644).
4. Icons (`aMPedMenuPlugin.Images.aMPedLogo.png`) als Embedded Resource übernehmen.
5. Test: Plugin-Liste in MP-Config, Fenster öffnen (IDs 88884–88887, 888811).

## Herkunft und Rechte

Die DLLs stammen aus aMPed 3.6.3.2060 (Dadeo/Migue, 2015). Die Quellen sind nicht
öffentlich; die hier abgelegten Dateien sind Dekompilate zum Zweck der
Interoperabilität mit MediaPortal 1.39. Sie werden nicht als eigenständiges
Produkt veröffentlicht, sondern nur im Rahmen dieses Ports neu gebaut.
