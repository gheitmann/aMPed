using System;
using MpeCore;

// Regenerates the serialized UniqueFileList of an MPE package description with
// MpeCore itself. Without this step the native installer only processes the
// file list that was indexed when the package was created.
//
// Build x86 (MpeCore.dll is 32-bit):
//   csc /platform:x86 /r:MpeCore.dll /out:MpeIndex.exe MpeIndex.cs
// Run:
//   MpeIndex.exe <template.xml> <output.xml>
class MpeIndex
{
    static int Main(string[] args)
    {
        if (args.Length < 2)
        {
            Console.WriteLine("usage: MpeIndex <template.xml> <output.xml>");
            return 2;
        }
        var package = new PackageClass();
        if (!package.Load(args[0]))
        {
            Console.WriteLine("Load failed: " + args[0]);
            return 1;
        }
        package.GenerateUniqueFileList();
        package.Save(args[1]);
        Console.WriteLine("installable=" + package.GetInstallableFileCount());
        return 0;
    }
}
