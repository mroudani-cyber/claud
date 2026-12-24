extends RefCounted
# scope.gd : what a rifle scope sees. A second camera looks out of its front lens into the same world; fx/scope.gdshader puts the picture into the glass.
const FIELD := .200   # half the field the eye sees through it ( tangent ), as far as the eyepiece is wide
const STEPS := [ 2., 3., 4., 6. ]
var vpo := SubViewport.new(); var cam := Camera3D.new(); var env: Environment; var from_: Environment; var zoom := 4.; var want := 4.; var at := CameraAttributesPractical.new(); var size := 0; var n := 0; var fine := 768; var turn := 0.; var slow := 0.   # slow: 0 the machine has time to spare, 1 it has not
func setup( parent: Node3D, main: Camera3D, e: Environment, big := 768 ):
	fine = big; from_ = e; env = e.duplicate(); env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.tonemap_exposure = 1.; env.glow_enabled = false; env.ssao_enabled = false; vpo.use_hdr_2d = true; vpo.positional_shadow_atlas_size = 2048; vpo.msaa_3d = Viewport.MSAA_2X; vpo.render_target_update_mode = SubViewport.UPDATE_DISABLED; vpo.size = Vector2i( 256, 256 ); parent.add_child( vpo ); vpo.add_child( cam ); cam.environment = env; cam.near = .03; cam.far = 2400.; cam.current = true; main.attributes = at
	RenderingServer.global_shader_parameter_set( "pip", vpo.get_texture() )
func step( me, dt: float ):   # me: a Fighter seen from inside
	var on: bool = me.gun != null and me.gun.name == "rifle" and me.gun.node.visible; var a := smoothstep( 0., 1., me.aim ); n += 1
	if not on: vpo.render_target_update_mode = SubViewport.UPDATE_DISABLED; at.dof_blur_far_enabled = false; return
	zoom = lerpf( zoom, want, 1. - exp( -dt * 14. ) ); var inside := a > .45; var half := FIELD / zoom if inside else .62; var s := ( fine if slow < .4 else fine * 3 / 4 if slow < .8 else fine / 2 ) if inside else 256 if slow < .7 else 160
	if s != size: size = s; vpo.size = Vector2i( s, s )
	vpo.render_target_update_mode = SubViewport.UPDATE_ALWAYS if inside or n % ( 2 + roundi( slow * 6. ) ) == 0 else SubViewport.UPDATE_DISABLED
	var T: Transform3D = me.body.node.global_transform * me.tg; cam.fov = rad_to_deg( 2. * atan( half ) ); cam.global_transform = T * Transform3D( Basis( Vector3.UP, PI ), Vector3( 0, .066, .200 ) )
	for k in [ "background_mode", "background_color", "sky", "background_energy_multiplier", "fog_enabled", "fog_mode", "fog_density", "fog_depth_begin", "fog_depth_end", "fog_depth_curve", "fog_light_energy", "fog_sky_affect", "fog_light_color", "volumetric_fog_enabled", "volumetric_fog_density" ]: if env.get( k ) != from_.get( k ): env.set( k, from_.get( k ) )
	me.gun.mi.set_instance_shader_parameter( "look", Vector4( a, FIELD, half, 1. ) ); turn = ( zoom - 2. ) * -.42; me.gun.zoomed = turn
	at.dof_blur_far_enabled = a > .05; at.dof_blur_far_distance = .55; at.dof_blur_far_transition = 2.5; at.dof_blur_amount = .055 * a   # the eye is on the picture in the glass: what is round it goes soft
func change( d: int ): var i: int = clampi( STEPS.find( want ) + d, 0, STEPS.size() - 1 ); want = STEPS[ i ]
