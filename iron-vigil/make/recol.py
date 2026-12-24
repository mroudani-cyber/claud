# recol.py <place> : only what one bumps into is made again; light and surfaces stay
import sys, json, os; import numpy as np, places
n = sys.argv[ 1 ]; k, _ = getattr( places, n )( 1, 1. ); [ None for _ in () ]
if k.jobs: print( 'jobs still open', len( k.jobs ) ); getattr( k, 'join', getattr( k, 'run', lambda: None ) )()
f = os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '../game/world', n + '.json' ); js = json.load( open( f ) ); old = js[ 'col' ]
js[ 'col' ] = [ dict( room=r, m=np.round( m[ :3 ].T.ravel(), 5 ).tolist(), d=np.asarray( d ).tolist(), dyn=-1 if y is None else y ) for r, m, d, y in k.col ]; print( len( old ), '->', len( js[ 'col' ] ), 'dyn', sorted( { c[ 'dyn' ] for c in old } ) == sorted( { c[ 'dyn' ] for c in js[ 'col' ] } ) ); json.dump( js, open( f, 'w' ) )
