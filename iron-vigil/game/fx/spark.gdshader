shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// things that glow and fly: a streak as long as its way during one picture
varying vec2 uv; varying vec4 c;
void vertex() { vec3 p = MODEL_MATRIX[ 3 ].xyz, v = MODEL_MATRIX[ 1 ].xyz; float l = length( v ); vec3 d = v / max( l, 1e-5 ), s = normalize( cross( d, CAMERA_POSITION_WORLD - p ) ); float w = length( MODEL_MATRIX[ 0 ].xyz ) + length( CAMERA_POSITION_WORLD - p ) * .00045; c = INSTANCE_CUSTOM; uv = UV * 2. - 1.; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4( p + v * VERTEX.y + s * VERTEX.x * w, 1. ); }
void fragment() { float e = exp( -uv.x * uv.x * 3. ) * smoothstep( 1., .5, abs( uv.y ) ); ALBEDO = c.rgb * c.a * e; ALPHA = 0.; }
