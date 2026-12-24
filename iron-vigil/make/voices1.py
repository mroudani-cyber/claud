# voices1.py : Mission 1 "First Rain". python3 voices1.py <folder for raw takes> -> game/snd/vo/<name>.wav + game/vo.json ( who, words, seconds )
import sys, os, json, numpy as np, wave, subprocess, concurrent.futures as cf
import voices; from voices import take
HERE = os.path.dirname( os.path.abspath( __file__ ) ); OUT = os.path.join( HERE, '..', 'game', 'snd', 'vo' )
K, Q, B, M, H, J = 'low, deep, quiet, close to the microphone, unhurried', 'calm, controlled military commander on a radio, a woman in her fifties', 'whispering, weak, wounded, breathing hard', 'frightened whispering mother, trying not to wake a child', 'soldier, hard, low, through a mask', 'soldier shouting in a fight, short, loud'
L = dict(
 q01=( 'selene', Q, 'Knight, this is Queen. I have you at the door. Time is oh seven forty.' ),
 k01=( 'rehn', K, "I'm in." ),
 q02=( 'selene', Q + ', dry', 'Eight homes, Tomas. Most of them are awake, and pretending not to be. One of them is Brandt.' ),
 k02=( 'rehn', K, 'Which one?' ),
 q03=( 'selene', Q, 'The bell that says temporary. Second floor, on the left. And you are not the first. Halberd went in four minutes ago.' ),
 k03=( 'rehn', K, "Then I'm late." ),
 h01=( 'jordan', H, 'Check the family. Maybe he paid them.' ),
 h02=( 'ethan', H, "It's locked." ),
 h03=( 'jordan', H + ', bored, cruel', 'Then knock with your foot.' ),
 w01=( 'hannah', M, "Please. Please, there's a child in here. We don't know him. We don't know anybody." ),
 k04=( 'rehn', K + ', gentle', 'Is anyone hurt?' ),
 w02=( 'hannah', M, 'No. No... Who are you?' ),
 k05=( 'rehn', K + ', gentle', 'Get into the bathtub, all of you. Stay below the rim until it is quiet.' ),
 w03=( 'hannah', M, "The man upstairs. He doesn't sleep. He walks. All night, he just walks." ),
 q04=( 'selene', Q, "That was loud. Police are eleven minutes out, and they won't know whose side you are on." ),
 k06=( 'rehn', K, 'Eleven is enough.' ),
 h04=( 'ethan', H, "He's not here. The bed is still warm." ),
 h05=( 'jordan', H, 'Find the drives. Then find him.' ),
 q05=( 'selene', Q, 'Look around you. What was he working on?' ),
 k07=( 'rehn', K + ', slow', 'The Moon.' ),
 q06=( 'selene', Q + ', puzzled', 'Say again?' ),
 k08=( 'rehn', K + ', reading, slow', 'Thirty-one flights. Vale told the world... twelve.' ),
 b01=( 'adrian2', B + ', behind a door', "If you're going to do it... do it through the door." ),
 k09=( 'rehn', K + ', gentle', 'Ilya Brandt. My name is Rehn.' ),
 b02=( 'adrian2', B + ', surprised', 'Rehn? Like... Elin Rehn?' ),
 k10=( 'rehn', K, 'My wife.' ),
 b03=( 'adrian2', B + ', almost laughing, almost crying', "Then she doesn't know. Oh God. She doesn't know what she built." ),
 b04=( 'adrian2', B, "They got me on the stairs. It's all right. It stopped hurting." ),
 k11=( 'rehn', K + ', gentle', "Don't talk." ),
 b05=( 'adrian2', B + ', dry little laugh', "It's the only thing I have left to do." ),
 b06=( 'adrian2', B + ', urgent', "The mirrors. They're not for power. It's a lens. He calls it Lantern. It doesn't launch. It doesn't fly. You only see it... when it's already there." ),
 k12=( 'rehn', K + ', harder', "What's the target?" ),
 b07=( 'adrian2', B, 'What do you do... when two hundred people in one room are about to make peace?' ),
 b08=( 'adrian2', B + ', fading', 'What time is it?' ),
 k13=( 'rehn', K, 'Seven fifty-eight.' ),
 b09=( 'adrian2', B + ', fading, last breath', 'Go up. Go up... and look.' ),
 k14=( 'rehn', 'low, deep, urgent, commanding', 'Queen. The summit hall. Get them out. Get them out now!' ),
 q07=( 'selene', Q + ', alarmed', "Tomas, there are two hundred people in there, I can't just..." ),
 k15=( 'rehn', 'low, deep, shouting, desperate', 'Hanna! Now!' ),
 q08=( 'selene', Q + ', shaken, quiet', 'Knight... I lost the hall. I lost everything. Tell me what you see.' ),
 k16=( 'rehn', K + ', empty, shaken, very slow', "Nothing. There's nothing there." ),
 # what the others shout; two voices each
 contact_0=( 'ethan', J, 'Contact! Contact front!' ), contact_1=( 'jordan', J, "There! He's right there!" ), contact_2=( 'ethan', J, "It's him! It's the Knight!" ),
 noise_0=( 'jordan', H, 'Did you hear that?' ), noise_1=( 'ethan', H, 'Movement. Over there.' ), noise_2=( 'jordan', H, 'Quiet. Listen.' ),
 reload_0=( 'ethan', J, 'Reloading!' ), reload_1=( 'jordan', J, 'Changing magazine!' ),
 lost_0=( 'ethan', J, 'I lost him!' ), lost_1=( 'jordan', J, 'Where is he? Where is he?' ),
 push_0=( 'jordan', J, 'Moving up!' ), push_1=( 'ethan', J, 'On him! Go, go!' ),
 flank_0=( 'ethan', J, 'Going around!' ), flank_1=( 'jordan', J, 'Other side! Take the other side!' ),
 search_0=( 'jordan', H, "Check the corners. He's still in here." ), search_1=( 'ethan', H, 'Room by room. Slowly.' ),
 breach_0=( 'jordan', J, 'Door! Go!' ), breach_1=( 'ethan', J, 'Breaching!' ),
 hurt_0=( 'ethan', J + ', in pain', "Ah! I'm hit!" ), hurt_1=( 'jordan', J + ', in pain', 'Argh! My leg!' ), hurt_2=( 'ethan', J + ', in pain', 'Agh!' ),
 down_0=( 'jordan', J, 'Man down! Man down!' ), down_1=( 'ethan', J, 'He got Reiss!' ), down_2=( 'jordan', J, "He's down! Watch it!" ),
)
WHO = dict( k='REHN', q='QUEEN', b='BRANDT', w='WOMAN', h='HALBERD' )
# pitch: how much lower than the take; room: which way it is heard
PITCH = dict( k=.90, q=.95, b=1.0, w=1.0, h=.88 )
def far( n ): return n[ 0 ] in 'kqbwh' and n[ 1:3 ].isdigit()
def load( f ):
	r = subprocess.run( [ 'ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '44100', '-' ], capture_output=True ).stdout; return np.frombuffer( r, np.float32 ).copy()
def filt( n ):  # lower without slower; then what the way to the ear does to it
	k = n[ 0 ] if far( n ) else 'h'; p = PITCH[ k ] if far( n ) else ( .86, .94, .80 )[ int( n[ -1 ] ) ]
	a = f'rubberband=pitch={ p }:formant=shifted,highpass=f=55'
	if k == 'k': a += ',equalizer=f=115:t=q:w=1:g=4.5,equalizer=f=300:t=q:w=1.2:g=-2,equalizer=f=1150:t=q:w=3:g=2.5,equalizer=f=2600:t=q:w=1:g=2,lowpass=f=9000,acompressor=threshold=-22dB:ratio=3.5:attack=4:release=90:makeup=3,aecho=1:.32:5|11:.22|.13'   # inside a closed helm: close, dark, a little shell round it
	if k == 'q': a += ',highpass=f=280,lowpass=f=3500,equalizer=f=1700:t=q:w=1:g=4,acompressor=threshold=-26dB:ratio=6:attack=2:release=60:makeup=5,acrusher=bits=11:mode=log:mix=.25'   # in his ear
	if k == 'h': a += ',highpass=f=150,equalizer=f=900:t=q:w=1.4:g=4,lowpass=f=5200,acompressor=threshold=-20dB:ratio=4:attack=3:release=70:makeup=3,aecho=1:.25:7|16:.2|.1'   # mask and small speaker
	if n in ( 'w01', 'w02', 'w03', 'b01', 'b02', 'b03' ): a += ',lowpass=f=1500,equalizer=f=220:t=q:w=1:g=4'   # through a door
	return a
def work( n, f ):
	g = f'{ OUT }/{ n }.wav'; subprocess.run( [ 'ffmpeg', '-v', 'error', '-y', '-i', f, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,' + filt( n ) + ',loudnorm=I=-18:TP=-1.5:LRA=7', '-ar', '44100', '-ac', '1', '-sample_fmt', 's16', g ], check=True )
	w = wave.open( g ); return round( w.getnframes() / w.getframerate(), 2 )
if __name__ == '__main__':
	R = sys.argv[ 1 ]; os.makedirs( R, exist_ok=True ); os.makedirs( OUT, exist_ok=True ); voices.V[ 'adrian2' ] = voices.V[ 'ethan' ]; voices.L.update( L ); ns = sys.argv[ 2: ] or list( L ); O = {}
	with cf.ThreadPoolExecutor( 3 ) as ex:
		for n, f in ex.map( lambda n: take( n, R ), ns ):
			if f is None: print( n, 'NO TAKE' ); continue
			t = work( n, f ); O[ n ] = dict( who=WHO[ n[ 0 ] ] if far( n ) else '', say=L[ n ][ 2 ], t=t ); print( n, t, 's', flush=True )
	p = os.path.join( HERE, '..', 'game', 'vo.json' ); A = json.load( open( p ) ) if os.path.exists( p ) else {}; A.update( O ); json.dump( { k: A[ k ] for k in L if k in A }, open( p, 'w' ), indent=0, ensure_ascii=False )
