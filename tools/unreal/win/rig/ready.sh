#!/bin/bash
# waits until the title is ready (at most $1 tries of 4 s)
for i in $(seq 1 ${1:-25}); do sleep 4; r=$(node $(dirname $0)/cdp.mjs 'return [document.querySelector("#load span").textContent, document.body.className, window.__G?.unreal?.state]' 2>&1 | tail -1); case $r in *ready*) echo "$i $r"; exit 0;; esac; done; echo "NOT READY $r"
