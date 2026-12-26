"""the narrators that can tell a film, all free and with preset or designed voices (nobody is cloned)"""
import re
HOW="Documentary narrator telling a true story to one person. Calm, relaxed and curious, natural conversational pace, small pauses, not an advertisement."
def load(who,threads):
    import torch;torch.set_num_threads(threads);import soundfile as sf
    if who.startswith('kokoro_'):
        torch.jit.script=getattr(torch.jit,'script',lambda f,*a,**k:f);import numpy as np;from kokoro import KPipeline;v=who[7:];P=KPipeline(lang_code=v[0],repo_id='hexgrad/Kokoro-82M')
        def say(t,seed,out): w=np.concatenate([a.numpy() for _,_,a in P(t,voice=v,speed=.95)]);sf.write(str(out),w,24000);return len(w)/24000
        return say
    from qwen_tts import Qwen3TTSModel;kind='CustomVoice';M=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-'+kind,device_map='cpu',dtype=torch.bfloat16);v=who[5:]
    def say(t,seed,out): torch.manual_seed(seed);w,sr=M.generate_custom_voice(text=t,language='English',speaker=v,instruct=HOW);sf.write(str(out),w[0],sr,subtype='PCM_16');return len(w[0])/sr
    return say
