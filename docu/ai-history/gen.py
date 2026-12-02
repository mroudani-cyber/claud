import sys,json,os,soundfile as sf
from kokoro_onnx import Kokoro
W=sys.argv[1];k=Kokoro(sys.argv[2]+'/kokoro.onnx',sys.argv[2]+'/voices.bin');os.makedirs(W+'/vo',exist_ok=True)
for sid,txt in json.load(open(W+'/script.json')):
    s,sr=k.create(txt,voice='bm_lewis',speed=0.9,lang='en-gb');sf.write(f'{W}/vo/{sid}.wav',s,sr);print(sid,round(len(s)/sr,2))
