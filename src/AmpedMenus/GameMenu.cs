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
[assembly: Guid("bb23e3c6-cab0-44ce-8756-d1c72f26410c")]
[assembly: AssemblyTitle("Game Menu")]
[assembly: AssemblyVersion("1.0.1.0")]
[assembly: AssemblyFileVersion("1.0.1.0")]

namespace GameMenuPlugin
{
    public class GameMenuWindow : GUIWindow, ISetupForm
    {
        private const int WindowId = 888811;

        public override int GetID { get { return WindowId; } }

        public int GetWindowId() { return WindowId; }

        public string PluginName() { return "Game Menu"; }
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
            strPictureImage = "hover_game menu.png";
            return true;
        }

        public override bool Init() { return Load(GUIGraphicsContext.Skin + "\\GameMenu.xml"); }
    }
}
