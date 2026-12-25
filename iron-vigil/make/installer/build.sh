#!/bin/bash
# build.sh <folder with IronVigil.exe, .pck, .dll>  : the two setup files, both packed at once
O=$1; H=$(cd "$(dirname "$0")" && pwd); N=$(stat -c %s "$O/IronVigil.pck"); C=${CUT:-1285000000}
head -c $C "$O/IronVigil.pck" > "$O/part1"; tail -c +$((C+1)) "$O/IronVigil.pck" > "$O/part2"; cat "$O/part1" "$O/part2" | cmp - "$O/IronVigil.pck" || exit 1
makensis -V2 -DOUT="$O" -DSIZE=$N "$H/setup.nsi" & makensis -V2 -DOUT="$O" "$H/setup2.nsi" & wait; ls -la "$O"/*Setup*; echo PACKED
