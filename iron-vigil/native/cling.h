// cling.h : everything a man wears touches everything else he wears. Plates on their leathers, a sword on its slings, pouches, cloth. Small steps, positions first ( XPBD, Macklin & Mueller )
#include <stdint.h>
void *cling_new( const int32_t *blob, int n ); void *cling_twin( void * ); void cling_free( void * );
void cling_step( void *, const float *bones, const float *world, float dt, int sub, const float *wind, const float *boxes, int nbox );   // bones: 12 numbers each ( rows ), from rest to now, in his own space
void cling_bones( void *, float *bones );                  // writes back where the loose pieces really are
int cling_verts( void *, int c ); void cling_mesh( void *, int c, float *pos, float *nrm ); void cling_buf( void *, int c, uint8_t *out ); void cling_nodes( void *, int c, float *pos );
void cling_reset( void * ); int cling_pairs( void * ); void cling_deep( void *, float *out );   // for the test: how far each pair is into each other, metres
