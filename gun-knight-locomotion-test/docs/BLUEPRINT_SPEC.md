# Gun-Knight: blueprint specification and bill of materials

Scale: 1 unit = 1 m. Every part below is its own named mesh in `knight.glb`.
Moving parts have their pivot at the real hinge or pin, and their motion
axis is given in the part's own frame (X right, Y up, Z toward the muzzle /
forward).

Sources (fetched December 2026): Wikipedia, "Winchester Model 1897",
"Webley Revolver", "Longsword", "Heater shield", "Plate armour", "Gauge
(firearms)", "Shotgun cartridge". Figures marked *(est.)* were not on those
pages. They are common reference values chosen for the model and are flagged
here so they are not mistaken for sourced numbers.

## 1. Main weapon: Knight's trench shotgun (after the Winchester 1897 trench gun)

| Spec | Value | Source |
| --- | --- | --- |
| Overall length | 997 mm (39.25 in) | Winchester Model 1897 |
| Barrel | 510 mm (20 in), 12 gauge | Winchester Model 1897 (riot/trench) |
| Bore | 18.5 mm (0.729 in) | Gauge (firearms) |
| Mass | 3.6 kg | Winchester Model 1897 |
| Magazine | 5-round tube under the barrel, +1 chambered | Winchester Model 1897 |
| Shell | 70 mm (2 3/4 in), brass head 12 mm high *(est.)*, rim 22.5 mm *(est.)* | Gauge (firearms) |
| Action | Slide (pump) with exposed hammer. Pulling the forend back ejects the shell and cocks the hammer; pushing it forward chambers a round. | Winchester Model 1897 |
| Trench fittings | Perforated heat shield over the barrel, bayonet lug, sling swivels | Winchester Model 1897 |
| Forend travel | 95 mm *(est.)* | |

The trench gun's heat shield is steel. Here it is brass with engraved bands, to
match the knight's trim. That is a deliberate style change; everything else
follows the 1897.

| # | Part | Material | Moves |
| --- | --- | --- | --- |
| 01 | receiver | gunmetal | |
| 02 | barrel (hollow, 18.5 mm bore) | gunmetal | |
| 03 | magazine_tube | gunmetal | |
| 04 | magazine_cap | brass | |
| 05 | forend (pump) | walnut | slides −Z 95 mm |
| 06 | action_bars (×2) | gunmetal | with the forend |
| 07 | bolt | gunmetal (bright) | slides −Z 95 mm and lifts 8 mm at the rear, as the 1897's bolt does |
| 08 | hammer | gunmetal | rotates about X, 0° to −38° (cocked) |
| 09 | trigger | gunmetal | rotates about X, 0° to 12° |
| 10 | trigger_guard | gunmetal | |
| 11 | heat_shield (perforated) | brass | |
| 12 | barrel_band | brass | |
| 13 | bayonet_lug | gunmetal | |
| 14 | front_bead | brass | |
| 15 | stock | walnut | |
| 16 | butt_plate | gunmetal | |
| 17 | sling_swivels (×2) | gunmetal | |
| 18 | shells (×5, in the tube), chambered shell | brass + red paper | ejected shells spin out at 3–4 m/s |

## 2. Sidearm: top-break revolver (after the Webley Mk VI)

| Spec | Value | Source |
| --- | --- | --- |
| Overall length | 286 mm (11.25 in) | Webley Revolver |
| Barrel | 150 mm (6 in) | Webley Revolver |
| Mass | 1.1 kg unloaded | Webley Revolver |
| Calibre | .455 (11.6 mm), 6-round cylinder | Webley Revolver |
| Action | Single and double action. Top-break: breaking it open works the extractor. | Webley Revolver |
| Hinge | At the front of the frame, below the cylinder axis *(est., not on the page)* | |

| # | Part | Material | Moves |
| --- | --- | --- | --- |
| 01 | frame | gunmetal | |
| 02 | barrel_with_rib (+ top strap) | gunmetal | breaks open about the hinge pin, 0° to 70° |
| 03 | hinge_pin | gunmetal | |
| 04 | barrel_latch | gunmetal | |
| 05 | cylinder (6 flutes) | gunmetal | turns 60° about Z per shot |
| 06 | extractor_star | gunmetal (bright) | |
| 07 | cartridges (×6) | brass | |
| 08 | hammer | gunmetal | rotates about X |
| 09 | trigger | gunmetal | rotates about X |
| 10 | trigger_guard | gunmetal | |
| 11 | grip_panels (×2) | walnut | |
| 12 | lanyard_ring | brass | |
| 13 | holster (moulded leather) + steel throat + strap | leather / gunmetal | spring-damped on the right rear hip |

## 3. Back weapon: longsword and scabbard

| Spec | Value | Source |
| --- | --- | --- |
| Overall length | 1150 mm (in the 100–140 cm range) | Longsword |
| Blade | 900 mm (Oakeshott XVIIIb: 90–107 cm) | Longsword |
| Grip | 230 mm (20–30 cm range) | Longsword |
| Mass | 1.5 kg (1.2–1.8 kg range) | Longsword |
| Blade width at the base | 50 mm *(est.)* | |
| Fuller | Along the first third of the blade (XVIa style) | Longsword |

| # | Part | Material |
| --- | --- | --- |
| 01 | blade (diamond section, fuller) | bright steel |
| 02 | cross_guard | gunmetal with brass terminals |
| 03 | grip_core + leather_wrap | leather |
| 04 | pommel (wheel) | brass |
| 05 | scabbard_body | dark leather |
| 06 | scabbard_locket (throat) | brass |
| 07 | scabbard_chape (tip) | brass |
| 08 | scabbard_bands (×2) | gunmetal |
| 09 | baldric_straps (shoulder to hip, front and back) | leather |

It rides diagonally across the back: hilt over the right shoulder, tip toward
the left hip. It is mounted on the backplate through the two bands, as a
pendulum about the upper band (±6° swing, spring-damped).

## 4. Gun-shield: heater shield with a concealed barrel

| Spec | Value | Source |
| --- | --- | --- |
| Construction | Thin wood faced with leather, braced with steel; held by a hand strap and a guige strap round the neck | Heater shield |
| Size | 600 mm wide × 780 mm tall *(est.)* | |
| Mass | 5.5 kg with the gun *(est.)* | |
| Concealed gun | Short 11.6 mm barrel, 120 mm long *(est.)*, fired through a port in the shield face | |

| # | Part | Material | Moves |
| --- | --- | --- | --- |
| 01 | face (curved heater, steel over wood) | gunmetal | |
| 02 | rim (rolled edge) | brass | |
| 03 | boss_plate (cross) | brass | |
| 04 | port_frame | gunmetal | |
| 05 | port_shutter | gunmetal | slides +Y 60 mm before firing |
| 06 | receiver_mount (inside) | gunmetal | |
| 07 | short_barrel | gunmetal | |
| 08 | breech_block | gunmetal | recoils −Z 12 mm |
| 09 | shock_bracket (spring) | gunmetal | |
| 10 | enarmes (forearm straps ×2) + hand grip | leather | |
| 11 | guige strap | leather | |
| 12 | rivets (×20) | gunmetal | |

## 5. Armour harness

| Spec | Value | Source |
| --- | --- | --- |
| Harness mass | 15–25 kg (well-tempered steel) | Plate armour |
| Plate thickness | 1.2–2.5 mm (breastplate thickest) *(est.)* | |
| Knight + kit | about 115 kg: 85 kg man, 22 kg harness, 3.6 kg shotgun, 1.5 kg sword, 1.1 kg revolver, 5.5 kg shield *(est.)* | |

The components are named as on the page: gorget, pauldrons, rerebraces,
couters, vambraces, gauntlets, cuirass (breastplate and backplate) with fauld,
tassets, cuisses, poleyns, greaves and sabatons.

Each plate is a rigid mesh on its bone, never skinned, so it cannot stretch.
Lames that overlap (pauldrons, fauld, tassets, sabatons) hang on hinge
springs at their top edge, with 2 mm clearance gaps. Each gets a hinge axis,
a swing limit (±8° to ±25°), a frequency and damping. At runtime they swing
with the body's motion and settle, and they are kept off the body by the limb
capsules.

| Group | Parts | Bone | Hinge |
| --- | --- | --- | --- |
| helm | skull, face_plate, visor_slit, brass_crest, breaths (vent holes) | head | |
| gorget | gorget_front, gorget_back | spine_03 | |
| cuirass | breastplate, backplate, side_straps | spine_03 | |
| fauld | fauld_1, fauld_2, fauld_3 | pelvis | top edge, ±8° |
| tassets | tasset_l/r_1, _2 | pelvis | top edge, ±25°, pushed by the thigh |
| pauldrons | pauldron_l/r_1 … _4 | upperarm (top lame clavicle) | lame edges, ±10° |
| arms | rerebrace, couter, vambrace (l/r) | upperarm / lowerarm | |
| gauntlets | cuff, back_of_hand, finger plates | hand / finger bones | |
| legs | cuisse, poleyn, greave (l/r) | thigh / calf | |
| feet | sabaton lames (l/r) | foot / ball | |
| soft | gambeson (quilted), mail coif, mail skirt, trousers | skinned | |
| gear | belt, buckle, satchel, ammo pouch, coiled rope + free tail, tabard strips | belt bones + runtime physics | |
