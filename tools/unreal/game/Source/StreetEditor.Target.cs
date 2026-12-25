using UnrealBuildTool;
public class StreetEditorTarget : TargetRules { public StreetEditorTarget(TargetInfo T) : base(T) { Type = TargetType.Editor; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest; ExtraModuleNames.Add("Street"); } }
