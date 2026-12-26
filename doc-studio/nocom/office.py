"""one room: a cork board, a desk with papers, an old television.  the pieces for every explanation that is not a place in the game"""
from stage import *
import prints as P
from mathutils import Matrix
A_=S.A if hasattr(S,'A') else P.A;TX=P.A/'t'
BZ,BY=1.62,1.98;DZ=.792;TV=(-2.35,1.45,.80)                                  # board centre height and wall, table top, television
class Set:
    def __init__(s,warm=1.,tvon=0.):
        start(exposure=.55,top=(.012,.013,.018),bottom=(.02,.016,.012),strength=1.,look='AgX - Medium High Contrast');s.it=[]
        W=lambda n,sc,**k:S.mat(n+str(sc),TX/f'{n}_Diffuse.jpg',nor=TX/f'{n}_nor_gl.jpg',rgh=TX/f'{n}_Rough.jpg',closest=False,scale=sc,**k)
        S.plane('wall',9,3.4,(0,BY+.03,1.7),W('plastered_wall_04',(3.2,1.2,1),tint=(.50,.55,.56)));S.plane('floor',9,7,(0,-1.2,0),W('dark_wooden_planks',(3,2.4,1)),rot=(0,0,0));S.plane('side',7,3.4,(-4.0,-1.2,1.7),W('plastered_wall_04',(2.6,1.2,1),tint=(.42,.46,.47)),rot=(PI/2,0,PI/2))
        S.plane('cork',3.30,1.86,(0,BY-.012,BZ),S.mat('cork',P.T/'Cork004.jpg',closest=False,scale=(2.6,1.5,1),tint=(.80,.70,.60),rough=.95));w=W('dark_paneled_wood',(1,.1,1))
        for l,sz in(((0,BY-.02,BZ+.95),(3.42,.05,.07)),((0,BY-.02,BZ-.95),(3.42,.05,.07)),((-1.68,BY-.02,BZ),(.07,.05,1.97)),((1.68,BY-.02,BZ),(.07,.05,1.97))): S.box('fr',sz,l,S.mat('frame',col=(.10,.055,.03),rough=.45,spec=.4),bevel=.006)
        S.model('metal_office_desk',(0,.30,0),0);S.plane('top',1.98,.92,(0,.30,DZ+.001),S.mat('top',TX/'wood_table_001_Diffuse.jpg',closest=False,scale=(1.4,.7,1),tint=(.62,.50,.42),rough=1.,spec=.04),rot=(0,0,0));s.lampo=S.model('desk_lamp_arm_01',(-.80,.42,DZ+.09),-.9);S.model('drawer_cabinet',(TV[0]-1.0,BY-.32,0),0,.62)
        S.box('cab',(1.05,.55,TV[2]),(TV[0],BY-.34,TV[2]/2),S.mat('cabm',TX/'dark_paneled_wood_Diffuse.jpg',closest=False,tint=(.6,.5,.45),rough=.5),bevel=.01);s.tv=S.model('Television_01',(TV[0],TV[1]+.12,TV[2]),0,1.35);s.warm=warm
        s.lamp=S.light('SPOT',(-.62,.32,DZ+.78),46*warm,(1,.74,.48),.05,to=(.10,.18,DZ),spot=1.9,blend=.8);s.pic=S.light('AREA',(0,.95,3.0),34*warm,(1,.80,.58),1.6,to=(0,BY,1.55),sy=.3);s.fill=S.light('AREA',(3.2,-1.6,2.6),26,(.45,.62,1.),1.8,to=(0,1,1.));s.glow=S.light('AREA',(TV[0],TV[1]-.32,TV[2]+.36),0,(.55,.75,1.),.45,to=(TV[0],-1,1.))
        s.bd=S.link(bpy.data.objects.new('board',None));s.bd.location=(0,BY-.016,BZ);s.bd.rotation_euler=(PI/2,0,0);s.ds=S.link(bpy.data.objects.new('desk',None));s.ds.location=(0,.30,DZ+.002)
        s.sc=S.link(bpy.data.objects.new('screen',None));s.sc.location=(TV[0]-.0,TV[1]-.171,TV[2]+.36);s.sc.rotation_euler=(PI/2,0,0);S.pinm=None
    def put(s,png,x,y,w=None,at=None,rot=0.,z=.0,a=0.,b=None,ink=False,how='x',px=P.D,shine=0.,ret=False,parent=None,curl=1.):
        if 'marker' in str(png): how='mul'
        """a picture on the board ('b'), the desk ('d') or the screen ('s'). ink: it is written from a to b; else it is laid down at a"""
        from PIL import Image
        k=str(png);W,H_=Image.open(k).size;w=w or W/px;h=w*H_/W;m,val=inkmat(k,how,shine);base={'b':s.bd,'d':s.ds,'s':s.sc}[at or s.at];n=1 if ink or at=='s' or shine else 12;me=bpy.data.meshes.new('p');V=[];U=[];F=[]
        for j in range(n+1):
            for i in range(n+1): u,v=i/n,j/n;V.append(((u-.5)*w,(v-.5)*h,0 if n==1 else .010*curl*w/.3*((u-.5)**2*(v-.5)**2*16)**1.2+.0016));U.append((u,v))
        for j in range(n):
            for i in range(n): q=j*(n+1)+i;F.append((q,q+1,q+n+2,q+n+1))
        me.from_pydata(V,[],F);uv=me.uv_layers.new().data
        for l in me.loops: uv[l.index].uv=U[l.vertex_index]
        me.materials.append(m);me.update();o=S.link(bpy.data.objects.new('p',me));o.parent=parent or base;o.location=(x,y,z);o.rotation_euler=(0,0,rot);o.visible_shadow=not(ink or shine)
        it=dict(o=o,x=x,y=y,z=z,rot=rot,a=a,b=b if b is not None else a+.45,ink=ink,val=val,on=at or s.at,h=h,w=w,out=None);s.it.append(it);return it
    def pin(s,x,y,a=0.,col=(.62,.03,.03),z=.0):
        m=S.mat('pin'+str(col),col=col,rough=.25,spec=.6,coat=.6)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.0125);o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth();o.parent=s.bd;o.location=(x,y,.024+z);it=dict(o=o,x=x,y=y,z=.024+z,rot=0,a=a,b=a+.18,ink=False,val=None,on='pin',out=None);s.it.append(it);return it
    def thread(s,p,q,a,b,col=(.55,.02,.02),sag=.035,r=.0028):
        c=bpy.data.curves.new('th','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;c.use_fill_caps=True;n=24;sp=c.splines.new('POLY');sp.points.add(n)
        for i in range(n+1): u=i/n;sp.points[i].co=(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u-sag*4*u*(1-u),.026+.004*math.sin(u*PI),1)
        o=S.link(bpy.data.objects.new('th',c));c.materials.append(S.mat('thr'+str(col),col=col,rough=.8));o.parent=s.bd;s.it.append(dict(o=o,th=c,a=a,b=b,on='th',out=None));return o
    def act(s,t):
        for i in s.it:
            o=i['o'];q=clamp((t-i['a'])/max(.01,i['b']-i['a']));hid=t<i['a'] or (i['out'] is not None and t>=i['out'])
            if o.hide_render!=hid: o.hide_render=hid
            if hid: continue
            v=smooth(clamp((t-i['out']+.42)/.42))**1.6 if i.get('fly') else 0.                                # taken off the desk, towards us
            if i.get('ink') and i.get('fly'): o.location=(i['x']-.9*v,i['y']-.75*v,i['z']+.10*v)
            if 'th' in i: i['th'].bevel_factor_end=max(.001,smooth(q));continue
            if i['ink']: i['val'].default_value=-.03+1.08*(q*q*(3-2*q));continue
            if i['val']: i['val'].default_value=2.
            if i['on']=='s': continue
            e=out(q,3);d=.0 if i['on']=='pin' else .32
            if i['on']=='pin': o.location=(i['x'],i['y'],i['z']+.09*(1-e));o.scale=(1,1,1);continue
            o.location=(i['x']+(.10 if i['on']=='d' else .02)*(1-e),i['y']-(.32 if i['on']=='d' else .05)*(1-e),i['z']+d*.45*(1-e));o.location+=Vector((-.9*v,-.75*v,.10*v));o.rotation_euler=((-.5 if i['on']=='d' else .35)*(1-e),0,i['rot']+.22*(1-e))
_N={}
def inkmat(k,how,shine):
    m=bpy.data.materials.new('ink');m.use_nodes=True;N=m.node_tree.nodes;Kk=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.82;b.inputs['Specular IOR Level'].default_value=.15
    t=N.new('ShaderNodeTexImage');t.image=S.img(k);t.interpolation='Cubic';t.extension='CLIP';Kk.new(t.outputs[0],b.inputs['Base Color'])
    if shine: Kk.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=shine;b.inputs['Base Color'].default_value=(0,0,0,1);[Kk.remove(l) for l in list(Kk) if l.to_socket==b.inputs['Base Color']]
    v=N.new('ShaderNodeValue');v.outputs[0].default_value=2.;uv=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');Kk.new(uv.outputs['UV'],sx.inputs[0])
    def M_(op,a,c):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,q in enumerate((a,c)):
            if q is None: continue
            if isinstance(q,(int,float)): n.inputs[i].default_value=q
            else: Kk.new(q,n.inputs[i])
        return n.outputs[0]
    if how in('x','mul'): g=sx.outputs[0]
    elif how=='y': g=M_('SUBTRACT',1.,sx.outputs[1])
    else:                                                                    # round, the way a ring is drawn
        g=M_('ARCTAN2',M_('SUBTRACT',.5,sx.outputs[1]),M_('SUBTRACT',sx.outputs[0],.5));g=M_('FRACT',M_('DIVIDE',M_('ADD',g,2.2+TAU),TAU),None)
    if how=='mul': g=sx.outputs[0]
    s_=M_('MULTIPLY',M_('SUBTRACT',v.outputs[0],g),60.);s_=M_('MINIMUM',M_('MAXIMUM',s_,0.),1.);al=M_('MULTIPLY',t.outputs[1],s_)
    if how=='mul':                                                           # a highlighter colours the paper, the words stay
        T1=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(1,1,1,1);Kk.new(t.outputs[0],mx.inputs[7]);Kk.new(al,mx.inputs[0]);Kk.new(mx.outputs[2],T1.inputs[0]);Kk.new(T1.outputs[0],N['Material Output'].inputs[0]);m.surface_render_method='BLENDED'
    else: Kk.new(al,b.inputs['Alpha'])
    return m,v.outputs[0]
def showlamp(s,on):
    for o in s.lampo.children_recursive: o.hide_render=not on
def onboard(u,v,d=0.): return (u,BY-.016-d,BZ+v)
def ondesk(u,v,d=0.): return (u,.30+v,DZ+.002+d)
def onscreen(u,v,d=0.): return (TV[0]+u,TV[1]-.171-d,TV[2]+.36+v)
