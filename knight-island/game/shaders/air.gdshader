shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;
#include "land.gdshaderinc"
// What the air carries: every quad works out its own place from the clock, wrapped round the eye. Nothing is simulated, so it costs no script.
uniform int kind = 0; // 0 rain, 1 drops landing, 2 leaves, 3 sand, 4 midges and dust in the sun, 5 fireflies, 6 butterflies, 7 spindrift
uniform vec3 span = vec3( 22., 14., 22. ); uniform float amount = 1.; uniform vec4 roof_a = vec4( 0., 0., 0., -1. ); uniform vec4 roof_b = vec4( 0., 0., 0., -1. );
varying float a_; varying vec3 tint; varying float glow; varying vec2 shape_;
float cover( vec3 p ) { return ( distance( p.xz, roof_a.xz ) < roof_a.w && p.y < roof_a.y ) || ( distance( p.xz, roof_b.xz ) < roof_b.w && p.y < roof_b.y ) ? 0. : 1.; }
void vertex() {
	float id = float( INSTANCE_ID ); vec4 h = vec4( hash2( vec2( id * .731, id * 1.37 ) ), hash2( vec2( id * 2.11 + 5., id * .417 + 9. ) ) ); highp vec3 eye = CAMERA_POSITION_WORLD; vec2 q = UV * 2. - 1.; float v = wind.z, t = TIME; a_ = 0.; tint = vec3( 1. ); glow = 0.; shape_ = q; highp vec3 w = vec3( 0. );
	if ( h.w < amount ) {
	highp vec3 base = vec3( h.x, h.z, h.y ) * span * vec3( 1., 1., 1. );
	if ( kind == 0 ) {
		vec3 vel = vec3( wind.x * v * .85, -7.6 - h.w * 2.4, wind.y * v * .85 ); highp vec3 p = base + vel * t; p = mod( p - eye + span * .5, span ) - span * .5 + eye; vec3 d = normalize( vel ), side = normalize( cross( d, p - eye ) ); float dist = distance( p, eye ); w = p + side * q.x * ( .0028 + dist * .0006 ) + d * q.y * ( .16 + .10 * h.x ); a_ = .30 * smoothstep( .7, 2.2, dist ) * ( 1. - smoothstep( span.x * .36, span.x * .5, length( p.xz - eye.xz ) ) ) * step( max( height_at( p.xz ), 0. ), p.y ) * cover( p );
	} else if ( kind == 1 ) {
		float T = t * 3.6 + h.w * 7., c = floor( T ), f = fract( T ); vec2 r = hash2( vec2( id * .37 + c * .113, id * .91 - c * .071 ) ); highp vec2 p = mod( r * span.xz * 3. - eye.xz + span.xz * .5, span.xz ) - span.xz * .5 + eye.xz; float wl = water_at( p ), y = max( max( height_at( p ), wl > -100. ? wl : -99. ), 0. ); highp vec3 o = vec3( p.x, y, p.y ); vec3 side = normalize( cross( vec3( 0., 1., 0. ), o - eye ) ); float s = ( .010 + .026 * f ) * ( .7 + .6 * h.x ); w = o + side * q.x * s + vec3( 0., ( q.y * .5 + .5 ) * s * 1.3 * ( 1. - f * f * .5 ), 0. ); shape_.x = q.x * ( h.y > .5 ? 1. : -1. ); a_ = ( 1. - f ) * .42 * cover( o + vec3( 0., .2, 0. ) ) * smoothstep( 9., 6., distance( p, eye.xz ) );
	} else if ( kind == 2 ) {
		float fall = .55 + h.w * .7; vec3 vel = vec3( wind.x * v * .8, -fall, wind.y * v * .8 ); highp vec3 p = base + vel * t + vec3( sin( t * 2.1 + h.x * 40. ), 0., cos( t * 1.7 + h.y * 40. ) ) * .35; p = mod( p - eye + span * .5, span ) - span * .5 + eye; float a = t * ( 3. + 6. * h.x ) + h.y * 40., b = t * ( 2. + 5. * h.y ); vec3 u = vec3( cos( a ), sin( a ) * sin( b ), sin( a ) * cos( b ) ), r = normalize( cross( u, vec3( .3, cos( b ), sin( b ) ) ) ); w = p + ( u * q.x * .5 + r * q.y ) * ( .022 + .018 * h.z );
		float forest = textureLod( mask_map, land_uv( p.xz - wind.xy * 6. ), 0. ).r; a_ = smoothstep( .15, .5, forest ) * smoothstep( .4, 1., distance( p, eye ) ) * step( height_at( p.xz ) + .02, p.y ) * cover( p ); tint = mix( mix( vec3( .10, .16, .03 ), vec3( .34, .24, .05 ), h.x ), vec3( .30, .11, .03 ), step( .7, h.y ) );
	} else if ( kind == 3 || kind == 7 ) {
		highp vec2 p = base.xz + wind.xy * v * ( kind == 3 ? .75 : .9 ) * t; p = mod( p - eye.xz + span.xz * .5, span.xz ) - span.xz * .5 + eye.xz; float g = height_at( p ), sand = textureLod( mask_map, land_uv( p ), 0. ).b, low = h.w * h.w; vec3 d = vec3( wind.x, 0., wind.y );
		if ( kind == 3 ) { w = vec3( p.x, max( g, 0. ) + .02 + low * .5, p.y ) + d * q.x * .5 + vec3( 0., q.y * .05, 0. ); a_ = .16 * smoothstep( .3, .7, sand ) * step( .45, g ) * ( .3 + gust( p ) ); tint = vec3( .72, .60, .42 ); }
		else { w = vec3( p.x, .1 + sea.x * .4 + low * 1.1, p.y ) + d * q.x * .9 + vec3( 0., q.y * .16, 0. ); a_ = .14 * step( g, -.4 ) * gust( p ); }
	} else if ( kind == 6 ) {
		float ph = t * ( .10 + .06 * h.w ) + h.z * 40.; highp vec2 c = floor( eye.xz / span.xz ) * span.xz + h.xy * span.xz; c = mod( c - eye.xz + span.xz * .5, span.xz ) - span.xz * .5 + eye.xz; highp vec3 p = vec3( c.x + sin( ph * 7. ) * 1.6 + sin( ph * 23. ) * .3, 0., c.y + cos( ph * 5. ) * 1.6 + cos( ph * 19. ) * .3 ); p.y = height_at( p.xz ) + .55 + .35 * sin( ph * 11. ) + .08 * sin( t * 14. + h.x * 9. ); vec4 m = textureLod( mask_map, land_uv( p.xz ), 0. ); float yaw = ph * 7. + h.x * 6., fl = sin( t * ( 26. + 9. * h.x ) + h.y * 30. ) * 1.05 + .25; vec3 f = vec3( cos( yaw ), 0., sin( yaw ) ), r = vec3( -f.z, 0., f.x ); float x = q.x; w = p + ( r * x * cos( fl ) + vec3( 0., 1., 0. ) * abs( x ) * sin( fl ) ) * .030 + f * q.y * .022;
		a_ = step( m.b, .4 ) * step( m.g, .5 ) * step( 1., height_at( p.xz ) ) * ( 1. - rain ) * step( v, 9. ) * step( .15, sun_dir.y * sun_color.a ); tint = h.z < .4 ? vec3( .85, .80, .62 ) : h.z < .7 ? vec3( .80, .34, .05 ) : vec3( .18, .32, .75 );
	} else {
		highp vec3 p = base + vec3( sin( t * .4 + h.x * 30. ), sin( t * .55 + h.y * 30. ) * .5, cos( t * .37 + h.z * 30. ) ) * .8 + vec3( wind.x, 0., wind.y ) * v * t * ( kind == 4 ? .10 : .0 ); p = mod( p - eye + span * .5, span ) - span * .5 + eye; float g = height_at( p.xz ), up = p.y - g, dist = distance( p, eye ); vec3 r = normalize( cross( p - eye, vec3( 0., 1., 0. ) ) ), u = cross( r, normalize( p - eye ) ); float s = kind == 4 ? .0035 + .003 * h.x : .012; w = p + ( r * q.x + u * q.y ) * s * ( 1. + dist * .12 );
		if ( kind == 4 ) { float s_ = max( dot( normalize( p - eye ), sun_dir ), 0. ); a_ = ( .10 + .55 * pow( s_, 6. ) ) * step( 0., up ) * smoothstep( 6., 1., up ) * smoothstep( .3, 1.2, dist ) * ( 1. - rain ); glow = .55 * sun_color.a * step( .02, sun_dir.y ); tint = vec3( 1., .92, .75 ); }
		else { float bl = smoothstep( .55, 1., sin( t * ( 1.1 + h.x ) + h.y * 40. ) ); a_ = bl * step( .1, up ) * smoothstep( 2.6, 1., up ) * ( 1. - rain ) * step( 1.2, g ); glow = 5.; tint = vec3( .62, 1., .22 ); }
	}
	}
	if ( a_ < .004 ) w = vec3( 0., -900., 0. ); VERTEX = ( inverse( MODEL_MATRIX ) * vec4( w, 1. ) ).xyz; NORMAL = vec3( 0., 1., 0. );
}
void fragment() {
	float d = 1.; vec2 q = shape_;
	if ( kind == 0 ) d = ( 1. - abs( q.x ) ) * smoothstep( 1., .3, abs( q.y ) ); else if ( kind == 1 ) d = smoothstep( .17, .04, length( q - vec2( -.62, .05 ) ) ) + smoothstep( .14, .03, length( q - vec2( -.18, .66 ) ) ) + smoothstep( .16, .04, length( q - vec2( .50, .30 ) ) ) + smoothstep( .12, .03, length( q - vec2( .80, -.25 ) ) ) + .55 * smoothstep( .30, .05, abs( length( vec2( q.x, ( q.y + .86 ) * 4. ) ) - .62 ) );
	else if ( kind == 2 ) d = step( abs( q.x ), .95 * ( 1. - q.y * q.y ) ); else if ( kind == 3 || kind == 7 ) d = smoothstep( 1., 0., length( q ) ) * ( .4 + .6 * texture( noise_map, q * .2 + TIME * .05 ).r );
	else if ( kind == 6 ) { float e = abs( q.x ); d = step( length( vec2( e - .5, ( q.y - .25 ) * .8 ) ), .52 ) + step( length( vec2( e - .42, ( q.y + .5 ) * .9 ) ), .40 ); d = min( d, 1. ); ALBEDO = tint * ( .35 + .65 * step( length( vec2( e - .5, ( q.y - .2 ) * .8 ) ), .40 ) ); } else d = smoothstep( 1., 0., length( q ) );
	if ( kind != 6 ) ALBEDO = tint; EMISSION = tint * glow; ALPHA = clamp( d, 0., 1. ) * a_; ROUGHNESS = 1.; if ( kind < 2 ) { ALBEDO = vec3( .75 ); } BACKLIGHT = tint * ( kind == 2 || kind == 6 ? .6 : .3 );
}
