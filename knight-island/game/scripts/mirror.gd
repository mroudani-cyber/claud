class_name Mirror extends Node
# What the water shows: the island drawn a second time by an eye as far below the surface as yours is above it.
const WIDE := 1.14; const HIDE := 1 << 10; const ONLY := 1 << 19  # layer 11 is never mirrored, layer 20 is seen in the mirror alone
var v := SubViewport.new(); var c := Camera3D.new(); var env := Environment.new(); var part := .6; var level := -999.; var on := 0.; var tick := 0.; var clear := Vector2i.ZERO; var mats: Array = []; var skies: Skies
func _ready() -> void:
	v.use_hdr_2d = true; v.render_target_update_mode = SubViewport.UPDATE_DISABLED; v.positional_shadow_atlas_size = 0; v.msaa_3d = Viewport.MSAA_DISABLED; v.gui_disable_input = true; v.audio_listener_enable_3d = false; v.size = Vector2i( 64, 64 ); add_child( v ); v.world_3d = get_viewport().find_world_3d(); v.add_child( c ); c.environment = env; c.cull_mask = 0xFFFFF & ~HIDE; c.current = true
	env.background_mode = Environment.BG_SKY; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
func quality( q: Dictionary ) -> void:
	part = [ 0., .4, .6, .85 ][ clampi( q.reflect, 0, 3 ) ]; v.mesh_lod_threshold = [ 6., 5., 3., 1.5 ][ q.tier ]; v.msaa_3d = Viewport.MSAA_2X if q.tier > 2 else Viewport.MSAA_DISABLED; clear = Vector2i.ZERO; tick = 0.
func follow( e: Camera3D, dt: float ) -> void:
	var p := e.global_position; var f := -e.global_basis.z; tick -= dt
	if tick < 0. and part > 0.: tick = .2; var m: Vector2 = Land.core.mirror_level( p.x, p.y, p.z, f.x, f.z, deg_to_rad( e.fov * .5 ) * 1.6, level ); on = 1. if m.y > .02 else 0.; if on > 0.: level = m.x
	var use := on > 0. and part > 0. and p.y > level + .05
	for m: ShaderMaterial in mats: m.set_shader_parameter( "mirror", Vector4( level, 1. if use else 0., WIDE, 0 ) )
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS if use else SubViewport.UPDATE_DISABLED; if not use: return
	var w := get_viewport(); var s := Vector2i( ( Vector2( w.get_visible_rect().size ) * w.scaling_3d_scale * part ).max( Vector2( 64, 64 ) ) ); if w is Window: s = Vector2i( ( Vector2( ( w as Window ).size ) * w.scaling_3d_scale * part ).max( Vector2( 64, 64 ) ) )
	if absi( s.x - clear.x ) > 8 or absi( s.y - clear.y ) > 8: clear = s; v.size = s
	var b := e.global_basis.orthonormalized(); var F := Vector3( 1, -1, 1 ); c.global_transform = Transform3D( Basis( b.x * F, -( b.y * F ), b.z * F ), Vector3( p.x, 2. * level - p.y, p.z ) )  # upside down, so that it stays a proper turn; the shader turns the picture back
	c.fov = rad_to_deg( atan( tan( deg_to_rad( e.fov * .5 ) ) * WIDE ) * 2. ); c.keep_aspect = e.keep_aspect; c.near = clampf( ( p.y - level ) * .6, .05, 30. ); c.far = e.far
	var E := skies.env; if env.sky == null: env.sky = E.sky
	env.fog_light_color = E.fog_light_color; env.fog_light_energy = E.fog_light_energy; env.fog_density = E.fog_density; env.fog_sun_scatter = E.fog_sun_scatter; env.fog_aerial_perspective = E.fog_aerial_perspective; env.fog_sky_affect = E.fog_sky_affect; env.ambient_light_energy = E.ambient_light_energy
