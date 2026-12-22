# Packs each scan's pictures into two game textures: colour+alpha, and normal.xy+roughness+metal.
import json, glob, os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ni
from concurrent.futures import ProcessPoolExecutor
import cv2
os.environ[ 'OPENCV_IO_ENABLE_OPENEXR' ] = '1'
D = os.path.dirname( os.path.abspath( __file__ ) ); O = os.path.join( D, '../game/tex' ); os.makedirs( O, exist_ok=True )
SIZE = { 'props': 1024, 'plants': 1024, 'trees': 1024, 'rocks': 1024 }
def rd( p, mode, s ):
	if p.endswith( '.exr' ):
		import OpenEXR; f = OpenEXR.File( p ).channels(); k = list( f ); a = f[ k[ 0 ] ].pixels if len( k ) == 1 else np.dstack( [ f[ c ].pixels for c in 'RGB' if c in f ] ); a = ( np.clip( a, 0, 1 ) * 255 ).astype( np.uint8 ); im = Image.fromarray( a[ ..., 0 ] if a.ndim == 3 and a.shape[ 2 ] == 1 else a )
	else: im = Image.open( p )
	if im.mode in ( 'I;16', 'I' ): im = Image.fromarray( ( np.asarray( im ) / 257 ).astype( np.uint8 ) )
	return np.asarray( im.convert( mode ).resize( ( s, s ), Image.LANCZOS ) )
def one( a ):
	n, r, s = a; safe = n.replace( '.', '_' ).lower(); lines = ''
	if 'diff' not in r: return f'{ n } has no colour: { r }'
	c = rd( r[ 'diff' ], 'RGB', s ); al = rd( r[ 'alpha' ], 'L', s ) if 'alpha' in r else None
	if al is not None:  # bleed leaf colour under the cut edge, so no pale fringe
		i = ni.distance_transform_edt( al < 100, return_distances=False, return_indices=True ); c = c[ i[ 0 ], i[ 1 ] ]; Image.fromarray( np.dstack( [ c, al ] ), 'RGBA' ).save( f'{ O }/{ safe }_c.png' )
	else: Image.fromarray( c ).save( f'{ O }/{ safe }_c.png' )
	q = rd( r[ 'nor' ], 'RGB', s ) if 'nor' in r else np.full( ( s, s, 3 ), ( 128, 128, 255 ), np.uint8 )
	if 'rough' in r and 'arm' in os.path.basename( r[ 'rough' ] ): m = rd( r[ 'rough' ], 'RGB', s ); ro, me = m[ ..., 1 ], m[ ..., 2 ]
	else: ro = rd( r[ 'rough' ], 'L', s ) if 'rough' in r else np.full( ( s, s ), 200, np.uint8 ); me = rd( r[ 'metal' ], 'L', s ) if 'metal' in r else np.zeros( ( s, s ), np.uint8 )
	Image.fromarray( np.dstack( [ q[ ..., 0 ], q[ ..., 1 ], ro, 255 - me ] ), 'RGBA' ).save( f'{ O }/{ safe }_n.png' ); return f'ok { safe } { sorted( r ) }'
J = []
for f in glob.glob( D + '/build/mats_*.json' ):
	for n, r in json.load( open( f ) ).items():
		if __import__( 're' ).search( r'\.\d{3}$', n ): continue  # the same picture under another name
		J.append( ( n, r, 512 if any( k in n for k in ( 'axe', 'plane', 'horse', 'bucket', 'stool', 'spade', 'basket', 'shell', 'bark_debris', 'dry_branch', 'gnome', 'weed', 'nettle', 'celandine', 'periwinkle', 'dandelion', 'lantern' ) ) else SIZE[ os.path.basename( f )[ 5:-5 ].split( '_' )[ 0 ] ] ) )
with ProcessPoolExecutor( 4 ) as ex:
	for r in ex.map( one, J ): print( r )
