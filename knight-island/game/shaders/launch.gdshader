shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Painted steel that has lain in salt water for a year: chalk, chips down to primer and rust along the edges, weed at the water line, streaks under every fitting.
uniform int kind = 0;  // 0 paint 1 steel 2 rubber 3 leather 4 cowl
global uniform sampler2D noise_map : filter_linear_mipmap_anisotropic, repeat_enable; uniform vec3 paint = vec3( .020, .040, .048 ); uniform bool moves = false; varying vec3 op; varying vec3 on;
void vertex() { op = VERTEX; on = NORMAL; }
vec4 tri( vec3 p, vec3 w, float s ) { return texture( noise_map, p.zy * s ) * w.x + texture( noise_map, p.xz * s + .37 ) * w.y + texture( noise_map, p.xy * s + .71 ) * w.z; }
void fragment() {
	vec3 w = pow( abs( normalize( on ) ), vec3( 6. ) ); w /= w.x + w.y + w.z; vec4 a = tri( op, w, .31 ), b = tri( op, w, 1.7 ), c = tri( op, w, 7.3 ); float fine = c.a * .6 + b.a * .4; vec3 col; float rough, met = 0., h = fine;
	if ( kind == 0 || kind == 4 ) {
		vec3 P = kind == 4 ? vec3( .19, .022, .016 ) : op.y < -.02 && ! moves ? vec3( .115, .022, .016 ) : paint; float chalk = smoothstep( .35, .75, a.b * .6 + b.b * .4 ); col = mix( P, P * .8 + vec3( .020, .022, .022 ), chalk * .6 ); rough = mix( .30, .58, chalk ) + .10 * ( fine - .5 );
		float low_ = moves ? 0. : smoothstep( .42, .02, abs( op.y - .02 ) ), edge = moves ? 0. : max( smoothstep( .055, .0, abs( abs( op.x ) - ( op.z > .0 ? 1.04 * pow( max( 1. - pow( clamp( op.z / 3.2, 0., 1. ), 2.6 ), 0. ), .72 ) : 1.02 ) ) ) * step( .55, op.y ), low_ * .8 ), q = b.a * .52 + c.a * .30 + a.b * .26 + edge * .075; float chip = smoothstep( .735, .755, q ), rust = smoothstep( .705, .765, q ); float run = smoothstep( .60, .80, texture( noise_map, vec2( ( abs( on.x ) > .5 ? op.z : op.x ) * 1.3, op.y * .09 ) ).a ) * ( 1. - abs( on.y ) ) * .5;
		col = mix( col, col * vec3( .75, .52, .36 ) + vec3( .02, .008, .002 ), run ); col = mix( col, vec3( .17, .062, .022 ) * ( .6 + fine * .8 ), rust * .85 ); col = mix( col, vec3( .072, .030, .016 ) * ( .5 + fine ), chip ); rough = mix( rough, .88, rust ); h -= chip * .5;
		if ( kind == 0 && ! moves ) { float weed = smoothstep( .13, -.05, op.y + ( b.a - .5 ) * .20 ) * smoothstep( .9, .2, abs( on.y ) - .1 ) ; col = mix( col, vec3( .020, .030, .009 ) * ( .6 + fine ), weed * .75 ); rough = mix( rough, .55, weed ); }
		SPECULAR = .5; CLEARCOAT = ( 1. - rust ) * .35; CLEARCOAT_ROUGHNESS = .25;
	} else if ( kind == 1 ) { float rust = smoothstep( .58, .72, b.a * .6 + a.b * .35 + c.a * .1 ); col = mix( vec3( .55, .54, .52 ), vec3( .15, .058, .022 ) * ( .6 + fine ), rust ); met = 1. - rust; rough = mix( .26 + .22 * b.b, .85, rust ); }
	else if ( kind == 2 ) { col = vec3( .016 ) + .018 * smoothstep( .5, .8, b.a ); rough = .78 + .1 * fine; }
	else { float worn = smoothstep( .52, .74, a.b * .5 + b.a * .5 ), crk = smoothstep( .10, .02, abs( c.b - .5 ) ) * worn; col = mix( vec3( .105, .042, .020 ), vec3( .20, .115, .066 ), worn * .7 ) * ( 1. - crk * .7 ); rough = mix( .42, .70, worn ); h -= crk * .6; }
	{ vec3 dx = dFdx( VERTEX ), dy = dFdy( VERTEX ), r1 = cross( dy, NORMAL ), r2 = cross( NORMAL, dx ); float det = dot( dx, r1 ), hx = dFdx( h ), hy = dFdy( h ); float k = .0012 * smoothstep( .012, .002, length( dx ) ); NORMAL = normalize( abs( det ) * NORMAL - sign( det ) * ( hx * r1 + hy * r2 ) * k ); }
	ALBEDO = col; ROUGHNESS = clamp( rough, .05, 1. ); METALLIC = met;
}
