# Faults found by looking, and what became of them

Every room is looked at from two corners (`./tour.sh <out> 960 540`), every scene of the mission from the player's eyes (`playshot.sh`).

| Where | Fault | State |
|---|---|---|
| All storeys but the first | Both legs folded upwards into the body, so plates and pouches flew about (ground height was measured twice) | fixed |
| Everywhere indoors | Milky haze, rain falling in rooms | fixed |
| Roof | Metal black: its reflection was taken from inside the stairhead | fixed |
| City roofs | Sky showing through a slit under every gable | fixed |
| Brandt's desk | Screens, wall charts and orbit sheets blank: the game used an old picture sheet | fixed |
| Bedrooms | Blotchy light on the narrow frames of white wardrobes | fixed |
| Walls | Scribbled cracks, the same on every wall | fixed: one, faint |
| Vik's bath | Shower curtain bunched into a knot | fixed |
| Bedroom, child's room, small room | Bare walls | pictures, chest, baskets, ball |
| Mission end | Cloud too small and hidden behind the houses | fixed: true size, marched through |
| Enemies | Wore the Knight's goggles | fixed |
| Everywhere | Mirrors, chrome and glazed tiles black: the engine fades a room's reflection over a whole metre before the wall (`blend_distance`) | fixed: 5 cm |
| Kitchens, doors | Cloudy patches in the shine of paint and steel: roughness varied by 9 %, the highlight goes with its 4th power | fixed: 2 % |
| Ceilings | Scribbled cracks | fixed |
| Roof | Stairhead without a front wall, chimney bricks upright, thick black seams | fixed |
| Living rooms | Curtain blew through the armchair | fixed: stops at what stands before it, a real draught |
| Title screen | Camera never set up, restart after the end broken | fixed |
| Export | Second file missing from the installer; 1.3 GB of unused street air in memory | fixed |
| Beds | Hem of the blankets is jagged | open |
| Brandt | Hair like a cap | open, with the new heads |
| Enemies | Wear the Knight's armour, painted | open: own dark kit |
| Knight | Plates overlap by 5 to 10 mm when crouching and sprinting | open |
