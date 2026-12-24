extends Node3D
# ears.gd : real recordings, placed where they happen; rooms answer, walls muffle
var S := {}; var free3 := []; var flat := []; var i3 := 0; var i2 := 0; var last := {}; var wall := func( _a, _b ) -> bool: return false; var loops := {}
func setup():
	for f in DirAccess.get_files_at( "res://snd" ):
		f = f.trim_suffix( ".import" ).trim_suffix( ".remap" ); if not f.ends_with( ".wav" ): continue
		var b := f.trim_suffix( ".wav" ); var k := b.substr( 0, b.rfind( "_" ) ) if b.get_slice( "_", b.get_slice_count( "_" ) - 1 ).is_valid_int() else b; if not S.has( k ): S[ k ] = []
		var s: AudioStream = AudioStreamWAV.load_from_file( "res://snd/" + f ) if OS.has_feature( "editor" ) else load( "res://snd/" + f ); if s != null and not S[ k ].has( s ): S[ k ].append( s )
	for n in [ "Room", "World", "Voice", "Music" ]: if AudioServer.get_bus_index( n ) < 0: AudioServer.add_bus(); AudioServer.set_bus_name( AudioServer.bus_count - 1, n )
	var rv := AudioEffectReverb.new(); rv.room_size = .32; rv.damping = .62; rv.wet = .16; rv.dry = 1.; rv.hipass = .25; rv.predelay_msec = 12.; AudioServer.add_bus_effect( AudioServer.get_bus_index( "Room" ), rv ); var li := AudioEffectHardLimiter.new(); li.ceiling_db = -.8; AudioServer.add_bus_effect( 0, li )
	for i in 40: var p := AudioStreamPlayer3D.new(); p.bus = "Room"; p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE; p.unit_size = 4.; p.max_db = 3.; add_child( p ); free3.append( p )
	for i in 14: var p := AudioStreamPlayer.new(); p.bus = "Room"; add_child( p ); flat.append( p )
func pick( n: String ) -> AudioStream:
	var a: Array = S.get( n, [] ); if a.is_empty(): return null
	var i := randi() % a.size(); if a.size() > 1 and i == last.get( n, -1 ): i = ( i + 1 ) % a.size()
	last[ n ] = i; return a[ i ]
func at( n: String, p: Vector3, db := 0., pitch := 1., unit := 4. ):
	var s := pick( n ); if s == null: return
	var a: AudioStreamPlayer3D = free3[ i3 % free3.size() ]; i3 += 1; a.stream = s; a.global_position = p; a.unit_size = unit; a.pitch_scale = pitch * randf_range( .96, 1.04 ); var c := get_viewport().get_camera_3d(); var w: bool = c != null and wall.call( c.global_position, p ); a.volume_db = db - ( 9. if w else 0. ); a.attenuation_filter_cutoff_hz = 900. if w else 9000.; a.attenuation_filter_db = -24. if w else -12.; a.play()
func own( n: String, db := 0., pitch := 1. ):
	var s := pick( n ); if s == null: return
	var a: AudioStreamPlayer = flat[ i2 % flat.size() ]; i2 += 1; a.stream = s; a.volume_db = db; a.pitch_scale = pitch * randf_range( .97, 1.03 ); a.play()
