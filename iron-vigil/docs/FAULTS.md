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
| Beds | Hem of the blankets is jagged | fixed: a sewn edge is stiffer than the cloth |
| Brandt | Hair like a cap | open, with the new heads |
| Enemies | Wear the Knight's armour, painted | open: own dark kit |
| Knight | Plates overlap by 5 to 10 mm when crouching and sprinting | open |
| Reflections | Smears of light on walls, ceilings, fridge; cloth looked like wet leather | fixed: rooms are taken from a free place, without glare and with the lamps held down |
| Kitchen clock | Square paper behind it, showed 2:41 | fixed |
| Soldiers | Both sides could stand with blocked barrels for ever; ran out of rounds | fixed: he looks for a place from which he can shoot |
| Fallen soldiers | A limb may slide for some seconds before it rests (at most 9 s) | open, small |

## Mission 2, "The Long Street"

| Where | Fault | State |
|---|---|---|
| Side street | Closed by houses back to back; vehicles would have driven through a brick wall | fixed: street, gate house and yard are open |
| Wet ground | White crumbs of snow | fixed: water lies by the real height of the ground, detail fades with distance |
| Street mouth | Respawn in the open, shot again at once | fixed: behind cover, three seconds of mercy, damage softens after several deaths |
| After many deaths | "Too many bodies" | fixed: fallen men out of sight are cleared |
| Quay | White out: no light measured there | fixed: the last exposure is kept |
| Bridge | People still on it when it is blown | fixed: she waits until it is empty |
| People | Skin through collars and hoods | fixed: the skin gives way under the cloth, in every frame |
| People | Rucksack straps in loops off the shoulders, a flap through the jacket | fixed: strap, sack and scarf ends lie on the cloth as it lies in every frame |
| People | Clothes without seams | fixed: seams, hems, cuffs, cords |
| Allies on the bridge | Wear the Knight's parade armour | open, with the soldiers' kits |
