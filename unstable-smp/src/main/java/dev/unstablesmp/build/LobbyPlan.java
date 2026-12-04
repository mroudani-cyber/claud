package dev.unstablesmp.build;

/**
 * Spawn lobby: an Italian hilltop piazza. Paving after Michelangelo's star on the
 * Campidoglio, an obelisk fountain like Piazza Navona, and a ring of marble pavilions with
 * oxidized-copper domes - one for each menu, with a clickable sign and a floating title.
 */
public final class LobbyPlan extends Plan {
    static final long SEED = 0x10BB7L;
    static final int PLAZA = 19, RING = 25;
    public final int[] spawn = {0, 1, 11};

    /** name, colour (text), command */
    static final String[][] STATIONS = {
        {"Characters", "gold", "/characters"}, {"Story", "light_purple", "/storymenu"}, {"Party Finder", "green", "/parties"},
        {"Squad Orders", "red", "/squad"}, {"Allies", "aqua", "/allies"}, {"Arena", "yellow", "/arena"},
        {"Kingdoms", "dark_purple", "/kingdoms"}, {"Main Menu", "white", "/menu"},
    };

    /** Darker shade of each colour so the sign text reads on oak. */
    static final java.util.Map<String, String> SIGN = java.util.Map.of("light_purple", "dark_purple", "green", "dark_green", "red", "dark_red",
        "aqua", "dark_aqua", "yellow", "gold", "white", "black");

    public LobbyPlan() {
        super(64);
        blend = 18;
        clearTo = 40;
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++) {
                double d = Math.hypot(x, z);
                int i = idx(x, z);
                double drop = smooth(RING + 5, r - 6, d) * (9 + 5 * fbm(x / 30.0, z / 30.0, SEED, 2)) + (fbm(x / 12.0, z / 12.0, SEED + 1, 2) - 0.5) * 2 * smooth(RING + 5, RING + 14, d);
                ground[i] = -(int) Math.round(drop);
                keep[i] = d < RING + 6;
            }
        piazza();
        fountain();
        for (int k = 0; k < STATIONS.length; k++) pavilion(k);
        colonnade();
        paths();
        greenery();
        title();
    }

    private void piazza() {
        for (int x = -RING - 4; x <= RING + 4; x++)
            for (int z = -RING - 4; z <= RING + 4; z++) {
                double d = Math.hypot(x, z), t = Math.atan2(z, x);
                if (d > RING + 3) continue;
                String b;
                if (d <= PLAZA) {
                    // Campidoglio-style rosette: twelve interlaced curves in light stone on dark
                    double v = d + 2.6 * Math.sin(12 * t) * Math.min(1, d / 8);
                    double w = d - 2.6 * Math.sin(12 * t) * Math.min(1, d / 8);
                    boolean line = Math.floorMod((int) Math.floor(v), 4) == 0 || Math.floorMod((int) Math.floor(w), 4) == 0;
                    b = d > PLAZA - 1 ? "minecraft:polished_diorite" : line ? "minecraft:polished_diorite" : "minecraft:polished_andesite";
                    if (d <= 2) b = "minecraft:chiseled_stone_bricks";
                } else if (d <= PLAZA + 2) {
                    b = "minecraft:smooth_stone";
                } else {
                    b = mix(x, 0, z, SEED, "minecraft:stone_bricks", "minecraft:stone_bricks", "minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:andesite");
                }
                set(x, 0, z, b);
                set(x, -1, z, "minecraft:stone");
                // two steps down to the inner piazza
                if (d > PLAZA + 2 && d <= RING + 3) set(x, 0, z, b);
            }
        // benches facing the fountain, between the pavilions
        for (int k = 0; k < 8; k++) {
            double t = (k + 0.5) * Math.PI / 4;
            for (int s = -1; s <= 1; s++) {
                double tt = t + s * 0.06;
                int x = (int) Math.round(Math.cos(tt) * (PLAZA - 3)), z = (int) Math.round(Math.sin(tt) * (PLAZA - 3));
                set(x, 1, z, "minecraft:spruce_stairs[facing=" + facing(Math.cos(t), Math.sin(t)) + "]");
            }
            int lx = (int) Math.round(Math.cos(t + 0.16) * (PLAZA - 3)), lz = (int) Math.round(Math.sin(t + 0.16) * (PLAZA - 3));
            set(lx, 1, lz, "minecraft:stone_brick_wall");
            set(lx, 2, lz, "minecraft:spruce_fence");
            set(lx, 3, lz, "minecraft:lantern[hanging=false]");
        }
    }

    private void fountain() {
        for (int x = -8; x <= 8; x++)
            for (int z = -8; z <= 8; z++) {
                double d = Math.hypot(x, z);
                if (d <= 6.4) {
                    set(x, 0, z, "minecraft:water");
                    set(x, -1, z, "minecraft:smooth_quartz");
                } else if (d <= 7.6) {
                    set(x, 0, z, "minecraft:smooth_quartz");
                    set(x, 1, z, "minecraft:smooth_quartz_slab[type=bottom]");
                }
            }
        // rock base with four spouts, then the obelisk
        for (int x = -2; x <= 2; x++)
            for (int z = -2; z <= 2; z++) {
                set(x, 0, z, "minecraft:chiseled_quartz_block");
                set(x, 1, z, Math.abs(x) == 2 || Math.abs(z) == 2 ? "minecraft:quartz_bricks" : "minecraft:chiseled_quartz_block");
                if (Math.abs(x) <= 1 && Math.abs(z) <= 1) set(x, 2, z, "minecraft:quartz_bricks");
            }
        for (int[] s : new int[][] {{3, 0}, {-3, 0}, {0, 3}, {0, -3}}) set(s[0], 1, s[1], "minecraft:water");
        for (int y = 3; y <= 4; y++) set(0, y, 0, "minecraft:chiseled_quartz_block");
        for (int y = 5; y <= 16; y++) set(0, y, 0, "minecraft:quartz_pillar[axis=y]");
        set(0, 17, 0, "minecraft:gold_block");
        set(0, 18, 0, "minecraft:lightning_rod[facing=up]");
        for (int[] c : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) {
            set(c[0], 3, c[1], "minecraft:quartz_stairs[facing=" + facing(-c[0], -c[1]) + "]");
            set(c[0], 16, c[1], "minecraft:quartz_slab[type=top]");
        }
    }

    private void pavilion(int k) {
        double t = k * Math.PI / 4 - Math.PI / 2; // first one due north
        int cx = (int) Math.round(Math.cos(t) * RING), cz = (int) Math.round(Math.sin(t) * RING);
        // platform
        for (int x = -4; x <= 4; x++)
            for (int z = -4; z <= 4; z++) {
                double d = Math.hypot(x, z);
                if (d <= 4.4) set(cx + x, 0, cz + z, d <= 3.4 ? "minecraft:polished_diorite" : "minecraft:smooth_quartz");
                if (d > 4.4) continue;
                for (int y = 1; y <= 9; y++) set(cx + x, y, cz + z, "minecraft:air");
            }
        // eight columns in a ring
        for (int c = 0; c < 8; c++) {
            double a = c * Math.PI / 4 + Math.PI / 8;
            int x = cx + (int) Math.round(Math.cos(a) * 3.6), z = cz + (int) Math.round(Math.sin(a) * 3.6);
            set(x, 1, z, "minecraft:chiseled_quartz_block");
            for (int y = 2; y <= 5; y++) set(x, y, z, "minecraft:quartz_pillar[axis=y]");
            set(x, 6, z, "minecraft:chiseled_quartz_block");
        }
        // ring beam and copper dome
        for (int x = -5; x <= 5; x++)
            for (int z = -5; z <= 5; z++) {
                double d = Math.hypot(x, z);
                if (d <= 4.6 && d > 3.0) set(cx + x, 7, cz + z, "minecraft:smooth_quartz");
                for (int y = 8; y <= 12; y++) {
                    double rr = 4.4 * Math.sqrt(Math.max(0, 1 - Math.pow((y - 7.6) / 4.6, 2)));
                    if (d <= rr && d > rr - 1.3) set(cx + x, y, cz + z, (x + z + y) % 5 == 0 ? "minecraft:weathered_cut_copper" : "minecraft:oxidized_cut_copper");
                }
            }
        set(cx, 13, cz, "minecraft:lightning_rod[facing=up]");
        set(cx, 6, cz, "minecraft:lantern[hanging=true]");
        set(cx, 7, cz, "minecraft:iron_chain[axis=y]");
        for (int y = 8; y <= 11; y++) if (get(cx, y, cz) == null) set(cx, y, cz, "minecraft:air");
        // a lectern-like pedestal with the sign facing the fountain
        int px = cx - (int) Math.round(Math.cos(t) * 1.5), pz = cz - (int) Math.round(Math.sin(t) * 1.5);
        set(px, 1, pz, "minecraft:chiseled_quartz_block");
        int rot = Math.floorMod((int) Math.round((Math.atan2(-Math.cos(t), Math.sin(t)) / (2 * Math.PI)) * 16) + 8, 16);
        String[] s = STATIONS[k];
        set(px, 2, pz, "minecraft:air");
        command(px, 2, pz, "setblock %X %Y %Z minecraft:oak_sign[rotation=" + rot + "]{front_text:{messages:["
            + "{text:\"» CLICK «\",color:\"dark_gray\",click_event:{action:\"run_command\",command:\"" + s[2] + "\"}},"
            + "{text:\"" + s[0] + "\",color:\"" + SIGN.getOrDefault(s[1], s[1]) + "\",bold:true},"
            + "{text:\"" + s[2] + "\",color:\"gray\"},{text:\"\"}]}} replace");
        command(cx, 3, cz, "summon minecraft:text_display %X %Y %Z {billboard:\"center\",text:{text:\"" + s[0] + "\",color:\"" + s[1]
            + "\",bold:true},background:0,shadow:1b,transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.6f,1.6f,1.6f]},Tags:[\"usmp_build\"]}");
    }

    /** Low balustrade on the edge of the terrace with gaps for the pavilions and the four stairways. */
    private void colonnade() {
        for (int x = -RING - 4; x <= RING + 4; x++)
            for (int z = -RING - 4; z <= RING + 4; z++) {
                double d = Math.hypot(x, z);
                if (d < RING + 2.5 || d > RING + 3.5) continue;
                if (Math.abs(x) <= 2 || Math.abs(z) <= 2) continue; // stairways N/E/S/W
                boolean nearPav = false;
                for (int k = 0; k < 8; k++) {
                    double t = k * Math.PI / 4 - Math.PI / 2;
                    if (Math.hypot(x - Math.cos(t) * RING, z - Math.sin(t) * RING) < 5.5) nearPav = true;
                }
                if (nearPav) continue;
                set(x, 1, z, Math.floorMod(x * 3 + z * 7, 5) == 0 ? "minecraft:quartz_pillar[axis=y]" : "minecraft:diorite_wall");
                set(x, 2, z, "minecraft:smooth_quartz_slab[type=bottom]");
            }
    }

    /** Four stairways down the hill and gravel paths beyond. */
    private void paths() {
        for (int[] dir : new int[][] {{0, 1}, {0, -1}, {1, 0}, {-1, 0}}) {
            for (int s = RING + 3; s <= r - 4; s++) {
                for (int w = -2; w <= 2; w++) {
                    int x = dir[0] * s + (dir[0] == 0 ? w : 0), z = dir[1] * s + (dir[1] == 0 ? w : 0);
                    int g = groundAt(x, z);
                    String b = Math.abs(w) == 2 ? "minecraft:stone_bricks" : (s % 5 == 0 ? "minecraft:polished_andesite" : "minecraft:gravel");
                    if (Math.abs(w) == 2 && s < RING + 12) set(x, g + 1, z, "minecraft:cypress".equals("") ? "" : "minecraft:air");
                    top[idx(x, z)] = b.equals("minecraft:gravel") ? "minecraft:gravel" : b;
                }
            }
        }
    }

    private void greenery() {
        // cypress avenue along the stairways, olive groves on the slopes
        for (int[] dir : new int[][] {{0, 1}, {0, -1}, {1, 0}, {-1, 0}})
            for (int s = RING + 7; s <= r - blend - 4; s += 5)
                for (int side : new int[] {-4, 4}) {
                    int x = dir[0] * s + (dir[0] == 0 ? side : 0), z = dir[1] * s + (dir[1] == 0 ? side : 0);
                    Nature.cypress(this, x, z, SEED + x * 13L + z);
                }
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++) {
                double d = Math.hypot(x, z);
                if (d < RING + 6 || edge(x, z) < blend + 3) continue;
                if (Math.abs(x) <= 6 || Math.abs(z) <= 6) continue;
                if (Math.floorMod(x, 5) == 0 && Math.floorMod(z, 5) == 0 && hash(x, z, SEED + 3) < 0.55) {
                    int tx = x + (int) (hash(z, x, SEED + 4) * 3) - 1, tz = z + (int) (hash(x, z, SEED + 5) * 3) - 1;
                    if (hash(tx, tz, SEED + 6) < 0.7) Nature.olive(this, tx, tz, SEED + tx * 7L + tz);
                    else Nature.cypress(this, tx, tz, SEED + tx * 7L + tz);
                } else if (hash(x, z, SEED + 7) < 0.02) {
                    Nature.bush(this, x, z, SEED + 8);
                } else {
                    Nature.flowers(this, x, z, SEED + 9, true);
                }
            }
        // lavender-like beds (allium) and hedges around the terrace
        for (int x = -RING - 6; x <= RING + 6; x++)
            for (int z = -RING - 6; z <= RING + 6; z++) {
                double d = Math.hypot(x, z);
                if (d > RING + 4 && d <= RING + 5.5 && !(Math.abs(x) <= 3 || Math.abs(z) <= 3)) {
                    int g = groundAt(x, z);
                    set(x, g + 1, z, "minecraft:oak_leaves[persistent=true]");
                }
            }
    }

    private void title() {
        command(0, 21, 0, "summon minecraft:text_display %X %Y %Z {billboard:\"center\",text:{text:\"UNSTABLE SMP\",color:\"gold\",bold:true},background:0,shadow:1b,"
            + "transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[6f,6f,6f]},Tags:[\"usmp_build\"]}");
        command(0, 19, 0, "summon minecraft:text_display %X %Y %Z {billboard:\"center\",text:{text:\"Story • Parties • Arena • Kingdoms\",color:\"gray\"},background:0,"
            + "transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[2f,2f,2f]},Tags:[\"usmp_build\"]}");
    }
}
