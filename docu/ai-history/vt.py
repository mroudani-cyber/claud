import sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro(sys.argv[1]+'/kokoro.onnx',sys.argv[1]+'/voices.bin')
txt="In nineteen fifty, a British mathematician asked a simple, dangerous question. Can machines think?"
def f0(x,sr):
    hop=int(sr*0.01);w=int(sr*0.04);out=[]
    for i in range(0,len(x)-w,hop):
        s=x[i:i+w];
        if np.sqrt((s**2).mean())<0.02: continue
        s=s-s.mean();ac=np.correlate(s,s,'full')[w-1:];lo,hi=int(sr/300),int(sr/60)
        j=lo+np.argmax(ac[lo:hi]);
        if ac[j]>0.3*ac[0]: out.append(sr/j)
    return np.array(out)
for v in ['am_onyx','am_fenrir','am_adam','am_eric','am_liam','am_michael','bm_george','bm_lewis','bm_daniel','bm_fable']:
    try:
        s,sr=k.create(txt,voice=v,speed=0.9,lang='en-us' if v[0]=='a' else 'en-gb');sf.write(f'vt/{v}.wav',s,sr);p=f0(s,sr)
        print(f'{v:12s} median F0 {np.median(p):6.1f} Hz  variation {np.std(np.log2(p))*12:4.2f} st  dur {len(s)/sr:.1f}s')
    except Exception as e: print(v,'ERR',str(e)[:80])
