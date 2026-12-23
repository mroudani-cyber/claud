// The engine's own light (Burley, GGX, light through thin things) with one thing added: the sun is dimmed where a cloud stands in its way. SHEEN 0 leaves out the gloss, WRAP lets light round the edge.
varying float skyl; varying float spec_;
void light() {
	float nl = dot( NORMAL, LIGHT ), l = clamp( nl, 0., 1. ), nv = clamp( abs( dot( NORMAL, VIEW ) ), 1e-3, 1. ), r = ROUGHNESS, a = max( r * r, .002 ); vec3 L = LIGHT_COLOR * ATTENUATION * ( LIGHT_IS_DIRECTIONAL ? skyl : 1. );
#ifdef WRAP
	float df = max( ( nl + r ) / ( ( 1. + r ) * ( 1. + r ) ), 0. ) / 3.14159;
#else
	vec3 H = normalize( LIGHT + VIEW + 1e-5 ); float lh = clamp( dot( LIGHT, H ), 0., 1. ), f = 2. * lh * lh * r - .5, df = l / 3.14159 * ( 1. + f * pow( 1. - nv, 5. ) ) * ( 1. + f * pow( 1. - l, 5. ) );
#endif
	DIFFUSE_LIGHT += L * ( df + ( vec3( 1. / 3.14159 ) - df ) * BACKLIGHT );
#ifndef NO_SHEEN
	float nh = clamp( dot( NORMAL, H ), 0., 1. ), a2 = a * a, d = nh * nh * ( a2 - 1. ) + 1.; vec3 f0 = mix( vec3( .16 * spec_ * spec_ ), ALBEDO, METALLIC ); float f90 = clamp( dot( f0, vec3( 16.5 ) ), 0., 1. ); if ( l > 0. ) SPECULAR_LIGHT += min( L * SPECULAR_AMOUNT * l * a2 / ( 3.14159 * d * d ) * .5 / max( mix( 2. * l * nv, l + nv, a ), 1e-3 ) * ( f0 + ( vec3( f90 ) - f0 ) * pow( 1. - lh, 5. ) ), vec3( 64. ) );
#endif
}
