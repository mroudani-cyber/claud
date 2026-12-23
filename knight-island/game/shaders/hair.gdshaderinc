#include "body.gdshaderinc"
// strand cards: colour runs root to tip, light slides along the strand in two bands
uniform sampler2D tc : filter_linear_mipmap_anisotropic; uniform sampler2D tn : filter_linear_mipmap_anisotropic; uniform vec3 root_color : source_color = vec3( .1, .05, .03 ); uniform vec3 tip_color : source_color = vec3( .2, .1, .05 ); uniform float cut = .34; uniform float grey = 0.; uniform float gloss = 1.; uniform float flutter = 0.;
varying vec3 vn; varying vec3 vt;
varying float skyl; varying float tilt; varying float occ; varying float thin;
void vertex() {
	highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz; if ( flutter > 0. ) { float k = COLOR.g * COLOR.g * flutter * clamp( wind.z * .08, .04, 1. ); w += vec3( wind.x, .15, wind.y ) * ( sin( TIME * 6. + COLOR.a * 40. + w.y * 9. ) * .6 + .3 ) * k * .02 + vec3( sin( TIME * 4.1 + COLOR.a * 70. ), 0., cos( TIME * 3.7 + COLOR.a * 50. ) ) * k * .008; VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; }
	wp = w; vn = normalize( ( MODELVIEW_MATRIX * vec4( NORMAL, 0. ) ).xyz ); vt = normalize( ( MODELVIEW_MATRIX * vec4( BINORMAL, 0. ) ).xyz ); thin = 1.;
	if ( UV2.x != 0. && PROJECTION_MATRIX[ 3 ][ 3 ] < .5 ) {  // a hair is never drawn thinner than a pixel or so: it gets wider and fainter by the same amount
		vec3 p = ( MODELVIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz; float px = 2. * abs( p.z ) / ( PROJECTION_MATRIX[ 1 ][ 1 ] * VIEWPORT_SIZE.y ), hw = abs( UV2.x ), want = px * LEAST; vec3 side = cross( normalize( p ), vt ); float l = length( side ); vec3 tg = ( MODELVIEW_MATRIX * vec4( TANGENT, 0. ) ).xyz;
		p *= 1. - min( PULL * px / max( abs( p.z ), .01 ), .02 ); VERTEX = ( inverse( MODELVIEW_MATRIX ) * vec4( p, 1. ) ).xyz;  // and never lost in the skin it grows from
		if ( l > .05 && hw < want ) { side *= ( dot( side, tg ) < 0. ? -1. : 1. ) / l; p += side * sign( UV2.x ) * ( want - hw ); thin = hw / want; VERTEX = ( inverse( MODELVIEW_MATRIX ) * vec4( p, 1. ) ).xyz; }
	}
}
void fragment() {
	vec4 t = texture( tc, UV ), n = texture( tn, UV ); vec2 sz = vec2( textureSize( tc, 0 ) ), mx = dFdx( UV ) * sz, my = dFdy( UV ) * sz; float mip = max( .5 * log2( max( max( dot( mx, mx ), dot( my, my ) ), 1. ) ), 0. ); 
#ifdef CUT
	ALPHA = clamp( t.a * ( 1. + mip * .34 ), 0., 1. ); ALPHA_SCISSOR_THRESHOLD = cut; ALPHA_ANTIALIASING_EDGE = cut * .8; ALPHA_TEXTURE_COORDINATE = UV * sz;
#else
	ALPHA = clamp( t.a * FULL * ( 1. + min( mip, 3. ) * .15 ) * mix( thin, 1., KEEP ), 0., 1. );
#endif
	vec3 N = normalize( vn ), T = normalize( vt ); N = normalize( N + cross( N, T ) * ( n.x * 2. - 1. ) * .45 ); float w = wetness( vec3( 0., 1., 0. ), UV ), v = t.r, len = COLOR.g, ao = COLOR.b, own = ( t.g - .5 ) * .6 + ( COLOR.r - .5 ) * .6;
	vec3 c = mix( root_color, tip_color, clamp( smoothstep( .04, .9, len ) + own * .35, 0., 1. ) ) * ( .62 + v * .62 ) * ( 1. + own * .5 ); c = mix( c, vec3( dot( c, vec3( .33 ) ) ) * 1.1, step( .93, t.g ) * grey ); c *= mix( 1., .42, w ); ALBEDO = c * 1.28 * mix( .70, 1., ao ); NORMAL = N; ROUGHNESS = mix( .44, .26, w ) + ( t.g - .5 ) * .08; SPECULAR = .10; AO = mix( .62, 1., ao ); occ = ao; AO_LIGHT_AFFECT = .55; BACKLIGHT = c * ao; tilt = ( t.g - .5 ) * .12; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); TOWN_AIR
}
// one hair is a clear tube with colour in it: a white shine off its scales, tipped toward the root; a coloured one from the light that went through and came back, tipped toward the tip; and light straight through from behind
float lobe( float s, float w ) { return exp( -s * s / ( 2. * w * w ) ); }
void light() {
	vec3 T = normalize( vt + NORMAL * tilt ); float sl = dot( T, LIGHT ), sv = dot( T, VIEW ), cl = sqrt( max( 1. - sl * sl, 0. ) ), cv = sqrt( max( 1. - sv * sv, 1e-4 ) ), nl = dot( NORMAL, LIGHT ); vec3 L = ( LIGHT_COLOR * ( LIGHT_IS_DIRECTIONAL ? skyl : 1. ) ) * ATTENUATION; float s = sl + sv, w = ROUGHNESS * .34, phi = clamp( dot( normalize( LIGHT - T * sl ), normalize( VIEW - T * sv ) ), -1., 1. ), face_ = clamp( nl * 1.3 + .40, 0., 1. ) * occ;
	DIFFUSE_LIGHT += L * ( clamp( nl * .62 + .38, 0., 1. ) * mix( 1., cl, .7 ) ) * mix( .55, 1., occ ) * .85 / 3.14159;
	float R = lobe( s - .10, w ) * sqrt( .5 + .5 * phi ) * .010 * gloss, TT = lobe( s + .05, w * .8 ) * exp( -3.2 * ( 1. + phi ) ) * .55 * gloss, TRT = lobe( s + .16, w * 1.7 ) * ( .35 + .65 * max( phi, 0. ) ) * .20 * gloss;
	vec3 deep = pow( max( ALBEDO * 2.2, vec3( 1e-3 ) ), vec3( .75 ) ); SPECULAR_LIGHT += L * cl * ( vec3( R ) * face_ + deep * TRT * face_ * .75 + deep * BACKLIGHT * 2.2 * TT * clamp( .7 - nl * .5, 0., 1. ) );
}
