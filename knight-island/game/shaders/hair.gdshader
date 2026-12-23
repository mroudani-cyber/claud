shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, alpha_to_coverage;
// hair with hard edges, smoothed by multisampling: phones
#define CUT
#define LEAST .5
#define KEEP 1.
#define FULL 1.
#define PULL 0.
#include "hair.gdshaderinc"
