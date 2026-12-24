shader_type spatial;
render_mode blend_mix, cull_disabled, unshaded, shadows_disabled;
// the window of a dot sight: a thin coated glass, and a point of light that stands still at infinity over what the barrel looks at
uniform sampler2D vp : filter_nearest, repeat_disable; instance uniform int row : instance_index( 1 ) = 0; varying vec3 lp; varying flat vec3 ax; varying flat vec3 ux; varying flat vec3 uy; global uniform float therm;
vec4 r_( int b, int i ) { return texelFetch( vp, ivec2( b * 3 + i, row ), 0 ); }
void vertex() { int b = int( UV2.x + .5 ); vec4 a = r_( b, 0 ), c = r_( b, 1 ), d = r_( b, 2 ); vec3 P = vec3( dot( a, vec4( VERTEX, 1. ) ), dot( c, vec4( VERTEX, 1. ) ), dot( d, vec4( VERTEX, 1. ) ) ); VERTEX = P; mat3 M = mat3( MODELVIEW_MATRIX ); ax = M * vec3( a.z, c.z, d.z ); ux = M * vec3( a.x, c.x, d.x ); uy = M * vec3( a.y, c.y, d.y ); lp = ( MODELVIEW_MATRIX * vec4( P, 1. ) ).xyz; }
void fragment() {
	vec3 d = normalize( lp ); vec2 t = vec2( dot( d, normalize( ux ) ), dot( d, normalize( uy ) ) ) / max( dot( d, normalize( ax ) ), .01 ); float l = length( t ), px = length( fwidth( t ) ) * .7; // angle from the bore
	float dot_ = smoothstep( .00062 + px * 1.3, .00062, l ), ring = smoothstep( px * 1.1, 0., abs( l - .0125 ) - .00022 ) * step( .15, abs( fract( atan( t.y, t.x ) / 6.2832 * 4. + .5 ) - .5 ) ) * .55, halo = exp( -l * l / 2.2e-6 ) * .35; float on = step( 0., dot( d, ax ) );
	vec3 red = vec3( 2.6, .16, .06 ); float a = clamp( dot_ + ring + halo, 0., 1. ) * on; ALBEDO = mix( vec3( .010, .022, .024 ), red, a ); ALPHA = max( .10, a ); if( therm > .5 ) { ALBEDO = vec3( .1 ); ALPHA = 1.; } }
