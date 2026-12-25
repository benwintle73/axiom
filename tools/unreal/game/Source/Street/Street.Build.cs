using UnrealBuildTool;
public class Street : ModuleRules {
  public Street(ReadOnlyTargetRules T) : base(T) {
    PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs; bUseUnity = false;
    PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "Sockets", "Networking", "Json", "ProceduralMeshComponent", "ImageWrapper", "RenderCore", "RHI" });
    if (T.bBuildEditor) PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd", "MaterialEditor" });
  }
}
