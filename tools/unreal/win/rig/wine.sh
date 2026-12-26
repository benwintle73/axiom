#!/bin/bash
# starts the packed Windows folder itself under Wine, with the small Windows stand-in inside it
S=$(cd $(dirname $0) && pwd); cd $S/../out/MERCER; exec env -i PATH=/usr/bin:/bin HOME=$S/wh WINEPREFIX=$S/wh/w DISPLAY=:77 WINEDEBUG=-all LANG=C.UTF-8 nice -n 10 /usr/lib/wine/wine64 MERCER.exe --no-sandbox --remote-debugging-port=9377 "$@"
