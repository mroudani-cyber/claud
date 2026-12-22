# Sky photographs -> one strength each, with the sun disc taken out (the game's own sun lights the scene) and its place written down.
import numpy as np, cv2, json, sys, os
S = sys.argv[ 1 ]; O = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/sky' ); os.makedirs( O, exist_ok=True ); J = {}
for tag, n in ( ( 'day', 'kloofendal_48d_partly_cloudy_puresky' ), ( 'gold', 'qwantani_late_afternoon_puresky' ), ( 'storm', 'kloofendal_overcast_puresky' ), ( 'dusk', 'qwantani_dusk_2_puresky' ), ( 'night', 'qwantani_night_puresky' ), ( 'morning', 'qwantani_morning_puresky' ) ):
	f = f'{ S }/{ n }_2k.hdr'
	if not os.path.exists( f ): print( 'missing', n ); continue
	a = cv2.imread( f, cv2.IMREAD_UNCHANGED )[ :, :, ::-1 ].astype( np.float32 ); h, w = a.shape[ :2 ]; L = a.mean( 2 ); lat = ( .5 - ( np.arange( h ) + .5 ) / h ) * np.pi; wt = np.cos( lat )[ :, None ]; up = lat > 0
	j, i = np.unravel_index( cv2.GaussianBlur( L, ( 0, 0 ), 2 ).argmax(), L.shape ); u, v = ( i + .5 ) / w, ( j + .5 ) / h
	cap = np.percentile( L[ up ], 99.3 ) * 2.2; sun = np.maximum( L - cap, 0 ); E = float( ( sun * wt ).sum() * ( np.pi / h ) * ( 2 * np.pi / w ) ); k = np.minimum( 1, cap / np.maximum( L, 1e-6 ) )[ ..., None ]; b = a * k
	amb = float( ( L.clip( 0, cap ) * wt )[ up ].sum() / ( wt * np.ones_like( L ) )[ up ].sum() ); sc = 1.0 / amb; b = b * sc
	hz = b[ int( h * .47 ):int( h * .5 ) ].mean( ( 0, 1 ) ); b[ h // 2: ] = b[ h // 2: ] * .0 + hz * np.linspace( 1, .35, h - h // 2 )[ :, None, None ]
	cv2.imwrite( f'{ O }/{ tag }.exr', b[ :, :, ::-1 ].astype( np.float32 ), [ cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF ] ) if 0 else cv2.imwrite( f'{ O }/{ tag }.hdr', b[ :, :, ::-1 ].astype( np.float32 ) )
	J[ tag ] = { 'u': round( float( u ), 4 ), 'el': round( float( 90 - v * 180 ), 2 ), 'amb': round( amb, 4 ), 'sun_over_sky': round( E * sc, 3 ), 'horizon': [ round( float( x ), 3 ) for x in hz ], 'zenith': [ round( float( x ), 3 ) for x in b[ :h // 6 ].mean( ( 0, 1 ) ) ] }; print( tag, J[ tag ] )
json.dump( J, open( O + '/sky.json', 'w' ) )
