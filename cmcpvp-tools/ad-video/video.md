# CMCPVP ad: storyboard

1920x1080, 30 fps, 54 s (1620 frames). Red / white / black, Teko + Inter.
Every claim comes from the real server (ad.md, the website). No server IP anywhere.
End card: cmcpvp.netlify.app and discord.gg/6UTcmJWDhM.

Easing used throughout:
- `snap`  = bezier(0.16, 1, 0.3, 1)   entrances, camera pushes
- `whip`  = bezier(0.7, 0, 0.2, 1)    camera whips between scenes
- `drift` = linear                     slow camera drift so nothing is ever still

Camera: every scene is a CSS 3D stage (perspective 1400px). The "camera" is a wrapper
that translates/rotates the whole stage; layers sit at different translateZ so they
parallax. Focus pulls are a blur() on out-of-focus layers that eases to 0 on the subject.

| # | Time | Frames | Picture | Camera | VO | Audio cue |
|---|------|--------|---------|--------|----|-----------|
| 1 | 0.0-4.5 | 0-135 | Black. Embers. A thick 3D diamond sword spins out of the dark, a red slash cuts the frame, the CMCPVP logo slams in. | Push in z -600 to 0 (snap), slight roll 6deg to 0 | "This is CMCPVP." (1.2 s) | Riser 0-1.2 s, impact + sub drop on logo (f 60) |
| 2 | 4.5-11 | 135-330 | Version numbers 1.8 ... 1.21 fly past on a z-tunnel, then "ONE SERVER. EVERY VERSION." with CRACKED + PREMIUM chips. | Dolly forward through the tunnel (drift), whip out at end | "One server. Every version. From one point eight to one point twenty-one, cracked or premium." | Whoosh per number, hit on headline |
| 3 | 11-20 | 330-600 | 8 kit icons on a 3D ring (sword, axe, mace, crystal, UHC, pot, neth pot, sumo). Each comes to front with focus pull and its name. | Orbit ring 360deg (snap per stop), depth of field | "Eight kits. Sword, axe, mace, crystal, UHC, pot, neth pot and sumo. Pick your fight." | Tick per kit, swell |
| 4 | 20-30 | 600-900 | 3D Minecraft player on a block staircase; tiers LT5 to HT1 light up as he climbs. Elo counter ticks. | Crane up the staircase, rotate 25deg around | "Queue ranked. Climb the ladder. Earn your tier in official tier tests, from LT5 all the way to HT1." | Rising arp, hit on HT1 |
| 5 | 30-38 | 900-1140 | Four 3D cards fan out: FFA, PARTIES, BOTS, KIT EDITOR, each with real item art. | Truck left to right across the fanned cards | "FFA with no queue. Parties with your friends. Practice bots and a full kit editor." | Card flips |
| 6 | 38-46 | 1140-1380 | The real website on a tilted 3D screen (home, then client page), Matrex Client logo. | Dolly + tilt from 30deg to 8deg, focus pull to screen | "Track the tiers live on our website, grab the free Matrex Client, and join us on Discord." | Soft whoosh |
| 7 | 46-54 | 1380-1620 | End card: logo, "GET IN THE QUEUE", website + Discord. Floating items orbit behind. | Slow push in (drift) | "CMCPVP. Get in the queue." | Big hit, tail out |

Music: original synth bed generated in `audio/make_music.py` (128 BPM, kick on every beat,
sub bass, a bright arp from scene 4). Ducks under the voice.
