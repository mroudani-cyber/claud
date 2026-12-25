#!/bin/bash
# build.sh <folder with IronVigil.exe, .pck, .dll> : the setup files, packed at once. PACK=lzma is a third smaller and takes six times as long
O=$1; H=$(cd "$(dirname "$0")" && pwd); P=$O/IronVigil.pck; n=${PARTS:-4}; [ -s $P ] || { echo "no pck"; exit 1; }
N=$(stat -c %s $P); sha256sum $P | cut -c1-64 > $O/pck.sha; c=(0 $(python3 $H/cuts.py $P $n 46000000)); echo "cuts ${c[*]}"
for ((i=n;i>1;i--)); do tail -c +$((${c[i-1]}+1)) $P > $O/part$i; truncate -s ${c[i-1]} $P; done; mv $P $O/part1   # taken apart from behind, so it needs little room
l=""; for ((i=1;i<=n;i++)); do l="$l $O/part$i"; done; [ "$(cat $l | sha256sum | cut -c1-64)" = "$(cat $O/pck.sha)" ] || { echo SPLITBAD; exit 1; }
makensis -V2 -DPACK=${PACK:-zlib} -DOUT=$O -DSIZE=$N $H/setup.nsi & for ((i=2;i<=n;i++)); do makensis -V2 -DPACK=${PACK:-zlib} -DOUT=$O -DN=$i $H/setup2.nsi & done; wait; ls -la $O | grep Setup; echo PACKED
