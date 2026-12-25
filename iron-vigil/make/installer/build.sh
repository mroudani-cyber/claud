#!/bin/bash
# build.sh <folder with IronVigil.exe, .pck, .dll> : the three setup files, packed at once
O=$1; H=$(cd "$(dirname "$0")" && pwd); P=$O/IronVigil.pck; N=$(stat -c %s $P); C=$(( (N+2)/3 ))
sha256sum $P | cut -c1-64 > $O/pck.sha   # taken apart from behind, so it needs little room
tail -c +$((2*C+1)) $P > $O/part3; truncate -s $((2*C)) $P; tail -c +$((C+1)) $P > $O/part2; truncate -s $C $P; mv $P $O/part1
[ "$(cat $O/part1 $O/part2 $O/part3 | sha256sum | cut -c1-64)" = "$(cat $O/pck.sha)" ] || { echo SPLITBAD; exit 1; }
makensis -V2 -DOUT=$O -DSIZE=$N $H/setup.nsi & a=$!; makensis -V2 -DOUT=$O -DN=2 $H/setup2.nsi & b=$!; makensis -V2 -DOUT=$O -DN=3 $H/setup2.nsi & c=$!
wait $a; echo "A $?"; wait $b; echo "B $?"; wait $c; echo "C $?"; echo PACKED
