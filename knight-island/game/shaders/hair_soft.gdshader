shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha;
// the body of the hair: full parts first, soft edges over them, smooth with or without multisampling
#define LEAST .8
#define KEEP .5
#define FULL 1.5
#define PULL 0.
#include "hair.gdshaderinc"
