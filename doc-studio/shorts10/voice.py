"""voice.py SEED part parts [ids…] — the user's own voice (assets/me.wav, private, never in the repository)"""
import sys,time,torch,soundfile as sf;from pathlib import Path;from lines import L,spoken
H=Path(__file__).resolve().parent;s,p,n=map(int,sys.argv[1:4]);N=sys.argv[4:];O=H/'out/vo';torch.set_num_threads(4//n)
J=[(i,spoken(w)) for i,w in L if (not N or i in N) and not (O/f'{i}_{s}.wav').exists()][p::n]
from qwen_tts import Qwen3TTSModel
M=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base',device_map='cpu',dtype=torch.bfloat16);R=M.create_voice_clone_prompt(ref_audio=str(H/'assets/ref.wav'),x_vector_only_mode=True)
for k in range(0,len(J),3):
    P=J[k:k+3];t=time.time();torch.manual_seed(s);w,sr=M.generate_voice_clone(text=[x for _,x in P],language=['English']*len(P),voice_clone_prompt=R,temperature=.7,max_new_tokens=int(12.5*(3+max(len(x.split()) for _,x in P)/1.9)))
    for (i,_),q in zip(P,w): sf.write(str(O/f'{i}_{s}.wav'),q,sr,subtype='PCM_16')
    print(P[0][0],round(time.time()-t),flush=True)
