# halves.py file outdir : cuts the game into part1 and part2 that weigh about the same once compressed
import sys, os, zlib, shutil
from concurrent.futures import ThreadPoolExecutor
f, out = sys.argv[ 1 : 3 ]; n = os.path.getsize( f ); C = 1 << 24
def weigh( o ):
    with open( f, 'rb' ) as h: h.seek( o ); return len( zlib.compress( h.read( C ), 6 ) )
w = list( ThreadPoolExecutor( 4 ).map( weigh, range( 0, n, C ) ) ); a = i = 0
while a < sum( w ) / 2: a += w[ i ]; i += 1
with open( f, 'rb' ) as h:
    with open( out + '/part1', 'wb' ) as p:
        for _ in range( i ): p.write( h.read( C ) )
    with open( out + '/part2', 'wb' ) as p: shutil.copyfileobj( h, p, C )
print( i * C )
