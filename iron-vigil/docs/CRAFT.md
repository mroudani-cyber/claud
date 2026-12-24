# How this game is built
Notes from the research and what they decided. Sources at the end.

## Light
- Call of Duty lights its worlds with precomputed light: path-traced lightmaps with direction for still things, a grid of light probes for moving things, box-projected reflection probes that are scaled by the local baked light so nothing glows in a dark corner, and volumetric fog on top. We do the same: Cycles traces, our shader reads.
- Three light directions per lightmap point (radiosity normal mapping), so relief in walls and floors answers to baked light. That is what makes textures stand out.
- Three layers per room: the world outside, the room's own lamps, the rest of the home. Shoot a lamp, throw a breaker, and the room really goes dark.
- Lamps in real units (lumen, kelvin), exposure does the rest. Night: sodium and LED outside, warm lamps inside.

## Matter
- No asset libraries. Every surface is computed by our own code from how the real thing is made: bricks are laid, boards are sawn from trunks, cloth is woven.
- Colour stays inside measured ranges (dark coal 0.04, fresh white paint 0.8). Non-metals reflect about 4 %. Metals have no diffuse. What tells materials apart is roughness and its changes: finger marks, wear, damp.
- Two scales always: what the hand would feel, what the eye sees from the door.

## Hands and guns
- Head leads, gun follows. "Active idle": small quick muscle corrections, never the slow sway of a ship.
- A reload with rounds left and a reload from empty are different actions; magazines are real objects that leave and arrive; the sight stays on target when aiming.
- Weight per weapon: stiffness, lag, recoil and foot sound follow from kilograms.
- Body camera look: slightly wide lens, small free-aim zone, exposure that lags, but every curve smooth.

## Bodies
- Walk and run follow measured joint curves over the gait cycle, scaled by speed; feet are planted by inverse kinematics, the centre of mass stays over the feet, hips lead a turn, arms lag.
- Gestures: preparation, stroke, hold, return. The stroke lands on or just before the stressed syllable. Every word in a scene has an entry: hand, eyes, head, weight.
- Nobody loops. Breathing, gaze jumps and weight shifts are generated with their real timing.

## Clouds
- Voxel clouds after Guerrilla's Nubis³: a shaped density volume, eroded by billow and wisp noise, stepped by signed distance, with a precomputed light volume and multiple scattering. You can fly through them.

## Homes
- Every home belongs to somebody. First the person, then the furniture, then the mess.

## The loop
Build, play, look close, compare with the real thing, fix. After each new mission the ones before it are played again and improved.

## Sources
- [Rendering of Call of Duty: Infinite Warfare](https://www.activision.com/cdn/research/2017_DD_Rendering_of_COD_IW.pdf)
- [Hemispherical Lighting Insights](https://research.activision.com/publications/2024/05/hemispherical-lighting-insights), [Large-Scale Global Illumination in Call of Duty](https://research.activision.com/publications/2021/09/large-scale-global-illumination-in-call-of-duty)
- [Reflectometer Material Capture](https://research.activision.com/publications/2024/11/Reflectometer_Material_Capture)
- [Modern Warfare: animation and authenticity](https://blog.activision.com/call-of-duty/2019-07/Modern-Warfare-Initial-Intel-Detailing-Advancements-in-Animation-and-Authenticity)
- [Nubis³, SIGGRAPH 2023](https://advances.realtimerendering.com/s2023/Nubis%20Cubed%20(Advances%202023).pdf)
- [Prosody of co-speech gestures](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6137092/)
- [Rockstar on Euphoria in Red Dead Redemption 2](https://wccftech.com/rockstar-euphoria-evolved-rdr2/)
- [Unrecord: why it looks real](https://www.creativebloq.com/news/unrecord-is-an-optical-illusion)
