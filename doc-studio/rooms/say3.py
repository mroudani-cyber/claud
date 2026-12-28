"""every line in its own mood; two takes of each"""
import sys,time,glob,torch,soundfile as sf;from pathlib import Path
H=Path(__file__).resolve().parent;A=H.parent/'inhabited/assets';torch.set_num_threads(3);from qwen_tts import Qwen3TTSModel
L=[('a','story',"In twenty ten, a player walks through his own world... and finds rooms."),('b','low',"He says he never built them."),('c','bright',"Chests. Torches. And an unfinished bridge, pointing straight at his house!"),('d','bright',"People called it fake."),('e','low',"Then, another player said he had them too."),('f','low',"In a different world.")]
ONE=[('g','bright',"The chests... the torches..."),('h','bright',"and an unfinished bridge, pointing straight at his house!")] if '-c' in sys.argv else None;torch.set_num_threads(4)
M=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16);tx=(A/'ref2.txt').read_text().strip()
P={m:M.create_voice_clone_prompt(ref_audio=str(H/f'out/ref_{m}.wav'),ref_text=tx)[0] for m in('story','low','bright')}
for s in [int(q) for q in sys.argv[1:] if q!='-c']:
    t0=time.time();torch.manual_seed(s);Q=L*2 if not ONE else [q for q in ONE for _ in range(2)];w,sr=M.generate_voice_clone(text=[q[2] for q in Q],language=['English']*len(Q),voice_clone_prompt=[P[q[1]] for q in Q],max_new_tokens=85,temperature=1.0,top_p=.95)
    for i,(q,y) in enumerate(zip(Q,w)): sf.write(H/f"out/vo/t{q[0]}{s}{'xy'[i//6 if not ONE else i%2]}.wav",y,sr)
    print('done',s,round(time.time()-t0),[round(len(q)/sr,1) for q in w],flush=True)
