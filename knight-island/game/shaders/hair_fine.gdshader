shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never;
// single hairs: brows, beard, the hairline, what stands off
#define LEAST .85
#define KEEP .25
#define FULL 1.7
#define PULL 1.6
#include "hair.gdshaderinc"
