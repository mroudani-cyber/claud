class_name Sound extends Node3D
# One place to make a noise. Beds of wind and water follow the weather and the place; everything else is a one-shot from a pool.
var beds := {}; var pool: Array[ AudioStreamPlayer3D ] = []; var at := 0; var flat: Array[ AudioStreamPlayer ] = []; var fl := 0; var cache := {}; var count := {}
static var me: Sound
func _ready() -> void:
	me = self
	for b: String in [ "World", "Beds", "Ui" ]: if AudioServer.get_bus_index( b ) < 0: AudioServer.add_bus(); AudioServer.set_bus_name( AudioServer.bus_count - 1, b ); AudioServer.set_bus_send( AudioServer.bus_count - 1, "Master" )
	if AudioServer.get_bus_effect_count( AudioServer.get_bus_index( "World" ) ) > 0: AudioServer.remove_bus_effect( AudioServer.get_bus_index( "World" ), 0 ); AudioServer.remove_bus_effect( AudioServer.get_bus_index( "Beds" ), 0 ); AudioServer.remove_bus_effect( 0, 0 )
	var lp := AudioEffectLowPassFilter.new(); lp.cutoff_hz = 20000.; AudioServer.add_bus_effect( AudioServer.get_bus_index( "World" ), lp ); var l2 := AudioEffectLowPassFilter.new(); l2.cutoff_hz = 20000.; AudioServer.add_bus_effect( AudioServer.get_bus_index( "Beds" ), l2 ); var li := AudioEffectHardLimiter.new(); AudioServer.add_bus_effect( 0, li )
	for i in 26: var p := AudioStreamPlayer3D.new(); p.bus = "World"; p.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE; p.max_polyphony = 1; add_child( p ); pool.append( p )
	for i in 5: var p := AudioStreamPlayer.new(); p.bus = "Ui"; add_child( p ); flat.append( p )
	for f in DirAccess.get_files_at( "res://snd" ): var n := f.trim_suffix( ".import" ).trim_suffix( ".wav" ); var stem := n; var c := n.rfind( "_" ); if c > 0 and n.substr( c + 1 ).is_valid_int(): stem = n.left( c ); count[ stem ] = maxi( count.get( stem, 0 ), n.substr( c + 1 ).to_int() + 1 )
	for b: String in [ "wind", "leaves", "stream", "falls", "sea", "rain", "downpour", "crickets" ]: var p := AudioStreamPlayer.new(); p.stream = get_( b + "_loop" ); p.bus = "Beds"; p.volume_db = -80.; add_child( p ); beds[ b ] = p
func get_( n: String ) -> AudioStream:
	if not cache.has( n ): cache[ n ] = load( "res://snd/%s.wav" % n ) if ResourceLoader.exists( "res://snd/%s.wav" % n ) else null
	return cache[ n ]
func pick( n: String ) -> AudioStream: return get_( "%s_%d" % [ n, randi() % count[ n ] ] ) if count.has( n ) else get_( n )
static func play( n: String, p: Vector3, db := 0., pitch := 1., size := 8. ) -> void: if me: me._play( n, p, db, pitch, size )
func _play( n: String, p: Vector3, db: float, pitch: float, size: float ) -> void:
	var s := pick( n ); if s == null: return
	var c := get_viewport().get_camera_3d(); if c and c.global_position.distance_to( p ) > size * 40.: return
	var a := pool[ at ]; at = ( at + 1 ) % pool.size(); a.stream = s; a.global_position = p; a.volume_db = db; a.pitch_scale = pitch * randf_range( .95, 1.05 ); a.unit_size = size; a.play()
static func ui( n: String, db := -10. ) -> void:
	if me: var p := me.flat[ me.fl ]; me.fl = ( me.fl + 1 ) % me.flat.size(); p.stream = me.pick( n ); p.volume_db = db; p.play()
static func loop_at( n: String, node: Node3D, db := 0., size := 4. ) -> AudioStreamPlayer3D: 
	var p := AudioStreamPlayer3D.new()
	if me: p.stream = me.get_( n + "_loop" )
	p.volume_db = db; p.unit_size = size; p.bus = "World"; p.max_distance = size * 14.; node.add_child( p ); p.play( randf() * 5. ); return p
func bed( n: String, v: float, dt: float ) -> void:
	var p: AudioStreamPlayer = beds[ n ]; var t := linear_to_db( maxf( v, .0001 ) ); p.volume_db = lerpf( p.volume_db, t, 1. - exp( -2.2 * dt ) ); 
	if p.volume_db > -55. and not p.playing: p.play( randf() * 6. )
	elif p.volume_db < -60. and p.playing: p.stop()
func under( on: float ) -> void: for b: String in [ "World", "Beds" ]: ( AudioServer.get_bus_effect( AudioServer.get_bus_index( b ), 0 ) as AudioEffectLowPassFilter ).cutoff_hz = lerpf( 20000., 480., on )
