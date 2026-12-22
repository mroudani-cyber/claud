float veil( highp vec3 p, highp vec3 eye ) {  // what stands between the eye and the hero thins out: 1 solid, 0 gone
	highp vec3 ab = hero + vec3( 0., 1.15, 0. ) - eye; float L = length( ab ); if ( L > 7. ) return 1.; vec3 d = ab / L, q = p - eye; float t = dot( q, d ); return t > L - .45 ? 1. : max( smoothstep( .28, .62, length( q - d * t ) ), .0 ) * smoothstep( .15, .6, length( q ) );
}
// wind and touch for everything that grows. r = how far it bends, g = how loose, b = its own phase
vec3 sway( highp vec3 w, highp vec3 root, vec3 c, float scale, float stiff ) {
	float g = gust( root.xz + w.xz * .15 ), v = wind.z, lean = min( v * v * .0022, .55 ) * ( .35 + g * 1.3 ), t = TIME, ph = root.x * .37 + root.z * .53;
	float osc = sin( t * ( 1.1 + 1. / ( .4 + scale ) ) + ph ) * .35 + sin( t * 2.7 + ph * 1.7 + c.b * 3. ) * .2; vec2 o = wind.xy * lean * ( 1. + osc * .8 ) + vec2( -wind.y, wind.x ) * lean * osc * .4;
	float r = c.r * c.r * stiff; vec3 p = w; p.xz += o * r * ( w.y - root.y + .2 ); p.y -= dot( o, o ) * r * r * ( w.y - root.y ) * .45;
	float fl = c.g * min( .012 + v * .0055, .11 ); p += vec3( sin( t * ( 5. + v * .5 ) + c.b * 40. + w.y * 3. ), sin( t * ( 6.3 + v * .5 ) + c.b * 57. + w.x * 3. ), sin( t * ( 5.6 + v * .5 ) + c.b * 23. + w.z * 3. ) ) * fl * ( .4 + g );
	p.y -= rain * c.r * .02 * scale; return p;
}
vec3 brush( vec3 p, highp vec3 root, float c, float radius ) { // legs push through
	for ( int k = 0; k < 2; k++ ) { highp vec3 h = k == 0 ? hero : mate; vec2 d = p.xz - h.xz; float l = length( d ), y = p.y - h.y; if ( l < radius && y > -.6 && y < 1.6 ) { float f = 1. - l / radius; p.xz += d / max( l, .05 ) * f * radius * .8 * c; p.y -= f * c * max( p.y - root.y, 0. ) * .55; } }
	return p;
}
