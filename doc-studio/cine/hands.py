"""Dream's hands take something and hold it up to the lens (his own skin, the game's own items).
bv/bin/python hands.py out_dir SHOT first last | still SHOT frame out.png"""
import sys,math,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from tools import *
from sets import player,item,B
PX=S.PX
# what is taken: (item, how big, how it lies, how it is held)
SHOTS=dict(pearl=dict(it=['ender_pearl'],n=70),two=dict(it=['ender_pearl','blaze_rod'],n=72),rod=dict(it=['blaze_rod'],n=60),gold=dict(it=['gold_ingot'],n=74),clock=dict(it=['clock_00'],n=80),boat=dict(it=['oak_boat'],n=72),shears=dict(it=['shears'],n=80),book=dict(it=['written_book'],n=84),food=dict(it=['cooked_beef'],n=72))
AL=.655
def build(q,top='dark_oak_planks'):
    m=mat('flo',B(top),rough=.7,spec=.3);w,d=2.6,1.7;U=6.;V=[(-w,-d,0),(w,-d,0),(w,.06,0),(-w,.06,0),(-w,.06,-.09),(w,.06,-.09)];S.mesh('table',V,[(0,1,2,3),(3,2,5,4)],[(-w*U/4,-d*U/4),(w*U/4,-d*U/4),(w*U/4,.06*U/4),(-w*U/4,.06*U/4),(-w*U/4,.06*U/4),(w*U/4,.06*U/4),(w*U/4,.2),(-w*U/4,.2)],[m])
    J=player('Dream',(0,.36,-.80),0,1.);I=[]
    for k,n in enumerate(q['it']):
        e=link(bpy.data.objects.new('it',None));o=item(n,e,(0,0,0),(0,0,0),q.get('s',.0205));b_=o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs;b_['Roughness'].default_value=.85;b_['Specular IOR Level'].default_value=.12;bb=[V3(c) for c in o.bound_box];c=sum(bb,V3())/8;o.location=-c;I.append(e)
    return J,I
def aim(arm,T):
    M=arm.parent.matrix_world;o=M@arm.location;d=(T-o).normalized();arm.rotation_mode='QUATERNION';arm.rotation_quaternion=(-(M.to_3x3().inverted()@d)).to_track_quat('Z','Y');return o+d*AL,d
def pose(J,I,q,f):
    t=f/24.;T=q['n']/24.;n=len(I);rc=ease((t-.08)/.50);lift=ease((t-.66)/.62);tilt=ease((t-1.15)/.8)
    J['hip'].rotation_euler=(.16+.24*rc-.20*lift,0,.03*math.sin(t*1.4)+(.10*rc-.06*lift if n==1 else 0));J['head'].rotation_euler=(.26*rc*(1-lift)-.02,.05*tilt,(-.16*rc+.12*lift if n==1 else 0)+.05*math.sin(t*1.1))
    bpy.context.view_layer.update()
    for k,e in enumerate(I):
        sg=-1 if k==0 else 1;arm=J['ra' if sg<0 else 'la'];o=arm.parent.matrix_world@arm.location;x0=sg*(.27 if n>1 else .10);z0=.055
        if not hasattr(pose,'lie') or pose.lie.get(k) is None or f==0 or True:
            J['hip'].rotation_euler,keep=(.40,0,.10 if n==1 else 0),J['hip'].rotation_euler.copy();bpy.context.view_layer.update();o1=arm.parent.matrix_world@arm.location;J['hip'].rotation_euler=keep;bpy.context.view_layer.update();y=o1.y-math.sqrt(max(.01,AL*AL-(z0+.03-o1.z)**2-(x0-o1.x)**2));lie=V3((x0,y,z0))
        rest=V3((sg*.36,-.02,.10));high=V3((sg*(.25 if n>1 else .06),-1.,.62+.10*math.sin(t*1.7+k)*.25));tg=rest.lerp(lie,rc).lerp(high,lift);tg.z+=.12*math.sin(math.pi*rc)*(1-lift)
        h_,d=aim(arm,tg);held=ease((t-.60)/.07);p=lie.copy();p.z=.022;p=p.lerp(h_+d*.045+V3((0,0,.055)),held if lift>0 else 0);e.location=p
        view=(V3((.0,-1.5,1.35))-p).normalized();qb=view.to_track_quat('-Y','Z') if False else (Matrix.Rotation(.35*math.sin(t*1.6+k)+sg*.10,3,'Z')@Matrix.Rotation(math.radians(-34),3,'X')).to_quaternion();qa=(Matrix.Rotation(math.radians(20*sg),3,'Z')@Matrix.Rotation(math.radians(-90),3,'X')).to_quaternion();e.rotation_mode='QUATERNION';e.rotation_quaternion=qa.slerp(qb,ease((t-.62)/.75))
    if n==1: aim(J['la'],V3((.40,-.20+.02*math.sin(t*1.8),.02)))
    z=ease(t/T);c=V3((.05-.10*z,-1.62+.10*z,1.22-.06*z));cam(c,(0,-.02-.10*lift,.30+.10*lift),33,2.0,(c-I[0].location).length)
def lights():
    bpy.context.scene.render.film_transparent=True
    L=S.light;S.world((.02,.024,.03),(.012,.012,.014),1.);L('AREA',(-1.5,-1.5,2.2),62,(1,.86,.68),.5,to=(0,-.5,.4));L('AREA',(1.4,1.1,1.5),60,(.40,1.,.42),.5,to=(0,0,.5));L('AREA',(1.2,-1.8,1.3),10,(.75,.88,1),1.,to=(0,-.6,.5))
if __name__=='__main__':
    import time;S.reset();a=sys.argv
    if a[1]=='still': n=a[2];setup(640,360,12);J,I=build(SHOTS[n]);lights();F=[int(x) for x in a[4:]];out=lambda f:f'{a[3]}_{n}_{f:03d}.png'
    else: n=a[2];setup(1280,720,int(os.environ.get('SPP','20')));J,I=build(SHOTS[n]);lights();F=range(int(a[3]),int(a[4]));Path(a[1]).mkdir(parents=True,exist_ok=True);out=lambda f:f'{a[1]}/{f:04d}.png'
    for f in F:
        if a[1]!='still' and os.path.exists(out(f)): continue
        t=time.time();pose(J,I,SHOTS[n],f);bpy.context.scene.render.filepath=out(f);bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t,2),flush=True)
