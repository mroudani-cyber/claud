"""the spoken end of the clips.   endline.py → prints the take's key"""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent/'dream'));import voice
for l in ('The full story is coming to YouTube soon. The channel is called M.C. Case.','The full story is coming to this channel soon.'): print(*voice.one(l))
