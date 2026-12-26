#!/bin/bash
# every way it can end. For each: how it is brought about, what the message says, and that nothing is left running
S=$(cd $(dirname $0) && pwd); cd $S; export DISPLAY=:77; left() { ps aux | grep -E "[s]tandin.mjs|[t]est/paint|[w]inapp/dl/linux/electron" | wc -l; }
shot() { for i in $(seq 1 30); do sleep 1; node cdp.mjs 'return [document.querySelector("h1").textContent, document.querySelector("p").textContent.replace(/\n+/g," / "), document.querySelector("small").textContent]' message 2>/dev/null | grep -v "no page" && break; done; sleep .7; import -window root out/end_$1.png; echo "  picture part still running: $(ps aux | grep -c "[s]tandin.mjs")"; xdotool key Escape; sleep 2; echo "  left after Close: $(left)"; }
one() { echo "== $1"; }
case $1 in
die) one "Unreal stops at once"; STANDIN=die bash up.sh > /dev/null; shot die;;
crash) one "Unreal crashes in play"; STANDIN=crash:6 bash up.sh > /dev/null; shot crash;;
page) one "the page crashes"; bash up.sh > /dev/null; bash ready.sh; P=$(ps -C electron -o pid,args | grep "type=renderer" | awk '{print $1}' | head -1); kill -9 $P; shot page;;
main) one "the app itself is killed"; bash up.sh > /dev/null; bash ready.sh; kill -9 $(cat pids); sleep 2; echo "  left: $(left)";;
hang) one "Unreal stops answering (limit 45 s)"; STANDIN=hang:3 bash up.sh > /dev/null; bash ready.sh; sleep 24; shot hang;;
files) one "a part was not unzipped"; mkdir -p part/picture; echo '[{"p":"picture/big.ucas","n":5,"s":[3,2]},{"p":"picture/a.pak","n":3}]' > part/files.json; printf abc > part/picture/big.ucas.001; MERCER_ROOT=$S/part bash up.sh > /dev/null; shot files;;
f4) one "Alt+F4"; bash up.sh > /dev/null; bash ready.sh; xdotool key alt+F4; sleep 2; echo "  left: $(left)";;
exit) one "Unreal is closed by itself"; STANDIN=exit:8 bash up.sh > /dev/null; sleep 16; echo "  left: $(left)";;
twice) one "started twice"; bash up.sh > /dev/null; bash ready.sh; A=$(ps aux | grep -c "[s]tandin.mjs"); P=$(cat pids); bash up.sh > /dev/null; sleep 4; echo "  picture parts before and after: $A $(ps aux | grep -c "[s]tandin.mjs")"; kill $P; sleep 2; echo "  left: $(left)";;
esac
