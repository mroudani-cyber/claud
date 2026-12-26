"""Players that act: skins cut into bending boxes, eyes that look and blink, brows, a mouth, all set per frame.
a=Actor('nc_FitMC',face); a.pose(dict) with angles in radians. Unit: 1 block; a player is 1.8 tall. Faces -Y."""
import bpy,math,numpy as np,sets as S
from mathutils import Matrix,Vector,Euler
PX=1.8/32
# eyes: (x of white, x of pupil) seen from the front, left→right in skin pixels, row from the top; brow row; mouth (x0,width,row)
FACE={'nc_FitMC':dict(eye=[(1,2),(6,5)],row=4,brow=[(1,2),(5,2)],brow_row=3,mouth=(2,4,7),skin=(2,2),lip=(3,7)),
 'nc_Babbaj':dict(eye=[(1,2),(6,5)],row=4,brow=[(1,2),(5,2)],brow_row=3,mouth=(2,4,7),skin=(1,2),lip=(2,7)),
 'nc_Hausemaster':dict(eye=[(1,2),(5,6)],row=4,brow=None,brow_row=3,mouth=(2,4,7),skin=(3,3),lip=(3,7)),
 'nc_0x22':dict(eye=[(1,2),(6,5)],row=4,brow=[(0,2),(6,2)],brow_row=3,mouth=(2,4,7),skin=(3,3),lip=(3,7)),
 'nc_leijurv':dict(eye=None,brow=None,mouth=(3,2,6),skin=(3,3),lip=(3,6)),'nc_0Neb':dict(eye=None,brow=None,mouth=(3,2,7),skin=(3,6),lip=(3,7))}
def _px(name):
    im=S.img(S.SK/f'{name}.png');w,h=im.size;return np.array(im.pixels[:]).reshape(h,w,4)[::-1],h
def _flat(name,c,emit=0): return S.mat(name,col=tuple(float(v)**2.2 for v in c[:3]),rough=.75,spec=.15,emit=emit)
class Actor:
    def __init__(s,name,loc=(0,0,0),yaw=0,slim=False):
        s.name=name;px,h=_px(name);s.aw=3 if slim else 4;s.sz=(64,h);f=s.f=FACE.get(name,dict(eye=None,brow=None,mouth=(2,4,7),skin=(3,3),lip=(3,7)))
        e=lambda n,p=None:setattr(o:=bpy.data.objects.new(name+n,None),'parent',p) or S.link(o)
        s.root=e('root');s.root.location=loc;s.root.rotation_euler=(0,0,yaw);s.hip=e('hip',s.root);s.neck=e('neck',s.hip);im=S.SK/f'{name}.png'
        P=px[:h].copy();face=P[8:16,8:16];sk=face[f['skin'][1],f['skin'][0]].copy();s.white=(.96,.96,.96);s.pup=(.1,.1,.1)
        if f.get('eye'):                                                     # take the painted eyes off, real ones come on top
            r=f['row'];s.white=tuple(face[r,f['eye'][0][0]][:3]);s.pup=tuple(face[r,f['eye'][0][1]][:3]);s.lid=tuple(face[min(7,r+1),f['eye'][0][0]][:3])
            if f['brow']: s.brc=tuple(face[f['brow_row'],f['brow'][0][0]][:3]);[face.__setitem__((f['brow_row'],slice(x,x+w)),sk) for x,w in f['brow']]
        tex=bpy.data.images.new(name+'_f',64,h,alpha=True);tex.pixels=P[::-1].astype(np.float32).ravel();tex.pack();s.m=s.skinmat(name,tex,False);s.m2=s.skinmat(name+'2',tex,True)
        s.G=[];new=h==64
        s.limb('body',(16,16),(8,12,4),s.hip,(0,0,0),1);new and s.limb('body2',(16,32),(8,12,4),s.hip,(0,0,0),1,.5)
        for k,x,uv,uv2 in(('ra',-4-s.aw/2,(40,16),(40,32)),('la',4+s.aw/2,(32,48) if new else (40,16),(48,48))):
            s.limb(k,uv,(s.aw,12,4),s.hip,(x,0,10),-1,mir=(k=='la' and not new));new and s.limb(k+'2',uv2,(s.aw,12,4),s.hip,(x,0,10),-1,.5)
        for k,x,uv,uv2 in(('rl',-2,(0,16),(0,32)),('ll',2,(16,48) if new else (0,16),(0,48))):
            s.limb(k,uv,(4,12,4),s.root,(x,0,12),-1,mir=(k=='ll' and not new));new and s.limb(k+'2',uv2,(4,12,4),s.root,(x,0,12),-1,.5)
        S.part(None,(0,0),(8,8,8),s.m,s.neck,(0,0,0),(0,0,4),sz=s.sz);S.part(None,(32,0),(8,8,8),s.m2,s.neck,(0,0,0),(0,0,4),1,s.sz)
        q=lambda n,c,em=0:S.box(name+n,(1,1,1),(0,0,0),_flat(name+n,c,em),parent=s.neck)
        if f.get('eye'): s.ew=[q('w%d'%i,s.white) for i in(0,1)];s.ep=[q('p%d'%i,s.pup) for i in(0,1)];s.el=[q('l%d'%i,s.lid) for i in(0,1)];s.es=[q('s%d'%i,(1,1,1),.6) for i in(0,1)]
        s.eb=[q('b%d'%i,s.brc) for i in(0,1)] if f.get('brow') else []
        s.mo=q('mo',(.10,.02,.02));s.jaw=q('jaw',tuple(face[7,f['lip'][0]][:3]));s.tee=q('te',(.93,.92,.88))
    def skinmat(s,n,tex,alpha):
        m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;b=N['Principled BSDF'];t=N.new('ShaderNodeTexImage');t.image=tex;t.interpolation='Closest';m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.78;b.inputs['Specular IOR Level'].default_value=.15
        if alpha: m.node_tree.links.new(t.outputs[1],b.inputs['Alpha'])
        return m
    def limb(s,k,uv,size,parent,loc,way,grow=0,mir=False,n=12):
        """a box in slices along its length, so that it can bend. way 1: grows up from its joint, -1: hangs"""
        w,h,d=size;u,v=uv;x,y=(w+grow)/2,(d+grow)/2;V=[];F=[];U=[];sx,sy=s.sz;e=.02
        side=[((-x,-y),(x,-y),u+d,w),((x,-y),(x,y),u+d+w,d),((x,y),(-x,y),u+2*d+w,w),((-x,y),(-x,-y),u,d)]
        zs=[(-grow/2+(h+grow)*i/n) for i in range(n+1)]
        for a,b,uu,ww in side:
            for i in range(n):
                t0,t1=i/n,(i+1)/n;q=len(V);r=(uu,uu+ww) if not mir else (uu+ww,uu)
                V+=[(a[0],a[1],zs[i]),(b[0],b[1],zs[i]),(b[0],b[1],zs[i+1]),(a[0],a[1],zs[i+1])];F.append((q,q+1,q+2,q+3));f=lambda t:1-(v+d+h*(1-t))/sy;c0,c1=f(t0)+e/sy,f(t1)-e/sy;U+=[((r[0]+e)/sx,c0),((r[1]-e)/sx,c0),((r[1]-e)/sx,c1),((r[0]+e)/sx,c1)]
        for z,uu in((zs[-1],u+d),(zs[0],u+d+w)):
            q=len(V);V+=[(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)] if z>0 else [(-x,y,z),(x,y,z),(x,-y,z),(-x,-y,z)];F.append((q,q+1,q+2,q+3));U+=[((uu+e)/sx,1-(v+d-e)/sy),((uu+w-e)/sx,1-(v+d-e)/sy),((uu+w-e)/sx,1-(v+e)/sy),((uu+e)/sx,1-(v+e)/sy)]
        o=S.mesh(s.name+k,[(a*PX,b*PX,c*PX) for a,b,c in V],F,U,[s.m2 if grow else s.m],parent=parent);o.location=[c*PX for c in loc];s.G.append((k.rstrip('2'),o,np.array(V,np.float32),way,h))
    def pose(s,**k):
        """root: pos, yaw · hip: lift, lean(x), sway(y) · head: (pitch, roll, yaw) · ra la rl ll: (swing x, out y, twist z, elbow) · body: bend · look (x,y) −1…1 · lid 0 open…1 shut · brow raise, brow_tilt · mouth 0…1, wide"""
        g=k.get
        if 'pos' in k:
            z=0.
            if k.get('ground'):                                              # the lower foot stands on the floor
                z=12*PX-max(6*PX*math.cos(k[l][0])+6*PX*math.cos(k[l][0]-k[l][3])+(1.4*PX*abs(math.sin(k[l][0]-k[l][3]))) for l in('rl','ll'));z=-z
            s.root.location=(k['pos'][0],k['pos'][1],k['pos'][2]+z)
        if 'yaw' in k: s.root.rotation_euler=(0,0,k['yaw'])
        s.hip.location=(0,0,12*PX+g('lift',0));s.hip.rotation_euler=(g('lean',0),g('sway',0),g('twist',0));bb=g('bend',0)
        top=s._bend(np.array([[0,0,12.]],np.float32),-bb,12)[0]*PX;s.neck.location=top;hp=g('head',(0,0,0));s.neck.rotation_euler=(hp[0]+bb*.35,hp[1],hp[2])
        for key,o,V,way,h in s.G:
            if key=='body': v=s._bend(V,-bb,h)
            else:
                a=g(key,(0,0,0,0));arm=key in('ra','la');o.rotation_euler=(-a[0]+(bb*.6 if arm else 0),a[1],a[2]);v=V.copy();v[:,2]-=h-(2. if arm else 0.);v=s._joint(v,-a[3] if arm else a[3],4. if arm else 6.)
                if arm: b0=np.array(o.get('b0',o.location));o['b0']=b0.tolist();o.location=Vector((b0[0]+a[4]*PX if len(a)>4 else b0[0],top[1]*.83,top[2]-2*PX))
            o.data.vertices.foreach_set('co',(v*PX).ravel());o.data.update()
        f=s.f;y=-4.;bl=g('lid',.0);lx,ly=g('look',(0,0));X=lambda px:(px-4);Z=lambda row:8-row
        if f.get('eye'):
            for i in(0,1):
                a,b=f['eye'][i];c=(X(min(a,b))+1);z=Z(f['row'])-.5;H=1.12;put=lambda o,x,zz,w,hh,dep:(setattr(o,'location',((x)*PX,(y-dep/2)*PX,zz*PX)),setattr(o,'scale',(w*PX,(dep+.02)*PX,max(hh,.001)*PX)))
                put(s.ew[i],c,z,1.98,H,.06);px_=c+(b-a)*0+lx*.5+(.0 if lx else (.5 if b>a else -.5)*g('rest',1.));put(s.ep[i],px_,z+ly*.18,.98,H-.02-abs(ly)*.2,.12);put(s.es[i],px_-.26,z+.26+ly*.18,.26,.26*(bl<.5),.15)
                hh=H*min(1,bl+g('squint',.0));put(s.el[i],c,z+H/2-hh/2+.01,2.04,hh+.02,.2)
                if s.eb: bx,bw=f['brow'][i];put(s.eb[i],X(bx)+bw/2,Z(f['brow_row'])-.5+g('brow',0)*.55-g('squint',0)*.4,2.02,.86,.3);s.eb[i].rotation_euler=(0,(1 if i else -1)*g('brow_tilt',0),0)
        mx,mw,mr=f['mouth'];op=g('mouth',0);w=mw*(.62+.38*g('wide',.6));c=X(mx)+mw/2;z=Z(mr);hh=.15+1.05*op;z0=z-.1
        if f.get('nomouth'): hh=0
        put=lambda o,x,zz,w,hh,dep:(setattr(o,'location',(x*PX,(y-dep/2)*PX,zz*PX)),setattr(o,'scale',(max(w,.001)*PX,(dep+.02)*PX,max(hh,.001)*PX)))
        sh=op>.04;put(s.mo,c,z0-hh/2,w if sh else 0,hh if sh else 0,.10);put(s.tee,c,z0-.12,(w-.5) if op>.3 else 0,.24 if op>.3 else 0,.13);put(s.jaw,c,z0-hh-.05,w if sh else 0,.24 if sh else 0,.16)
    @staticmethod
    def _bend(V,a,h):
        """the back: a soft curve"""
        v=V.copy()
        if abs(a)<1e-4: return v
        L0,L1=h*.2,h*.9;t=v[:,2];yy=v[:,1];r=(L1-L0)/a;q=np.clip((t-L0)/(L1-L0),0,1)*a;ex=np.maximum(t-L1,0);ny=r-(r-yy)*np.cos(q)+ex*math.sin(a);nz=L0+(r-yy)*np.sin(q)+ex*math.cos(a);lo=t<=L0
        v[:,1]=np.where(lo,yy,ny);v[:,2]=np.where(lo,t,nz);return v
    @staticmethod
    def _joint(V,a,mid):
        """elbow and knee: two straight halves that meet in a clean fold, like in the game's own animations. a>0 folds towards +y"""
        v=V.copy();t=-v[:,2];y=v[:,1].copy();u=np.unique(np.round(t,3));m=u[np.argmin(np.abs(u-mid))];k=math.tan(a/2);c,s_=math.cos(a),math.sin(a);lim=y*k
        on=np.abs(t-m)<.01;up=(t<m)&~on;d=np.where(on,lim,np.maximum(t-m,lim));T=np.where(up,np.minimum(t,m-lim),0)
        ly=y*c+d*s_;lt=m-y*s_+d*c;v[:,1]=np.where(up,y,ly);v[:,2]=-np.where(up,T,lt);return v
