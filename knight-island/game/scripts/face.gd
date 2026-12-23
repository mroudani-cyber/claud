class_name Face extends RefCounted
# A face at work: twenty muscles, eyes that lead the head, lids that ride on them, pupils, blood in the skin, tears. The moves are built into the heads by pipeline/heads.py, the lips of a line come
# from pipeline/story_lips.py (30 times a second open, round, wide, press), what is felt during it from story/feel.json: "worry .4 tears" is worry first and tears from four tenths of the line on.
const SHAPES := [ "open", "round", "wide", "press", "smile_l", "smile_r", "blink_l", "blink_r", "inner", "down", "up_l", "up_r", "widen", "squint", "sad", "upper", "grim", "part", "flare", "neck" ]
enum { OPEN, ROUND, WIDE, PRESS, SMILE_L, SMILE_R, BLINK_L, BLINK_R, INNER, DOWN, UP_L, UP_R, WIDEN, SQUINT, SAD, UPPER, GRIM, PART, FLARE, NECK }
# pupil: wider or narrower; blood: red in the face; pale; tear: water on the eye; lid: how far the upper lid hangs; beat: seconds between blinks; away: how much the eyes leave the other one
const FEEL := {
	calm = {}, tired = { inner = .18, sad = .14, lid = .24, squint = .08, beat = 2.4, away = .5 }, grim = { down = .42, press = .16, squint = .26, grim = .10, sad = .12, beat = 5., away = .4 },
	dread = { inner = .50, down = .22, squint = .10, sad = .26, part = .10, neck = .10, pale = .4, pupil = .3, beat = 6., away = .8 }, warm = { smile_l = .40, smile_r = .34, squint = .32, inner = .10, blood = .25, pupil = .2, beat = 3.4 },
	laugh = { smile_l = .80, smile_r = .74, squint = .46, up_l = .12, up_r = .12, upper = .10, blood = .4, beat = 2.6 }, tease = { smile_l = .46, smile_r = .12, up_r = .42, squint = .22, beat = 3.6 }, dry = { smile_l = .10, smile_r = .26, up_l = .22, squint = .14, beat = 4.4 },
	worry = { inner = .62, down = .20, squint = .14, sad = .18, part = .08, beat = 2.2 }, fear = { inner = .66, up_l = .34, up_r = .34, widen = .62, part = .30, grim = .16, neck = .34, flare = .2, pale = .7, pupil = .6, beat = 5. },
	sorrow = { inner = .90, sad = .62, squint = .12, press = .12, lid = .12, tear = .5, blood = .2, beat = 2.8, away = .5 }, tears = { inner = .92, sad = .70, squint = .40, grim = .20, press = .18, lid = .12, tear = 1., blood = .6, beat = 1.7, away = .3 },
	pain = { down = .55, inner = .35, squint = .82, upper = .34, grim = .55, neck = .40, flare = .3, blood = .5, lid = .3, beat = 3. }, anger = { down = .90, squint = .42, upper = .10, press = .30, sad = .30, flare = .50, neck = .20, widen = .15, blood = .6, pupil = -.3, beat = 6. },
	shout = { down = .55, up_l = .15, up_r = .15, widen = .35, upper = .26, flare = .4, neck = .55, part = .2, blood = .7, beat = 6. }, firm = { down = .38, squint = .28, press = .22, flare = .14, beat = 6. }, doubt = { down = .26, up_l = .52, squint = .30, sad = .10, press = .10, beat = 3. },
	shock = { up_l = .72, up_r = .72, inner = .30, widen = .85, part = .42, pale = .5, pupil = .5, beat = 7. }, relief = { inner = .42, smile_l = .34, smile_r = .30, squint = .30, part = .16, lid = .14, tear = .35, blood = .2, beat = 2.2 }, tender = { inner = .34, smile_l = .24, smile_r = .20, squint = .24, lid = .08, pupil = .3, tear = .2, blood = .2, beat = 3. },
	plead = { inner = .88, up_l = .12, up_r = .12, sad = .24, widen = .16, part = .16, tear = .6, pupil = .3, beat = 3. }, think = { down = .22, up_r = .16, squint = .20, press = .12, beat = 3.4, away = 1. }, awe = { up_l = .40, up_r = .40, inner = .26, widen = .36, part = .26, smile_l = .10, smile_r = .08, pupil = .5, beat = 5., away = .3 },
	cold = { inner = .22, squint = .42, grim = .22, press = .22, neck = .18, pale = .6, beat = 2.4 }, smile = { smile_l = .42, smile_r = .38, squint = .32 }, frown = { down = .5, squint = .28, press = .12 }
}
var M: Array = []; var eyes: Array[ MeshInstance3D ] = []; var skin: Array[ MeshInstance3D ] = []; var v := PackedFloat32Array(); var to := PackedFloat32Array(); var was := PackedFloat32Array(); var track := ""; var t := 0.; var T := 1.; var mood := ""; var plan: Array = []; var blink := 2.; var bt := -1.; var blen := .10; var chat := 0.; var ph := 0.; var twice := false; var who: Actor
var gz := Vector2.ZERO; var gv := Vector2.ZERO; var hop := Vector2.ZERO; var hop_t := 0.; var off := Vector2.ZERO; var off_t := 1.; var pupil := 0.; var blood := 0.; var pale := 0.; var tear := 0.; var lid := 0.; var hit := 0.; var hit_v := 0.; var last_o := 0.; var side := 1.; var strain := 0.; var hurt := 0.; var sent := Vector4( 9, 9, 9, 9 ); var sent_s := Vector4( 9, 9, 9, 9 ); var at := Vector3.INF
func _init( a: Actor ) -> void:
	who = a; v.resize( 20 ); to.resize( 20 ); was.resize( 20 ); was.fill( -1. ); side = 1. if a.who == "wife" else -1.
	for m: MeshInstance3D in a.model.find_children( "*", "MeshInstance3D", true, false ):
		var nm := String( m.name ); if nm.begins_with( "eye" ): eyes.append( m )
		if nm.begins_with( "head" ): skin.append( m )
		if m.mesh and m.mesh.get_blend_shape_count() > 0:
			var ix := []; for s: String in SHAPES: ix.append( m.find_blend_shape_by_name( s ) )
			M.append( [ m, ix ] )
func say( tr: String, md := "", feel := "" ) -> void:
	track = tr; t = 0.; T = maxf( tr.length() / 120., .3 ); mood = md; plan = []; if feel != "": _plan( feel )
func feel( f: String ) -> void: mood = f; plan = []  # until something else is felt
func _plan( f: String ) -> void:
	var from := 0.
	for w in f.split( " ", false ):
		if w.is_valid_float(): from = w.to_float()
		else: plan.append( [ from, w ] )
	mood = plan[ 0 ][ 1 ] if plan else ""
func hush() -> void: track = ""; chat = 0.
func tick( dt: float, cam: Vector3 ) -> void:
	if M.is_empty(): return
	t += dt; if cam.distance_squared_to( who.global_position ) > 400.: return
	to.fill( 0. ); var f := t * 30.; var i := int( f ) * 4; var lo := 0.; var lr := 0.; var lw := 0.; var lp := 0.
	if track != "" and i + 8 <= track.length():
		var u := f - floorf( f ); lo = lerpf( _n( track.unicode_at( i ) ), _n( track.unicode_at( i + 4 ) ), u ); lr = lerpf( _n( track.unicode_at( i + 1 ) ), _n( track.unicode_at( i + 5 ) ), u ); lw = lerpf( _n( track.unicode_at( i + 2 ) ), _n( track.unicode_at( i + 6 ) ), u ); lp = lerpf( _n( track.unicode_at( i + 3 ) ), _n( track.unicode_at( i + 7 ) ), u )
		for p: Array in plan: if t >= p[ 0 ] * T - .18: mood = p[ 1 ]  # the face changes a little before the words do
	elif track != "": track = ""
	if chat > 0.: chat -= dt; ph += dt * 11.; lo = clampf( sin( ph ) * .4 + sin( ph * .63 + 1. ) * .35 + .3, 0., 1. ) * minf( chat * 4., 1. ); lr = clampf( sin( ph * .41 ), 0., 1. ) * .5; lw = clampf( -sin( ph * .37 ), 0., 1. ) * .4
	var talk := track != "" or chat > 0.; var F: Dictionary = FEEL.get( mood if hurt < .5 else "pain", FEEL.calm ); var k := 1. if talk or mood in [ "", "calm" ] else .72
	# what is felt: never quite still, never quite the same on both sides
	for n: String in F:
		var q := SHAPES.find( n ); if q >= 0: to[ q ] = F[ n ] * k * ( 1. + .14 * sin( t * ( 1.1 + q * .13 ) + q * 1.7 ) + .07 * sin( t * 2.9 + q ) )
	to[ SMILE_L ] *= 1. + .12 * side; to[ SMILE_R ] *= 1. - .12 * side; to[ UP_L ] *= 1. - .1 * side; to[ UP_R ] *= 1. + .1 * side
	# the voice: a stressed word lifts or knits the brows, tightens the lids, shows in the throat
	var rise := maxf( lo - last_o, 0. ) / maxf( dt, .004 ); last_o = lerpf( last_o, lo, 1. - exp( -9. * dt ) ); hit_v += ( ( clampf( rise * .085, 0., 1. ) if lo > .45 else 0. ) * 150. - hit * 120. - hit_v * 17. ) * minf( dt, .03 ); hit = clampf( hit + hit_v * minf( dt, .03 ), 0., 1. )
	if to[ DOWN ] > .3: to[ DOWN ] += hit * .28; to[ SQUINT ] += hit * .16
	else: to[ UP_L ] += hit * ( .30 + .06 * side ); to[ UP_R ] += hit * ( .30 - .06 * side ); to[ INNER ] += hit * .14
	to[ FLARE ] += hit * .18; to[ NECK ] += lo * lo * .16 + hit * .10
	# the lips: the feeling gives way where a sound needs the mouth
	var busy := clampf( maxf( lr, lp ), 0., 1. ); for q: int in [ SMILE_L, SMILE_R, GRIM, SAD, PRESS ]: to[ q ] *= 1. - busy * .55
	to[ OPEN ] += lo * .62; to[ ROUND ] += lr * .82; to[ WIDE ] += lw * .62 * ( 1. - to[ SMILE_L ] * .5 ); to[ PRESS ] = maxf( to[ PRESS ] * ( 1. - lo ), lp * .95 ); to[ PART ] = maxf( to[ PART ], .16 if talk and lp < .3 else 0. ) * ( 1. - lp ); to[ UPPER ] += lw * lo * .22; to[ SMILE_L ] += lw * lo * .06; to[ SMILE_R ] += lw * lo * .06
	# breath through the mouth after work, teeth set under a blow or a load
	var puff := clampf( who.rig.effort if who.rig else 0., 0., 1. ); if not talk and puff > .35: var b := .5 + .5 * sin( who.rig.breath ) if who.rig else .5; to[ OPEN ] += ( puff - .35 ) * .30 * b; to[ PART ] = maxf( to[ PART ], ( puff - .35 ) * .7 ); to[ FLARE ] += puff * .3 * b
	hurt = maxf( hurt - dt * 1.4, 0. ); strain = maxf( strain - dt * 2., 0. ); to[ GRIM ] += strain * .5; to[ DOWN ] += strain * .4; to[ SQUINT ] += strain * .4
	# eyes
	_eyes( dt, F, talk ); lid = lerpf( lid, F.get( "lid", 0. ), 1. - exp( -3. * dt ) ); var hang := clampf( lid + maxf( -gz.y, 0. ) * 1.15 - maxf( gz.y, 0. ) * .25, 0., .62 ); if gz.y > .1: to[ WIDEN ] += ( gz.y - .1 ) * .8
	blink -= dt; if blink < 0. and bt < 0.: bt = 0.; blen = randf_range( .085, .125 ) * ( 1.35 if lid > .15 else 1. )
	var sh := 0.
	if bt >= 0.:
		bt += dt; sh = smoothstep( 0., 1., bt / ( blen * .75 ) ) if bt < blen else 1. - smoothstep( 0., 1., ( bt - blen ) / ( blen * 2. ) )
		if bt > blen * 3.: bt = -1.; twice = not twice and randf() < .16; blink = .14 if twice else float( F.get( "beat", 3.6 ) ) * randf_range( .55, 1.5 )
	to[ BLINK_L ] = maxf( hang, sh ); to[ BLINK_R ] = maxf( hang * .96, sh * ( 1. if bt > .02 or bt < 0. else .7 ) ); to[ DOWN ] += sh * .05
	for q in 20:
		var r := 70. if q == BLINK_L or q == BLINK_R else 36. if q < 4 or q == PART else 12. if q in [ UP_L, UP_R, UPPER ] else 5.5; v[ q ] = lerpf( v[ q ], clampf( to[ q ], 0., 1.1 ), 1. - exp( -r * dt ) )
		if absf( v[ q ] - was[ q ] ) < .003: continue
		was[ q ] = v[ q ]; for m: Array in M: if m[ 1 ][ q ] >= 0: m[ 0 ].set_blend_shape_value( m[ 1 ][ q ], v[ q ] if v[ q ] > .004 else 0. )
	var e := 1. - exp( -1.1 * dt ); pupil = lerpf( pupil, F.get( "pupil", 0. ) + .05 * sin( t * 1.3 ), 1. - exp( -2.2 * dt ) ); blood = lerpf( blood, clampf( F.get( "blood", 0. ) + puff * .5 + ( .4 if who.cold > .5 else 0. ), 0., 1. ), e ); pale = lerpf( pale, F.get( "pale", 0. ), e ); tear = lerpf( tear, F.get( "tear", 0. ), e * .7 )
	var g := Vector4( gz.x, gz.y, pupil, tear ); if g.distance_squared_to( sent ) > 2e-6: sent = g; for m in eyes: m.set_instance_shader_parameter( "gaze", g )
	var s := Vector4( blood, clampf( puff * .6 + tear * .15, 0., 1. ), pale, tear ); if s.distance_squared_to( sent_s ) > 2e-5: sent_s = s; for m in skin: m.set_instance_shader_parameter( "flush", s )
func _eyes( dt: float, F: Dictionary, talk: bool ) -> void:
	if not who.rig or not who.sk: return
	var H := who.rig.face_x; if H.origin == Vector3.ZERO: return
	var fw := H.basis.orthonormalized() * who.rig.rest( "head" ).basis.orthonormalized().inverse(); var to_ := who.rig.look if at == Vector3.INF else who.to_local( at ); var d := ( fw.inverse() * ( to_ - H.origin - fw * Vector3( 0, .07, .08 ) ) ).normalized(); var a := Vector2( atan2( d.x, maxf( d.z, .05 ) ), asin( clampf( d.y, -1., 1. ) ) )
	hop_t -= dt; if hop_t < 0.: hop_t = randf_range( .25, 1.1 ); hop = Vector2( [ -.028, .028, 0. ].pick_random(), [ 0., 0., -.055 ].pick_random() ) + Vector2( randf_range( -.008, .008 ), randf_range( -.006, .006 ) )  # from one eye of the other to the other, and down to the mouth
	off_t -= dt; var aw: float = F.get( "away", .25 )
	if off_t < 0.:
		if off == Vector2.ZERO and randf() < aw: off = Vector2( randf_range( .16, .34 ) * ( 1. if randf() < .5 else -1. ), randf_range( -.22, .06 ) ); off_t = randf_range( .5, 1.5 ) * ( .7 + aw )
		else: off = Vector2.ZERO; off_t = randf_range( 1.4, 4.2 ) * ( .8 if talk else 1.3 )
		if randf() < .5 and bt < 0.: blink = minf( blink, .03 )  # a big turn of the eyes takes a blink along
	a = ( a + hop + off ).clamp( Vector2( -.52, -.38 ), Vector2( .52, .30 ) ); var j := a - gz; gz += j * ( 1. - exp( -( 46. if j.length() > .035 else 9. ) * dt ) )  # they jump, they do not glide
func _n( c: int ) -> float: return ( c - 48 if c < 58 else c - 55 ) / 35.
