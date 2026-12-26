"""the narrators that can tell a film, all free and with preset or designed voices (nobody is cloned)"""
import re
REF="In April of 2021, Dream uploaded a recording, and called it uncut. Twelve million people watched it, as proof that his videos were real. But five years later, a few people looked at the hunger bar, and found out that the recording had been cut."
HOW="Documentary narrator telling a true story to one person. Calm, relaxed and curious, natural conversational pace, small pauses, not an advertisement."
def load(who,threads):
    import torch;torch.set_num_threads(threads);import soundfile as sf
    if who.startswith('kokoro_'):
        torch.jit.script=getattr(torch.jit,'script',lambda f,*a,**k:f);import numpy as np;from kokoro import KPipeline;v=who[7:];P=KPipeline(lang_code=v[0],repo_id='hexgrad/Kokoro-82M')
        def say(t,seed,out): w=np.concatenate([a.numpy() for _,_,a in P(t,voice=v,speed=.95)]);sf.write(str(out),w,24000);return len(w)/24000
        return say
    from qwen_tts import Qwen3TTSModel
    if who=='warm':                                                         # a man who does not exist: designed from a description once (assets/narrator/warm.wav), then kept for every line
        from pathlib import Path;M=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base',device_map='cpu',dtype=torch.bfloat16);R=M.create_voice_clone_prompt(ref_audio=str(Path(__file__).parent/'assets/narrator/warm.wav'),ref_text=REF)
        def say(t,seed,out):
            torch.manual_seed(seed);w,sr=M.generate_voice_clone(text=t if isinstance(t,list) else [t],language=['English']*(len(t) if isinstance(t,list) else 1),voice_clone_prompt=R)
            for q,o in zip(w,out if isinstance(out,list) else [out]):
                sf.write(str(o),q,sr,subtype='PCM_16');e=M.create_voice_clone_prompt(ref_audio=(q,sr),x_vector_only_mode=True)[0].ref_spk_embedding;Path(str(o).replace('.tmp.wav','.same')).write_text('%.3f'%float(torch.nn.functional.cosine_similarity(e.flatten().float(),R[0].ref_spk_embedding.flatten().float(),dim=0)))      # is it still the same man?
            return sum(len(q) for q in w)/sr
        return say
    kind='CustomVoice';M=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-'+kind,device_map='cpu',dtype=torch.bfloat16);v=who[5:]
    def say(t,seed,out): torch.manual_seed(seed);w,sr=M.generate_custom_voice(text=t,language='English',speaker=v,instruct=HOW);sf.write(str(out),w[0],sr,subtype='PCM_16');return len(w[0])/sr
    return say
