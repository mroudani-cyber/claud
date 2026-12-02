import sys,json,soundfile as sf
from kokoro_onnx import Kokoro
W=sys.argv[1];k=Kokoro(W+'/tts/kokoro.onnx',W+'/tts/voices.bin')
import os;os.makedirs(W+'/vo',exist_ok=True)
for sid,txt in json.load(open(W+'/script.json')):
    s,sr=k.create(txt,voice='bm_george',speed=0.93,lang='en-us');sf.write(f'{W}/vo/{sid}.wav',s,sr);print(sid,round(len(s)/sr,2))
