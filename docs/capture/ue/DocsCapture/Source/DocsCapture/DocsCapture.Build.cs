using UnrealBuildTool;

public class DocsCapture : ModuleRules
{
	public DocsCapture(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core",
			"CoreUObject",
			"Engine",
			"EditorSubsystem",
			"InputCore",
		});

		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"ApplicationCore",
			"BlueprintGraph",
			"DeveloperSettings",
			"ImageCore",
			"LevelEditor",
			"Slate",
			"SlateCore",
			"UnrealEd",
		});
	}
}
