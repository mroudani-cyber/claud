"""a base is found, compared with untouched land, copied block by block, visited again, and torn down in the record too"""
from stage import *
from stage import _h,_dir
from cues import *
import base as BB
END_=END['g'];N=240;ODD=at('g3','different');FULL=E_('g3',-.2);DOWN=at('g5','torn')
def setup():
    start(exposure=.25,top=(.10,.24,.62),bottom=(1.,.66,.42),mid=(.40,(.62,.66,.78)),strength=1.0,look='AgX - Punchy');K.material=BB.material
    c=dict(show=grown(lambda:BB.build(False),lambda:BB.build(True),(9,14,40),N,(300,(.74,.62,.56),.45)));c['sun']=S.light('SUN',(0,0,0),5.5,(1,.80,.58),.012,to=(.46,.80,-.46))
    c['L']=[(S.light('POINT',l[:3],0,(1,.55,.24),.15),l[3],s) for l,s in c['show'].lights]
    m=S.mat('ping',col=(1,.95,.8),emit=14,emitcol=(1,.86,.55));c['ping']=[S.box('ping',(1.06,1.06,1.06),(0,0,-99),m) for _ in range(26)];return c
TOPZ={}
def stepat(t):
    if t<ODD: return 0
    if t<DOWN: return N+2 if t>=FULL else int(1+N*seg(t,ODD,FULL)**1.7)
    return max(0,int(N*(1-.93*smooth(seg(t,DOWN,E_('g5',.5))))))
def act(c,t):
    k=stepat(t);c['show'](k)
    a=S_('g4');z=E_('g4');q=seg(t,a,z);day=q*3*TAU if a<t<z else 0.                 # three days pass while it comes back again and again
    h=math.cos(day);az=.52+day;c['sun'].rotation_euler=Vector((math.sin(az)*.9,math.cos(az)*.9,-(.30+.35*max(0,h)))).to_track_quat('-Z','Y').to_euler();dayl=smooth(seg(h,-.35,.35));c['sun'].data.energy=.25+5.3*dayl;c['sun'].data.color=(lerp(.5,1,dayl),lerp(.62,.80,dayl),lerp(1.,.58,dayl))
    S.sc.world.node_tree.nodes['Background'].inputs[1].default_value=.10+.9*dayl
    for o,e,s in c['L']: o.data.energy=(30+90*(1-dayl))*e*(1 if k>=s and k>0 else 0)
    # the clicks: a few spots on untouched ground, then the edge of what is known
    O=c['show'].order;G0=c['show'].G0
    for i,p in enumerate(c['ping']):
        p.location=(0,0,-99)
        if S_('g1')<t<ODD+.2:
            per=.55;n=math.floor((t+i*.11)/per);u=((t+i*.11)/per)%1;x,y=int(_h(n,i,3)*44-20),int(_h(n,i,4)*30-12)
            if i<9: z=BB.TOP.get((x,y),3);p.location=(x+.5,y+.5,z+.5);r=back(min(1,u*3))*(1-smooth(seg(u,.55,1.)));p.scale=(r,)*3
        elif ODD<=t<FULL:
            j=int(len(O)*(k+1)/N)-1-int(_h(i,int(t*FPS),5)*len(O)*.03)
            if 0<=j<len(O): x,y,z=O[j];p.location=(x+.5,y+.5,z+.5);p.scale=(1.,)*3
def shot(c,t):
    d=hand(t,.05);x=at('g2','clicks');w=S_('g3',-.3);v=S_('g4',-.2);u=S_('g5',-.2);z=S_('g6',-.2)
    if t<x: q=smooth(seg(t,-1,x+1));cam(Vector((-34+14*q,-44+12*q,30-8*q))+d,(0,8,7),30)
    elif t<w: q=smooth(seg(t,x,w+1));cam(Vector((18-10*q,-22+4*q,13-2*q))+d,(2,9,8),30)
    elif t<v: q=smooth(seg(t,w,v));A=lerp(.85,-.55,q);R=lerp(33,44,q);cam(Vector((3+R*math.sin(A),12-R*math.cos(A),lerp(22,15,q)))+d,(3,10,lerp(15,10,q)),32)
    elif t<u: cam(Vector((-25,-30,13))+d,(2,9,10),27)
    elif t<z: q=smooth(seg(t,u,z));cam(Vector((-6+15*q,-19-3*q,7+5*q))+d,(1,10,10),25)
    else: q=smooth(seg(t,z,END_+1));cam(Vector((8+4*q,-30-26*q,18+26*q))+d,(1,14,8),28)
SEC='g';_a,_s=act,shot
_u=setup
def setup():
    c=_u()
    if SEC!='a': return c
    _a(c,E_('g3',.05));V=[o for o in list(S.sc.objects) if o.type=='MESH']                                         # the finished base as one piece: nothing changes in this shot
    dead=[o for o in V if o.hide_render or o.name.startswith('ping')];[bpy.data.objects.remove(o) for o in dead];c['ping']=[];V=[o for o in S.sc.objects if o.type=='MESH' and o.parent is None]
    bpy.ops.object.select_all(action='DESELECT');[(o.hide_set(False),o.select_set(True)) for o in V];bpy.context.view_layer.objects.active=V[0];bpy.ops.object.join();c['show_']=c['show'];n=sorted(c['L'],key=lambda q:abs(q[0].location.x)+abs(q[0].location.y))
    for k,q in enumerate(n): q[0].data.use_shadow=k<3
    return c
def act(c,t):
    if SEC=='g': return _a(c,t)
    c['sun'].data.energy=1.5;c['sun'].data.color=(1,.55,.32);c['sun'].rotation_euler=Vector((.92,.35,-.20)).to_track_quat('-Z','Y').to_euler();S.sc.world.node_tree.nodes['Background'].inputs[1].default_value=.30
    for o,e,s in c['L']: o.data.energy=105*e*(1 if t>.9+.9*_h(int(o.location.x*3),int(o.location.y*3),8) else 0)      # the lamps come on, one after the other
def shot(c,t):
    if SEC=='g': return _s(c,t)
    q=smooth(seg(t,-1.5,S_('a2')+1.));cam(Vector((lerp(-40,-15,q),lerp(-62,-27,q),lerp(6,10.5,q)))+hand(t,.05),(lerp(2,1,q),10,lerp(14,11,q)),lerp(34,28,q))
if __name__=='__main__': SEC=sys.argv.pop(2) if sys.argv[1]!='frames' else sys.argv.pop();main(setup,act,shot,END[SEC])
