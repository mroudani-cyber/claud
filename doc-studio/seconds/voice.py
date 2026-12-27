"""voice.py SEED [ids…] — the owner's own voice, asked for by them (assets/ref.wav, private, never in the repository) → out/vo/ID_SEED.wav"""
import sys,time,glob,torch,soundfile as sf;from pathlib import Path;from lines import L,spoken
H=Path(__file__).resolve().parent;s=int(sys.argv[1]);N=sys.argv[2:];O=H/'out/vo';torch.set_num_threads(int(__import__('os').environ.get('TH',2)))
J=sorted([(i,spoken(w)) for i,w in L if (not N or i in N) and not (O/f'{i}_{s}.wav').exists()],key=lambda x:len(x[1]))
from qwen_tts import Qwen3TTSModel
M=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16);R=M.create_voice_clone_prompt(ref_audio=str(H/'assets/ref.wav'),x_vector_only_mode=True)
for k in range(0,len(J),4):
    P=J[k:k+4];t=time.time();torch.manual_seed(s);w,sr=M.generate_voice_clone(text=[x for _,x in P],language=['English']*len(P),voice_clone_prompt=R,max_new_tokens=int(12.5*(3+max(len(x.split()) for _,x in P)/1.9)))
    for (i,_),q in zip(P,w): sf.write(str(O/f'{i}_{s}.wav'),q,sr,subtype='PCM_16')
    print([i for i,_ in P],round(time.time()-t),flush=True)
