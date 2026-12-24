# mats.py : what every material is, for the light tracer and for the engine -> game/mats.json
#  tex  its sheet in game/tex ( without one: a smooth stuff with fine unevenness from the sheet 'fine' )   m  metres per sheet, if not the sheet's own
#  mul  colour multiplied in, linear    r  roughness x, +    metal    f0  reflectance looking straight at it ( .04 most, .02 water, .05 glaze )
#  sheen  velvet edge of cloth    thru  light that gets through a thin sheet    kind  solid | cut ( holes ) | glass | glow | print | screen | mirror
import json, os, cv2, numpy as np
H = os.path.dirname( os.path.abspath( __file__ ) ); TX = os.path.join( H, '..', 'game', 'tex' )
def d( **k ): return k
own = 'parquet floorboards oak walnut darkwood beech woodpaint plaster ceiling paper_vine paper_stripe paper_damask tile_white tile_metro tile_check tile_cement terrazzo linoleum concrete stucco brick setts asphalt slabs granite bitumen slate pantile clinker copper leaflitter linen cotton sofa denim cordura ripstop curtain webbing carpet knit leather brushed metal plate metalpaint rust plastic rubber cardboard paperplain marble'.split()
M = { n: d( tex=n ) for n in own }
for n in ( 'linen', 'cotton', 'sofa', 'denim', 'curtain', 'knit', 'carpet' ): M[ n ][ 'sheen' ] = .10 if n in ( 'carpet', 'sofa', 'knit' ) else .05
for n in ( 'sofa', 'leather', 'cordura', 'carpet' ): M[ n ][ 'mul' ] = ( 1, 1, 1 )  # these sheets only give the weave, the colour comes from the thing
M[ 'plaster' ][ 'r' ] = ( .35, .60 ); M[ 'ceiling' ][ 'r' ] = ( .3, .66 ); M[ 'plaster' ][ 'bump' ] = .45; M[ 'paper_vine' ][ 'r' ] = ( .5, .42 ); M[ 'paper_stripe' ][ 'r' ] = ( .5, .42 )
M[ 'curtain' ][ 'thru' ] = .06; M[ 'cotton' ][ 'thru' ] = .04; M[ 'linen' ][ 'thru' ] = .05; M[ 'paperplain' ][ 'thru' ] = .12
for n in ( 'brushed', 'metal' ): M[ n ][ 'metal' ] = 1
M.update(
	steel=d( tex='brushed', metal=1, mul=( .56, .57, .58 ), r=( 1., 0 ) ), etched=d( tex='plate', metal=1, mul=( .56, .57, .58 ), r=( 1., 0. ) ), plate=d( tex='plate', metal=1, mul=( .56, .57, .58 ), r=( 1., 0. ) ), iron=d( tex='metal', metal=1, mul=( .56, .57, .58 ), r=( .9, .12 ) ), chrome=d( metal=1, mul=( .55, .556, .554 ), rough=.06 ), brass=d( tex='metal', metal=1, mul=( .75, .55, .24 ), r=( .75, .02 ), flat=1 ), metalgrey=d( tex='plastic', metal=1, mul=( .52, .53, .55 ), r=( .5, .10 ), flat=1 ),
	enamel=d( mul=( .82, .82, .80 ), rough=.16, f0=.05 ), glaze=d( mul=( 1, 1, 1 ), rough=.10, f0=.05 ), gloss=d( mul=( 1, 1, 1 ), rough=.045, f0=.045 ), clay=d( tex='concrete', m=.5, mul=( .42, .20, .11 ), r=( 1, .05 ), flat=1 ), soil=d( tex='asphalt', m=.5, mul=( .045, .030, .020 ), r=( 1, .15 ), flat=1 ), bark=d( tex='darkwood', m=.3, mul=( .22, .15, .10 ), r=( 1, .25 ), flat=1 ), bread=d( tex='stucco', m=.35, mul=( .50, .27, .12 ), r=( 1, .0 ), flat=1 ),
	fruit=d( tex='leather', m=.12, mul=( 1, 1, 1 ), r=( .55, .02 ), flat=1 ), fur=d( tex='carpet', m=.16, mul=( 1, 1, 1 ), r=( 1, .1 ), sheen=.2, flat=1 ), cardcover=d( tex='linen', m=.12, mul=( 1, 1, 1 ), r=( .62, 0 ), flat=1 ), leaf=d( tex='leather', m=.10, mul=( 1, 1, 1 ), r=( .62, .04 ), flat=1, thru=.22, kind='leaf' ), liquid=d( mul=( 1, 1, 1 ), rough=.03, f0=.02 ),
	pane=d( kind='pane', rough=.02, mul=( .03, .03, .032 ) ), shop=d( kind='glass', mul=( .97, .98, .97 ), rough=.015, pass_=.88 ), zinc=d( tex='metal', metal=1, mul=( .42, .43, .45 ), r=( .8, .22 ) ), rail=d( tex='brushed', metal=1, mul=( .50, .50, .50 ), r=( .8, .05 ) ), litgreen=d( tex='leather', m=.1, mul=( 1, 1, 1 ), r=( .6, .1 ), flat=1 ),
	print=d( kind='print', rough=.42 ), screen=d( kind='screen', rough=.22 ), screenoff=d( kind='print', rough=.12, mul=( .04, .04, .045 ) ), mirror=d( kind='mirror', metal=1, mul=( .91, .92, .91 ), rough=.02 ), lace=d( kind='lace', tex='linen', m=.12, thru=.55, sheen=.03 ),
	glass=d( kind='glass', mul=( .96, .97, .96 ), rough=.03, pass_=.90 ), bottle=d( kind='glass', mul=( 1, 1, 1 ), rough=.04, pass_=.30 ), window=d( kind='window', rough=.02, pass_=.85 ), frost=d( kind='frost', rough=.35, pass_=.70, mul=( .80, .84, .82 ) ), shade=d( kind='glow', mul=( .72, .70, .64 ), rough=.75 ), opal=d( kind='glow', mul=( .78, .78, .76 ), rough=.25, pass_=1. ), bulb=d( kind='glow', mul=( .7, .7, .68 ), rough=.2, pass_=1. ) )
def lin( c ): return np.where( c <= .04045, c / 12.92, ( ( c + .055 ) / 1.055 ) ** 2.4 )
if __name__ == '__main__':
	sheets = json.load( open( TX + '/matter.json' ) ); mean = {}
	for n in own: a = lin( cv2.imread( f'{ TX }/{ n }_a.png', -1 )[ ::4, ::4, 2::-1 ] / 255. ).reshape( -1, 3 ).mean( 0 ); mean[ n ] = a
	for n, q in M.items():
		t = q.get( 'tex' ); q.setdefault( 'kind', 'solid' ); q.setdefault( 'metal', 0 ); q.setdefault( 'f0', .04 )
		if t: q.setdefault( 'm', sheets[ t ][ 'm' ] ); q[ 'depth' ] = sheets[ t ][ 'depth' ] * q[ 'm' ] / sheets[ t ][ 'm' ]; mu = q.get( 'mul' ); g = mean[ t ]; q[ 'alb' ] = ( g if mu is None else np.array( mu ) ).tolist(); q[ 'mean' ] = g.tolist()
		else: q[ 'alb' ] = list( q.get( 'mul', ( .5, .5, .5 ) ) )
	json.dump( M, open( H + '/../game/mats.json', 'w' ), indent=0 ); print( len( M ), 'materials' ); print( { n: np.round( q[ 'alb' ], 2 ).tolist() for n, q in M.items() } )
