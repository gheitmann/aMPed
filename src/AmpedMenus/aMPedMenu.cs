// aMPed menu plugin, rebuilt for MediaPortal 1.39 (original: Dadeo/Migue, 2015).
// Behaviour matches the original DLL: a GUIWindow with a fixed id, no configuration.
using System;
using System.Reflection;
using System.Runtime.InteropServices;
using MediaPortal.Common.Utils;
using System.Windows.Forms;
using MediaPortal.GUI.Library;
using MediaPortal.Util;

[assembly: ComVisible(false)]
[assembly: CompatibleVersion("1.39.0.0")]
[assembly: Guid("27F5A82F-3EAE-4159-931A-97AA7A440CC0")]
[assembly: AssemblyTitle("aMPed Menu")]
[assembly: AssemblyVersion("1.0.1.0")]
[assembly: AssemblyFileVersion("1.0.1.0")]

namespace aMPedMenuPlugin
{
    public class aMPedMenuWindow : GUIWindow, ISetupForm
    {
        private const int WindowId = 88887;

        public override int GetID { get { return WindowId; } }

        public int GetWindowId() { return WindowId; }

        public string PluginName() { return "aMPed Menu"; }
        public string Description() { return "Used by aMPed"; }
        public string Author() { return "Team aMPed"; }

        public void ShowPlugin() { MessageBox.Show("Nothing to configure"); }

        public bool CanEnable() { return true; }
        public bool DefaultEnabled() { return true; }
        public bool HasSetup() { return false; }

        public bool GetHome(out string strButtonText, out string strButtonImage,
                            out string strButtonImageFocus, out string strPictureImage)
        {
            strButtonText = PluginName();
            strButtonImage = string.Empty;
            strButtonImageFocus = string.Empty;
            strPictureImage = "hover_extra menu.png";
            return true;
        }

        public override bool Init() { return Load(GUIGraphicsContext.Skin + "\\aMPedMenu.xml"); }
    }
}
