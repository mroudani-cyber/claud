class_name Purge extends CompositorEffect
# Takes broken pixels out of the picture before lens blur and glow can spread them.
var rd: RenderingDevice; var sh: RID; var pipe: RID
func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT; access_resolved_color = true; rd = RenderingServer.get_rendering_device(); RenderingServer.call_on_render_thread( _make )
func _notification( w: int ) -> void: if w == NOTIFICATION_PREDELETE and sh.is_valid(): RenderingServer.free_rid( sh )
func _make() -> void:
	if not rd: return
	var f: RDShaderFile = load( "res://shaders/purge.glsl" ); if not f: return
	sh = rd.shader_create_from_spirv( f.get_spirv() ); if sh.is_valid(): pipe = rd.compute_pipeline_create( sh )
func _render_callback( _type: int, data: RenderData ) -> void:
	if not pipe.is_valid(): return
	var b := data.get_render_scene_buffers() as RenderSceneBuffersRD; if not b: return
	var s := b.get_internal_size(); if s.x == 0 or s.y == 0: return
	var pc := PackedByteArray(); pc.resize( 16 ); pc.encode_s32( 0, s.x ); pc.encode_s32( 4, s.y )
	for v in b.get_view_count():
		var u := RDUniform.new(); u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE; u.binding = 0; u.add_id( b.get_color_layer( v ) ); var set_ := UniformSetCacheRD.get_cache( sh, 0, [ u ] )
		var l := rd.compute_list_begin(); rd.compute_list_bind_compute_pipeline( l, pipe ); rd.compute_list_bind_uniform_set( l, set_, 0 ); rd.compute_list_set_push_constant( l, pc, 16 ); rd.compute_list_dispatch( l, ( s.x + 7 ) / 8, ( s.y + 7 ) / 8, 1 ); rd.compute_list_end()
