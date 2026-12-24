shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled;
// simulated smoke and dust ( make/puff.cpp ), lit from six sides by the room and by the shot itself
#include "res://sh/room.gdshaderinc"
uniform sampler2DArray sa : filter_linear_mipmap, repeat_disable; uniform sampler2DArray sb : filter_linear_mipmap, repeat_disable; uniform sampler2D depth : hint_depth_texture, filter_nearest; uniform vec4 shot; uniform vec3 shotc = vec3( 1., .62, .30 );
varying flat vec4 a; varying vec2 uv; varying flat vec4 tint; varying vec3 wp; varying flat vec3 ex; varying flat vec3 ey; varying flat vec3 ez; varying flat float size;
void vertex() {  // custom: sheet, frame 0..63, opacity, turn ; color: tint + how hot
	a = INSTANCE_CUSTOM; tint = COLOR; vec3 c = MODEL_MATRIX[ 3 ].xyz, f = MODEL_MATRIX[ 0 ].xyz; size = length( f ); ez = normalize( CAMERA_POSITION_WORLD - c ); vec3 up = mat3( INV_VIEW_MATRIX ) * vec3( 0., 1., 0. );
	if( a.x < 1.5 ) { vec3 q = f / size; vec3 w = q - ez * dot( q, ez ); float l = length( w ); ex = l > .05 ? w / l : normalize( cross( up, ez ) ); ey = cross( ez, ex ); if( abs( a.w ) > .5 ) ey = -ey; }   // flows along the first axis
	else { ex = normalize( cross( up, ez ) ); ey = cross( ez, ex ); }
	uv = vec2( UV.x, UV.y ); wp = c + ex * VERTEX.x * size + ey * VERTEX.y * size; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4( wp, 1. ); }
vec4 at( sampler2DArray s, float f, float l ) { float i = floor( f ); vec2 u = ( clamp( uv, .004, .996 ) + vec2( mod( i, 8. ), floor( i / 8. ) ) ) / 8.; return texture( s, vec3( u, l ) ); }
void fragment() {
	float f = clamp( a.y, 0., 62.99 ), l = a.x, k = fract( f ); vec4 A = mix( at( sa, f, l ), at( sa, f + 1., l ), k ), B = mix( at( sb, f, l ), at( sb, f + 1., l ), k ); float al = A.a * a.z; if( al < .002 ) discard;
	vec4 v = INV_PROJECTION_MATRIX * vec4( SCREEN_UV * 2. - 1., texture( depth, SCREEN_UV ).r, 1. ); float far_ = -v.z / v.w, me_ = -( VIEW_MATRIX * vec4( wp, 1. ) ).z; al *= smoothstep( 0., .10 + size * .12, far_ - me_ ) * smoothstep( .04, .22, me_ );
	vec3 q = cell( wp ), c = vec3( 0. ); vec4 a0 = texture( p0, q ), a1 = texture( p1, q ), a2 = texture( p2, q ); a1.rgb *= lamps( q ); c = ( lit( a0, a1, a2, ex ) * A.r + lit( a0, a1, a2, -ex ) * A.g + lit( a0, a1, a2, ey ) * A.b + lit( a0, a1, a2, -ey ) * B.r + lit( a0, a1, a2, ez ) * B.g + lit( a0, a1, a2, -ez ) * B.b ) * .30; if( have < .5 ) c = vec3( .5 ) * ( A.b + .35 );
	vec3 d = shot.xyz - wp; float r = length( d ); d /= r + 1e-4; float w = dot( max( vec3( dot( d, ex ), dot( d, ey ), dot( d, ez ) ), 0. ), vec3( A.r, A.b, B.g ) ) + dot( max( -vec3( dot( d, ex ), dot( d, ey ), dot( d, ez ) ), 0. ), vec3( A.g, B.r, B.b ) ) + .25; c += shotc * shot.w * w / ( .02 + r * r );
	ALBEDO = ( c * tint.rgb + vec3( 1., .42, .12 ) * tint.a * B.a * 18. ) * al; ALPHA = al; }
