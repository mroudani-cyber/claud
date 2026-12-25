import sys,json;sys.path.insert(0,'/home/user/claud/doc-studio/dream');import voice
T="In April of twenty twenty-one, Dream uploaded a recording, and called it uncut. Twelve million views. One long chase. But five years later, people looked closer. And the smallest thing on the screen, told a different story."
k,q,d,t,w=voice.one(T);print(k,q,d);print([(x['word'],round(x['start'],2),round(x['end'],2)) for x in json.loads((voice.VO/f'{k}.json').read_text())['words']])
open('assets/vo.txt','w').write(k)
import shutil;shutil.copy(voice.VO/f'{k}.mp3','assets/vo.mp3')
