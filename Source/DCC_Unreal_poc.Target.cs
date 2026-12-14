using UnrealBuildTool;
using System.Collections.Generic;

public class DCC_Unreal_pocTarget : TargetRules
{
	public DCC_Unreal_pocTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("DCC_Unreal_poc");
		// This PC also has VS 2026 with a partial older MSVC that lacks delayimp.lib; use the 2022 Build Tools.
		WindowsPlatform.Compiler = WindowsCompiler.VisualStudio2022;
	}
}
