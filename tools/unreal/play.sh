#!/bin/bash
# On the rented machine. play.sh setup | code | level | turn | run [W H] | page. Needs /work/pack (split parts in /work/send), /work/repo (this branch), the engine in /home/ue4.
UE=/home/ue4/UnrealEngine; ED=$UE/Engine/Binaries/Linux/UnrealEditor-Cmd; PR=/work/proj; X=/work/repo/tools/unreal; O="-RenderOffscreen -vulkan -unattended -nosplash -nosound -stdout -FullStdOutLogOutput"; S=; [ $(id -u) = 0 ] || S=sudo; export PACK=/work/pack
export CHAPTER=${CHAPTER:-1}; if [ $CHAPTER = 1 ]; then MAP=/Game/Street/Avenue; LOOKS="white whole final dynmat dyn robot hero corner rain scan inside"; elif [ $CHAPTER = 2 ]; then MAP=/Game/Flood/Suburb; LOOKS="dynmat dyn ch2"; elif [ $CHAPTER = 3 ]; then MAP=/Game/Under/Terminus; LOOKS="dynmat dyn ch3"; else MAP=/Game/Street/Hospital; LOOKS="white dynmat dyn ch$CHAPTER"; fi # CHAPTER=0: /work/pack and /work/proj are then that chapter's own. CHAPTER=2 and 3 live in chapter 1's project, with their own packs in /work/pack2 and /work/pack3
quit() { pkill -f 'Binaries/Linux/[U]nrealEditor'; for i in 1 2 3 4 5 6 7 8; do pgrep -f 'Binaries/Linux/[U]nrealEditor' > /dev/null || return; sleep 1; done; pkill -9 -f 'Binaries/Linux/[U]nrealEditor'; sleep 1; } # two at once write over each other
case $1 in
setup) mkdir -p $PR/Config $PR/Source /work/out; cat > $PR/Street.uproject <<'P'
{"FileVersion":3,"EngineAssociation":"","Category":"","Description":"","Modules":[{"Name":"Street","Type":"Runtime","LoadingPhase":"Default"}],"Plugins":[{"Name":"PythonScriptPlugin","Enabled":true},{"Name":"EditorScriptingUtilities","Enabled":true},{"Name":"InterchangeEditor","Enabled":true},{"Name":"Interchange","Enabled":true},{"Name":"ProceduralMeshComponent","Enabled":true},{"Name":"PixelStreaming2","Enabled":true}]}
P
cat > $PR/Config/DefaultEngine.ini <<'P'
[/Script/Engine.RendererSettings]
r.DynamicGlobalIlluminationMethod=1
r.ReflectionMethod=1
r.GenerateMeshDistanceFields=True
r.Shadow.Virtual.Enable=1
r.RayTracing=True
r.Lumen.HardwareRayTracing=True
r.SkinCache.CompileShaders=True
r.VolumetricFog=1
r.MegaLights.EnableForProject=1
r.Substrate=False
r.AllowStaticLighting=False
r.DefaultFeature.AutoExposure=False
r.DefaultFeature.MotionBlur=False
[/Script/LinuxTargetPlatform.LinuxTargetSettings]
!TargetedRHIs=ClearArray
+TargetedRHIs=SF_VULKAN_SM6
[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Game/Street/Avenue
GameDefaultMap=/Game/Street/Avenue
GlobalDefaultGameMode=/Script/Street.MirrorMode
[/Script/Engine.Engine]
bSmoothFrameRate=False
[SystemSettings]
r.Vulkan.Bindless.MaxResourceUniformTexelBufferCount=262144
r.Vulkan.Bindless.MaxResourceStorageTexelBufferCount=262144
r.Vulkan.Bindless.MaxResourceStorageBufferCount=262144
r.Vulkan.Bindless.MaxResourceSampledImageCount=262144
r.Vulkan.Bindless.MaxResourceStorageImageCount=131072
r.Vulkan.Bindless.MaxResourceUniformBufferCount=262144
P
cat > $PR/Config/DefaultGame.ini <<'P'
[/Script/UnrealEd.ProjectPackagingSettings]
+MapsToCook=(FilePath="/Game/Street/Avenue")
+DirectoriesToAlwaysCook=(Path="/Game/Street/Dyn")
+DirectoriesToAlwaysCook=(Path="/Engine/BasicShapes")
P
sed -i "s#/Game/Street/Avenue#$MAP#" $PR/Config/*.ini; [ $CHAPTER = 3 ] && echo '+DirectoriesToAlwaysCook=(Path="/Game/Under/Mat")' >> $PR/Config/DefaultGame.ini;; # the C++ side asks for these by name
code) rm -rf $PR/Source; cp -r $X/game/Source $PR/; time $UE/Engine/Build/BatchFiles/Linux/Build.sh StreetEditor Linux Development -project=$PR/Street.uproject -waitmutex 2>&1 | grep -E "error|warning: |Error|Result|succeeded|FAILED|Total" | head -60; echo CODE_EXIT;;
level) cp $X/build_ue.py $X/live.py $X/look/room.hlsl /work/; rm -rf $PR/Content; $ED $PR/Street.uproject -ExecutePythonScript=/work/build_ue.py $O > /work/build.log 2>&1; echo BUILD_EXIT $?; grep -aE "BUILD DONE|LogPython: Error" /work/build.log | tail -5; rm -f /work/cmd.*
  bash $0 look $LOOKS; echo LEVEL_EXIT;;
look) shift; quit; rm -f /work/cmd.*
  (nohup $ED $PR/Street.uproject $MAP -ExecCmds="py /work/live.py" $O -ResX=1920 -ResY=1080 > /work/live.log 2>&1 &) ; for f in $*; do rm -f /work/cmd.out; cat $X/look/kit.py $X/look/$f.py > /work/cmd.new; mv /work/cmd.new /work/cmd.py; touch /work/cmd.py; for i in $(seq 1 400); do sleep 3; grep -q RAN /work/cmd.out 2>/dev/null && break; done; echo "== $f"; tail -25 /work/cmd.out | cut -c1-400; cp /work/cmd.out /work/$f.out; done; echo LOOK_EXIT;;
turn) $S apt-get update -qq; $S apt-get install -y -qq coturn > /tmp/apt.log 2>&1; tail -1 /tmp/apt.log; IP=$(hostname -I | cut -d' ' -f1); (nohup turnserver -n --listening-ip=$IP --relay-ip=$IP --listening-port=3478 --no-udp --no-tls --no-dtls --no-cli --lt-cred-mech --user=play:$TURNPASS --realm=play --allowed-peer-ip=$IP --min-port=49200 --max-port=49400 --log-file=stdout > /work/turn.log 2>&1 &); sleep 1; pgrep -a turnserver | cut -c1-60;;
page) cd $X/stream && npm i --silent 2>&1 | tail -2; pkill -f '[s]erver.mjs'; (GAME=/work/repo KEY=$KEY TURN=$TURN nohup node server.mjs > /work/page.log 2>&1 &); sleep 3; tail -2 /work/page.log;;
pack) quit; rm -rf /work/out; time $UE/Engine/Build/BatchFiles/RunUAT.sh BuildCookRun -project=$PR/Street.uproject -noP4 -platform=Linux -clientconfig=Development -build -cook -stage -pak -iostore -compressed -archive -archivedirectory=/work/out -map=$MAP -unattended -utf8output > /work/pack.log 2>&1; tail -5 /work/pack.log; du -sh /work/out/*; mkdir -p /work/build; rm -f /work/build/*; (cd /work/out/Linux 2>/dev/null && tar c . | split -b 60M - /work/build/p; cd /work/build && md5sum p* > list.txt; du -sh .); echo PACK_EXIT;;
run) quit; Q=$(awk '{print $1=="max"?0:int($1/$2)}' /sys/fs/cgroup/cpu.max); N=$(nproc); T=; [ $Q -gt 0 ] && [ $Q -lt $N ] && T="taskset -c 0-$((Q > 12 ? Q - 4 : Q - 1))" # a rented share of a big machine: without this the engine starts a worker per core it can see, and is then held back
  (nohup $T $UE/Engine/Binaries/Linux/UnrealEditor $PR/Street.uproject $MAP -game ${O/-nosound/} -ForceRes -ResX=${2:-1920} -ResY=${3:-1080} -PixelStreamingConnectionURL=ws://127.0.0.1:8888 -PixelStreamingURL=ws://127.0.0.1:8888 -PixelStreamingEncoderCodec=H264 -PixelStreamingWebRTCDisableTransmitAudio=true -PixelStreamingWebRTCDisableReceiveAudio=true -ExecCmds="r.VSync 0,t.MaxFPS 60,r.Streaming.PoolSize 8000,r.ScreenPercentage 100,r.Shadow.Virtual.ResolutionLodBiasLocal -2" $RUNX > /work/run.log 2>&1 &); echo RUNNING;;
esac
