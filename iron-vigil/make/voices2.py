# voices2.py : Mission 2 "The Long Street". python3 voices2.py <folder for raw takes> [names] -> game/snd/vo/<name>.wav, added to game/vo.json
import sys, os, json, concurrent.futures as cf
import voices, voices1 as one; from voices import take; from voices1 import K, Q, H, J
R, O, I, C = 'big warm deep man on a radio, a former firefighter, loud over a crowd, friendly', 'old truck driver, gravelly, dry humour, out of breath', 'young woman, mechanic, quick, practical, out of breath from lifting', 'frightened, running, shouting over a crowd'
L = dict(
 q20=( 'selene', Q, "Knight, this is Queen. The Directorate thinks we burned their people. Their tanks were waiting. They crossed the north road nine minutes ago." ),
 k20=( 'rehn', K, 'How long until they are here?' ),
 q21=( 'selene', Q, 'Twenty minutes. There are four thousand people in these streets, and one bridge still standing. Get them over the Kastell.' ),
 k21=( 'rehn', K, 'Who holds the bridge?' ),
 q22=( 'selene', Q + ', a hint of a smile', 'Rook. He has six men, and a very loud voice.' ),
 k22=( 'rehn', K + ', almost amused', "That's enough." ),
 q23=( 'selene', Q, "I'm sending you something faster than your feet. Green truck, middle of the street. Be kind to the crew. They drove through the fire." ),
 o01=( 'jordan', O, 'Commander! Mind the ramp. She weighs more than my first house.' ),
 i01=( 'elin', I, 'Straps are off. Easy... easy... I have the front.' ),
 o02=( 'jordan', O, 'Three hundred and forty kilos. New battery. And she brakes now. Last time she did not brake.' ),
 k23=( 'rehn', K + ', dry', 'Last time, somebody shot the brake.' ),
 i02=( 'elin', I + ', dry', 'We know. We found the bullet. Oskar wears it round his neck.' ),
 o03=( 'jordan', O + ', then quiet and serious', 'For luck. Sir... what happened up there? At the hall?' ),
 k24=( 'rehn', K + ', heavy', "I'll tell you when I know. Your box is empty now. Take people back with you." ),
 i03=( 'elin', I + ', shouting to a crowd', 'You heard him! Doors stay open! Children first!' ),
 q24=( 'selene', Q + ', angry underneath', 'The square, Knight. Halberd is shooting into the crowd. They want the street empty, for themselves.' ),
 k25=( 'rehn', K + ', cold', 'They can have the street. Not the people.' ),
 k26=( 'rehn', K, 'The square is clear. Send them through.' ),
 q25=( 'selene', Q + ', urgent', 'Gun truck! North side of the square. Get behind stone!' ),
 k27=( 'rehn', 'low, deep, urgent', 'I see it.' ),
 q26=( 'selene', Q, 'That was the last of Halberd. Now the bad news. Tanks, west end. They are coming through the square.' ),
 r20=( 'ethan2', R, "Rook here, boss. The bridge is packed. Old people, prams, a man with a cello. I need four minutes!" ),
 k28=( 'rehn', K, 'You get four.' ),
 q27=( 'selene', Q, 'Infantry in front of the tanks. They are not Halberd, Tomas. They are soldiers. They think you did it.' ),
 k29=( 'rehn', K + ', sad', 'I know what they think.' ),
 r21=( 'ethan2', R + ', urgent', 'Halfway! Keep them off the street, boss!' ),
 r22=( 'ethan2', R + ', shouting', "Last hundred! That's everybody! Get out of there, boss! Now!" ),
 k30=( 'rehn', K, 'Moving.' ),
 r23=( 'ethan2', R + ', proud, quieter', "Everybody's over. The charges are set. On your word." ),
 k31=( 'rehn', K + ', slow, final', 'Do it.' ),
 q28=( 'selene', Q + ', quiet', 'Four thousand and eleven. Rook counted them.' ),
 k32=( 'rehn', K + ', tired, quiet', 'Who is missing?' ),
 q29=( 'selene', Q + ', careful, quiet', "Elin was on the list for the hall. She wasn't in it. Vale sent a plane for her, one hour before." ),
 k33=( 'rehn', K + ', realising, cold, very slow', 'Then he knew.' ),
 q30=( 'selene', Q + ', quiet, certain', 'Then he knew.' ),
 crowd_0=( 'hannah', C, "It's the Vigil! It's the Vigil! Go, go!" ), crowd_1=( 'ethan', C, 'This way! To the bridge!' ), crowd_2=( 'elin', C, "Take my hand! Don't let go!" ), crowd_3=( 'laura', C, 'Has anybody seen my son? Emil! Emil!' ), crowd_4=( 'jordan', C, 'Keep moving! Do not stop!' ), crowd_5=( 'hannah', C + ', sobbing', 'Thank you. Thank you!' ),
)
one.WHO.update( o='OSKAR', i='IDA', r='ROOK' ); one.PITCH.update( o=.93, i=1., r=.86, c=1. ); old = one.filt; far0 = one.far; one.far = lambda n: far0( n ) or n[ 0 ] in 'oir' and n[ 1:3 ].isdigit()
def filt( n ):
	if n[ 0 ] == 'r' and n[ 1:3 ].isdigit(): return 'rubberband=pitch=.86:formant=shifted,equalizer=f=130:t=q:w=1:g=5,highpass=f=170,lowpass=f=3600,equalizer=f=1500:t=q:w=1:g=3,acompressor=threshold=-24dB:ratio=5:attack=3:release=60:makeup=4,acrusher=bits=11:mode=log:mix=.2'
	if n.startswith( 'crowd' ): return 'highpass=f=140,equalizer=f=1400:t=q:w=1.2:g=2,aecho=1:.3:43|97:.16|.10'
	return old( n )
one.filt = filt
if __name__ == '__main__':
	Rw = sys.argv[ 1 ]; os.makedirs( Rw, exist_ok=True ); voices.V[ 'ethan2' ] = voices.V[ 'ethan' ]; voices.L.update( L ); ns = sys.argv[ 2: ] or list( L ); O_ = {}
	with cf.ThreadPoolExecutor( 3 ) as ex:
		for n, f in ex.map( lambda n: take( n, Rw ), ns ):
			if f is None: print( n, 'NO TAKE', flush=True ); continue
			t = one.work( n, f ); O_[ n ] = dict( who=one.WHO.get( n[ 0 ], '' ) if one.far( n ) else '', say=L[ n ][ 2 ], t=t ); print( n, t, 's', flush=True )
	p = os.path.join( one.HERE, '..', 'game', 'vo.json' ); A = json.load( open( p ) ); A.update( O_ ); json.dump( A, open( p, 'w' ), indent=0, ensure_ascii=False )
