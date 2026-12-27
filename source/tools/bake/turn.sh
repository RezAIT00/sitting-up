#!/bin/bash
# turn.sh <log> <blender args...> : one Blender job on the card, lane and limit from lanes.json. Exit code is Blender's.
cd /d/demos/sitting-up; L=$1; shift; case "$L" in *.log) ;; *) echo "first argument must be a .log file"; exit 2;; esac
read N M < <(node -p "const l=JSON.parse(require('fs').readFileSync('tools/lanes.json'));l.bake+' '+l.maxTurnMinutes")
node D:/demos/sitting-up/tools/card.mjs --name $N --max-minutes $M -- D:/Blender/blender-5.2.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 "$@" > "$L" 2>&1; R=$?
grep -E "^\[|rror|Trace" "$L" | tail -${TAIL:-30}; exit $R
