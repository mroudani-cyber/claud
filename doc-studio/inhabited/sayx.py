"""one more line in the same voice: sayx.py NAME SEED TEXT → out/vo/NAME.wav"""
import sys,glob,torch,soundfile as sf;from pathlib import Path
H=Path(__file__).resolve().parent;torch.set_num_threads(4);from qwen_tts import Qwen3TTSModel
M=Qwen3TTSModel.from_pretrained(glob.glob('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*')[0],device_map='cpu',dtype=torch.bfloat16);torch.manual_seed(int(sys.argv[2]))
w,sr=M.generate_voice_clone(text=[sys.argv[3]],language=['English'],voice_clone_prompt=M.create_voice_clone_prompt(ref_audio=str(H/'assets/ref2.wav'),ref_text=(H/'assets/ref2.txt').read_text().strip()),max_new_tokens=60);sf.write(H/f'out/vo/{sys.argv[1]}.wav',w[0],sr)
