import sys,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro(sys.argv[1]+'/kokoro.onnx',sys.argv[1]+'/voices.bin')
text=open(sys.argv[2]).read() if sys.argv[2].endswith('.txt') else sys.argv[2]
for v in sys.argv[3].split(','):
    s,sr=k.create(text,voice=v,speed=float(sys.argv[4]) if len(sys.argv)>4 else 0.92,lang='en-us')
    sf.write(f'{sys.argv[1]}/../t_{v}.wav',s,sr);print(v,round(len(s)/sr,2),'s')
