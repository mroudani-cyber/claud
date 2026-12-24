shader_type spatial;
render_mode unshaded, cull_front, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
// the skin of air seen edge on: blue where the sun comes through, and the thin green line of airglow at 95 km
uniform vec3 sun = vec3( 0., 0., -1. ); uniform float r0 = 1.; uniform float power = 1.; varying vec3 o; uniform vec3 eye_o;
void vertex() { o = VERTEX; }
void fragment() { vec3 d = normalize( o - eye_o ); float b = dot( -eye_o, d ); vec3 m = eye_o + d * b; float h = length( m ) - r0; if( h < 0. ) discard; vec3 n = normalize( m ); float s = dot( n, normalize( sun ) ); float dens = exp( -h / .0042 ), lit = smoothstep( -.20, .10, s ); vec3 col = mix( vec3( 1., .34, .10 ), vec3( .24, .50, 1. ), smoothstep( .0, .010, h ) + .25 * smoothstep( .0, .25, s ) );
	ALBEDO = ( col * dens * lit * 5.5 + vec3( .10, .20, .42 ) * exp( -h / .012 ) * lit * .9 + vec3( .16, .42, .20 ) * exp( -pow( ( h - .0152 ) / .0024, 2. ) ) * .055 ) * power; }
