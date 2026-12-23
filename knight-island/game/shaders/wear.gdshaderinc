#include "body.gdshaderinc"
#include "relief.gdshaderinc"
// steel, mail, leather, wool: everything worn
uniform sampler2D tc : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tn : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D td : filter_linear_mipmap, repeat_enable; // fine detail normal
uniform vec3 tint = vec3( 1. ); uniform float metal = 0.; uniform float rough_mul = 1.; uniform float rough_add = 0.; uniform vec2 rep = vec2( 1. ); uniform float detail = 0.; uniform float detail_rep = 8.; uniform float bump = 1.; uniform float cloth = 0.; uniform float back = 0.; uniform vec3 hem = vec3( .5, .3, .08 ); uniform float has_hem = 0.; uniform float flutter = 0.; uniform float weave = 0.; uniform float deep = .0015;
varying float ft;
void vertex() {
	highp vec3 w = ( MODEL_MATRIX * vec4( VERTEX, 1. ) ).xyz;
	if ( flutter > 0. ) { float k = COLOR.g * COLOR.g * flutter * clamp( wind.z * .06, .05, 1. ); w += ( vec3( wind.x, .25, wind.y ) * sin( TIME * ( 5. + wind.z * .35 ) + w.x * 9. + w.y * 7. ) + vec3( -wind.y, 0., wind.x ) * sin( TIME * 7.3 + w.y * 11. + w.z * 6. ) * .6 ) * k * .02; VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; }
	wp = w; ft = w.y - MODEL_MATRIX[ 3 ].y;
#ifdef SINK
	vec4 vs = VIEW_MATRIX * vec4( w, 1. ), p0 = PROJECTION_MATRIX * vs, p1 = PROJECTION_MATRIX * ( vs - vec4( 0., 0., SINK, 0. ) ); POSITION = vec4( p0.xy, p1.z / p1.w * p0.w, p0.w );  // an under layer never shows through the one above
#endif
}
void fragment() {
	vec2 uv = UV * rep, ux = dFdx( uv ), uy = dFdy( uv ); lit_ = 1.; skyl = sunlit( ( INV_VIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz ); float pit = 0., go = reach_( length( VERTEX ) * 1.1, deep ), D = deep * go;
	if ( D > .0002 ) { vec3 gu, gv, G = normalize( NORMAL ); slopes( VERTEX, uv, G, gu, gv ); vec3 a = sink( G, VIEW ) * D, b_ = rise( G, ( VIEW_MATRIX * vec4( sun_dir, 0. ) ).xyz ) * D; vec2 e = vec2( dot( gu, a ), dot( gv, a ) ); pit = carve_one( tc, uv, ux, uy, e, vec2( dot( gu, b_ ), dot( gv, b_ ) ), go * .8, lit_ ); uv += e * pit; pit *= go; }
	vec4 n = textureGrad( tn, uv, ux, uy ); vec3 c = textureGrad( tc, uv, ux, uy ).rgb * tint; vec2 b = ( n.xy * 2. - 1. ) * bump;
	if ( detail > 0. ) b += ( texture( td, UV * detail_rep ).xy * 2. - 1. ) * detail;
	float side = FRONT_FACING ? 1. : -1.; vec3 N = sane( normalize( TANGENT * b.x + BINORMAL * b.y + NORMAL * sqrt( max( 1. - dot( b, b ), .08 ) ) ), normalize( NORMAL ) ); vec3 W = ( INV_VIEW_MATRIX * vec4( N, 0. ) ).xyz; float M = metal, R = clamp( n.b * rough_mul + rough_add, .06, 1. ), cav = cloth > .5 ? mix( n.a, 1., .4 ) : n.a;
	if ( weave > 0. ) { vec2 dx = ux * 1024., dy = uy * 1024.; float far_ = clamp( .25 * log2( max( max( dot( dx, dx ), dot( dy, dy ) ), 1. ) ), 0., 1. ) * weave; R = mix( R, .60, far_ ); c *= mix( 1., .62, far_ ); }  // rings too small to see still scatter the light
	if ( has_hem > .5 ) { float h = smoothstep( .4, .6, COLOR.b ); c = mix( c, hem, h ); M = mix( M, .75, h ); R = mix( R, .42, h ); }
	float md = mud_( ft, wp.xz + wp.y ); c = mix( c, vec3( .075, .052, .032 ), md ); M *= 1. - md; R = mix( R, .82, md );
	c = mix( c, vec3( .015 ), soak.w * .9 ); M *= 1. - soak.w * .8; R = mix( R, .9, soak.w );
	float w = wetness( W, UV );
	if ( cloth > .5 ) { c *= mix( 1., .42, w ); R = mix( R, .5, w * .7 ); } else { c *= mix( 1., .72, w * ( 1. - M ) ); vec3 d = beads( abs( W.y ) > .7 ? wp.xz : vec2( wp.x + wp.z, wp.y + TIME * .02 * w ), w ) * smoothstep( 6., 2., length( VERTEX ) ); N = normalize( N + ( TANGENT * d.x + BINORMAL * d.y ) * .7 ); R = mix( R, .08, d.z ); R = mix( R, R * .75, w ); }
	ALBEDO = c * mix( 1., cav, .35 ); METALLIC = M; ROUGHNESS = R; SPECULAR = cloth > .5 ? .25 : .5; spec_ = SPECULAR; NORMAL = N; if ( M > .3 ) { vec4 lm = land_mirror( ( INV_VIEW_MATRIX * vec4( reflect( -VIEW, N ), 0. ) ).xyz, R ); RADIANCE = street_mirror( lm, wp, ( INV_VIEW_MATRIX * vec4( reflect( -VIEW, N ), 0. ) ).xyz, R ); } AO = cav * ( 1. - .5 * pit ); AO_LIGHT_AFFECT = .35; if ( cloth > .5 ) { RIM = .25 * ( 1. - w ); RIM_TINT = .7; } if ( back > 0. ) BACKLIGHT = c * back; TOWN_AIR
}
