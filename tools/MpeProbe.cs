using System;
using System.Collections;
using System.IO;
using MpeCore;
using MpeCore.Classes.ZipProvider;

// Generische Installationsprobe: MpeProbe.exe <mpe1> <MP data> <MP program> <Windows\Fonts> <Skinname>
class MpeProbe
{
    static void Main(string[] args)
    {
        string root = args[1], baseDir = args[2], fonts = args[3], skinName = args[4];
        string skin = Path.Combine(root, "skin", skinName);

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
        Console.WriteLine("package: " + package.GeneralInfo.Name + " " + package.GeneralInfo.Version
            + " groups=" + package.Groups.Items.Count);
        foreach (var group in package.Groups.Items) group.Checked = true;
        try
        {
            package.Install(null);
            Console.WriteLine("install ok: files=" + Count(skin) + " registered=" + package.UnInstallInfo.Items.Count);
        }
        catch (Exception e)
        {
            Console.WriteLine("install failed: " + e.GetType().Name + ": " + e.Message);
            Console.WriteLine(e.StackTrace);
        }
        Console.WriteLine("skin dir exists: " + Directory.Exists(skin));
        try
        {
            package.UnInstall();
            Console.WriteLine("uninstall ok: files=" + Count(skin));
        }
        catch (Exception e)
        {
            Console.WriteLine("uninstall failed: " + e.GetType().Name + ": " + e.Message);
        }
    }

    static int Count(string dir)
    {
        return Directory.Exists(dir) ? Directory.GetFiles(dir, "*", SearchOption.AllDirectories).Length : 0;
    }
}
