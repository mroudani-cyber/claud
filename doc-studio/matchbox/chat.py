"""chat.py — cuts single lines of the original meeting chat out of the recordings: out/chat/NAME.png, letters kept as hard pixels"""
import cv2,subprocess as sp,numpy as np;from pathlib import Path
H=Path(__file__).resolve().parent;D=H.parents[1]/'downloads/matchbox';O=H/'out/chat';O.mkdir(parents=True,exist_ok=True)
# name: file, second, first line, last line (counted from the bottom line = 0, upwards)
C=dict(fifty=('r5',990,14,10),arrow=('r5',990,7,3),medic=('r5',1160,17,13),safe=('r5',1160,12,10),jjk=('r5',1160,7,7),orido=('r5',1222,2,0),target=('r3',1180,1,0),suspect=('r3',1224,1,0),runinto=('r3',1115,1,0),bail=('r3',1240,1,0),green=('r4',1200,6,4),north=('r4',1126,1,0),cave=('r4',1236,1,0),itsyou=('r3',1090,1,0))
if __name__=='__main__':
    for k,(f,t,a,b) in C.items():
        r=sp.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(D/f'{f}.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;im=np.frombuffer(r,np.uint8).reshape(720,1280,3)
        y1=613.5-b*14.6;y0=613.5-(a+1)*14.6;c=im[int(round(y0)):int(round(y1)),5:560].copy();c[:,434:]=0;w=int(np.where((c.max(-1)>150).any(0))[0].max())+10;c=c[:,:w]
        q=np.clip((cv2.resize(c.max(-1),None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).astype(float)-105)/60,0,1)[...,None];z=(np.array((22,18,17))*(1-q)+np.array((240,240,240))*q).astype(np.uint8);z=cv2.copyMakeBorder(z,26,26,30,30,cv2.BORDER_CONSTANT,value=(22,18,17));cv2.imwrite(str(O/f'{k}.png'),z);print(k,z.shape)
