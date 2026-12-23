class_name Face extends RefCounted
# Lids, brows and a mouth that follows the recorded voice. The shapes were put into the heads by pipeline/faces.py, the lip tracks come from pipeline/story_lips.py.
const SHAPES := [ "open", "round", "wide", "press", "smile", "blink", "worry", "frown", "lift" ]
var M: Array = []; var v := PackedFloat32Array(); var to := PackedFloat32Array(); var was := PackedFloat32Array(); var track := ""; var t := 0.; var mood := ""; var mood_w := 0.; var blink := 2.; var bt := -1.; var chat := 0.; var ph := 0.; var twice := false; var who: Actor
func _init( a: Actor ) -> void:
	who = a; v.resize( 9 ); to.resize( 9 ); was.resize( 9 ); was.fill( -1. )
	for m: MeshInstance3D in a.model.find_children( "*", "MeshInstance3D", true, false ):
		if m.mesh and m.mesh.get_blend_shape_count() >= 9:
			var ix := []; for s: String in SHAPES: ix.append( m.find_blend_shape_by_name( s ) )
			M.append( [ m, ix ] )
func say( tr: String, md := "" ) -> void: track = tr; t = 0.; mood = md
func hush() -> void: track = ""; chat = 0.
func tick( dt: float, cam: Vector3 ) -> void:
	if M.is_empty(): return
	t += dt; if cam.distance_squared_to( who.global_position ) > 400.: return
	to.fill( 0. ); var f := t * 30.; var i := int( f ) * 4
	if track != "" and i + 8 <= track.length():
		var u := f - floorf( f ); for q in 4: to[ q ] = lerpf( _n( track.unicode_at( i + q ) ), _n( track.unicode_at( i + q + 4 ) ), u )
	elif track != "": track = ""
	if chat > 0.: chat -= dt; ph += dt * 11.; to[ 0 ] = clampf( sin( ph ) * .4 + sin( ph * .63 + 1. ) * .35 + .3, 0., 1. ) * minf( chat * 4., 1. ); to[ 1 ] = clampf( sin( ph * .41 ), 0., 1. ) * .5; to[ 2 ] = clampf( -sin( ph * .37 ), 0., 1. ) * .4
	var talk := track != "" or chat > 0.; mood_w = lerpf( mood_w, 1. if talk else .35 if mood else 0., 1. - exp( -3. * dt ) )
	to[ 0 ] *= .42; to[ 1 ] *= .75; to[ 2 ] *= .75; to[ 4 ] = mood_w * ( .55 if mood == "smile" else 0. ); to[ 6 ] = mood_w * ( .75 if mood == "worry" else 0. ); to[ 7 ] = mood_w * ( .55 if mood == "frown" else 0. ); if talk: to[ 8 ] = clampf( sin( t * 1.7 ) * sin( t * .9 + 1. ), 0., 1. ) * .35
	blink -= dt; if blink < 0. and bt < 0.: bt = 0.
	if bt >= 0.: bt += dt; to[ 5 ] = clampf( bt / .06, 0., 1. ) if bt < .10 else clampf( 1. - ( bt - .10 ) / .13, 0., 1. ); if bt > .24: bt = -1.; twice = not twice and randf() < .18; blink = .12 if twice else randf_range( 1.6, 5.2 )
	for q in 9: v[ q ] = lerpf( v[ q ], to[ q ], 1. - exp( -( 60. if q == 5 else 34. if q < 4 else 5. ) * dt ) )
	for q in 9:
		if absf( v[ q ] - was[ q ] ) < .003: continue
		was[ q ] = v[ q ]; for m: Array in M: if m[ 1 ][ q ] >= 0: m[ 0 ].set_blend_shape_value( m[ 1 ][ q ], v[ q ] if v[ q ] > .004 else 0. )
func _n( c: int ) -> float: return ( c - 48 if c < 58 else c - 55 ) / 35.
