import numpy as np, pyproj, math
T=pyproj.Transformer.from_crs(4326,2263,always_xy=True); F=.3048006
O=np.array(T.transform(-74.0150,40.7003)); A=math.radians(29.); C,Sn=math.cos(A),math.sin(A)
def ft(e,n):  # state plane feet -> metres east, metres south, turned so the avenues run up the map
    x=(np.asarray(e)-O[0])*F; y=(np.asarray(n)-O[1])*F; return C*x-Sn*y, -(Sn*x+C*y)
def ll(lon,lat): return ft(*T.transform(np.asarray(lon,float),np.asarray(lat,float)))
