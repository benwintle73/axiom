#!/bin/bash
# stops what up.sh started: the app always, the screen with "all"
S=$(cd $(dirname $0) && pwd); for p in $(cat $S/pids) $([ "$1" = all ] && tac $S/xpids); do kill $p 2>/dev/null; done; [ "$1" = all ] && rm -f $S/xpids; true
