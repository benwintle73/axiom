using UnrealBuildTool;
public class StreetTarget : TargetRules { public StreetTarget(TargetInfo T) : base(T) { Type = TargetType.Game; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest; ExtraModuleNames.Add("Street"); } }
