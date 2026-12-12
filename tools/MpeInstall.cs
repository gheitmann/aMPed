using System;
using System.Collections;
using System.IO;
using MpeCore;
using MpeCore.Classes.ZipProvider;

// Installs one .mpe1 into the real MediaPortal installation and registers it.
//   MpeInstall.exe <mpe1> <MP data folder> <MP program folder> <Windows\Fonts>
class MpeInstall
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
        foreach (var group in package.Groups.Items) group.Checked = true;
        Console.WriteLine("== " + package.GeneralInfo.Name + " " + package.GeneralInfo.Version);
        package.Install(null);
        Console.WriteLine("files=" + package.UnInstallInfo.Items.Count);

        try
        {
            MpeCore.MpeInstaller.InstalledExtensions.Add(package);
            Console.WriteLine("registered");
        }
        catch (Exception e)
        {
            Console.WriteLine("register failed: " + e.GetType().Name + ": " + e.Message);
        }
    }
}
