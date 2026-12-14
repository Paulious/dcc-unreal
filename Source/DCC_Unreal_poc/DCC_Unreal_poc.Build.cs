using UnrealBuildTool;

public class DCC_Unreal_poc : ModuleRules
{
	public DCC_Unreal_poc(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput",
			"AIModule", "UMG", "Slate", "SlateCore", "NavigationSystem"
		});
	}
}
