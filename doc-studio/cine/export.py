"""the actors, frame by frame, as plain numbers for the fast renderer.   bv/bin/python export.py jobs.json"""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import host as K,hands as N,numpy as np,bpy
from mathutils.bvhtree import BVHTree
S=K.S
def tri(o,dg,world=False):
    e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();n=len(me.loop_triangles)
    a=np.empty(n*3,np.int32);me.loop_triangles.foreach_get('vertices',a);l=np.empty(n*3,np.int32);me.loop_triangles.foreach_get('loops',l);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)[a]
    nn=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3)[l];uv=np.zeros((n*3,2),np.float32)
    if me.uv_layers.active: u=np.empty(len(me.loops)*2,np.float32);me.uv_layers.active.data.foreach_get('uv',u);uv=u.reshape(-1,2)[l]
    mi=np.empty(n,np.int32);me.loop_triangles.foreach_get('material_index',mi);m=[s.material.name if s.material else '' for s in o.material_slots];e.to_mesh_clear();return co,nn,uv,np.repeat(mi,3),m
def matinfo(n):
    m=bpy.data.materials[n];b=m.node_tree.nodes['Principled BSDF'].inputs;t=[x for x in m.node_tree.nodes if x.type=='TEX_IMAGE'];bp=[x for x in m.node_tree.nodes if x.type=='TEX_NOISE'];return dict(name=n,col=list(b['Base Color'].default_value)[:3],rough=b['Roughness'].default_value,spec=b['Specular IOR Level'].default_value,sss=b['Subsurface Weight'].default_value,tex=bpy.path.abspath(t[0].image.filepath) if t else None,ns=bp[0].inputs['Scale'].default_value if bp else 0)
DY=('mouth','brow')
def static(objs,dg,ao=True):
    P=[];mats={}
    for i,o in enumerate(objs):
        co,n,u,mi,ms=tri(o,dg);ids=np.array([mats.setdefault(m,len(mats)) for m in ms] or [0]);P.append((co,n,u,ids[mi],np.full(len(co),i,np.int32)))
    v=[np.concatenate([p[k] for p in P]) for k in range(5)];A=np.ones(len(v[0]),np.float32)
    if ao:
        M=np.stack([np.array(o.matrix_world,np.float32) for o in objs])[v[4]];w=np.einsum('nij,nj->ni',M[:,:3,:3],v[0])+M[:,:3,3];nw=np.einsum('nij,nj->ni',np.linalg.inv(M[:,:3,:3]).transpose(0,2,1),v[1]);nw/=np.linalg.norm(nw,axis=1,keepdims=True)+1e-9
        T=BVHTree.FromPolygons(w.tolist(),np.arange(len(w)).reshape(-1,3).tolist());key=np.round(np.hstack([w,nw*.2]),3);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);r=np.random.default_rng(0);D=r.normal(size=(20,3));D/=np.linalg.norm(D,axis=1,keepdims=True);V=K.V3;out=np.ones(len(ix),np.float32)
        for j,i in enumerate(ix):
            d=D*.98+nw[i];d/=np.linalg.norm(d,axis=1,keepdims=True);p=V(w[i]+nw[i]*.003);h=0.
            for q in d:
                z=T.ray_cast(p,V(q),.22)[3]
                if z is not None: h+=1-z/.22*.6
            out[j]=1-h/len(d)
        A=out[inv.ravel()]
    return dict(p=v[0],n=v[1],u=v[2],m=v[3],o=v[4],ao=A),[matinfo(m) for m in mats]
def run(J):
    host=J['kind']=='host';S.reset();out=Path(J['out']);n=J['n']
    if host: h=K.Host((0,0,0));go=lambda i:h.pose(K.act(J['drive'],i))
    else: q=dict(N.SHOTS[J['item']]);q['n']=n;Jt,I=N.build(q,J.get('top','dark_oak_planks'));go=lambda i:N.pose(Jt,I,q,i-J.get('lag',0));N.lights()
    go(0);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ob=[o for o in bpy.data.objects if o.type in('MESH','CURVE')];dy=[o for o in ob if o.name.startswith(DY)];st=[o for o in ob if o not in dy]
    c=Path(J['cache'])/'host.npz'
    if host and c.exists(): z=np.load(c,allow_pickle=True);s={k:z[k] for k in('p','n','u','m','o','ao')};mats=json.loads(str(z['mats']))
    else:
        s,mats=static(st,dg,host)
        if host: np.savez(c,**s,mats=json.dumps(mats))
    F=[];Y=[];Cm=[];dm=None
    for i in range(n):
        go(i);bpy.context.view_layer.update();F.append(np.stack([np.array(o.matrix_world,np.float32) for o in st]))
        if not host: cc=bpy.context.scene.camera;Cm.append([*cc.location,*(cc.matrix_world.to_3x3()@K.V3((0,0,-1)))])
        if dy:
            dg=bpy.context.evaluated_depsgraph_get();L=[];mm=[]
            for o in dy: co,nn,u,mi,ms=tri(o,dg);M=np.array(o.matrix_world,np.float32);nw=nn@np.linalg.inv(M[:3,:3]);L.append(np.hstack([co@M[:3,:3].T+M[:3,3],nw/np.maximum(np.linalg.norm(nw,axis=1,keepdims=True),1e-9)]));mm.append((ms[0],len(co)))
            Y.append(np.concatenate(L));dm=mm
    if dm: dm=[dict(matinfo(a),count=c_) for a,c_ in dm]
    ln={len(y) for y in Y};assert len(ln)<2,ln
    out.parent.mkdir(parents=True,exist_ok=True);np.savez(out,**s,mats=json.dumps(mats),F=np.stack(F),Y=np.stack(Y) if Y else np.zeros((0,)),dm=json.dumps(dm or []),cam=np.float32(Cm));print('EXPORTED',J['id'],n,len(s['p']),flush=True)
for J in json.load(open(sys.argv[1])):
    if not Path(J['out']).exists(): run(J)
