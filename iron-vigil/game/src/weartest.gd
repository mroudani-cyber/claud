extends SceneTree
# weartest.gd : he does everything he can do; after every step each pair of things he wears is measured. FAULT where one is more than 4 mm in another
const Fighter := preload( "res://src/fighter.gd" ); const Body := preload( "res://src/body.gd" )
const DO := { stand = [], aim = [ [ 0., "aim" ] ], reload = [ [ .2, "reload" ] ], swap = [ [ .2, "pistol" ], [ 1.6, "rifle" ] ], walk = [ [ 0., "walk", 1.6 ] ], sprint = [ [ 0., "sprint", 5.4 ] ], crouch = [ [ .2, "crouch", 1. ], [ 1.6, "crouch", 0. ] ], up = [ [ 0., "aim" ], [ .2, "pitch", 55. ] ], down = [ [ 0., "aim" ], [ .2, "pitch", -55. ] ], turn = [ [ 0., "turn", 240. ] ], lean = [ [ 0., "lean", 1. ], [ 1.4, "lean", -1. ] ], shoot = [ [ 0., "aim" ], [ .4, "fire" ] ] }
func _initialize():
	await process_frame; await physics_frame; Body.keep = OS.has_environment( "KEEP" ); var kept := {}; var root_ := Node3D.new(); get_root().add_child( root_ ); var all := {}; var faults := 0; var ms := []; var only := OS.get_environment( "ONLY" )
	for what in DO:
		if only != "" and not what in only.split( "," ): continue
		Body.by_hand = true; var me := Fighter.new(); me.setup( "vigil", root_, [ "rifle", "pistol" ], false ); if not me.body.cl_: print( "FAULT no solver" ); quit(); return
		var worst := {}; var T := 0.; var orders: Array = DO[ what ].duplicate(); var turn := 0.; var fire := false; var to := { crouch = 0., lean = 0., pitch = 0., vz = 0. }   # he changes at the speeds the player does
		while T < 2.8:
			while not orders.is_empty() and T >= orders[ 0 ][ 0 ]:
				var o: Array = orders.pop_front(); match o[ 1 ]:
					"aim": me.aiming = true
					"reload": me.reload()
					"pistol", "rifle": me.swap( o[ 1 ] )
					"walk": to.vz = o[ 2 ]
					"sprint": me.sprint = true; to.vz = o[ 2 ]
					"crouch": to.crouch = o[ 2 ]
					"pitch": to.pitch = o[ 2 ]
					"lean": to.lean = o[ 2 ]
					"turn": turn = o[ 2 ]
					"fire": fire = true
			var d_ := 1. / 60.; me.crouch = move_toward( me.crouch, to.crouch, d_ * 3.4 ); me.lean = move_toward( me.lean, to.lean, d_ * 4.5 ); me.pitch = move_toward( me.pitch, to.pitch, d_ * 300. ); me.apitch = me.pitch; me.vel.z = move_toward( me.vel.z, to.vz, d_ * 14. )
			if fire: me.trigger = true; me.shoot()
			me.yaw += turn / 60.; me.ayaw = me.yaw; me.pos += me.vel / 60.; Body.clock += 1. / 60.; me.update( 1. / 60. ); T += 1. / 60.; ms.append( me.body.spent / 1000. )
			if T < .35: continue   # time to settle from the pose he was made in
			var d: PackedFloat32Array = Body.solver.run( 4, me.body.cl_, PackedFloat32Array(), PackedFloat32Array() )
			for i in d.size(): if d[ i ] > .001: worst[ i ] = maxf( worst.get( i, 0. ), d[ i ] )
		var l := worst.keys(); l.sort_custom( func( a, b ): return worst[ a ] > worst[ b ] ); var s := ""
		for i in l.slice( 0, 9 ): s += "  %s-%s %.1f" % [ me.body.q.cling.pairs[ i ][ 0 ], me.body.q.cling.pairs[ i ][ 1 ], worst[ i ] * 1000. ]
		var bad: bool = not l.is_empty() and worst[ l[ 0 ] ] > .004; faults += int( bad ); print( "%s %-7s mm:%s" % [ "FAULT" if bad else "ok   ", what, s ] ); me.body.gone()
		if Body.keep: kept[ what ] = Body.fed.duplicate(); Body.fed.clear()
	if Body.keep: FileAccess.open( OS.get_environment( "KEEP" ), FileAccess.WRITE ).store_string( JSON.stringify( { all = kept, pairs = Body.first_.keys(), J = [] } ) )
	ms.sort(); print( "%d faults ; a step of all he wears: middle %.2f ms, worst %.2f ms" % [ faults, ms[ ms.size() / 2 ], ms[ -1 ] ] ); quit()
