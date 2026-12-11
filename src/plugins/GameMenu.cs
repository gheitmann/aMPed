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
[assembly: AssemblyTitle("Game Menu")]
[assembly: AssemblyDescription("")]
[assembly: AssemblyConfiguration("")]
[assembly: AssemblyCompany("")]
[assembly: AssemblyProduct("")]
[assembly: AssemblyFileVersion("1.0.1.0")]
[assembly: RuntimeCompatibility(WrapNonExceptionThrows = true)]
[assembly: ComVisible(false)]
[assembly: Guid("bb23e3c6-cab0-44ce-8756-d1c72f26410c")]
[assembly: AssemblyTrademark("")]
[assembly: CompatibleVersion("1.1.6.27644")]
[assembly: Debuggable(DebuggableAttribute.DebuggingModes.IgnoreSymbolStoreSequencePoints)]
[assembly: CompilationRelaxations(8)]
[assembly: AssemblyVersion("1.0.1.0")]
namespace GameMenuPlugin;

[PluginIcons("GameMenuPlugin.Images.aMPedLogo.png", "GameMenuPlugin.Images.aMPedLogoDim.png")]
public class GameMenuWindow : GUIWindow, ISetupForm
{
	private const int WID = 888811;

	public override int GetID => 888811;

	public string PluginName()
	{
		return "Game Menu";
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
		return 888811;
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
		strPictureImage = "hover_game menu.png";
		return true;
	}

	public override bool Init()
	{
		return Load(GUIGraphicsContext.Skin + "\\GameMenu.xml");
	}
}

