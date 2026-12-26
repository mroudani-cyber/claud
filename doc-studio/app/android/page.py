"""python3 page.py OUT.html — the studio page, fed by the encrypted snapshot instead of a sign-in"""
import sys;from pathlib import Path
s=(Path(__file__).parent.parent/'index.html').read_text()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r("</style></head>","""#n-agent,#n-voice,#agent,#voice{display:none!important}</style><script>{
let ok;const D=new Promise(r=>ok=r);window.__data=d=>{window.__at=d.at;ok(d)};
const C=n=>({onSnapshot:f=>f({docs:(n||[]).map((d,i)=>({id:''+i,data:()=>d}))})});
window.claude={use:async n=>{if(n!=='mcp'&&n!=='db')return null;const d=await D;return n==='db'?{collection:c=>C(d[c]),doc:()=>({set:async()=>{throw Error('read only')}})}:{callTool:async(s,t,q)=>({payload:{status:'done',data:q.fields.includes('video_caption')?d.tiktok:q.fields.includes('video_title')?d.youtube:[{total_followers_count:d.followers,subscriber_count:d.subscribers}]}})}}};
}</script></head>""")
r("'Live, updated '+new Date().toLocaleTimeString('en',{hour:'2-digit',minute:'2-digit'})","'Updated '+new Date(window.__at).toLocaleString('en',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})")
r("Live from YouTube and TikTok. YouTube numbers can be two days late.","From YouTube and TikTok, refreshed about every six hours. YouTube numbers can be two days late.")
r("rendered in the cloud right now","rendered in the cloud")
r("Open this app while signed in to Claude, and allow it to use Windsor.ai.","Check your internet connection.")
r(".observe($('hill'));",".observe($('hill'));setTimeout(()=>{if(!window.__at)live('No connection yet, trying again',1)},9000);")
open(sys.argv[1],'w').write(s)
