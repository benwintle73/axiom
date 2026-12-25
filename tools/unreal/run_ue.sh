#!/bin/bash
# on the rented machine: /work/pack and /work/build_ue.py present. Makes the project, builds the level, renders the four cameras.
set -x; UE=$(ls -d /home/ue4/UnrealEngine 2>/dev/null || dirname $(dirname $(dirname $(find / -name UnrealEditor-Cmd -path '*Linux*' 2>/dev/null | head -1)))); ED=$(find $UE -name UnrealEditor-Cmd | head -1); mkdir -p /work/proj/Config /work/out
cat > /work/proj/Street.uproject <<'P'
{"FileVersion":3,"EngineAssociation":"","Category":"","Description":"","Plugins":[{"Name":"PythonScriptPlugin","Enabled":true},{"Name":"EditorScriptingUtilities","Enabled":true},{"Name":"InterchangeEditor","Enabled":true},{"Name":"Interchange","Enabled":true},{"Name":"MovieRenderPipeline","Enabled":true}]}
P
cat > /work/proj/Config/DefaultEngine.ini <<'P'
[/Script/Engine.RendererSettings]
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.GenerateMeshDistanceFields=True
r.Shadow.Virtual.Enable=1
r.RayTracing=True
r.Lumen.HardwareRayTracing=True
r.SkinCache.CompileShaders=True
r.VolumetricFog=1
r.Substrate=False
[/Script/LinuxTargetPlatform.LinuxTargetSettings]
+TargetedRHIs=SF_VULKAN_SM6
[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Game/Street/Avenue
GameDefaultMap=/Game/Street/Avenue
P
export PACK=/work/pack
$ED /work/proj/Street.uproject -ExecutePythonScript=/work/build_ue.py -RenderOffscreen -vulkan -unattended -nosplash -nosound -stdout -FullStdOutLogOutput > /work/build.log 2>&1; echo BUILD_EXIT $?
grep -E "BUILD DONE|MISSING|AXES|Error" /work/build.log | tail -20
$ED /work/proj/Street.uproject /Game/Street/Avenue -ExecCmds="py /work/shots.py" -RenderOffscreen -vulkan -unattended -nosplash -nosound -ResX=2560 -ResY=1440 -stdout -FullStdOutLogOutput > /work/shots.log 2>&1; echo SHOTS_EXIT $?
ls -la /work/out
