export PACK=/work/pack; ED=/home/ue4/UnrealEngine/Engine/Binaries/Linux/UnrealEditor-Cmd; O="-RenderOffscreen -vulkan -unattended -nosplash -nosound -stdout -FullStdOutLogOutput"
pkill -f UnrealEditor-Cmd; sleep 2
case $1 in *b*) rm -rf /work/proj/Content; $ED /work/proj/Street.uproject -ExecutePythonScript=/work/build_ue.py $O > /work/build.log 2>&1; echo BUILD_EXIT $?; grep -aE "BUILD DONE|LogPython: Error" /work/build.log | tail -12;; esac
grep -aq "BUILD DONE" /work/build.log || exit 1
case $1 in *s*) $ED /work/proj/Street.uproject /Game/Street/Avenue -ExecCmds="py /work/shots.py" $O -ResX=2560 -ResY=1440 > /work/shots.log 2>&1; echo SHOTS_EXIT $?;; esac
