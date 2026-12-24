# voices.py <folder for raw takes> [name ...] : asks Fish Audio's official voices for every line and keeps the clean takes. Rooms, radios and distances are added later, in the mix
import sys, os, json, hashlib, subprocess, time, concurrent.futures as cf
SR = 44100
V = dict( rehn='bf322df2096a46f18c579d0baa36f41d', elin='933563129e564b19a115bedd57b7406a', laura='e3cd384158934cc9a01029cd7d278634', ethan='536d3a5e000945adb7038665781a4aca', jordan='79d0bd3e4e5444b18f7b6d89b5927bf1', hannah='9a9cf47702da476aa4629e2506d4a857', selene='b347db033a6549378b48d00acb0d06cd' )
L = dict(  # name: ( voice, how, words )
 # the opening film
 k1=( 'rehn', 'low, tired, close to the microphone, slow', 'They will tell you... it began with a missile.' ),
 k2=( 'rehn', 'low, flat, certain', "It didn't." ),
 k3=( 'rehn', 'low, quiet, bitter', 'It began... with a signature.' ),
 v1=( 'jordan', 'calm, warm, persuasive, a rich man speaking on a stage', 'Every war in history was two hands... on two triggers.' ),
 v2=( 'jordan', 'softly, smiling, almost kind', 'I am only offering one.' ),
 f1=( 'hannah', 'laughing, excited, talking over a noisy crowd', 'Okay, okay, say something! Say something for the future!' ),
 f2=( 'ethan', 'laughing, happy, talking over a noisy crowd', "Uh, hi, future! They're signing it. Tonight. It's actually over!" ),
 f3=( 'elin', 'laughing, out of breath, happy', 'Hold it higher, you cut my head off!' ),
 f4=( 'hannah', 'confused, smile fading', "Wait... is yours doing that too?" ),
 f5=( 'elin', 'reading aloud, voice getting small, frightened', '"This is not a drill." ... What is this?' ),
 f6=( 'ethan', 'frightened, whispering at first then shouting', "Look up. Guys... look up!" ),
 d1=( 'selene', 'police dispatcher on the radio, urgent but controlled', 'All units, all units. This is not an exercise. Get them off the square. Get everyone off the square!' ),
 n1=( 'laura', 'news anchor on the radio, losing her calm', "...if you are near a window, move away from it. I repeat, move away from... oh my God. The lights. The lights are going out across the whole..." ),
 r1=( 'hannah', 'running, out of breath, terrified, shouting', "Don't stop! Don't stop! Come on!" ),
 r2=( 'hannah', 'gasping, coughing, terrified, whispering', 'Please... please...' ),
 k4=( 'rehn', 'calm, gentle, close, through a helmet', 'Up. Stay behind me.' ),
 k5=( 'rehn', 'commanding, loud, steady, like an oath', 'When the wall falls!' ),
 w1=( 'ethan', 'soldier shouting an oath in one voice with others, hard', 'I am the wall!' ),
 w2=( 'jordan', 'soldier shouting an oath in one voice with others, hard', 'I am the wall!' ),
 w3=( 'selene', 'soldier shouting an oath in one voice with others, hard', 'I am the wall!' ),
 w4=( 'rehn', 'soldier shouting an oath in one voice with others, hard', 'I am the wall!' ),
 h1=( 'ethan', 'helicopter pilot on the radio, quiet, shaken', 'Vigil, this is Heron Two. I have... thousands on the bridge. All of them moving west.' ),
 h2=( 'ethan', 'helicopter pilot on the radio, puzzled', 'And I count forty-four going east.' ),
 h3=( 'selene', 'radio operator, short', 'Say again, Heron? Who is going east?' ),
 h4=( 'ethan', 'helicopter pilot on the radio, awed, quiet', "They're walking... toward it." ),
 v3=( 'jordan', 'calm, soft, final, almost a whisper', 'Peace is not signed, Commander. It is switched on.' ),
)
def take( n, R ):
	w, how, t = L[ n ]; h = hashlib.md5( ( w + how + t ).encode() ).hexdigest()[ :8 ]; f = f'{ R }/{ n }_{ h }.wav'
	if os.path.exists( f ) and os.path.getsize( f ) > 9000: return n, f
	j = json.dumps( dict( text=f'[{ how }] { t }', reference_id=V[ w ], format='wav', sample_rate=SR, normalize=True, latency='normal' ) )
	for i in range( 5 ):
		subprocess.run( [ 'curl', '-s', '-m', '60', '-X', 'POST', 'https://api.fish.audio/v1/tts', '-H', 'content-type: application/json', '-H', 'model: s2.1-pro-free', '--data-binary', '@-', '-o', f ], input=j.encode() )
		if os.path.exists( f ) and os.path.getsize( f ) > 9000: return n, f
		time.sleep( 3 + 4 * i )
	return n, None
if __name__ == '__main__':
	R = sys.argv[ 1 ]; os.makedirs( R, exist_ok=True ); ns = sys.argv[ 2: ] or list( L )
	with cf.ThreadPoolExecutor( 3 ) as ex:
		for n, f in ex.map( lambda n: take( n, R ), ns ): print( n, f and round( ( os.path.getsize( f ) - 44 ) / 2 / SR, 2 ), 's' )
