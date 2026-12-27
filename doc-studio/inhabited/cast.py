"""cast.py design|own SEEDS…  designed voices for the characters (nobody real); the narrator is the owner's own voice, at their request, private"""
import sys,os,time,glob,torch,soundfile as sf;from pathlib import Path;from lines import *
H=Path(__file__).resolve().parent;O=H/'out/vo';torch.set_num_threads(4);from qwen_tts import Qwen3TTSModel
hub='/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-%s/snapshots/*';k=sys.argv[1];M=Qwen3TTSModel.from_pretrained(glob.glob(hub%('VoiceDesign' if k=='design' else 'Base'))[0],device_map='cpu',dtype=torch.bfloat16)
if k=='own': R=[('x',M.create_voice_clone_prompt(ref_audio=str(H/'assets/ref2.wav'),x_vector_only_mode=True)),('c',M.create_voice_clone_prompt(ref_audio=str(H/'assets/ref2.wav'),ref_text=(H/'assets/ref2.txt').read_text().strip()))]
for s in map(int,sys.argv[2:]):
    if k=='own':
        P=[(i,t) for i,w,t in L if w=='N']
        for n,r in R:
            t0=time.time();torch.manual_seed(s);w,sr=M.generate_voice_clone(text=[t for _,t in P],language=['English']*len(P),voice_clone_prompt=r,max_new_tokens=220)
            for (i,_),q in zip(P,w): sf.write(O/f'{i}_{n}{s}.wav',q,sr)
            print(n,s,round(time.time()-t0),flush=True)
    else:
        P=[(i,w,t) for i,w,t in L if w!='N'];t0=time.time();torch.manual_seed(s);w,sr=M.generate_voice_design(text=[t for *_,t in P],language=['English']*len(P),instruct=[ACT[a]+HOW[i] for i,a,_ in P],max_new_tokens=140)
        for (i,*_),q in zip(P,w): sf.write(O/f'{i}_{s}.wav',q,sr)
        print(s,round(time.time()-t0),flush=True)
