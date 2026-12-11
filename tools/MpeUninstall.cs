using System;
using System.Collections;
using System.IO;
using MpeCore;
using MpeCore.Classes;
using MpeCore.Classes.ZipProvider;

// Removes the installed TITANIUS package including its registration.
//   MpeUninstall.exe <mpe1> <real MP data folder> <real MP program folder> <Windows\Fonts>
class MpeUninstall
{
    static void Main(string[] args)
    {
        string root = args[1], baseDir = args[2], fonts = args[3];
        MpeInstaller.Init();
        var providers = (IDictionary)MpeInstaller.PathProviders;
        var provider = providers["MediaPortalPaths"];
        var paths = (IDictionary)provider.GetType().GetProperty("Paths").GetValue(provider, null);
        paths["%Base%"] = baseDir;
        paths["%Skin%"] = Path.Combine(root, "skin");
        paths["%Config%"] = root;
        paths["%Thumbs%"] = Path.Combine(root, "thumbs");
        paths["%Cache%"] = Path.Combine(root, "cache");
        paths["%Plugins%"] = Path.Combine(baseDir, "plugins");
        paths["%Log%"] = Path.Combine(root, "log");
        paths["%Language%"] = Path.Combine(root, "language");
        paths["%Database%"] = Path.Combine(root, "database");
        paths["%Fonts%"] = fonts;

        var package = new ZipProviderClass().Load(args[0]);
        Console.WriteLine("package=" + package.GeneralInfo.Name + " " + package.GeneralInfo.Version);

        package.UnInstallInfo = new UnInstallInfoCollection(package).Load();
        Console.WriteLine("uninstall items=" + package.UnInstallInfo.Items.Count);

        int before = Directory.Exists(Path.Combine(root, "skin", "TITANIUS"))
            ? Directory.GetFiles(Path.Combine(root, "skin", "TITANIUS"), "*", SearchOption.AllDirectories).Length : 0;
        Console.WriteLine("skin files before=" + before);

        package.UnInstall();

        int after = Directory.Exists(Path.Combine(root, "skin", "TITANIUS"))
            ? Directory.GetFiles(Path.Combine(root, "skin", "TITANIUS"), "*", SearchOption.AllDirectories).Length : 0;
        Console.WriteLine("skin files after=" + after +
            " fonts=" + Directory.GetFiles(fonts, "Avalon*.ttf").Length +
            " plugin=" + File.Exists(Path.Combine(baseDir, "plugins", "process", "SkinTranslations.dll")));

        try
        {
            MpeCore.MpeInstaller.InstalledExtensions.Remove(package);
            Console.WriteLine("registration removed");
        }
        catch (Exception e)
        {
            Console.WriteLine("registration remove failed: " + e.GetType().Name + ": " + e.Message);
        }
    }
}
