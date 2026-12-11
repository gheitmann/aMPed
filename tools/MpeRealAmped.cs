using System;
using System.Collections;
using System.IO;
using MpeCore;
using MpeCore.Classes.ZipProvider;

// Real-installation probe for aMPed 4.0: install -> verify -> uninstall.
// Elevated run, x64 build so the PlatformTarget_x64 plugin items install too.
//   MpeRealAmped.exe <mpe1> <MP data folder> <MP program folder> <Windows\Fonts>
class MpeRealAmped
{
    static string skin, pluginX64;

    static void Main(string[] args)
    {
        string root = args[1], baseDir = args[2], fonts = args[3];
        skin = Path.Combine(root, "skin", "aMPed");
        pluginX64 = Path.Combine(baseDir, "plugins", "windows", "aMPed Menu.dll");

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

        Console.WriteLine("is64=" + (IntPtr.Size == 8));
        var package = new ZipProviderClass().Load(args[0]);
        foreach (var group in package.Groups.Items) group.Checked = true;
        package.Install(null);

        Console.WriteLine("pluginArch=" + Arch(pluginX64));
        Console.WriteLine("install: files=" + Count() +
            " rating=" + File.Exists(Path.Combine(skin, "DialogUserRating.xml")) +
            " plugins=" + Directory.GetFiles(Path.Combine(baseDir, "plugins", "windows"), "*.dll").Length +
            " registered=" + package.UnInstallInfo.Items.Count);

        try
        {
            package.UnInstall();
            Console.WriteLine("uninstall: files=" + Count() +
                " ampedMenu=" + File.Exists(pluginX64));
            MpeCore.MpeInstaller.InstalledExtensions.Remove(package);
            Console.WriteLine("registration removed");
        }
        catch (Exception e)
        {
            Console.WriteLine("uninstall failed: " + e.GetType().Name + ": " + e.Message);
        }
    }

    static string Arch(string path)
    {
        if (!File.Exists(path)) return "fehlt";
        using (var stream = File.OpenRead(path))
        {
            var head = new byte[0x200];
            stream.Read(head, 0, head.Length);
            int pe = BitConverter.ToInt32(head, 0x3c);
            stream.Seek(pe, SeekOrigin.Begin);
            var sig = new byte[6];
            stream.Read(sig, 0, 6);
            int machine = BitConverter.ToUInt16(sig, 4);
            return machine == 0x14c ? "x86" : machine == 0x8664 ? "x64" : ("0x" + machine.ToString("x"));
        }
    }

    static int Count()
    {
        return Directory.Exists(skin) ? Directory.GetFiles(skin, "*", SearchOption.AllDirectories).Length : 0;
    }
}
