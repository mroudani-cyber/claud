"""say2.py c|x SEED : the text in its three thoughts, two takes each"""
import sys,time,glob,torch,soundfile as sf;from pathlib import Path
H=Path(__file__).resolve().parent;A=H.parent/'inhabited/assets';torch.set_num_threads(4);from qwen_tts import Qwen3TTSModel
T=["In twenty ten... a player walks through his own world, and finds ROOMS. He says he NEVER built them.","Chests! Torches! And an unfinished bridge... pointing STRAIGHT at his house.","People called it fake. Then, ANOTHER player said he had them too! In a DIFFERENT world."]
M=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16);k=sys.argv[1];a=str(A/'ref2.wav')
P=M.create_voice_clone_prompt(ref_audio=a,x_vector_only_mode=True) if k=='x' else M.create_voice_clone_prompt(ref_audio=a,ref_text=(A/'ref2.txt').read_text().strip())
for s in map(int,sys.argv[2:]):
    t0=time.time();torch.manual_seed(s);w,sr=M.generate_voice_clone(text=T*2,language=['English']*6,voice_clone_prompt=P,max_new_tokens=125,temperature=1.15,top_p=.98)
    for i,q in enumerate(w): sf.write(H/f'out/vo/p{i%3+1}{k}{s}{"ab"[i//3]}.wav',q,sr)
    print(k,s,round(time.time()-t0),[round(len(q)/sr,1) for q in w],flush=True)
