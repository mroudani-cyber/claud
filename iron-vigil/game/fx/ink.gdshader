shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// ink that is still wet where the pen has just been: it stands on the paper and shines, then sinks in. UV = when it was written, place across; UV2 = distance to the stroke's ends in breadths
uniform float t = 0.; uniform float glow = 0.; uniform float run = 0.; uniform vec3 beam : source_color = vec3( 1., .80, .52 );
void fragment() {
	float e = min( UV2.x, UV2.y ); float r = length( vec2( UV.y, max( 0., 1. - e ) ) ); if( UV.x > t || r > 1. ) discard;
	float age = t - UV.x, wet = exp( -age * .55 ), edge = smoothstep( 1., .55, r ); vec3 T = normalize( TANGENT ), B = normalize( BINORMAL );
	NORMAL = normalize( NORMAL + B * UV.y * ( .75 * wet + .06 ) ); ROUGHNESS = mix( .46, .05, wet ); SPECULAR = .5; ALBEDO = mix( vec3( .020, .026, .062 ), vec3( .006, .008, .022 ), wet ) * mix( 1.7, 1., edge );
	float g = glow * smoothstep( run - .25, run, 1. - 0. * age ) ; float k = smoothstep( 0., .12, run - UV.x ); EMISSION = beam * k * glow * ( 3. + 9. * exp( -abs( run - UV.x ) * 9. ) ) * edge; ALPHA = smoothstep( 1., .86, r ); }
