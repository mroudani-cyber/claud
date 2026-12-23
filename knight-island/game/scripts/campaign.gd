class_name Campaign extends Story
# "The Ashen": twelve chapters on the island and in the City. What is said stands in pipeline/story_lines.py; this file is where people stand, what they must do and where the camera is.
const HOME := Vector3( 117, 0, -46 ); const CAMP := Vector3( 30, 0, 150 ); const FALLS := Vector3( 74, 0, -112 ); const TEMPLE := Vector3( -78, 0, 60 ); const BEACH := Vector3( 42, 0, 424 ); const JETTY := Vector3( -134, 0, 398 ); const SKIFF := Vector3( 215, 0, -390 )
const HELI := Vector3( -300, 0, -1338 ); const BOWL := Vector3( -22, 0, -1509 ); const CRATER := Vector3( -36, 0, -1822 ); const ACRE := Vector3( -509, 0, -2253 ); const TENTS := Vector3( -57, 0, -2536 ); const POST_E := Vector3( 440, 0, -2300 ); const HAVEN := Vector3( 640, 0, -2440 ); const POST_N := Vector3( 115, 0, -2737 ); const NORTH := Vector3( -254, 0, -3116 ); const LAB := Vector3( -487, 0, -2511 ); const RIVER := Vector3( -639, 0, -1989 ); const POST_S := Vector3( -518, 0, -1787 )
# ---- pictures of people
func head( a: Actor ) -> Vector3: return a.global_position + Vector3( 0, 1.62 if a == pl.k else 1.52, 0 )
func over_( a: Actor, b: Actor, T: float, sd := 1., push := .15 ) -> Array:  # past the shoulder of one at the other
	var d := ( head( b ) - head( a ) ).normalized(); var r := d.cross( Vector3.UP ).normalized() * sd; var c := head( a ) - d * .95 + r * .48 + Vector3( 0, .12, 0 ); return [ T, c, c + d * push, head( b ), head( b ), 38., 35. ]
func round_( a: Actor, T: float, ang: float, dist: float, up := .05, ang2 := INF, dist2 := INF, fov := 36., low := 0. ) -> Array:  # round somebody, by the way he faces
	var f := func( q: float, l: float ) -> Vector3: var y := a.yaw + q; return head( a ) + Vector3( sin( y ), 0, cos( y ) ) * l + Vector3( 0, up, 0 )
	return [ T, f.call( ang, dist ), f.call( ang if ang2 == INF else ang2, dist if dist2 == INF else dist2 ), head( a ) - Vector3( 0, low, 0 ), head( a ) - Vector3( 0, low, 0 ), fov, fov ]
func two( T: float, ang: float, dist: float, up := .1, drift := .25 ) -> Array:  # both of them
	var c := ( head( pl.k ) + head( w ) ) * .5; var d := head( w ) - head( pl.k ); var y := atan2( d.x, d.z ) + PI * .5 + ang; var f := func( q: float ) -> Vector3: return c + Vector3( sin( q ), 0, cos( q ) ) * dist + Vector3( 0, up, 0 )
	return [ T, f.call( y ), f.call( y + drift ), c - Vector3( 0, .18, 0 ), c - Vector3( 0, .12, 0 ), 36., 34. ]
func scene_( T: float, a: Vector3, b: Vector3, la: Vector3, lb: Vector3, f0 := 40., f1 := 40. ) -> Array: return [ T, a, b, la, lb, f0, f1 ]
func meet( at: Vector3, yaw: float, gap := 1.15 ) -> void:  # the two of them, face to face
	var d := Vector3( sin( yaw ), 0, cos( yaw ) ) * gap * .5; pose( pl.k, at - d, at ); pose( w, at + d, at ); face( pl.k, w.global_position ); w.stay = true
func dry( at: Vector3, r0 := 0. ) -> Vector3:  # the nearest level, dry, empty place
	var sp := g.get_world_3d().direct_space_state
	for r in range( int( r0 ), 40 ):
		for i in 12:
			var a := i / 12. * TAU + r; var p := at + Vector3( sin( a ), 0, cos( a ) ) * float( r ); var y := Land.height( p.x, p.z ); if y < Land.water_level( p.x, p.z ) + .25 or Land.normal( p.x, p.z ).y < .9: continue
			if sp.intersect_ray( PhysicsRayQueryParameters3D.create( Vector3( p.x, y + 14., p.z ), Vector3( p.x, y + .3, p.z ), 1 ) ).is_empty(): return Vector3( p.x, y, p.z )
	return at
func dur( ks: Array ) -> float:
	var s := 0.; for k: String in ks: s += L[ k ][ 3 ] + .45 + .0
	return s
func strike( at: Vector3, big := 1. ) -> void:  # a shell from far away
	var p := at_( at, .4 ); n.fx.puff( "burst", p, Vector3.UP, 2.2 * big ); n.fx.puff( "smoke", p + Vector3.UP, Vector3.UP, 5. * big ); n.fx.puff( "dust", p, Vector3.UP, 6. * big ); n.fx.puff( "ember", p + Vector3.UP, Vector3.UP, 2. ); n.fx.light( p + Vector3( 0, 3, 0 ), Color( 1., .62, .30 ), 60. * big, 5., 60. ); Sound.play( "thunder", p, 8., 1.25, 60. ); Sound.play( "ash_slam", p, 8., .7, 40. ); var d := p.distance_to( pl.k.global_position ); n.shake = maxf( n.shake, clampf( 14. / maxf( d, 4. ), .15, 1. ) )
	if d < 7. * big: pl.harm( 30. * ( 1. - d / ( 8. * big ) ) + 6., p - pl.k.global_position ); pl.hv += ( pl.k.global_position - p ).normalized() * 5.
func pack( kinds: Array, at: Vector3, r: float, state := "sleep" ) -> Array:
	var o := []; for k: String in kinds: o.append( foe( k, ring_( at, 0., r ), state ) )
	return o
# ---------------------------------------------------------------- the book
func write() -> void:
	var q := Vector3( 74, 0, -1174 ); var isl := Vector3( 0, 20, 0 ); var town := Vector3( -30, 0, -2100 )
	chapters = [
		{ title = "The Cold House", where = [ "Day 412", "05:50", "The island" ], music = "theme", town = false, beats = [
			{ at = Vector3( 112, 0, -34 ), yaw = 2.4, hour = 6.6, wx = "breezy", run = c1_wake }, { at = Vector3( 112, 0, -34 ), yaw = 2.4, hour = 7.2, wx = "breezy", run = c1_wood }, { at = Vector3( 40, 0, 140 ), yaw = 0., hour = 8., wx = "breezy", run = c1_fire }, { at = Vector3( 60, 0, -60 ), yaw = PI, hour = 9., wx = "cloudy", run = c1_falls }, { at = Vector3( -40, 0, 30 ), yaw = 5., hour = 16., wx = "cloudy", run = c1_temple } ],
			brief = [
				{ say = "a1", eye = [ Vector3( 900, 1500, 900 ), Vector3( 500, 1300, 500 ) ], to = [ town, town ], fov = [ 40., 38. ], marks = [ [ Vector3( 0, 40, -1700 ), "THE CITY", "2.1 million people" ] ] },
				{ say = "a2", eye = [ Vector3( -300, 420, -1000 ), Vector3( -120, 380, -1200 ) ], to = [ Vector3( -20, 60, -1750 ), Vector3( 0, 80, -1850 ) ], ring = Vector3( -36, 0, -1822 ), marks = [ [ Vector3( -36, 0, -1822 ), "DAY 9", "one of eleven", true ] ] },
				{ say = "a3", live = [ Vector3( -38, 4.2, -1800 ), Vector3( -38, 3.4, -1808 ), Vector3( -38, 5., -1850 ), Vector3( -38, 5.5, -1850 ), 52., 46. ], at = Vector3( -36, 0, -1790 ), hour = 16.9 },
				{ say = "a4", eye = [ Vector3( 200, 900, -900 ), Vector3( -100, 1250, -1100 ) ], to = [ town, town ], burn = true, marks = [ [ Vector3( -54, 0, -2540 ), "HALCYON", "first case", true ], [ Vector3( 440, 0, -2300 ), "+6 HOURS", "sector lost", true ], [ Vector3( -255, 0, -3120 ), "+9 HOURS", "sector lost", true ] ] },
				{ say = "a5", eye = [ Vector3( -600, 300, -1700 ), Vector3( -420, 240, -1900 ) ], to = [ Vector3( -50, 40, -2400 ), Vector3( -50, 40, -2500 ) ], ring = Vector3( -54, 0, -2540 ) },
				{ say = "a6", eye = [ Vector3( 700, 700, -1500 ), Vector3( 420, 560, -900 ) ], to = [ Vector3( 74, 0, -1200 ), Vector3( 150, 0, -500 ) ], way = [ Vector3( 74, 5, -1165 ), Vector3( 140, 5, -800 ), Vector3( 215, 5, -420 ) ], marks = [ [ Vector3( 215, 4, -400 ), "THE ISLAND", "nobody's, then ours" ] ] },
				{ say = "a7", eye = [ Vector3( 480, 420, 380 ), Vector3( 230, 110, 90 ) ], to = [ isl, Vector3( 117, 22, -46 ) ], marks = [ [ Vector3( 117, 24, -46 ), "HOME", "two people" ] ] } ] },
		{ title = "What the Tide Brought", where = [ "Day 412", "23:20", "South shore" ], music = "dread", town = false, tint = Vector3( .75, .72, .55 ), beats = [
			{ at = Vector3( 32, 0, 154 ), yaw = 0., hour = 23.3, wx = "rain", run = c2_wake }, { at = Vector3( 40, 0, 380 ), yaw = 0., hour = 23.8, wx = "rain", run = c2_beach }, { at = Vector3( -60, 0, 392 ), yaw = 4.7, hour = .6, wx = "storm", run = c2_jetty }, { at = Vector3( -118, 0, 388 ), yaw = 4., hour = 1.5, wx = "rain", run = c2_radio } ],
			brief = [
				{ say = "c1", eye = [ Vector3( -500, 520, 500 ), Vector3( -120, 480, 640 ) ], to = [ isl, Vector3( 0, 0, 200 ) ], marks = [ [ Vector3( 0, 0, 430 ), "SOUTH SHORE", "900 m of open water" ] ] },
				{ say = "c2", eye = [ Vector3( 300, 200, 760 ), Vector3( 120, 90, 640 ) ], to = [ Vector3( 40, 0, 420 ), Vector3( 30, 0, 420 ) ], ring = Vector3( 42, 0, 470 ), marks = [ [ Vector3( 42, 0, 440 ), "CONTACT", "on foot", true ] ] } ] },
		{ title = "The Crossing", where = [ "Day 413", "05:40", "North shore" ], music = "theme", town = false, beats = [
			{ at = Vector3( 170, 0, -330 ), yaw = 2.6, hour = 5.9, wx = "cloudy", run = c3_shore }, { at = SKIFF, yaw = PI, hour = 6.4, wx = "cloudy", run = c3_row }, { at = q, yaw = PI, hour = 7.4, wx = "cloudy", run = c3_land } ],
			brief = [
				{ say = "d1", eye = [ Vector3( 300, 380, -2000 ), Vector3( 120, 300, -2200 ) ], to = [ Vector3( -54, 10, -2540 ), Vector3( -54, 10, -2540 ) ], marks = [ [ Vector3( -54, 4, -2540 ), "FIELD HOSPITAL", "evacuated day 11" ] ] },
				{ say = "d2", eye = [ Vector3( 500, 520, -1500 ), Vector3( 460, 420, -900 ) ], to = [ Vector3( 74, 0, -1200 ), Vector3( 150, 0, -700 ) ], way = [ Vector3( -54, 5, -2540 ), Vector3( -40, 5, -1826 ), Vector3( 74, 5, -1165 ), Vector3( 215, 5, -420 ) ] },
				{ say = "d3", eye = [ Vector3( 330, 60, -240 ), Vector3( 250, 24, -330 ) ], to = [ Vector3( 74, 60, -1300 ), Vector3( 40, 90, -1400 ) ], fov = [ 46., 34. ] } ] },
		{ title = "Whisper", where = [ "Day 413", "08:05", "The Battery" ], music = "dread", crowd = .55, beats = [
			{ at = q, yaw = PI, hour = 8.1, wx = "cloudy", run = c4_steps }, { at = Vector3( -176, 0, -1282 ), yaw = 4.3, hour = 9., wx = "cloudy", run = c4_heli }, { at = HELI, yaw = 2., hour = 9.6, wx = "cloudy", run = c4_road } ],
			brief = [
				{ say = "f1", eye = [ Vector3( 1500, 700, -1700 ), Vector3( 1150, 520, -1900 ) ], to = [ Vector3( 500, 0, -2300 ), Vector3( 700, 0, -2420 ) ], marks = [ [ Vector3( 779, 60, -2425 ), "EAST BRIDGE", "closed", true ] ] },
				{ say = "f2", eye = [ Vector3( 760, 300, -2000 ), Vector3( 700, 180, -2150 ) ], to = [ Vector3( 640, 0, -2440 ), Vector3( 700, 20, -2440 ) ], ring = Vector3( 640, 0, -2440 ) },
				{ say = "f3", eye = [ Vector3( 0, 2300, -1500 ), Vector3( 0, 1900, -1700 ) ], to = [ town, town ], burn = true, marks = [ [ Vector3( -30, 0, -2100 ), "CLEAN SLATE", "standing order", true ] ] },
				{ t = 5., eye = [ Vector3( 420, 420, -900 ), Vector3( 100, 260, -1020 ) ], to = [ Vector3( 0, 0, -1300 ), Vector3( -60, 0, -1350 ) ], way = [ Vector3( 74, 4, -1172 ), Vector3( -16, 4, -1208 ), Vector3( -96, 4, -1246 ), Vector3( -176, 4, -1282 ), Vector3( -300, 4, -1338 ) ], marks = [ [ Vector3( 74, 4, -1172 ), "FERRY STEPS", "landing" ], [ Vector3( -300, 4, -1338 ), "HELICOPTER", "battery" ] ] } ] },
		{ title = "Broadway", where = [ "Day 413", "11:30", "Lower Broadway" ], music = "dread", crowd = .8, beats = [
			{ at = BOWL, yaw = PI, hour = 11.6, wx = "breezy", run = c5_up }, { at = Vector3( -2, 0, -1651 ), yaw = 3.4, hour = 12.2, wx = "breezy", run = c5_crater }, { at = CRATER, yaw = PI, hour = 13., wx = "cloudy", run = c5_after } ],
			brief = [
				{ say = "g1", eye = [ Vector3( 120, 420, -1250 ), Vector3( 30, 340, -1400 ) ], to = [ Vector3( -30, 0, -1700 ), Vector3( -40, 0, -1850 ) ], way = [ Vector3( -22, 4, -1509 ), Vector3( 26, 4, -1595 ), Vector3( -20, 4, -1709 ), Vector3( -36, 4, -1822 ) ] },
				{ say = "g2", eye = [ Vector3( 120, 160, -1700 ), Vector3( 60, 120, -1740 ) ], to = [ Vector3( -38, 0, -1830 ), Vector3( -38, 0, -1830 ) ], ring = Vector3( -38, 0, -1840 ), marks = [ [ Vector3( -38, 0, -1840 ), "UNATTRIBUTED", "40 m, day 9", true ] ] } ] },
		{ title = "The Quiet Acre", where = [ "Day 413", "15:10", "West side" ], music = "theme", crowd = .7, beats = [
			{ at = Vector3( -37, 0, -1845 ), yaw = PI, hour = 14.4, wx = "rain", run = c6_chase }, { at = Vector3( -500, 0, -2240 ), yaw = PI, hour = 15.4, wx = "rain", run = c6_acre }, { at = ACRE, yaw = 1.6, hour = 16., wx = "rain", run = c6_leave } ],
			brief = [ { say = "h1", eye = [ Vector3( -200, 700, -1800 ), Vector3( -360, 480, -1960 ) ], to = [ Vector3( -500, 0, -2200 ), Vector3( -505, 0, -2250 ) ], way = [ Vector3( -36, 4, -1822 ), Vector3( -189, 4, -1946 ), Vector3( -349, 4, -2057 ), Vector3( -415, 4, -2155 ), Vector3( -509, 4, -2253 ) ], marks = [ [ Vector3( -509, 0, -2253 ), "THE ACRE", "never struck" ] ] } ] },
		{ title = "Three Hundred Beds", where = [ "Day 413", "18:20", "City Hall lawn" ], music = "dread", town = false, beats = [
			{ at = Vector3( -130, 0, -2538 ), yaw = 1.6, hour = 18.2, wx = "cloudy", run = c7_lawn }, { at = Vector3( -62, 0, -2500 ), yaw = PI, hour = 18.9, wx = "cloudy", run = c7_warden }, { at = Vector3( -62, 0, -2500 ), yaw = PI, hour = 19.4, wx = "cloudy", run = c7_dose } ],
			brief = [
				{ say = "i1", eye = [ Vector3( 180, 330, -2280 ), Vector3( 60, 210, -2400 ) ], to = [ Vector3( -54, 0, -2540 ), Vector3( -54, 0, -2540 ) ], marks = [ [ Vector3( -54, 3, -2540 ), "FIELD HOSPITAL", "300 beds" ] ] },
				{ say = "i2", live = [ Vector3( -88, 2.6, -2512 ), Vector3( -80, 2.2, -2518 ), Vector3( -52, 1.6, -2540 ), Vector3( -46, 1.6, -2542 ), 50., 44. ], at = Vector3( -110, 0, -2500 ), hour = 17.2 } ] },
		{ title = "Haven", where = [ "Day 413", "21:40", "Bridge plaza" ], music = "dread", crowd = .9, beats = [
			{ at = Vector3( -46, 0, -2532 ), yaw = 1.6, hour = 20.6, wx = "cloudy", run = c8_east }, { at = Vector3( 441, 0, -2303 ), yaw = 1.8, hour = 21.4, wx = "cloudy", run = c8_plaza }, { at = Vector3( 634, 0, -2432 ), yaw = 2., hour = 22., wx = "cloudy", run = c8_hold }, { at = Vector3( 634, 0, -2432 ), yaw = 2., hour = 22.4, wx = "rain", run = c8_fall } ],
			brief = [
				{ say = "j1", eye = [ Vector3( 300, 500, -2000 ), Vector3( 420, 330, -2200 ) ], to = [ Vector3( 600, 0, -2440 ), Vector3( 640, 0, -2440 ) ], ring = Vector3( 640, 0, -2440 ), marks = [ [ Vector3( 640, 2, -2440 ), "HAVEN", "on the air" ] ] },
				{ say = "j2", eye = [ Vector3( 0, 620, -2000 ), Vector3( 330, 420, -2100 ) ], to = [ Vector3( 200, 0, -2450 ), Vector3( 500, 0, -2400 ) ], way = [ Vector3( -56, 4, -2535 ), Vector3( 144, 4, -2494 ), Vector3( 250, 4, -2332 ), Vector3( 440, 4, -2304 ), Vector3( 604, 4, -2355 ), Vector3( 640, 4, -2439 ) ] } ] },
		{ title = "The Last Voice", where = [ "Day 414", "01:15", "North checkpoint" ], music = "dread", crowd = 1., beats = [
			{ at = Vector3( 130, 0, -2726 ), yaw = 4., hour = 1.2, wx = "rain", run = c9_door }, { at = Vector3( 120, 0, -2790 ), yaw = PI, hour = 1.5, wx = "storm", alone = true, elin = POST_N, run = c9_north }, { at = Vector3( -240, 0, -3090 ), yaw = 3.4, hour = 2.4, wx = "rain", alone = true, elin = POST_N, run = c9_dane } ],
			brief = [
				{ say = "l1", eye = [ Vector3( 0, 2300, -1700 ), Vector3( 0, 1700, -2000 ) ], to = [ town, town ], burn = true, marks = [ [ Vector3( 640, 0, -2440 ), "HAVEN", "silent", true ], [ Vector3( -30, 0, -2100 ), "CLEAN SLATE", "authorised: sunrise", true ] ] },
				{ say = "l2", eye = [ Vector3( 300, 480, -2600 ), Vector3( 60, 360, -2750 ) ], to = [ Vector3( -60, 0, -2950 ), Vector3( -240, 0, -3110 ) ], way = [ Vector3( 115, 4, -2739 ), Vector3( 124, 4, -2844 ), Vector3( 70, 4, -2949 ), Vector3( -24, 4, -3015 ), Vector3( -234, 4, -3027 ), Vector3( -254, 4, -3116 ) ], marks = [ [ Vector3( -254, 4, -3116 ), "DANE", "two rounds and a window" ] ] } ] },
		{ title = "Blood", where = [ "Day 414", "03:30", "West checkpoint" ], music = "dread", crowd = 1., beats = [
			{ at = Vector3( -254, 0, -3100 ), yaw = 0., hour = 3.2, wx = "cloudy", alone = true, elin = LAB, run = c10_west }, { at = Vector3( -482, 0, -2524 ), yaw = 3.9, hour = 4., wx = "cloudy", run = c10_needle }, { at = Vector3( -482, 0, -2524 ), yaw = 0., hour = 4.2, wx = "cloudy", run = c10_hold }, { at = Vector3( -482, 0, -2524 ), yaw = 0., hour = 4.5, wx = "clear", run = c10_clear } ],
			brief = [
				{ say = "m1", live = [ Vector3( -470, 2.2, -2480 ), Vector3( -474, 2.0, -2488 ), Vector3( -489, 1.6, -2512 ), Vector3( -489, 1.6, -2512 ), 46., 40. ], at = Vector3( -440, 0, -2470 ), hour = 3.4 },
				{ say = "m2", eye = [ Vector3( -100, 600, -2700 ), Vector3( -320, 380, -2500 ) ], to = [ Vector3( -400, 0, -2700 ), Vector3( -487, 0, -2511 ) ], way = [ Vector3( -254, 4, -3119 ), Vector3( -268, 4, -2853 ), Vector3( -274, 4, -2719 ), Vector3( -385, 4, -2690 ), Vector3( -467, 4, -2611 ), Vector3( -487, 4, -2511 ) ], marks = [ [ Vector3( -487, 4, -2511 ), "MARROW'S LAB", "one machine, running" ] ] } ] },
		{ title = "Clean Slate", where = [ "Day 414", "05:20", "The river road" ], music = "fight", crowd = 1.2, tint = Vector3( 1., .34, .16 ), beats = [
			{ at = Vector3( -480, 0, -2500 ), yaw = 0., hour = 5.4, wx = "breezy", rate = 24. / 9000., run = c11_run } ],
			brief = [
				{ say = "m12", eye = [ Vector3( -30, 2000, -1300 ), Vector3( -30, 1500, -1500 ) ], to = [ town, town ], burn = true, marks = [ [ Vector3( -30, 0, -2100 ), "CLEAN SLATE", "T minus 15:00", true ] ] },
				{ say = "o1", eye = [ Vector3( -900, 700, -1900 ), Vector3( -500, 520, -1300 ) ], to = [ Vector3( -500, 0, -2200 ), Vector3( -200, 0, -1500 ) ], way = [ Vector3( -487, 4, -2511 ), Vector3( -495, 4, -2191 ), Vector3( -639, 4, -1989 ), Vector3( -518, 4, -1787 ), Vector3( -382, 4, -1636 ), Vector3( -200, 4, -1448 ), Vector3( -66, 4, -1288 ), Vector3( 74, 4, -1172 ) ], marks = [ [ Vector3( 74, 4, -1172 ), "THE BOAT", "1.5 miles" ] ] } ] },
		{ title = "The Long Warm Day", where = [ "Day 520", "17:30", "The island" ], music = "hope", town = false, tint = Vector3( 1., .78, .44 ), beats = [
			{ at = Vector3( 112, 0, -34 ), yaw = 2.4, hour = 16.8, wx = "clear", run = c12_home }, { at = Vector3( 40, 0, 140 ), yaw = 0., hour = 17.6, wx = "clear", run = c12_speech }, { at = Vector3( 40, 0, 330 ), yaw = 0., hour = 18.4, wx = "clear", run = c12_beach } ],
			brief = [
				{ say = "p1", eye = [ Vector3( 480, 420, 380 ), Vector3( 330, 260, 240 ) ], to = [ isl, Vector3( 60, 20, 0 ) ], marks = [ [ Vector3( 117, 24, -46 ), "HOME", "two people, 37.0" ] ] },
				{ say = "p2", eye = [ Vector3( 330, 260, 240 ), Vector3( 200, 90, 40 ) ], to = [ Vector3( 60, 20, 0 ), Vector3( 117, 22, -46 ) ] } ] } ]
# ---------------------------------------------------------------- I
func c1_wake() -> void:
	music( "theme" ); if n.fires.size(): for f: Dictionary in n.fires: f.node.want = 0.
	meet( dry( Vector3( 108, 0, -30 ), 1. ), 2.2, 1.7 ); card( [ "The Cold House", "Day 412. The island, 9 km from anything.", "Tomas and Elin Hale" ] ); var h := pl.k.global_position; await fade( 0., 1.4 )
	film( [ scene_( 6., h + Vector3( -34, 13, 26 ), h + Vector3( -22, 8, 17 ), h + Vector3( 8, 1, -8 ), h + Vector3( 3, 1.4, -3 ), 34., 38. ), two( 5., 0., 3.4 ), over_( pl.k, w, 5. ), over_( w, pl.k, 9., -1. ) ], [ "b1", "b2", "b3" ] ); await done_()
func done_() -> void:  # until the camera has come back to him
	var m := gen; await wait( .1 )
	while pl.film: await _f( m )
	w.stay = false
var cut_ := false
func c1_wood() -> void:
	cut_ = false; var f := func( _p: Vector3 ) -> void: cut_ = true
	if not n.fell.is_connected( f ): n.fell.connect( f )
	aim( "Fell a tree  ( take the axe, and cut from the side it leans )", Vector3( 60, Land.height( 60, 10 ), 10 ), 40. ); var m := gen; if quick: cut_ = true
	while not cut_: await _f( m )
	n.fell.disconnect( f ); obj = {}; await wait( 2.5 ); await line( "b4" )
func c1_fire() -> void:
	var F := {}; for f: Dictionary in n.fires: if f.tended and ( F.is_empty() or f.at.distance_to( CAMP ) < F.at.distance_to( CAMP ) ): F = f
	await go( F.at, 5., "Go to the camp by the lake" ); var m := gen; aim( "Light the fire", F.at ); if quick: F.node.want = 1.
	while F.node.want <= 0.: await _f( m )
	obj = {}; await wait( 2.4 ); await line( "b5", .8 ); await fade( 1., .6 ); meet( dry( F.at, 2. ), 1.2, .95 ); board.dark = 0.; pl.k.set_helm( true )
	film( [ two( 6.5, .2, 3., -.1 ), over_( w, pl.k, 6.5, 1. ), over_( pl.k, w, 6., -1. ), round_( w, 7., 2.4, 1.5 ), two( 9., -.3, 2.6, .2, .5 ), round_( pl.k, 9., .35, 1.3, .02, .1 ) ], [ "b6", "b7", "b8", "b9", "b10", "b11" ] ); await done_(); await line( "b12" )
func c1_falls() -> void:
	var p := dry( FALLS + Vector3( -4, 0, 10 ), 2. ); await go( p, 6., "Bring Elin to the falls", true ); meet( dry( p, 1. ), 0., 1.6 ); face( w, FALLS ); var c := head( w ); var to := ( FALLS - w.global_position ) * Vector3( 1, 0, 1 ); to = to.normalized()
	film( [ scene_( 7., c - to * 5. + Vector3( 2.4, 1.2, 0 ), c - to * 3.4 + Vector3( 1.6, .6, 0 ), c + to * 6. + Vector3( 0, 1, 0 ), c + to * 5., 46., 42. ), round_( w, 8., 2.7, 1.7 ), two( 8., 0., 3., .1 ), over_( w, pl.k, 6. ) , over_( pl.k, w, 7., -1. ) ], [ "b13", "b14", "b15", "b16" ] ); await done_()
func c1_temple() -> void:
	var p := dry( TEMPLE, 0. ); await go( p, 7., "Climb to the old temple", true ); meet( dry( TEMPLE + Vector3( 3, 0, 3 ), 0. ), 2.8, 1.5 ); var c := ( head( w ) + head( pl.k ) ) * .5; var nth := Vector3( .08, 0, -1 )
	film( [ scene_( 9., c - nth * 9. + Vector3( 3, 3.4, 0 ), c - nth * 6. + Vector3( 1.6, 1.5, 0 ), c + nth * 60. + Vector3( 0, 4, 0 ), c + nth * 60. + Vector3( 0, 7, 0 ), 40., 32. ), two( 6., .1, 3.2 ), over_( pl.k, w, 6. ), scene_( 9., c + Vector3( 2, 1, 5 ), c + Vector3( 7, 9, 16 ), c, c + Vector3( 0, 2, -8 ), 42., 48. ) ], [ "b17", "b18", "b19" ] ); await done_(); await fade( 1., 1.6 )
# ---------------------------------------------------------------- II
func c2_wake() -> void:
	for f: Dictionary in n.fires: if f.at.distance_to( CAMP ) < 12.: f.node.want = 1.
	var c := dry( CAMP, 3. ); meet( c, .4, 1.4 ); card( [ "What the Tide Brought", "The same night. 23:20" ] ); film( [ round_( w, 5., 2.2, 2.2, .1 ), two( 4.5, .1, 2.8 ) ], [ "c3" ] ); await done_()
	await go( dry( BEACH + Vector3( 0, 0, -22 ), 0. ), 12., "Go down to the south beach" )
func c2_beach() -> void:
	var c := Vector3( 42, 0, 452 ); var A := []
	for i in 4:
		var z := 420.; while z < 520. and Land.height( 30. + i * 8., z ) > -1.0: z += 1.
		A.append( foe( [ "jacket", "suit", "jacket", "shirt" ][ i ], Vector3( 30. + i * 8., 0, z ), "sleep", PI ) )
	for a: Horde.Ashen in A: a.state = "wander"; a.to = BEACH
	var e := at_( BEACH + Vector3( 4, 0, -14 ), 1.3 ); film( [ scene_( 6., e, e + Vector3( -1, .1, 2 ), at_( c, 1. ), at_( c, 1. ), 34., 28. ), round_( pl.k, 4.5, .5, 1.8 ) ], [ "c4", "c5" ] ); await done_(); for a: Horde.Ashen in A: H.wake( a, false )
	w.stay = true; await kill( A, "Stop them on the beach" ); voices( [ "c6" ] ); await wait( 3. ); await waves( BEACH, [ [ "suit", "jacket", "skirt" ], [ "shirt", "jacket", "suit", "jacket" ] ], "Hold the beach", 18., 34. ); w.stay = false; await line( "c7" )
func c2_jetty() -> void:
	await go( dry( JETTY, 0. ), 16., "Run to the jetty" ); await waves( pl.k.global_position, [ [ "shirt", "shirt", "jacket" ], [ "suit", "skirt", "jacket", "shirt", "suit" ] ], "They are among the boats", 16., 34. )
func c2_radio() -> void:
	var p := dry( JETTY + Vector3( 8, 0, -8 ), 0. ); var b := foe( "jacket", p ); b.hp = 0.; b.die( Vector3( 0, 0, -1 ), 20., false ); b.t = 0.; await use_at( p, "Search him", "Look at the last one", 2.2, 2.2 ); meet( dry( p, 2. ), 1.6, 1.2 ); b.t = 0.
	film( [ two( 6., .2, 3. ), over_( w, pl.k, 8. ), round_( pl.k, 9., .5, 1.5 ), two( 6., -.2, 2.7 ), over_( pl.k, w, 6., -1. ), round_( pl.k, 9., -.4, 1.7, .1, -.1 ), two( 8., 0., 3.4 ), over_( w, pl.k, 9., -1. ), two( 9., .3, 4., .4 ) ], [ "c8", "c9", "c10", "c11", "c12", "c13", "c14", "c15", "c16" ] ); await done_(); await fade( 1., 1.4 )
# ---------------------------------------------------------------- III
func c3_shore() -> void: card( [ "The Crossing", "Day 413. First light", "North shore" ] ); voices( [ "d4" ] ); await go( SKIFF, 7., "Go down to the skiff" )
func c3_row() -> void:
	var m := gen; await wait( .1 ); var b := g.boat; if b.global_position.distance_to( SKIFF ) > 60.: b.berth( Vector4( Boat.HOME.x, Boat.HOME.z, PI, 0 ) )
	aim( "Get in, and row for the City", b.global_position ); if quick: b.global_position = Vector3( 74, 0, -1080 ); pl.place( Vector3( 74, 0, -1174 ), PI )
	while not b.on and pl.k.global_position.z > -1050.: await _f( m )
	music( "theme" ); var q := Boat.quay(); aim( "Row for the City", Vector3( q.x, 0, q.z ) ); var L_ := [ [ -520., [ "d5", "d6" ] ], [ -700., [ "d7", "d8", "d9", "d10" ] ], [ -960., [ "d11" ] ] ]; var z := pl.k.global_position.z
	while pl.k.global_position.z > q.z + 26.:
		z = pl.k.global_position.z; if L_ and z < L_[ 0 ][ 0 ]: voices( L_.pop_front()[ 1 ] )
		await _f( m )
	aim( "Land at the old ferry steps", at_( Vector3( 74, 0, q.z - 9. ) ) ); while b.on or pl.k.global_position.z > q.z + 2.: await _f( m )
	obj = {}
func c3_land() -> void:
	var c := pl.k.global_position; await wait( 1. ); music( "dread" ); film( [ scene_( 8., c + Vector3( 3, 1.2, 7 ), c + Vector3( 1.4, 1., 5 ), c + Vector3( 0, 10, -40 ), c + Vector3( 0, 46, -90 ), 52., 44. ), round_( pl.k, 4., .5, 2. ) ] ); await done_(); await fade( 1., 1.2 )
# ---------------------------------------------------------------- IV
func c4_steps() -> void:
	card( [ "Whisper", "Day 413. 08:05", "The Battery, south end of the City" ] ); voices( [ "f4" ] ); H.town = false; for i in 7: foe( [ "suit", "jacket", "suit" ][ i % 3 ], ring_( Vector3( -92, 0, -1244 ), 5., 30. ) )
	await go( Vector3( -16, 0, -1208 ), 13., "Leave the ferry steps" ); voices( [ "f5" ] ); await go( Vector3( -96, 0, -1246 ), 14., "Go by them. Crouch, and slowly" ); voices( [ "f6" ] ); pack( [ "suit", "suit", "jacket", "shirt", "suit" ], Vector3( -178, 0, -1282 ), 20. ); await go( Vector3( -176, 0, -1282 ), 14., "Go by them. Crouch, and slowly" )
func c4_heli() -> void:
	H.town = false; var h := foe( "skirt", ring_( Vector3( -244, 0, -1312 ), 0., 8. ), "sleep" ); voices( [ "f7" ] ); pack( [ "jacket", "suit", "jacket", "suit" ], Vector3( -250, 0, -1316 ), 20. ); await go( Vector3( -252, 0, -1316 ), 13., "Past the Howler" ); pack( [ "jacket", "shirt" ], HELI, 14. ); await use_at( HELI, "Take the battery", "Find the helicopter in the park", 3., 1.6 )
	meet( dry( HELI, 1. ), 1.9, 1.2 ); film( [ round_( pl.k, 4., .6, 1.8 ), two( 7., .1, 3. ), over_( pl.k, w, 5. ), two( 9., -.3, 3.6, .5 ) ], [ "f8", "f9", "f10", "f11" ] ); await done_(); if is_instance_valid( h ): h.story = false
func c4_road() -> void: H.town = true; await go( Vector3( -226, 0, -1414 ), 14., "East, to Broadway", true ); await go( Vector3( -165, 0, -1508 ), 14., "East, to Broadway", true ); foe( "shirt", ring_( pl.k.global_position, 24., 34. ), "hunt" ); foe( "shirt", ring_( pl.k.global_position, 24., 34. ), "hunt" ); await wait( 1. ); await go( Vector3( -80, 0, -1598 ), 14., "East, to Broadway" ); await go( BOWL, 16., "To the foot of Broadway" )
# ---------------------------------------------------------------- V
func c5_up() -> void:
	card( [ "Broadway", "Day 413. 11:30" ] ); await go( Vector3( 26, 0, -1595 ), 14., "North, up Broadway" ); var A := pack( [ "suit", "jacket", "shirt", "suit", "jacket" ], Vector3( 0, 0, -1655 ), 16., "wander" ); await go( Vector3( 2, 0, -1645 ), 12., "North, up Broadway" ); A = A.filter( func( a: Variant ) -> bool: return is_instance_valid( a ) ); await kill( A, "Clear the road" )
func c5_crater() -> void:
	await go( Vector3( -35, 0, -1770 ), 14., "To the crater", true ); await talk( [ "g3", "g4" ] ); music( "fight" ); w.stay = true
	await waves( pl.k.global_position, [ [ "jacket", "suit", "suit", "jacket" ], [ "shirt", "shirt", "jacket", "skirt", "suit" ] ], "Hold them at the crater", 26., 44., Vector3( -40, 0, -1870 ) ); voices( [ "g5" ] ); await waves( pl.k.global_position, [ [ "shirt", "shirt", "shirt", "suit", "jacket", "suit", "jacket" ] ], "Hold them at the crater", 24., 40. ); await wait( 1. ); await talk( [ "g6", "g7" ] ); w.stay = false
func c5_after() -> void:
	await wait( 1. ); meet( dry( pl.k.global_position, 1. ), .8, 1.3 ); film( [ two( 7., .2, 3. ), over_( w, pl.k, 4. ), round_( w, 5., 2.4, 1.6 ), scene_( 6., head( w ) + Vector3( 3, 2, 3 ), head( w ) + Vector3( 5, 6, 6 ), head( w ), head( w ), 40., 44. ) ], [ "g8", "g9", "g10" ] ); await done_()
# ---------------------------------------------------------------- VI
func c6_chase() -> void:
	card( [ "The Quiet Acre", "Day 413. 14:20. Rain" ] ); await go( Vector3( -189, 0, -1946 ), 14., "West, to the river side" ); pack( [ "suit", "jacket", "shirt", "jacket" ], pl.k.global_position + Vector3( 30, 0, 10 ), 12., "search" ); await go( Vector3( -349, 0, -2057 ), 14., "West, to the river side" )
	var A := pack( [ "shirt", "shirt", "shirt", "suit", "jacket", "suit", "jacket", "skirt" ], ring_( pl.k.global_position, 30., 44. ), 12., "hunt" ); music( "fight" ); await go( Vector3( -470, 0, -2212 ), 14., "Too many. Run for the open ground" ); for a in A: if is_instance_valid( a ) and not a.dead: a.state = "sleep"; a.t = 0.; a.story = true
	H.town = false; music( "theme" )
func c6_acre() -> void:
	H.town = false; music( "theme" ); await go( ACRE, 9., "Between the trees", true ); H.clear(); var L_: Array = []; for i in 9: var a := foe( [ "suit", "jacket", "skirt", "suit", "jacket", "suit", "shirt", "jacket", "suit" ][ i ], ACRE + Vector3( -7. + i * 1.7, 0, -15. ), "sleep", 0. ); a.heat = .1; L_.append( a )
	for a: Horde.Ashen in L_: a.state = "still"
	meet( ACRE, 2.6, 1.5 ); var c := head( w ); var far := at_( ACRE + Vector3( 0, 0, -15 ), 1.4 )
	film( [ two( 5., .2, 3.4 ), scene_( 9., c + Vector3( -2.5, .2, 3 ), c + Vector3( 2., .3, 2.4 ), far, far, 40., 34. ), over_( w, pl.k, 6. ), scene_( 9., far + Vector3( 3.4, .1, 3.2 ), far + Vector3( 1.6, .1, 2.6 ), far, far, 34., 30. ), round_( w, 5., 2.4, 1.6 ), over_( w, pl.k, 5., -1. ), two( 10., 0., 2.7 ), round_( pl.k, 9., .2, 1.4, .02, .5 ), two( 12., -.2, 3.2, .3, .5 ) ], [ "h2", "h3", "h4", "h5", "h6", "h7", "h8", "h9", "h10", "h11" ] ); await done_()
func c6_leave() -> void:
	H.town = true; await go( Vector3( -424, 0, -2339 ), 14., "East, to the hospital on the lawn" ); pack( [ "jacket", "suit", "shirt" ], Vector3( -300, 0, -2420 ), 16. ); await go( Vector3( -275, 0, -2433 ), 14., "East, to the hospital on the lawn" ); pack( [ "suit", "suit", "shirt", "jacket" ], Vector3( -190, 0, -2520 ), 16., "wander" ); await go( Vector3( -143, 0, -2538 ), 14., "East, to the hospital on the lawn" )
# ---------------------------------------------------------------- VII
func c7_lawn() -> void:
	card( [ "Three Hundred Beds", "Day 413. 18:20", "City Hall lawn" ] ); voices( [ "i3" ] ); pack( [ "jacket", "suit", "skirt", "jacket" ], TENTS, 24. ); await go( TENTS + Vector3( -8, 0, 0 ), 12., "Into the hospital", true ); voices( [ "i4" ] ); await wait( 3. )
	await seek( [ dry( TENTS + Vector3( 4, 0, 22 ), 0. ), dry( TENTS + Vector3( 24, 0, -4 ), 0. ), dry( TENTS + Vector3( -14, 0, 14 ), 0. ), dry( TENTS + Vector3( 14, 0, 38 ), 0. ) ], "medbox", "Search", "Find Dr. Marrow's notes", [ "i5", "i6", "i7", "i8" ] )
func c7_warden() -> void:
	var c := dry( TENTS + Vector3( 0, 0, 34 ), 0. ); await wait( .5 ); await line( "i9" ); var b := foe( "brute", dry( TENTS + Vector3( 6, 0, 16 ), 2. ), "sleep", 0. ); b.hp = 620.; b.heat = 1.; b.look(); var e := b.global_position + Vector3( 0, 1.9, 0 ); var f := ( pl.k.global_position - b.global_position ) * Vector3( 1, 0, 1 ); f = f.normalized(); b.yaw = atan2( f.x, f.z ); b.rotation.y = b.yaw; var sd := f.cross( Vector3.UP ); lamp( Vector3( e.x, 3.2, e.z ) + ( f * 3.4 + sd * 1.8 ) * Vector3( 1, 0, 1 ) )
	Sound.play( "ash_roar", e, 6., .8, 40. ); film( [ scene_( 3.4, e + f * 4.6 + Vector3( 0, -.75, 0 ), e + f * 3.2 + Vector3( 0, -.55, 0 ), e - Vector3( 0, .1, 0 ), e + Vector3( 0, .1, 0 ), 44., 36. ), round_( pl.k, 2.4, .3, 1.8 ) ] ); await done_(); voices( [ "i10" ] ); H.wake( b, false ); w.stay = true; w.warp( c ); var A := [ b ]; music( "fight" ); await wait( 12. ); if not b.dead: A.append_array( pack( [ "jacket", "shirt" ], ring_( pl.k.global_position, 26., 38. ), 6., "hunt" ) )
	await kill( A, "Bring down the Warden" ); w.stay = false
func c7_dose() -> void:
	await wait( 1.2 ); await use_at( dry( TENTS + Vector3( -6, 0, 6 ), 0. ), "Take the doses", "The Warden's tent", 2.4, 1.4 ); meet( dry( TENTS + Vector3( -2, 0, 24 ), 1. ), 2., 1.35 ); film( [ two( 5., .1, 2.8 ), over_( pl.k, w, 6. ), round_( pl.k, 4., .3, 1.5 ) ], [ "i11" ] ); await done_(); await fade( 1., 1.4 )
# ---------------------------------------------------------------- VIII
func c8_east() -> void:
	card( [ "Haven", "Day 413. 20:40" ] ); await go( Vector3( 46, 0, -2536 ), 14., "Follow the voice, east" ); pack( [ "jacket", "suit", "jacket" ], Vector3( 120, 0, -2500 ), 14. ); await go( Vector3( 150, 0, -2490 ), 14., "Follow the voice, east" ); pack( [ "shirt", "shirt", "suit" ], Vector3( 185, 0, -2400 ), 14., "wander" ); await go( Vector3( 175, 0, -2408 ), 14., "Follow the voice, east" ); await go( Vector3( 250, 0, -2332 ), 14., "Follow the voice, east" )
	var A := pack( [ "skirt", "jacket", "suit", "jacket", "suit" ], Vector3( 330, 0, -2290 ), 18. ); A[ 0 ].state = "wander"; await go( Vector3( 340, 0, -2288 ), 14., "Follow the voice, east" ); await go( POST_E, 14., "Through the checkpoint" )
func c8_plaza() -> void:
	voices( [ "j3" ] ); await go( Vector3( 563, 0, -2351 ), 14., "The light at the bridge" ); await go( Vector3( 628, 0, -2420 ), 13., "The light at the bridge", true ); H.town = false; H.clear(); var c := dry( HAVEN, 0. ); prop( "tent", c + Vector3( 4, 0, -4 ), .5 ); prop( "generator", c + Vector3( -2.6, 0, -4 ), 1. ); prop( "floods", c + Vector3( 2, 0, 3.4 ), 3.6 ); prop( "desk", c + Vector3( 0, 0, -2.4 ), 0. ); lamp( c + Vector3( 2, 3.6, 3 ) ); voices( [ "j4" ] ); await use_at( c + Vector3( 0, 0, -1 ), "Look inside", "Go in", 2.6, .8 )
	meet( dry( c + Vector3( 0, 0, 2 ), 0. ), 1.6, 1.6 ); film( [ scene_( 7., c + Vector3( 3, 2., 6 ), c + Vector3( 1, 1.6, 3.4 ), c + Vector3( 0, 1, -2.4 ), c + Vector3( 0, 1, -2.4 ), 42., 34. ), round_( pl.k, 4., .3, 1.5 ), over_( w, pl.k, 4. ), two( 9., .1, 3. ), round_( pl.k, 5., -.4, 1.3 ), two( 12., -.3, 3.8, .3, .6 ), over_( pl.k, w, 6. ), two( 9., .2, 3. ) ], [ "j5", "j6", "j7", "j8", "j9", "j10", "j11", "j12" ] ); await done_()
func c8_hold() -> void:
	H.town = false; w.stay = true; if things_.is_empty(): var c := dry( HAVEN, 0. ); prop( "tent", c + Vector3( 4, 0, -4 ), .5 ); prop( "floods", c + Vector3( 2, 0, 3.4 ), 3.6 ); prop( "desk", c + Vector3( 0, 0, -2.4 ), 0. ); lamp( c + Vector3( 2, 3.6, 3 ) )
	music( "fight" ); await hold( HAVEN, 24., 180., "Keep them off the plaza", [ "jacket", "suit", "shirt", "jacket", "skirt", "suit" ], 9, func() -> void: foe( "brute", ring_( HAVEN, 30., 46. ), "hunt" ) ); for a in H.L: if not a.dead: a.state = "wander"; a.to = HAVEN + ( a.global_position - HAVEN ) * 3.
	await line( "j13" )
func c8_fall() -> void:
	H.clear(); music( "theme" ); await wait( .6 ); meet( dry( HAVEN + Vector3( 0, 0, 3 ), 0. ), 1.2, 1. ); w.act( "sit", 1., true, .4, .4 ); film( [ over_( pl.k, w, 7., 1. ), two( 5., .1, 2.6 ), scene_( 6., head( pl.k ) + Vector3( 2, 1, 3 ), head( pl.k ) + Vector3( 5, 8, 9 ), head( pl.k ), head( pl.k ), 38., 44. ) ], [ "j14", "j15" ] ); await done_(); await fade( 1., 1.6 )
func lamp( at: Vector3 ) -> void: var l := OmniLight3D.new(); l.light_color = Color( 1., .86, .62 ); l.light_energy = 6.; l.omni_range = 22.; l.shadow_enabled = Settings.q.tier > 1; add_child( l ); l.global_position = Vector3( at.x, Land.height( at.x, at.z ) + at.y, at.z ); things_.append( l )
# ---------------------------------------------------------------- IX
func c9_door() -> void:
	card( [ "The Last Voice", "Day 414. 01:15. Rain", "North checkpoint" ] ); await go( POST_N, 9., "Bring Elin to the checkpoint", true ); meet( dry( POST_N, 0. ), 2.6, 1.1 ); film( [ two( 6., .1, 3. ), over_( pl.k, w, 6. ), over_( w, pl.k, 6., -1. ) ], [ "l3", "l4" ] ); await done_(); w.stay = true
func c9_north() -> void:
	w.visible = false; w.stay = true; await go( Vector3( 120, 0, -2844 ), 14., "Find Dane, to the north" ); voices( [ "l5", "l6", "l7", "l8" ] ); pack( [ "shirt", "shirt", "jacket", "suit" ], Vector3( 80, 0, -2935 ), 16., "wander" ); await go( Vector3( 70, 0, -2949 ), 14., "Find Dane, to the north" ); pack( [ "jacket", "suit", "suit", "jacket", "skirt" ], Vector3( -10, 0, -3012 ), 18. ); await go( Vector3( -24, 0, -3015 ), 14., "Find Dane, to the north" )
	pack( [ "shirt", "shirt", "shirt" ], ring_( Vector3( -90, 0, -3030 ), 0., 20. ), 10., "hunt" ); await go( Vector3( -129, 0, -3032 ), 14., "Find Dane, to the north" ); await waves( pl.k.global_position, [ [ "suit", "jacket", "shirt", "suit", "jacket" ] ], "They have found you", 24., 40. ); await go( Vector3( -234, 0, -3034 ), 14., "Find Dane, to the north" )
func c9_dane() -> void:
	w.visible = false; w.stay = true; H.town = false; var c := dry( NORTH, 0. ); await waves( c, [ [ "jacket", "suit", "shirt", "jacket", "suit", "shirt" ], [ "brute", "jacket", "suit" ] ], "Get them away from his door", 10., 26. ); var d := foe( "jacket", c + Vector3( 0, 0, -1 ), "still", 0. ); d.heat = .5; d.play( "crouch", .1 ); d.tag = "dane"; music( "theme" ); await go( c, 3.4, "Go in to him" ); lamp( Vector3( c.x + 2.2, 2.3, c.z + 1.4 ) )
	pose( pl.k, c + Vector3( 0, 0, 1.2 ), d.global_position ); var hd := d.global_position + Vector3( 0, 1.0, 0 ); film( [ scene_( 9., hd + Vector3( 1.9, .5, 2.4 ), hd + Vector3( 1.2, .3, 1.8 ), hd, hd, 40., 34. ), scene_( 9., hd + Vector3( -.7, .9, -1.2 ), hd + Vector3( -.5, .8, -1. ), head( pl.k ), head( pl.k ), 38., 34. ), scene_( 10., hd + Vector3( 2.4, .3, .4 ), hd + Vector3( 2., .2, .9 ), hd + Vector3( 0, .1, .6 ), hd + Vector3( 0, .1, .6 ), 42., 36. ), scene_( 5., hd + Vector3( .9, .4, 1.3 ), hd + Vector3( .7, .3, 1.1 ), hd, hd, 34., 30. ), scene_( 8., hd + Vector3( 3, 2, 4 ), hd + Vector3( 5, 9, 8 ), hd, hd, 40., 46. ) ], [ "l9", "l10", "l11", "l12", "l13" ] ); await done_(); d.cold = 1.; d.heat = 0.; d.look(); await fade( 1., 2. )
# ---------------------------------------------------------------- X
func c10_west() -> void:
	card( [ "Blood", "Day 414. 03:10" ] ); w.visible = false; w.stay = true; await go( Vector3( -256, 0, -2987 ), 14., "To the lab, by the west checkpoint" ); pack( [ "jacket", "suit", "shirt", "suit", "skirt" ], Vector3( -266, 0, -2870 ), 16. ); await go( Vector3( -268, 0, -2853 ), 14., "To the lab, by the west checkpoint" ); await go( Vector3( -274, 0, -2719 ), 14., "To the lab, by the west checkpoint" ); pack( [ "shirt", "shirt", "jacket", "jacket", "suit", "suit" ], Vector3( -385, 0, -2690 ), 20., "wander" ); await go( Vector3( -385, 0, -2690 ), 14., "To the lab, by the west checkpoint" ); await go( Vector3( -467, 0, -2611 ), 14., "To the lab, by the west checkpoint" ); w.warp( dry( LAB, 1. ) ); w.visible = true; await go( LAB, 9., "Elin is at the rocket truck" ); w.stay = false
func c10_needle() -> void:
	w.visible = true; H.town = false; H.clear(); var c := dry( LAB, 0. ); prop( "desk", c + Vector3( 2.4, 0, 0 ), 1.5 ); prop( "generator", c + Vector3( 3.4, 0, 2.6 ), .4 ); lamp( c + Vector3( 1.4, 2.6, 0 ) ); meet( c, 2.2, 1.1 ); music( "theme" )
	film( [ two( 6., .1, 2.9 ), round_( pl.k, 4., .3, 1.4 ), over_( pl.k, w, 9. ), two( 9., -.2, 2.6 ), over_( w, pl.k, 7., -1. ), round_( pl.k, 4., -.3, 1.6 ) ], [ "m3", "m4", "m5", "m6", "m7", "m8" ] ); await done_()
func c10_hold() -> void:
	w.stay = true; H.town = false; music( "fight" ); await hold( LAB, 22., 240., "Four minutes. Nobody touches the machine", [ "jacket", "suit", "shirt", "suit", "jacket", "shirt", "skirt" ], 10, func() -> void: voices( [ "m9" ] ); foe( "brute", ring_( LAB, 30., 46. ), "hunt" ); foe( "brute", ring_( LAB, 30., 46. ), "hunt" ) )
	await kill( H.L.filter( func( a: Horde.Ashen ) -> bool: return a.kind == "brute" and not a.dead ), "Finish them" )
func c10_clear() -> void:
	H.clear(); music( "hope" ); await wait( .8 ); meet( dry( LAB, 0. ), 2.2, .9 ); film( [ two( 7., .1, 2.6 ), over_( pl.k, w, 6. ), scene_( 9., head( w ) + Vector3( 2, .4, 2.4 ), head( w ) + Vector3( 3, 3, 5 ), head( w ), head( w ) + Vector3( 0, .6, 0 ), 36., 44. ) ], [ "m10", "m11" ] ); await done_(); await fade( 1., 1.6 )
# ---------------------------------------------------------------- XI
func c11_run() -> void:
	var m := gen; card( [ "Clean Slate", "Day 414. 05:20", "Get to the boat" ] ); music( "fight" ); g.boat.berth( Vector4( Boat.quay().x, Boat.quay().z, PI * .5, 0 ) ); voices( [ "o2", "o3" ] ); w.stay = false; H.crowd = 1.3
	var W := [ Vector3( -442, 0, -2405 ), Vector3( -495, 0, -2298 ), Vector3( -495, 0, -2191 ), Vector3( -495, 0, -2084 ), Vector3( -551, 0, -1977 ), Vector3( -613, 0, -1943 ), Vector3( -582, 0, -1851 ), Vector3( -518, 0, -1787 ), Vector3( -418, 0, -1700 ), Vector3( -382, 0, -1636 ), Vector3( -306, 0, -1604 ), Vector3( -232, 0, -1488 ), Vector3( -160, 0, -1408 ), Vector3( -66, 0, -1288 ), Vector3( 14, 0, -1228 ), Vector3( 74, 0, -1174 ) ]; var T := 780.; var i := 0; var hit := 6.; var told := false; if quick: i = W.size() - 1; pl.place( W[ i ], 0. )
	while i < W.size():
		var p: Vector3 = at_( W[ i ] ); if obj.is_empty() or obj.at != p: aim( "Get to the boat", p, 16. )
		await _f( m ); var dt := get_process_delta_time(); T -= dt; clock = T; hit -= dt; if hit < 0.:
			hit = randf_range( 3.5, 9. ) * lerpf( .5, 1., T / 780. ); var v := pl.hv.normalized() if pl.hv.length() > 1. else pl.fwd(); var q := pl.k.global_position + v * randf_range( 14., 40. ) + Vector3( randf_range( -16, 16 ), 0, randf_range( -16, 16 ) ); strike( q, randf_range( .8, 1.5 ) ); if not told: told = true; get_tree().create_timer( 1.5 ).timeout.connect( func() -> void: if gen == m: voices( [ "o4" ] ) )
		for j in range( W.size() - 1, i - 1, -1 ): if Vector2( pl.k.global_position.x - W[ j ].x, pl.k.global_position.z - W[ j ].z ).length() < 16.: i = j + 1; break
		if T <= 0.: strike( pl.k.global_position, 3. ); pl.k.health = 0.; pl.harm( 100., Vector3.ZERO ); await wait( 9. )
	clock = -1.; obj = {}; H.town = false; H.clear(); voices( [ "o5" ] ); await fade( 1., .8 ); var b := g.boat; var q := Boat.quay(); pl.place( Vector3( q.x, 0, q.z ), 0. ); b.berth( Vector4( 110., -820., 0., 0 ) ); b.board(); b.mate = true; b.hop.clear(); b.yaw = 0.; w.visible = true; g.skies.hour = 6.2; for u in 6: await _f( m )
	music( "theme" ); var c := b.global_position; board.dark = 0.; film( [ scene_( 7., c + Vector3( 5, 2.2, 5 ), c + Vector3( 6, 2., 7 ), c + Vector3( -20, 34, -400 ), c + Vector3( -30, 44, -400 ), 44., 40. ), scene_( 9., c + Vector3( 2.6, 1.6, 3.2 ), c + Vector3( 2.2, 1.4, 2.6 ), c + Vector3( 0, 1.1, 0 ), c + Vector3( 0, 1.1, 0 ), 40., 36. ), scene_( 9., c + Vector3( 1, 3, 9 ), c + Vector3( 1, 26, 30 ), c + Vector3( -40, 60, -500 ), c + Vector3( -40, 30, -500 ), 38., 46. ) ], [ "o6", "o7" ] )
	for s in 15: await wait( 1.2 ); n.fx.light( Vector3( randf_range( -300, 300 ), 40, -1300 - randf() * 300. ), Color( 1., .6, .3 ), 400., 3., 500. ); Sound.play( "thunder", pl.cam.global_position + Vector3( 0, 0, -60 ), -2., .8, 80. ); n.shake = .25
	await done_(); await fade( 1., 1.8 ); if b.on: b.drop()
# ---------------------------------------------------------------- XII
func c12_home() -> void:
	music( "hope" ); H.town = false; for f: Dictionary in n.fires: f.node.want = 0.
	meet( dry( Vector3( 108, 0, -30 ), 1. ), 2.2, 1.5 ); card( [ "The Long Warm Day", "Day 520. The island" ] ); var h := pl.k.global_position; film( [ scene_( 7., h + Vector3( -30, 10, 24 ), h + Vector3( -16, 6, 13 ), h + Vector3( 8, 1, -8 ), h, 36., 38. ), over_( pl.k, w, 4. ), two( 6., .1, 3. ), over_( pl.k, w, 8., -1. ) ], [ "p3", "p4", "p5" ] ); await done_(); await c1_wood_()
	var F := {}; for f: Dictionary in n.fires: if f.tended and ( F.is_empty() or f.at.distance_to( CAMP ) < F.at.distance_to( CAMP ) ): F = f
	var m := gen; aim( "Light the fire by the lake", F.at ); if quick: F.node.want = 1.
	while F.node.want <= 0.: await _f( m )
	obj = {}
func c1_wood_() -> void:
	cut_ = quick; var f := func( _p: Vector3 ) -> void: cut_ = true
	n.fell.connect( f ); aim( "One more tree", Vector3( 60, Land.height( 60, 10 ), 10 ), 40. ); var m := gen
	while not cut_: await _f( m )
	n.fell.disconnect( f ); obj = {}; await wait( 2. )
func c12_speech() -> void:
	await go( dry( TEMPLE, 0. ), 7., "Up to the temple, to the radio", true ); pl.k.set_helm( false ); var c := dry( TEMPLE + Vector3( 3, 0, 3 ), 0. ); prop( "tv", c + Vector3( 0, .7, -1.1 ), 0. ); prop( "crate", c + Vector3( 0, 0, -1.1 ), 0. ); meet( c, 2.8, 1.6 ); face( pl.k, c + Vector3( 0, 0, -3 ) )
	film( [ scene_( 9., c + Vector3( -4, 1.8, -4 ), c + Vector3( -2.4, 1.6, -2.6 ), head( pl.k ), head( pl.k ), 36., 32. ), round_( pl.k, 9., .5, 1.4, .0, .3 ), two( 9., .2, 3., .2 ), scene_( 12., c + Vector3( 3, 2, 6 ), c + Vector3( 9, 12, 18 ), c, c + Vector3( 0, 0, -20 ), 40., 50. ) ], [ "p6", "p7" ] ); await done_(); await wait( 1.2 ); await line( "p8" ); await line( "p9" ); await fade( 1., 1. )
func c12_beach() -> void:
	board.dark = 0.; var z := 420.; while z < 520. and Land.height( 42., z ) > -.8: z += 1.
	var a := foe( "jacket", Vector3( 42, 0, z ), "still", PI ); a.hp = 1e6; a.heat = .25; a.state = "come"; a.to = BEACH; a.tag = "cole"; await go( BEACH + Vector3( 0, 0, -10 ), 9., "Go down to the beach" ); await line( "p10" ); var m := gen; aim( "Take his arm, and walk him into the cold water  ( or lift the sword )", a.global_position ); want = { at = a.global_position, text = "Take his arm", r = 2.4 }; used_ = quick
	while not used_: want.at = a.global_position; obj.at = a.global_position; await _f( m ); if a.hp < 1e6 - 10.: a.hp = 1e6; hud_say( "Elin: Tomas. Look at him first." )
	want = {}; obj = {}; a.state = "still"; await fade( 1., .8 ); var c := dry( BEACH, 0. ); a.global_position = at_( c + Vector3( 0, 0, .9 ) ); a.yaw = PI; a.rotation.y = PI; a.play( "crouch", 0. ); a.heat = 0.; a.look(); pose( pl.k, c + Vector3( -1.2, 0, -.1 ), a.global_position ); pose( w, c + Vector3( 1.5, 0, .45 ), a.global_position ); w.stay = true; pl.k.set_helm( false ); board.dark = 0.; var hd := a.global_position + Vector3( 0, .8, 0 )
	film( [ scene_( 7., hd + Vector3( .5, .6, -4. ), hd + Vector3( .3, .45, -3.3 ), hd + Vector3( 0, .15, 0 ), hd + Vector3( 0, .1, 0 ), 40., 36. ), scene_( 7., hd + Vector3( .4, .6, 1.9 ), hd + Vector3( -.4, .6, 1.7 ), head( pl.k ), head( pl.k ), 40., 36. ), scene_( 7., hd + Vector3( .1, .15, -2.7 ), hd + Vector3( .05, .1, -2.2 ), hd, hd, 34., 30. ), scene_( 16., hd + Vector3( .6, 1.2, -5 ), hd + Vector3( 16, 22, -40 ), hd, hd + Vector3( 0, 0, 20 ), 40., 52. ) ], [ "p11", "p12", "p13", "p14" ] ); await done_(); await fade( 1., 3. ); await wait( 2. )
func hud_say( t: String ) -> void: sub_ = [ "", t, "e" ]; sub_t = 3.
