# heads_map.py : where things are on the picture of a face, stood upright. x from the middle (his left is +), y down; 1 = the whole picture (0.34 of the skin sheet).
#   eyes +-.104 .517 ; mouth 0 .73, corners +-.06 ; nose tip 0 .62, wings +-.045 .645 ; ears +-.43 .55 ; hairline y .29
import numpy as np
sm = lambda a, b, x: ( lambda t: t * t * ( 3 - 2 * t ) )( np.clip( ( x - a ) / ( b - a ), 0, 1 ) )
def line( x, X, Y ): return np.interp( x, X, Y )
def beard( x, y, part='' ):
	a = np.abs( x ); lip_lo, lip_hi = line( a, ( 0, .03, .062, .09 ), ( .682, .684, .712, .74 ) ), line( a, ( 0, .03, .062, .09 ), ( .785, .782, .735, .73 ) )
	top = line( a, ( 0, .010, .040, .062, .080, .095, .105 ), ( .676, .664, .667, .682, .708, .740, .775 ) ); mo = sm( top - .004, top + .012, y ) * ( 1 - sm( lip_lo - .004, lip_lo + .005, y ) * ( a < .066 ) ) * sm( .108, .088, a ) * ( 1 - sm( .775, .80, y ) ) * ( .62 + .38 * sm( .002, .013, a ) ) * ( 1. + .9 * sm( .07, .05, a ) )  # over the lip, thinner under the nose, round the corners of the mouth down to the chin
	if part == 'lip': return np.clip( np.minimum( mo, 1 ) * 1.4 + sm( .11, .08, a ) * sm( .70, .69, y ), 0, 1 )
	up = line( a, ( 0, .07, .10, .14, .20, .27, .33, .37, .42 ), ( .9, .76, .742, .728, .700, .655, .595, .50, .44 ) )  # upper edge on the cheek, up to the sideburn
	ck = sm( up - .020, up + .035, y ); front = sm( .066, .080, a ) * ck; ch = sm( lip_hi + .006, lip_hi + .034, y ) * sm( .11, .085, a ); soul = np.exp( -( a / .012 ) ** 2 - ( ( y - .80 ) / .014 ) ** 2 ) * .7
	side = sm( .405, .385, a ) * sm( .30, .335, a ) * sm( .40, .46, y ) * ( 1 - sm( .60, .66, y ) ); low = line( a, ( 0, .12, .25, .36, .42 ), ( .955, .94, .88, .76, .70 ) ); fade = 1 - sm( low - .075, low, y )
	return np.maximum.reduce( [ mo, front * sm( .41, .385, a ), ch, soul, side * .8 ] ) * fade
def beard_len( x, y ): a = np.abs( x ); return .0036 + .0030 * sm( .33, .10, a ) * sm( .74, .80, y ) + .0034 * np.exp( -( a / .07 ) ** 2 - ( ( y - .86 ) / .06 ) ** 2 ) + .0022 * sm( .11, .07, a ) * ( y < .72 ) - .0014 * sm( .90, .95, y )
def brow( a, y, who, part='' ):
	kn = who == 'knight'; X = ( .036, .07, .115, .150, .180 ); mid = line( a, X, ( .482, .474, .463, .464, .479 ) if kn else ( .490, .483, .471, .469, .482 ) ); th = line( a, X, ( .0125, .0135, .0115, .0085, .003 ) if kn else ( .0085, .0092, .0078, .0052, .0018 ) )
	if part == 'mid': return mid
	d = np.abs( y - mid ) / th; return ( 1 - sm( .55, 1.15, d ) ) * sm( X[ 0 ] - .010, X[ 0 ] + .014, a ) * ( 1 - sm( X[ -1 ] - .012, X[ -1 ] + .004, a ) )
