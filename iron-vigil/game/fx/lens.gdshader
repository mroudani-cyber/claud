shader_type spatial;
render_mode blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled;
// a lens of a dot sight: coated glass that lets nearly all light through and mirrors a few per cent, tinted by the layers on it, more and whiter at a flat angle. The front one also carries the point of light, which stands still at infinity over what the barrel looks at
uniform sampler2D vp : filter_nearest, repeat_disable; instance uniform int row : instance_index( 1 ) = 0; varying vec3 lp; varying vec3 loc; varying flat float front; varying flat vec3 ax; varying flat vec3 ux; varying flat vec3 uy; global uniform float therm;
vec4 r_( int b, int i ) { return texelFetch( vp, ivec2( b * 3 + i, row ), 0 ); }
float h21( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
float n2( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h21( i ), h21( i + vec2( 1., 0. ) ), f.x ), mix( h21( i + vec2( 0., 1. ) ), h21( i + 1. ), f.x ), f.y ); }
void vertex() { int b = int( UV2.x + .001 ); vec4 a = r_( b, 0 ), c = r_( b, 1 ), d = r_( b, 2 ); loc = VERTEX; front = b > 0 ? 1. : 0.; vec3 P = vec3( dot( a, vec4( VERTEX, 1. ) ), dot( c, vec4( VERTEX, 1. ) ), dot( d, vec4( VERTEX, 1. ) ) ); NORMAL = normalize( vec3( dot( a.xyz, NORMAL ), dot( c.xyz, NORMAL ), dot( d.xyz, NORMAL ) ) ); VERTEX = P; mat3 M = mat3( MODELVIEW_MATRIX ); ax = M * vec3( a.z, c.z, d.z ); ux = M * vec3( a.x, c.x, d.x ); uy = M * vec3( a.y, c.y, d.y ); lp = ( MODELVIEW_MATRIX * vec4( P, 1. ) ).xyz; }
void fragment() {
	vec3 d = normalize( lp ); vec2 t = vec2( dot( d, normalize( ux ) ), dot( d, normalize( uy ) ) ) / max( dot( d, normalize( ax ) ), .01 ); float l = length( t ), px = length( fwidth( t ) ) * .7; // angle from the bore
	float on = step( 0., dot( d, ax ) ) * front, r0 = max( .00075, px * .95 ), dot_ = smoothstep( r0 + px * .6, r0 - px * .3, l ), halo = exp( -l * l / 9e-6 ) * .16 + exp( -l / .0045 ) * .035;
	vec3 N = normalize( NORMAL ); if( dot( N, VIEW ) < 0. ) N = -N; float c = clamp( dot( N, VIEW ), 0., 1. );
	float sm = n2( loc.xy * 260. ) * .6 + n2( loc.xy * vec2( 900., 500. ) ) * .4, wipe = smoothstep( .45, .85, sm ), dust = smoothstep( .986, 1., h21( floor( loc.xy * 5200. ) ) );
	vec3 coat = mix( vec3( .150, .050, .030 ), mix( vec3( .030, .012, .052 ), vec3( .008, .040, .030 ), smoothstep( .80, 1., c ) ), smoothstep( .35, .80, c ) );  // the colour of the layers walks with the angle
	ALBEDO = coat; METALLIC = 1.; ROUGHNESS = mix( .02, .13, wipe * .7 ); SPECULAR = .5; NORMAL = N; AO = 1.;
	float haze = .012 + .018 * wipe + .10 * dust; float f = .03 + .97 * pow( 1. - c, 5. );
	EMISSION = vec3( 5.5, .34, .10 ) * ( dot_ + halo ) * on; ALPHA = clamp( f + haze + dot_ * on, 0., 1. ); PREMUL_ALPHA_FACTOR = 1.;
	if( therm > .5 ) { ALBEDO = vec3( 0. ); METALLIC = 0.; EMISSION = vec3( .1 ); ALPHA = 1.; } }
