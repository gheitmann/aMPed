using System.Diagnostics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Runtime.Versioning;
using System.Windows.Forms;
using MediaPortal.Common.Utils;
using MediaPortal.Configuration;
using MediaPortal.GUI.Library;

[assembly: AssemblyCopyright("Copyright © 2013")]
[assembly: TargetFramework(".NETFramework,Version=v4.0", FrameworkDisplayName = ".NET Framework 4")]
[assembly: AssemblyTitle("Watch Menu")]
[assembly: AssemblyDescription("")]
[assembly: AssemblyConfiguration("")]
[assembly: AssemblyCompany("")]
[assembly: AssemblyProduct("")]
[assembly: AssemblyFileVersion("1.0.1.0")]
[assembly: RuntimeCompatibility(WrapNonExceptionThrows = true)]
[assembly: ComVisible(false)]
[assembly: Guid("5D755A91-F65C-4F8B-B38C-99E8619114C2")]
[assembly: AssemblyTrademark("")]
[assembly: CompatibleVersion("1.1.6.27644")]
[assembly: Debuggable(DebuggableAttribute.DebuggingModes.IgnoreSymbolStoreSequencePoints)]
[assembly: CompilationRelaxations(8)]
[assembly: AssemblyVersion("1.0.1.0")]
namespace WatchMenuPlugin;

[PluginIcons("WatchMenuPlugin.Images.aMPedLogo.png", "WatchMenuPlugin.Images.aMPedLogoDim.png")]
public class WatchMenuWindow : GUIWindow, ISetupForm
{
	private const int WID = 88883;

	public override int GetID => 88883;

	public string PluginName()
	{
		return "Watch Menu";
	}

	public string Description()
	{
		return "Used by aMPed";
	}

	public string Author()
	{
		return "Team aMPed";
	}

	public void ShowPlugin()
	{
		MessageBox.Show("Nothing to configure");
	}

	public bool CanEnable()
	{
		return true;
	}

	public int GetWindowId()
	{
		return 88883;
	}

	public bool DefaultEnabled()
	{
		return true;
	}

	public bool HasSetup()
	{
		return false;
	}

	public bool GetHome(out string strButtonText, out string strButtonImage, out string strButtonImageFocus, out string strPictureImage)
	{
		strButtonText = PluginName();
		strButtonImage = string.Empty;
		strButtonImageFocus = string.Empty;
		strPictureImage = "hover_watch menu.png";
		return true;
	}

	public override bool Init()
	{
		return Load(GUIGraphicsContext.Skin + "\\WatchMenu.xml");
	}
}

