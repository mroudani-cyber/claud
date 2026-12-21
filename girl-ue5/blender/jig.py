# ctypes door to JiggleCore.h, shared by the Blender scripts
import ctypes, os, subprocess, tempfile, json, numpy as np
HERE = os.path.dirname( os.path.abspath( __file__ ) )
PROF = json.load( open( os.path.join( HERE, '..', 'jiggle_profiles.json' ) ) )
so = os.path.join( tempfile.mkdtemp(), 'jig.so' )
subprocess.check_call( [ 'g++', '-std=c++17', '-O2', '-shared', '-fPIC', os.path.join( HERE, 'jiggle_c.cpp' ), '-o', so ] )
_f = ctypes.CDLL( so ).jiggle_track; D = ctypes.POINTER( ctypes.c_double )
def track( anchor, dt, hz, zeta, max, gain=1., warm=0, rest=None, kick=None ):
	a = np.ascontiguousarray( anchor, dtype=float ); out = np.zeros_like( a ); keep = [ None if x is None else np.ascontiguousarray( x, dtype=float ) for x in ( rest, kick ) ]
	p = lambda x: None if x is None else x.ctypes.data_as( D )
	_f( len( a ), p( a ), p( keep[ 0 ] ), p( keep[ 1 ] ), ctypes.c_double( dt ), ctypes.c_double( hz ), ctypes.c_double( zeta ), ctypes.c_double( max ), ctypes.c_double( gain ), warm, p( out ) )
	return out
