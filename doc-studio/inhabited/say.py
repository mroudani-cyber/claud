"""say.py x|c SEEDS…  the narrator in whole paragraphs, so that the sentences belong together (the owner's own voice, at their request, private) → out/vo/P_kSEED.wav"""
import sys,time,glob,torch,soundfile as sf;from pathlib import Path;from lines import PAR
H=Path(__file__).resolve().parent;O=H/'out/vo';torch.set_num_threads(int(__import__('os').environ.get('TH',4)));from qwen_tts import Qwen3TTSModel
M=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16);k=sys.argv[1];a=str(H/'assets/ref2.wav')
R=M.create_voice_clone_prompt(ref_audio=a,x_vector_only_mode=True) if k=='x' else M.create_voice_clone_prompt(ref_audio=a,ref_text=(H/'assets/ref2.txt').read_text().strip())
for s in map(int,sys.argv[2:]):
    t0=time.time();torch.manual_seed(s);w,sr=M.generate_voice_clone(text=[t for _,t in PAR],language=['English']*len(PAR),voice_clone_prompt=R,max_new_tokens=330)
    for (i,_),q in zip(PAR,w): sf.write(O/f'{i}_{k}{s}.wav',q,sr)
    print(k,s,round(time.time()-t0),flush=True)
