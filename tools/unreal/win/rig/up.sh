#!/bin/bash
# up.sh [app folder or packaged binary] : a small screen of its own (:77), a window manager, a compositor (for the glass), then the app with the stand-in. Programs it starts are listed in rig/pids
S=$(cd $(dirname $0) && pwd); export DISPLAY=:77 HOME=$S/home XDG_CONFIG_HOME=$S/home/.config; mkdir -p $XDG_CONFIG_HOME $S/out; : > $S/pids
xdotool getmouselocation > /dev/null 2>&1 || { (setsid nice -n 10 Xvfb :77 -screen 0 1280x720x24 +extension Composite +extension RANDR > /dev/null 2>&1 & echo $! >> $S/xpids); sleep 1; (nice -n 10 openbox > /dev/null 2>&1 & echo $! >> $S/xpids); (nice -n 10 xcompmgr -n > /dev/null 2>&1 & echo $! >> $S/xpids); sleep 1; }
export MERCER_ROOT=${MERCER_ROOT-$S/root} STANDIN_LOG=$S/out/standin.log; rm -f $STANDIN_LOG
if [ -n "$BIN" ]; then A=; else BIN=$S/../dl/linux/electron A=$S/../app; fi; nice -n 10 $BIN $A --no-sandbox --enable-transparent-visuals --use-angle=swiftshader --enable-unsafe-swiftshader --remote-debugging-port=9377 $X > $S/out/app.log 2>&1 & echo $! >> $S/pids; echo $!
