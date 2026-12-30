using UnrealBuildTool;

public class RoomKit : ModuleRules
{
	public RoomKit(ReadOnlyTargetRules Target) : base(Target)
	{
		// The core needs the same result in every configuration. Development uses /fp:fast by default.
		// Changing FPSemantics forces the module to have its own precompiled header.
		FPSemantics = FPSemanticsMode.Precise;
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivatePCHHeaderFile = "Private/RoomKitPCH.h";
		CppStandard = CppStandardVersion.Cpp20;

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });
	}
}
