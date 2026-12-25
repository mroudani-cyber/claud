extends SceneTree
# playshot.gd : plays by a list of orders and takes pictures.  -- out w h t t t ...   DO="t:order:x,..."
const World := preload( "res://src/world.gd" )
var w: Node3D; var ms; var out := ""; var shots := []; var i := 0; var orders := []; var wait := -1; var T := 0.; var cams := {}; var side: Camera3D; var ov: ColorRect; const Main := preload( "res://src/main.gd" )
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[ 0 ]; get_root().size = Vector2i( int( a[ 1 ] ), int( a[ 2 ] ) ); for k in range( 3, a.size() ): shots.append( float( a[ k ] ) )
	seed( 7 ); w = World.new(); get_root().add_child( w ); var p := ( OS.get_environment( "AT" ) if OS.get_environment( "AT" ) != "" else "3.4,3.6,205" ).split_floats( "," ); w.setup( OS.get_environment( "PLACE" ) if OS.get_environment( "PLACE" ) != "" else "vik1", Vector3( p[ 0 ], p[ 3 ] if p.size() > 3 else .02, p[ 1 ] ), p[ 2 ] ); w.still()
	for o in OS.get_environment( "DO" ).split( ",", false ): var q := o.split( ":" ); orders.append( [ float( q[ 0 ] ), q[ 1 ], float( q[ 2 ] ) if q.size() > 2 else 1. ] )
	var here: String = w.pl.where( Vector3( p[ 0 ], 1. + ( p[ 3 ] if p.size() > 3 else 0. ), p[ 1 ] ) ); for q in w.pl.caught: if q.get_meta( "room" ) != here: q.queue_free()
	w.pl.caught = w.pl.caught.filter( func( q ): return q.get_meta( "room" ) == here ); w.seent = 1e9   # only the mirror of the room he stands in
	print( "ready at %.1f s" % ( Time.get_ticks_msec() / 1000. ) )
func order( n: String, x: float ):
	var m = w.me
	match n:
		"go": m.want.move.y = x
		"side": m.want.move.x = x
		"yaw": m.ty = x
		"turn": m.ty += x
		"pitch": m.tp = x
		"aim": m.want.aim = x > 0.
		"fire": m.want.fire = x > 0.
		"sprint": m.want.sprint = x > 0.
		"crouch": m.want.crouch = x > 0.
		"lean": m.want.lean = x
		"flash": ms.flash()
		"nvg": w.nvg = x > 0.
		"dark": w.pl.lamp( w.pl.where( m.position ), 1. - x )
		"grid": RenderingServer.global_shader_parameter_set( "grid", x )
		_: m.act.append( n )
func people():
	if OS.has_environment( "MIS" ):   # the first mission with its people: MIS="x,y,z,yaw;..." soldiers, SAY=a line under the picture
		var F := {}
		for n in [ "InterDisplay-Thin", "InterDisplay-Light", "Inter-Regular", "Inter-Medium", "Inter-SemiBold" ]: F[ n.get_slice( "-", 1 ) ] = load( "res://type/%s.otf" % n )
		var cl2 := CanvasLayer.new(); get_root().add_child( cl2 ); var hud := Control.new(); hud.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); cl2.add_child( hud ); ms = load( "res://src/mission1.gd" ).new(); get_root().add_child( ms ); ms.setup( w, hud, F ); ms.veil.color.a = 0.
		for q in OS.get_environment( "MIS" ).split( ";", false ): var v := q.split_floats( "," ); if v.size() > 3: w.foe( Vector3( v[ 0 ], v[ 1 ], v[ 2 ] ), v[ 3 ] )
		if OS.has_environment( "SAY" ): var L: Dictionary = ms.lines[ OS.get_environment( "SAY" ) ]; ms.subs.text = "%s:  %s" % [ L.who, L.say ]
		if OS.has_environment( "OPEN" ): for i_ in OS.get_environment( "OPEN" ).split_floats( "," ): for q in w.doors.all: if w.doors.all.find( q ) == int( i_ ): q.lock = false; q.hold = false; w.doors.use( q )
func _physics_process( dt: float ) -> bool:
	if ms == null and OS.has_environment( "MIS" ): people()
	if OS.has_environment( "SHUT" ) and w.city: w.city.pl.visible = false
	if wait >= 0: return false
	while not orders.is_empty() and T >= orders[ 0 ][ 0 ]: var o: Array = orders.pop_front(); order( o[ 1 ], o[ 2 ] )
	for n in [ w.doors, w.me, w ]: n._physics_process( dt )
	T += dt; if i < shots.size() and T >= shots[ i ]: wait = 0
	return false
func _process( _d ) -> bool:
	if i >= shots.size(): quit(); return true
	get_root().disable_3d = wait < 0; w.me.scope.vpo.disable_3d = wait < 0   # nothing is drawn between the pictures
	if wait < 0: return false
	if wait == 0: w._process( 1. if i > 0 else 9. ); if i == 0: w.exp_ = w.pl.meter( w.me.cam.global_transform ) * 1.1; w.env.tonemap_exposure = w.exp_
	if wait == 0 and w.nvg:
		w.nvs = 1.; w.me.me.body.nv = 1.; w.env.tonemap_exposure = w.exp_ * World.gain( w.exp_ )
		if ov == null: var cl := CanvasLayer.new(); get_root().add_child( cl ); ov = ColorRect.new(); ov.set_anchors_and_offsets_preset( Control.PRESET_FULL_RECT ); var om := ShaderMaterial.new(); om.shader = load( "res://fx/nvg.gdshader" ); ov.material = om; cl.add_child( ov )
	if ov: Main.goggled( ov, ov.material, w )
	wait += 1
	if wait > ( 18 if i == 0 else 2 ): get_root().get_texture().get_image().save_png( "%s_%d.png" % [ out, i ] ); print( "shot %d t %.2f at %.1f s, pos %s room %s hint %s, exposure %.2f, %d puffs, %d chips, %d holes" % [ i, T, Time.get_ticks_msec() / 1000., w.me.position, w.pl.where( w.me.position ), w.me.near_.get( "say", "" ), w.exp_, w.fx.puffs.size(), w.fx.chips.size(), w.fx.nh ] ); i += 1; wait = -1
	return false
