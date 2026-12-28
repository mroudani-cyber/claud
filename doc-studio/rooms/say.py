"""say.py x|c SEEDS… : the whole text in one breath, so the melody belongs together (the owner's voice, private)"""
import sys,time,glob,torch,soundfile as sf;from pathlib import Path
H=Path(__file__).resolve().parent;A=H.parent/'inhabited/assets';torch.set_num_threads(4);from qwen_tts import Qwen3TTSModel
TEXT="In twenty ten, a player walks through his own world, and finds rooms. He says he never built them. Chests. Torches. And an unfinished bridge, pointing straight at his house. People called it fake. Then, another player said he had them too. In a different world."
M=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16)
k=sys.argv[1];a=str(A/'ref2.wav');P=M.create_voice_clone_prompt(ref_audio=a,x_vector_only_mode=True) if k=='x' else M.create_voice_clone_prompt(ref_audio=a,ref_text=(A/'ref2.txt').read_text().strip())
for s in map(int,sys.argv[2:]):
    t0=time.time();torch.manual_seed(s);w,sr=M.generate_voice_clone(text=[TEXT]*3,language=['English']*3,voice_clone_prompt=P,max_new_tokens=330,temperature=1.0,top_p=.95)
    for i,q in enumerate(w): sf.write(H/f'out/vo/{k}{s}{"abc"[i]}.wav',q,sr)
    print(k,s,round(time.time()-t0),[round(len(q)/sr,1) for q in w],flush=True)
