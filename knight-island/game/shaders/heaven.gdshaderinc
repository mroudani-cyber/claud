// The light of the clear air, from the table that pipeline/bake_sky.py made. Uniforms are shared by the sky and the clouds.
uniform sampler3D air : filter_linear, repeat_disable; uniform sampler3D mist : filter_linear, repeat_disable;
uniform vec4 sol = vec4( 0., 1., 0., .7 );      // the true sun, below the horizon too; w its row in the table
uniform vec4 luna = vec4( 0., 1., 0., .7 );     // the moon, w its row
uniform vec3 power = vec3( .6, 0., .2 );        // brightness of the day air, of the moonlit air, how grey
vec3 air_at( vec3 d, vec4 s ) {
	float e = sqrt( asin( clamp( d.y, 0., 1. ) ) / 1.5707963 ), c = clamp( dot( normalize( d.xz + 1e-5 ), normalize( s.xz + 1e-5 ) ), -1., 1. ), a = acos( c ) / 3.14159265, mu = dot( d, s.xyz ); vec3 q = ( vec3( e, a, s.w ) * vec3( 63., 31., 48. ) + .5 ) / vec3( 64., 32., 49. );
	return textureLod( air, q, 0. ).rgb + textureLod( mist, q, 0. ).rgb * .4224 / ( 12.566 * pow( 1.5776 - 1.52 * mu, 1.5 ) );
}
vec3 heaven( vec3 d ) {
	vec3 c = air_at( d, sol ) * power.x; if ( power.y > 0. ) c += air_at( d, luna ) * vec3( .70, .85, 1.10 ) * power.y; return mix( c, vec3( dot( c, vec3( .2126, .7152, .0722 ) ) ), power.z );
}
