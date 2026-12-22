extends SceneTree
func _init() -> void: run()
func run() -> void:
	await process_frame
	var L := Land.new()
	var k := Knight.new(); root.add_child( k ); await process_frame
	for i in 60:
		k.vel = Vector3( 0, 0, 5 ); k.locomotion( 1./60., k.vel, 0. ); k.tick( 1./60. )
		if i % 6 == 0: print( i, " ", k.tree.get( "parameters/move/blend_amount" ), " ", k.tree.get( "parameters/ts/scale" ), " a ", k.tree.get( "parameters/fwd/blend_amount" ), " foot ", k.sk.get_bone_global_pose( k.rig.B.foot_l ).origin.snapped( Vector3.ONE * .01 ), k.tree.get( "parameters/base/current_state" ) )
	quit()
