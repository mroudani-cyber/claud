extends RefCounted
# solid.gd : what one bumps into, and what bullets find. Layer 1: boxes for bodies. Layer 2: the true surfaces, each knows its stuff. Layer 3: people. Layer 4: loose things
const SOFT := { plaster = "plaster", ceiling = "plaster", paper_vine = "plaster", paper_stripe = "plaster", paper_damask = "plaster", stucco = "plaster", brick = "stone", concrete = "stone", setts = "stone", asphalt = "stone", slabs = "stone", granite = "stone", marble = "stone", terrazzo = "stone", tile_white = "tile", tile_metro = "tile", tile_check = "tile", tile_cement = "tile", enamel = "metal", steel = "metal", iron = "metal", chrome = "metal", brass = "metal", metalgrey = "metal", zinc = "metal", copper = "metal", rail = "metal", metalpaint = "metal", rust = "metal", glass = "glass", window = "glass", frost = "glass", mirror = "glass", screen = "glass", screenoff = "glass", glaze = "tile", opal = "glass", bulb = "glass", pane = "glass", bottle = "glass", sofa = "cloth", linen = "cloth", cotton = "cloth", curtain = "cloth", cordura = "cloth", carpet = "cloth", leather = "cloth", lace = "none", leaf = "none", fur = "cloth", knit = "cloth", denim = "cloth", webbing = "cloth", soil = "soil", litgreen = "glass", liquid = "none", shade = "cloth" }   # anything else is wood
const HARD := { wood = 1500., plaster = 2600., stone = 9000., tile = 6500., metal = 30000., glass = 900., cloth = 250., soil = 5200., flesh = 1700. }   # joules lost for a metre of it
static func kind( mat: String ) -> String: return SOFT.get( mat, "wood" )
static func town( pl: Node3D ):  # the open town: make/town.py has worked out what stands where
	var H: Dictionary = JSON.parse_string( FileAccess.get_file_as_string( "res://world/varen.solid.json" ) ); var b: PackedByteArray = preload( "res://src/raw.gd" ).bytes( "res://world/varen.solid" ); var st := StaticBody3D.new(); st.collision_layer = 1; st.collision_mask = 0; pl.add_child( st ); pl.set_meta( "floor", st )
	for o in H.boxes: var s := CollisionShape3D.new(); var x := BoxShape3D.new(); x.size = Vector3( o[ 3 ], o[ 4 ], o[ 5 ] ); s.shape = x; s.position = Vector3( o[ 0 ], o[ 1 ], o[ 2 ] ); st.add_child( s )
	var g := StaticBody3D.new(); g.collision_layer = 1; g.collision_mask = 0; pl.add_child( g ); var gs := CollisionShape3D.new(); var gc := ConcavePolygonShape3D.new(); gc.backface_collision = true; gc.set_faces( b.slice( int( H.ground[ 0 ] ), int( H.ground[ 0 ] ) + int( H.ground[ 1 ] ) ).to_vector3_array() ); gs.shape = gc; g.add_child( gs )
	for k in H.kinds:
		var bd := StaticBody3D.new(); bd.collision_layer = 2; bd.collision_mask = 0; bd.set_meta( "kind", ( k as String ).get_slice( "|", 0 ) ); bd.set_meta( "mat", ( k as String ).get_slice( "|", 1 ) if "|" in k else "" ); var s := CollisionShape3D.new(); var c := ConcavePolygonShape3D.new(); c.backface_collision = true; var r: Array = H.kinds[ k ]; c.set_faces( b.slice( int( r[ 0 ] ), int( r[ 0 ] ) + int( r[ 1 ] ) ).to_vector3_array() ); s.shape = c; bd.add_child( s ); pl.add_child( bd )
static func build( pl: Node3D ):
	if pl.js.name == "varen" and pl.lattice: town( pl ); return
	var st := StaticBody3D.new(); st.collision_layer = 1; st.collision_mask = 0; pl.add_child( st ); pl.set_meta( "floor", st )
	for c in pl.js.col:
		if c.dyn != null and int( c.dyn ) >= 0: continue
		var s := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3( maxf( .01, c.d[ 0 ] ), maxf( .01, c.d[ 1 ] ), maxf( .01, c.d[ 2 ] ) ); s.shape = b; var m: Array = c.m; s.transform = Transform3D( Basis( Vector3( m[ 0 ], m[ 3 ], m[ 6 ] ), Vector3( m[ 1 ], m[ 4 ], m[ 7 ] ), Vector3( m[ 2 ], m[ 5 ], m[ 8 ] ) ), Vector3( m[ 9 ], m[ 10 ], m[ 11 ] ) ); st.add_child( s )
	var by := {}
	for r in pl.rooms:
		for mi in pl.rooms[ r ]:
			var k := kind( mi.get_meta( "mat" ) ); if k == "none": continue
			var par: Node3D = mi.get_parent(); var key := [ par, k, mi.get_meta( "mat" ) if k == "glass" else "" ]; if not by.has( key ): by[ key ] = PackedVector3Array()
			var A: Array = mi.mesh.surface_get_arrays( 0 ); var V: PackedVector3Array = A[ Mesh.ARRAY_VERTEX ]; var F: PackedInt32Array = A[ Mesh.ARRAY_INDEX ]; var lt: Dictionary = pl.lods.get( mi, {} )
			for e in lt: if e < .006 and lt[ e ].size() < F.size(): F = lt[ e ]
			if pl.js.has( "things" ):   # what is loose has a body of its own
				var gone := PackedByteArray(); gone.resize( V.size() ); var any := false   # by corners, not by place in the list: the lighter versions list their triangles in another order
				for q in pl.js.things:
					if q == null: continue
					for r2 in q.parts:
						if int( r2[ 0 ] ) != int( mi.get_meta( "si" ) ): continue
						any = true
						for j in range( int( r2[ 1 ] ), int( r2[ 1 ] ) + int( r2[ 2 ] ) ): gone[ j ] = 1
				if any:
					var F2 := PackedInt32Array()
					for j in range( 0, F.size(), 3 ):
						if gone[ F[ j ] ] + gone[ F[ j + 1 ] ] + gone[ F[ j + 2 ] ] == 0: F2.append( F[ j ] ); F2.append( F[ j + 1 ] ); F2.append( F[ j + 2 ] )
					F = F2
				if F.is_empty(): continue
			var P := PackedVector3Array(); P.resize( F.size() )
			for i in F.size(): P[ i ] = V[ F[ i ] ]
			by[ key ].append_array( P )
	for key in by:
		if by[ key ].is_empty(): continue
		var p: Node3D = key[ 0 ]; var door: bool = p.has_meta( "m" ); var bd: PhysicsBody3D = AnimatableBody3D.new() if door else StaticBody3D.new(); if door: ( bd as AnimatableBody3D ).sync_to_physics = false
		bd.collision_layer = 2; bd.collision_mask = 0; bd.set_meta( "kind", key[ 1 ] ); bd.set_meta( "mat", key[ 2 ] ); if door: bd.set_meta( "door", p )
		var s := CollisionShape3D.new(); var c := ConcavePolygonShape3D.new(); c.backface_collision = true; c.set_faces( by[ key ] ); s.shape = c; bd.add_child( s ); p.add_child( bd )
	for d in pl.doors:
		var m: Dictionary = d.get_meta( "m" ); var sg := 1. if m.mirror else -1.; var bd := AnimatableBody3D.new(); bd.sync_to_physics = false; bd.collision_layer = 1; bd.collision_mask = 0; var s := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3( m.w, m.h, .045 ); s.shape = b; var B := Basis( Vector3.UP, sg * deg_to_rad( m.open ) ); s.transform = Transform3D( B, B * Vector3( -sg * m.w * .5, m.h * .5, 0. ) ); bd.add_child( s ); bd.set_meta( "door", d ); d.add_child( bd )
