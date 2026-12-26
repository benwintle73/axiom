#!/bin/bash
# pack.sh UNREAL_FOLDER [GAME_FOLDER] [OUT_FOLDER]
# UNREAL_FOLDER: what Unreal's packaging leaves for Windows (it holds Street/Binaries/Win64/Street*.exe). GAME_FOLDER: the web game (default /home/user/axiom-ue), at the version the Unreal level was exported from.
# Makes OUT/MERCER, ready to run, and OUT/MERCER.zip, or MERCER-1.zip, MERCER-2.zip ... each under 1.9 GB. Needs node, npm, unzip, zip, ImageMagick; no Windows and no Wine.
set -euo pipefail; umask 022; H=$(cd "$(dirname "$0")" && pwd); UE=$(cd "${1:?which folder did Unreal make?}" && pwd); GAME=$(cd "${2:-/home/user/axiom-ue}" && pwd); OUT=${3:-$H/out}; V=45.8.2; SUM=995589212d0daceb6e37e828dcc565765c343aba9bf2b7acbc4f912c8b1be3b3; LIMIT=${LIMIT:-1850000000}; SLICE=${SLICE:-900000000}; M=$OUT/MERCER
[ -d "$UE/Street/Binaries/Win64" ] || { for d in "$UE"/*/; do [ -d "$d/Street/Binaries/Win64" ] && UE=${d%/}; done; }; ls "$UE"/Street/Binaries/Win64/Street*.exe > /dev/null 2>&1 || { echo "No Street/Binaries/Win64/Street*.exe in $UE"; exit 1; }
mkdir -p "$H/dl" "$OUT"; rm -rf "$M" "$OUT"/MERCER*.zip; mkdir -p "$M"; [ -d "$H/tools/node_modules" ] || (cd "$H/tools" && npm i --silent)
Z=$H/dl/e-win32-x64.zip; [ -f "$Z" ] || curl -fsSL -o "$Z" "https://github.com/electron/electron/releases/download/v$V/electron-v$V-win32-x64.zip"; echo "$SUM  $Z" | sha256sum -c --quiet -
echo "1 the game"; node "$H/tools/web.mjs" "$GAME" "$H/app/web"
echo "2 the app"; unzip -q "$Z" -d "$M"; rm -f "$M/resources/default_app.asar" "$M/version"; find "$M/locales" -type f ! -name 'en-US.pak' -delete; mv "$M/LICENSE" "$M/LICENSE.electron.txt"; convert "$GAME/assets/icon-512.png" -define icon:auto-resize=256,128,64,48,32,16 "$H/dl/icon.ico"; node "$H/tools/exe.mjs" "$M" "$H/app" "$H/dl/icon.ico"
echo "3 the picture"; mkdir "$M/picture"; (cd "$UE" && tar c --exclude='*.pdb' --exclude='*.debug' --exclude='CrashReportClient*' --exclude='Manifest_*.txt' --exclude='./Street.exe' --exclude='*/Extras/Redist' --exclude='*/Saved' .) | tar x -C "$M/picture"
cp "$H/tools/READ-ME.txt" "$M/READ ME.txt"; printf '@echo off\r\nstart "" "%%~dp0MERCER.exe" --inset\r\n' > "$M/If the screen is black.bat"
echo "the lock"; CODE_FILE=${CODE_FILE:?the file with the code} node "$H/tools/lock.mjs" "$M"
echo "4 checks"; B=$M/picture/Street/Binaries/Win64; for d in msvcp140.dll vcruntime140.dll vcruntime140_1.dll; do find "$M/picture" -iname "$d" | grep -q . || echo "  WARNING: $d is not in the folder. On a PC without the Visual C++ runtime the game will not start. See patch.md, 'the runtime'"; done
node "$H/tools/parts.mjs" "$M" "$OUT" "$LIMIT" "$SLICE" "${BLOCK_WORDS:-}"
ls -la "$OUT"/*.zip | awk '{print "  " $5, $9}'; echo PACKED
