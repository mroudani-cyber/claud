shader_type spatial;
render_mode cull_disabled, shadows_disabled, specular_schlick_ggx;
// the two lenses of a rifle scope. `pip` is what a second camera sees from the front lens, live. With the eye behind it the eyepiece shows that picture, enlarged, at infinity, with the cross in it; from anywhere else the glass bends it like the thick lens it is: small and upside down.
uniform sampler2D vp : filter_nearest, repeat_disable; global uniform sampler2D pip : filter_linear, repeat_disable; instance uniform int row : instance_index( 1 ) = 0; instance uniform vec4 look : instance_index( 3 ) = vec4( 0. );  // look: aim 0..1, half field the eye sees ( tangent ), half field of the picture, picture there
const float AY = .066, ZE = .0022, RE = .0173, RO = .0145;
varying vec3 lp; varying vec3 loc; varying flat vec3 ax; varying flat vec3 ux; varying flat vec3 uy; varying flat vec3 cc; global uniform float therm;
vec4 r_( int i ) { return texelFetch( vp, ivec2( i, row ), 0 ); }
float h21( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
float n2( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h21( i ), h21( i + vec2( 1., 0. ) ), f.x ), mix( h21( i + vec2( 0., 1. ) ), h21( i + 1. ), f.x ), f.y ); }
void vertex() { vec4 a = r_( 0 ), c = r_( 1 ), d = r_( 2 ); loc = VERTEX - vec3( 0., AY, 0. ); mat3 M = mat3( MODELVIEW_MATRIX ); VERTEX = vec3( dot( a, vec4( VERTEX, 1. ) ), dot( c, vec4( VERTEX, 1. ) ), dot( d, vec4( VERTEX, 1. ) ) ); NORMAL = normalize( vec3( dot( a.xyz, NORMAL ), dot( c.xyz, NORMAL ), dot( d.xyz, NORMAL ) ) );
	ax = M * vec3( a.z, c.z, d.z ); ux = M * vec3( a.x, c.x, d.x ); uy = M * vec3( a.y, c.y, d.y ); lp = ( MODELVIEW_MATRIX * vec4( VERTEX, 1. ) ).xyz; vec4 o = vec4( 0., AY, ZE, 1. ); cc = ( MODELVIEW_MATRIX * vec4( dot( a, o ), dot( c, o ), dot( d, o ), 1. ) ).xyz; }
vec3 pic( vec2 t ) { return texture( pip, clamp( .5 - t * .5, vec2( .002 ), vec2( .998 ) ) ).rgb; }  // t: -1 .. 1 across the picture, x to the left, y up
float line( float d, float w, float px ) { return clamp( ( w - abs( d ) ) / px + .5, 0., 1. ); }
void fragment() {
	vec3 d = normalize( lp ), X = normalize( ux ), Y = normalize( uy ), Z = normalize( ax ); bool eye_ = loc.z < .09; float R = eye_ ? RE : RO; vec2 p = loc.xy / R; float r = length( p );
	vec3 N = normalize( NORMAL ); if( dot( N, VIEW ) < 0. ) N = -N; float c = clamp( dot( N, VIEW ), 0., 1. );
	vec2 t = vec2( dot( d, X ), dot( d, Y ) ) / max( abs( dot( d, Z ) ), .05 ); vec3 im = vec3( 0. ); float ink = 0., gl = 0.;
	if( look.w > .5 ) {
		// the thick lens: small, upside down, the colours come apart towards the rim
		vec2 q = -p * ( .55 + .45 * r * r ) * .9 - t * .35; float f = .035 * r * r; vec3 far = vec3( pic( q * ( 1. - f ) ).r, pic( q ).g, pic( q * ( 1. + f ) ).b ) * smoothstep( 1.02, .80, r ) * mix( .55, .16, smoothstep( .2, .9, length( t ) ) );
		im = far * ( eye_ ? 1. : .6 );
		if( eye_ ) {
			vec2 s = t / look.y; float l = length( s ), f2 = .010 * l * l * l; vec2 e = -vec2( dot( cc, X ), dot( cc, Y ) ); float ez = dot( cc, Z );   // where the eye is, off the axis and behind the glass
			vec2 k = s * ( 1. - .02 * l * l ); vec3 near = vec3( pic( k * ( 1. - f2 ) ).r, pic( k ).g, pic( k * ( 1. + f2 ) ).b );
			float sh = length( s * .92 + e / .0085 ), stop = smoothstep( 1., .985, l ), pupil = smoothstep( 1.12, .74, sh + max( 0., abs( ez - .078 ) - .012 ) * 14. );   // the ring that cuts the picture, and the shadow that creeps in when the eye is not in the middle
			near *= stop * pupil * mix( 1., .80, smoothstep( .55, 1., l ) ) * vec3( .955, .985, .965 );
			// the cross: fine near the middle, thick posts outside, marks for the drop below; a lit point in the middle
			float px = max( length( fwidth( s ) ) * .75, 1e-4 ); vec2 a = abs( s ); float w = .0016;
			ink = max( line( s.x, w, px ) * step( .030, a.y ), line( s.y, w, px ) * step( .030, a.x ) ); ink = max( ink, line( s.y, .0085, px ) * step( .52, a.x ) ); ink = max( ink, line( s.x, .0085, px ) * step( .52, -s.y ) );
			for( int i = 1; i < 6; i++ ) { float y = -float( i ) * .085; ink = max( ink, line( s.y - y, w, px ) * step( a.x, i % 2 == 0 ? .050 : .026 ) ); ink = max( ink, line( a.x - float( i ) * .085, w, px ) * step( a.y, i % 2 == 0 ? .030 : .016 ) ); }
			gl = clamp( ( .0085 - l ) / px + .5, 0., 1. ) + exp( -l * l / .0006 ) * .045; near = mix( near, vec3( .0015 ) + vec3( .085, .007, .003 ) * smoothstep( .05, .004, dot( near, vec3( .33 ) ) ), ink * .96 * stop );   // in the dark the cross is faintly lit
 near = near * ( 1. - clamp( gl, 0., 1. ) ) + vec3( 3.2, .16, .05 ) * gl * stop * pupil;
			im = mix( im * smoothstep( .5, .15, look.x ), near, smoothstep( .45, .75, look.x ) ); } }
	float sm = n2( loc.xy * 260. ) * .6 + n2( loc.xy * vec2( 900., 500. ) ) * .4, wipe = smoothstep( .5, .9, sm ), dust = smoothstep( .985, 1., h21( floor( loc.xy * 5200. ) ) );
	vec3 coat = mix( vec3( .160, .060, .035 ), mix( vec3( .050, .020, .085 ), vec3( .012, .055, .042 ), smoothstep( .82, 1., c ) ), smoothstep( .35, .82, c ) ) * ( eye_ ? .55 : 1.5 );   // the layers on the glass: green in the middle, violet, amber at a flat angle
	float F = .03 + .97 * pow( 1. - c, 5. ); float face_ = eye_ ? smoothstep( .3, .9, look.x ) : 0.; F *= 1. - .9 * face_; ALBEDO = coat * ( 1. - .93 * face_ );   // his own head keeps the room off the glass
	 METALLIC = 1. - face_; SPECULAR = .5 * ( 1. - face_ ); ROUGHNESS = mix( .02, .12, wipe * .6 ); NORMAL = N; AO = 1.; ALPHA = 1.;
	EMISSION = im * ( 1. - F ) * ( 1. - .10 * dust - .04 * wipe );
	if( therm > .5 ) { ALBEDO = vec3( 0. ); METALLIC = 0.; } }
