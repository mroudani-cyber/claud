# Pack the ambientCG (CC0) steel scans into the runtime textures.
#   python3 tools/pack_textures.py <dir with the unzipped 1K-JPG sets of Metal055A, Metal046A, Metal053C>
# Download: https://ambientcg.com/get?file=<id>_1K-JPG.zip
import sys, os
import numpy as np
from PIL import Image
src = sys.argv[ 1 ]
out = os.path.join( os.path.dirname( __file__ ), '..', 'game', 'public', 'assets', 'tex' )
os.makedirs( out, exist_ok=True )
X = lambda n, k: os.path.join( src, n, f'{n}_1K-JPG_{k}.jpg' )
L = lambda n, k: np.asarray( Image.open( X( n, k ) ).convert( 'RGB' ).resize( ( 1024, 1024 ) ), dtype=np.float32 ) / 255
lum = lambda c: c @ [ 0.2126, 0.7152, 0.0722 ]
c55, c46, c53 = L( 'Metal055A', 'Color' ), L( 'Metal046A', 'Color' ), L( 'Metal053C', 'Color' )
rust = np.clip( ( c53[ ..., 0 ] - c53[ ..., 2 ] ) * 3.2, 0, 1 )  # how orange the scan is
alb = np.stack( [ lum( c55 ) / lum( c55 ).mean() * 0.5, lum( c46 ) / lum( c46 ).mean() * 0.5, rust ], - 1 )
Image.fromarray( ( np.clip( alb, 0, 1 ) * 255 ).astype( np.uint8 ) ).save( os.path.join( out, 'steel_albedo.jpg' ), quality=92 )
r = np.stack( [ L( n, 'Roughness' )[ ..., 0 ] for n in ( 'Metal055A', 'Metal046A', 'Metal053C' ) ], - 1 )
Image.fromarray( ( r * 255 ).astype( np.uint8 ) ).save( os.path.join( out, 'steel_rough.jpg' ), quality=92 )
for n in ( 'Metal055A', 'Metal046A' ):
	Image.open( X( n, 'NormalGL' ) ).convert( 'RGB' ).save( os.path.join( out, f'{n}_normal.jpg' ), quality=94 )
