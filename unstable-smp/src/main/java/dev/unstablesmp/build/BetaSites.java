package dev.unstablesmp.build;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * The places of "The Nether War" beta storyline (Parrot's 50,000 player war), rebuilt from how
 * the video describes them. Each site is its own build; named points (spawn, npc spots,
 * objectives) are saved as places "beta_<site>_<point>" when the build finishes.
 */
public final class BetaSites {
    private BetaSites() {}

    /** A site: a plan plus its named points (relative x, y, z). */
    public static class Site extends Plan {
        public final String id;
        public final Map<String, int[]> points = new LinkedHashMap<>();

        Site(String id, int r) {
            super(r);
            this.id = id;
        }

        void point(String name, int x, int y, int z) {
            points.put(name, new int[] {x, y, z});
        }
    }

    public static final String[] IDS = {"highwater", "clowncastle", "cavekingdom", "ntopia", "guardiancity", "netherroof", "amplified", "treebo", "mist"};

    public static Site make(String id) {
        return switch (id) {
            case "highwater" -> highWater();
            case "clowncastle" -> clownCastle();
            case "cavekingdom" -> caveKingdom();
            case "ntopia" -> ntopia();
            case "guardiancity" -> guardianCity();
            case "netherroof" -> netherRoof();
            case "amplified" -> amplified();
            case "treebo" -> treebo();
            case "mist" -> mist();
            default -> throw new IllegalArgumentException(id);
        };
    }

    // ================================================================== shared pieces

    static void flat(Plan p, int g, String top, String under) {
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                p.ground[i] = g;
                p.top[i] = top;
                p.under[i] = under;
            }
    }

    static void keep(Plan p, int x1, int z1, int x2, int z2) {
        for (int x = Math.min(x1, x2); x <= Math.max(x1, x2); x++)
            for (int z = Math.min(z1, z2); z <= Math.max(z1, z2); z++)
                if (p.in(x, z)) p.keep[p.idx(x, z)] = true;
    }

    static void ocean(Plan p, int floor, long seed) {
        p.blend = 10;
        double shore = p.r - 12;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double d = Math.sqrt(x * x + z * z) + (Plan.fbm(x / 11.0, z / 11.0, seed + 7, 3) - 0.5) * 10;
                double t = Plan.smooth(shore - 18, shore, d); // 0 = open sea, 1 = beach
                p.ground[i] = (int) Math.round(floor + (1 - floor) * t + Plan.fbm(x / 14.0, z / 14.0, seed, 3) * 3 * (1 - t));
                p.top[i] = t >= 1 ? "minecraft:sand" : Plan.hash(x, z, seed) < 0.8 ? "minecraft:sand" : "minecraft:gravel";
                p.under[i] = "minecraft:sand";
                p.water[i] = p.ground[i] < -1 ? -1 : Integer.MIN_VALUE;
            }
    }

    /** Hollow box with a floor; walls of one block. */
    static void box(Plan p, int x1, int y1, int z1, int x2, int y2, int z2, String wall, String floor) {
        p.fill(x1, y1, z1, x2, y1, z2, floor);
        for (int y = y1 + 1; y <= y2; y++) {
            p.fill(x1, y, z1, x2, y, z1, wall);
            p.fill(x1, y, z2, x2, y, z2, wall);
            p.fill(x1, y, z1, x1, y, z2, wall);
            p.fill(x2, y, z1, x2, y, z2, wall);
        }
    }

    /** Small house: walls, a door gap, windows, a stepped roof. */
    static void house(Plan p, int cx, int g, int cz, int w, int d, String wall, String roof, String floor, long seed) {
        int x1 = cx - w / 2, x2 = x1 + w - 1, z1 = cz - d / 2, z2 = z1 + d - 1;
        box(p, x1, g, z1, x2, g + 4, z2, wall, floor);
        p.fill(x1 + 1, g + 1, z1 + 1, x2 - 1, g + 4, z2 - 1, "minecraft:air");
        p.set(cx, g + 1, z2, "minecraft:air");
        p.set(cx, g + 2, z2, "minecraft:air");
        p.set(x1, g + 2, cz, "minecraft:glass_pane");
        p.set(x2, g + 2, cz, "minecraft:glass_pane");
        for (int s = 0; s <= w / 2; s++) p.fill(x1 - 1 + s, g + 5 + s, z1 - 1, x2 + 1 - s, g + 5 + s, z2 + 1, roof);
        p.set(cx, g + 4, cz, "minecraft:lantern[hanging=true]");
        keep(p, x1 - 1, z1 - 1, x2 + 1, z2 + 1);
    }

    /** Text floating above a block (holograms that name places). */
    static void label(Plan p, int x, int y, int z, String text, String color) {
        p.command(x, y, z, "summon minecraft:text_display %X %Y %Z {Tags:[\"usmp_build\",\"usmp_beta\"],billboard:\"center\",text:{text:\"" + text
            + "\",color:\"" + color + "\",bold:true},background:0}");
    }

    static void sign(Plan p, int x, int y, int z, String facing, String l1, String l2, String l3) {
        p.set(x, y, z, "minecraft:oak_sign[rotation=" + rot(facing) + "]");
        p.command(x, y, z, "data merge block %X %Y %Z {front_text:{messages:[{text:\"" + l1 + "\"},{text:\"" + l2 + "\"},{text:\"" + l3 + "\"},{text:\"\"}]}}");
    }

    static int rot(String facing) {
        return switch (facing) {
            case "north" -> 8;
            case "east" -> 12;
            case "west" -> 4;
            default -> 0;
        };
    }

    /** Nether portal frame (4 x 5 outside) along x, lit. */
    static void portal(Plan p, int x, int g, int z) {
        for (int i = 0; i < 4; i++) {
            p.set(x - 1 + i, g, z, "minecraft:obsidian");
            p.set(x - 1 + i, g + 4, z, "minecraft:obsidian");
        }
        for (int y = 1; y <= 3; y++) {
            p.set(x - 1, g + y, z, "minecraft:obsidian");
            p.set(x + 2, g + y, z, "minecraft:obsidian");
            p.set(x, g + y, z, "minecraft:nether_portal[axis=x]");
            p.set(x + 1, g + y, z, "minecraft:nether_portal[axis=x]");
        }
    }

    // ================================================================== 1. High Water City

    /**
     * High Water City (as in the video, 0:04-0:15): a walled town on a cliff by the sea.
     * Half-timbered houses with teal roofs and a church tower, stone-brick streets, a stone wall
     * with a canal inside it and farm fields outside. Clown's red and black banners hang off the
     * walls. Under the town, a sea cave (the cove) with a ship moored in it; water columns
     * go from the cave up into the town; the Nether portal is in the town square.
     */
    static Site highWater() {
        Site p = new Site("highwater", 100);
        p.clearTo = 45;
        p.blend = 14;
        int town = 8;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double coast = -44 + (Plan.fbm(z / 13.0, 0, 101, 3) - 0.5) * 14;
                if (x < coast) { // the sea
                    double t = Plan.smooth(coast - 12, coast, x);
                    p.ground[i] = (int) Math.round(-16 + 10 * t + Plan.fbm(x / 9.0, z / 9.0, 102, 2) * 3);
                    p.top[i] = Plan.hash(x, z, 103) < 0.85 ? "minecraft:sand" : "minecraft:gravel";
                    p.under[i] = "minecraft:sand";
                    p.water[i] = -1;
                    if (Plan.hash(x, z, 104) < 0.06) p.set(x, p.ground[i] + 1, z, "minecraft:seagrass");
                } else {
                    p.ground[i] = town + (int) Math.round((Plan.fbm(x / 20.0, z / 20.0, 105, 3) - 0.5) * 2);
                    p.top[i] = "minecraft:grass_block";
                    p.under[i] = "minecraft:dirt";
                    if (x < coast + 3) { p.top[i] = "minecraft:stone"; p.under[i] = "minecraft:stone"; }
                    BetaKit.rock(p, x, z, -16, p.ground[i] - 3, 106, "minecraft:stone", "minecraft:stone", "minecraft:andesite", "minecraft:gravel");
                }
            }
        // the town ground is level inside the walls
        int wx1 = -36, wx2 = 52, wz1 = -42, wz2 = 42;
        for (int x = wx1; x <= wx2; x++)
            for (int z = wz1; z <= wz2; z++) p.ground[p.idx(x, z)] = town;
        // farm fields outside the walls (east), with water lines
        for (int x = wx2 + 4; x <= 92; x++)
            for (int z = -80; z <= 80; z++) {
                if (!p.in(x, z)) continue;
                int i = p.idx(x, z);
                p.ground[i] = town;
                if (Math.floorMod(z, 9) == 4) { p.top[i] = "minecraft:stone"; p.set(x, town, z, "minecraft:water"); continue; }
                p.top[i] = "minecraft:farmland[moisture=7]";
                if (Plan.hash(x, z, 107) < 0.8) p.set(x, town + 1, z, "minecraft:wheat[age=7]");
            }
        // the walls: stone bricks, 12 high, crenellated, towers on the corners
        for (int x = wx1; x <= wx2; x++)
            for (int z = wz1; z <= wz2; z++) {
                boolean edge = x == wx1 || x == wx2 || z == wz1 || z == wz2, inner = x == wx1 + 1 || x == wx2 - 1 || z == wz1 + 1 || z == wz2 - 1;
                if (!edge && !inner) continue;
                for (int y = town + 1; y <= town + 12; y++) p.set(x, y, z, Plan.mix(x, y, z, 108, "minecraft:stone_bricks", "minecraft:stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:andesite"));
                if (edge && (x + z) % 2 == 0) p.set(x, town + 13, z, "minecraft:stone_brick_wall");
            }
        for (int[] c : new int[][] {{wx1, wz1}, {wx2, wz1}, {wx1, wz2}, {wx2, wz2}}) BetaKit.tower(p, c[0], c[1], 4, town + 1, town + 18, "minecraft:stone_bricks", "minecraft:waxed_oxidized_cut_copper", "minecraft:glass_pane");
        // the canal inside the walls (east and north sides), 3 wide, cut into stone
        for (int x = wx1 + 2; x <= wx2 - 2; x++)
            for (int z = wz1 + 2; z <= wz2 - 2; z++) {
                boolean canal = (x >= wx2 - 5) || (z <= wz1 + 5);
                if (!canal) continue;
                p.set(x, town, z, "minecraft:water");
                p.set(x, town - 1, z, "minecraft:water");
                p.set(x, town - 2, z, "minecraft:stone_bricks");
            }
        // Clown's banners: long red and black strips hanging off the walls
        for (int k = 0; k < 10; k++) {
            int x = wx1 + 6 + k * 9;
            for (int y = town + 4; y <= town + 12; y++) {
                p.set(x, y, wz2 + 1, y % 2 == 0 ? "minecraft:red_wool" : "minecraft:black_wool");
                p.set(x, y, wz1 - 1, y % 2 == 0 ? "minecraft:red_wool" : "minecraft:black_wool");
            }
        }
        // streets: a cross of stone bricks with a square in the middle
        int sx = 8, sz = 0;
        for (int x = wx1 + 2; x <= wx2 - 6; x++)
            for (int dz = -2; dz <= 2; dz++) p.set(x, town, sz + dz, Plan.mix(x, 0, dz, 109, "minecraft:stone_bricks", "minecraft:cobblestone", "minecraft:andesite", "minecraft:gravel"));
        for (int z = wz1 + 6; z <= wz2 - 2; z++)
            for (int dx = -2; dx <= 2; dx++) p.set(sx + dx, town, z, Plan.mix(dx, 0, z, 110, "minecraft:stone_bricks", "minecraft:cobblestone", "minecraft:andesite", "minecraft:gravel"));
        for (int x = sx - 8; x <= sx + 8; x++)
            for (int z = sz - 8; z <= sz + 8; z++) p.set(x, town, z, Plan.mix(x, 0, z, 111, "minecraft:stone_bricks", "minecraft:polished_andesite", "minecraft:cracked_stone_bricks"));
        // houses
        int[][] hs = {{-22, -14, 9, 7}, {-8, -16, 8, 7}, {24, -16, 9, 7}, {38, -14, 7, 9}, {-22, 14, 9, 7}, {-8, 16, 8, 7}, {24, 16, 9, 7},
            {38, 14, 7, 9}, {-22, 30, 9, 7}, {24, 31, 9, 7}, {-24, -30, 7, 7}, {26, -30, 9, 7}, {-6, 32, 7, 7}, {40, 30, 7, 7}};
        for (int[] h : hs) BetaKit.tudor(p, h[0], town, h[1], h[2], h[3], 2, "minecraft:waxed_oxidized_cut_copper", 112);
        // the church tower by the square
        BetaKit.tudor(p, -8, town, -32, 9, 9, 3, "minecraft:waxed_oxidized_cut_copper", 113);
        BetaKit.tower(p, -8, -32, 3, town + 13, town + 26, "minecraft:stripped_spruce_log", "minecraft:waxed_oxidized_cut_copper", "minecraft:glass_pane");
        // the Nether portal in the square, with Clown's banners
        portal(p, sx, town, sz);
        for (int dx : new int[] {-3, 4}) {
            p.fill(sx + dx, town + 1, sz, sx + dx, town + 7, sz, "minecraft:nether_bricks");
            p.set(sx + dx, town + 8, sz, "minecraft:red_banner");
        }
        // the cove: a sea cave under the town, open to the sea, with a ship moored inside
        for (int x = -50; x <= -6; x++)
            for (int z = -16; z <= 16; z++)
                for (int y = -12; y <= 4; y++) {
                    double e = Math.pow((x + 26) / 24.0, 2) + Math.pow(z / 16.0, 2) + Math.pow((y + 3) / 8.0, 2);
                    if (e > 1) continue;
                    p.set(x, y, z, y <= -1 ? "minecraft:water" : BetaKit.AIR);
                    if (y == 4 && Plan.hash(x, z, 114) < 0.08) p.set(x, 3, z, "minecraft:pointed_dripstone[vertical_direction=down]");
                }
        for (int x = -24; x <= -8; x++)
            for (int z = 8; z <= 13; z++) p.set(x, -1, z, Plan.mix(x, 0, z, 115, "minecraft:stone", "minecraft:andesite", "minecraft:cobblestone")); // the ledge
        ship(p, -40, 22, -6, 3, 1, "minecraft:white_wool");
        // water columns from the ledge up into the town
        int cxp = -12, czp = 11;
        for (int y = -2; y <= town; y++) {
            p.set(cxp, y, czp, y == -2 ? "minecraft:soul_sand" : "minecraft:bubble_column[drag=false]");
            for (int[] d : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) if (y > -1) p.set(cxp + d[0], y, czp + d[1], "minecraft:glass");
        }
        p.set(cxp, -1, czp, "minecraft:bubble_column[drag=false]");
        keep(p, -52, -18, -4, 18);
        label(p, sx, town + 10, sz, "High Water City", "dark_aqua");
        p.point("spawn", -84, 0, 0);          // out at sea
        p.point("cove", -20, 0, 10);          // the ledge in the cave
        p.point("columns", -12, 0, 13);
        p.point("portal", sx, town + 1, sz + 3);
        p.point("river", -84, 0, 50);
        return p;
    }

    // ================================================================== 2. Clown's castle (Nether)

    /**
     * Clown's castle in the Nether (video 0:05-0:10). From the portal an ice-boat road runs
     * through a long corridor: blue ice floor, red nether brick sides, dark nether brick walls,
     * a pointed deepslate ceiling with lanterns. It ends at the castle: blackstone and deepslate
     * walkways and gothic spires with gold windows around a huge sunken courtyard where his army
     * stands, orange beacon beams, lava, and the hall (red carpet, red pillars, the library
     * tower) behind the stage he speaks from.
     */
    static Site clownCastle() {
        Site p = new Site("clowncastle", 100);
        p.clearTo = 50;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double n = Plan.fbm(x / 14.0, z / 14.0, 21, 3);
                p.ground[i] = (int) Math.round((n - 0.5) * 10);
                p.top[i] = n > 0.64 ? "minecraft:crimson_nylium" : n < 0.3 ? "minecraft:soul_soil" : "minecraft:netherrack";
                p.under[i] = "minecraft:netherrack";
                if (n < 0.24) { p.ground[i] = -3; p.set(x, -3, z, "minecraft:lava"); p.set(x, -4, z, "minecraft:lava"); }
                if (n > 0.66 && Plan.hash(x, z, 22) < 0.05) p.set(x, p.ground[i] + 1, z, "minecraft:crimson_roots");
            }
        // ---- the ice road corridor (south), from the portal at z=92 to the castle at z=46
        for (int z = 44; z <= 94; z++) {
            for (int x = -6; x <= 6; x++) {
                p.ground[p.idx(x, z)] = 0;
                for (int y = 0; y <= 12; y++) p.set(x, y, z, BetaKit.AIR);
            }
            p.fill(-1, 0, z, 1, 0, z, "minecraft:blue_ice");
            p.set(-2, 0, z, "minecraft:red_nether_bricks");
            p.set(2, 0, z, "minecraft:red_nether_bricks");
            p.set(-2, 1, z, "minecraft:red_nether_brick_slab");
            p.set(2, 1, z, "minecraft:red_nether_brick_slab");
            for (int y = 1; y <= 6; y++) {
                p.set(-3, y, z, y == 1 ? "minecraft:red_nether_bricks" : "minecraft:nether_bricks");
                p.set(3, y, z, y == 1 ? "minecraft:red_nether_bricks" : "minecraft:nether_bricks");
            }
            // pointed ceiling
            p.fill(-3, 7, z, -2, 7, z, "minecraft:deepslate_tiles");
            p.fill(2, 7, z, 3, 7, z, "minecraft:deepslate_tiles");
            p.fill(-2, 8, z, -1, 8, z, "minecraft:deepslate_tiles");
            p.fill(1, 8, z, 2, 8, z, "minecraft:deepslate_tiles");
            p.fill(-1, 9, z, 1, 9, z, "minecraft:deepslate_tiles");
            if (z % 6 == 0) p.set(0, 8, z, "minecraft:lantern[hanging=true]");
        }
        keep(p, -6, 44, 6, 94);
        portal(p, 0, 0, 95);
        // ---- the castle platform around the courtyard
        int top = 14, ax1 = -40, ax2 = 40, az1 = -36, az2 = 30;
        for (int x = -60; x <= 60; x++)
            for (int z = -70; z <= 44; z++) {
                if (!p.in(x, z)) continue;
                boolean court = x > ax1 && x < ax2 && z > az1 && z < az2;
                p.ground[p.idx(x, z)] = court ? 0 : top;
                p.top[p.idx(x, z)] = court ? "minecraft:polished_blackstone_bricks" : Plan.mix(x, 0, z, 23, "minecraft:polished_blackstone", "minecraft:deepslate_tiles", "minecraft:chiseled_polished_blackstone", "minecraft:polished_blackstone");
                p.under[p.idx(x, z)] = "minecraft:blackstone";
                BetaKit.rock(p, x, z, -6, p.ground[p.idx(x, z)] - 3, 24, "minecraft:blackstone", "minecraft:basalt", "minecraft:blackstone");
            }
        keep(p, -60, -70, 60, 44);
        // the corridor climbs a ramp up to the walkway
        for (int z = 30; z <= 46; z++) {
            int y = Math.min(top, (46 - z) * top / 16);
            p.fill(-2, 0, z, 2, y, z, "minecraft:polished_blackstone_bricks");
            p.fill(-2, y + 1, z, 2, y + 8, z, BetaKit.AIR);
            p.fill(-1, y, z, 1, y, z, "minecraft:blue_ice");
        }
        // courtyard: crenellated rim, lava trenches along the sides
        for (int x = ax1; x <= ax2; x++)
            for (int z = az1; z <= az2; z++) {
                boolean rim = x == ax1 || x == ax2 || z == az1 || z == az2;
                if (rim) {
                    p.fill(x, 1, z, x, top, z, "minecraft:deepslate_bricks");
                    if ((x + z) % 2 == 0) p.set(x, top + 1, z, "minecraft:polished_blackstone_brick_wall");
                }
                if (!rim) p.fill(x, 1, z, x, top + 6, z, BetaKit.AIR);
                if (!rim && (x == ax1 + 2 || x == ax2 - 2)) p.set(x, 0, z, "minecraft:lava");
            }
        // orange beacon beams around the courtyard
        for (int[] b : new int[][] {{ax1 - 4, az1 - 4}, {ax2 + 4, az1 - 4}, {ax1 - 4, az2 + 4}, {ax2 + 4, az2 + 4}, {ax1 - 4, 0}, {ax2 + 4, 0}, {-20, az2 + 4}, {20, az2 + 4}}) {
            p.fill(b[0] - 1, top - 1, b[1] - 1, b[0] + 1, top - 1, b[1] + 1, "minecraft:iron_block");
            p.set(b[0], top, b[1], "minecraft:beacon");
            p.set(b[0], top + 1, b[1], "minecraft:orange_stained_glass");
        }
        // gothic spires with gold windows
        for (int[] t : new int[][] {{ax1, az1}, {ax2, az1}, {ax1, az2}, {ax2, az2}, {0, az1 - 30}, {-24, az1 - 18}, {24, az1 - 18}, {ax1, -4}, {ax2, -4}}) {
            int h = 30 + Math.abs(t[0] + t[1]) % 9;
            for (int y = top + 1; y <= top + h; y++) {
                int r = y < top + h - 10 ? 3 : y < top + h - 4 ? 2 : 1;
                for (int x = -r; x <= r; x++)
                    for (int z = -r; z <= r; z++) {
                        if (Math.abs(x) + Math.abs(z) > r + 1) continue;
                        boolean edge = Math.abs(x) == r || Math.abs(z) == r;
                        p.set(t[0] + x, y, t[1] + z, edge ? ((y % 7 == 3 && (x == 0 || z == 0)) ? "minecraft:gold_block" : Plan.mix(x, y, z, 25, "minecraft:deepslate_bricks", "minecraft:deepslate_tiles", "minecraft:cracked_deepslate_bricks")) : "minecraft:deepslate_tiles");
                    }
            }
            p.set(t[0], top + h + 1, t[1], "minecraft:deepslate_tile_wall");
            p.set(t[0], top + h + 2, t[1], "minecraft:lightning_rod");
        }
        // the stage on the north side of the courtyard, and the hall behind it
        p.fill(-8, top, az1 - 1, 8, top, az1 + 4, "minecraft:red_nether_bricks");
        p.fill(-6, top + 1, az1 + 4, 6, top + 1, az1 + 4, "minecraft:red_nether_brick_wall");
        p.fill(-1, top + 1, az1 + 4, 1, top + 1, az1 + 4, BetaKit.AIR);
        int hz1 = az1 - 30, hz2 = az1 - 2;
        BetaSites.box(p, -14, top, hz1, 14, top + 18, hz2, "minecraft:deepslate_bricks", "minecraft:polished_blackstone");
        p.fill(-13, top + 1, hz1 + 1, 13, top + 18, hz2 - 1, BetaKit.AIR);
        p.fill(-13, top + 18, hz1, 13, top + 18, hz2, "minecraft:deepslate_tiles");
        for (int z = hz1 + 2; z <= hz2 - 2; z += 4)
            for (int x : new int[] {-10, 10}) p.fill(x, top + 1, z, x, top + 17, z, "minecraft:red_nether_bricks");
        for (int z = hz1 + 1; z <= hz2; z++) p.set(0, top + 1, z, "minecraft:red_carpet");
        for (int z = hz1 + 1; z <= hz2; z++) { p.set(-1, top + 1, z, "minecraft:red_carpet"); p.set(1, top + 1, z, "minecraft:red_carpet"); }
        p.fill(-3, top + 1, hz2, 3, top + 6, hz2, BetaKit.AIR); // opening onto the stage
        // the library tower at the end of the hall
        for (int y = top + 1; y <= top + 16; y++) {
            p.fill(-3, y, hz1 + 1, 3, y, hz1 + 1, y % 4 == 0 ? "minecraft:gold_block" : "minecraft:bookshelf");
        }
        p.fill(-2, top + 1, hz1 + 3, 2, top + 1, hz1 + 4, "minecraft:gold_block");
        p.set(0, top + 2, hz1 + 4, "minecraft:red_nether_brick_stairs[facing=south]");
        // crimson growth over the walls (the red blobs in the video)
        for (int k = 0; k < 14; k++) {
            int x = -56 + (int) (Plan.hash(k, 0, 26) * 112), z = -66 + (int) (Plan.hash(k, 1, 26) * 20);
            for (int dx = -3; dx <= 3; dx++)
                for (int dy = 0; dy <= 4; dy++)
                    for (int dz = -3; dz <= 3; dz++)
                        if (dx * dx + dy * dy + dz * dz < 12 && Plan.hash(x + dx, dy, z + dz) < 0.8) p.set(x + dx, top + 1 + dy, z + dz, "minecraft:nether_wart_block");
        }
        label(p, 0, top + 22, hz2, "The Castle of the Nether", "red");
        p.point("spawn", 0, 1, 90);
        p.point("hide", 6, top + 1, az2 + 2);   // on the walkway at the south rim, looking over the courtyard
        p.point("balcony", 0, top + 1, az1 + 1); // Clown's stage
        p.point("torin", 0, top + 1, hz1 + 10);  // inside the hall
        p.point("arena", 0, 1, 0);              // the courtyard where the army stands
        return p;
    }

    // ================================================================== 3. Kingdom of the Caves

    /**
     * The Kingdom of the Caves (video 0:23-0:37): a huge snowy mountain; inside it a dark cavern
     * with a gothic city of deepslate - towers with pointed roofs, arches, broken walls, cobwebs,
     * a pale dead tree on the plaza - Young's throne hall at the back, and the ice boat tunnel
     * (stone bricks, packed ice floor, lanterns) that runs out of the mountain to the sea.
     */
    static Site caveKingdom() {
        Site p = new Site("cavekingdom", 110);
        p.clearTo = 100;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double d = Math.sqrt(x * x + z * z) / 96.0, n = Plan.fbm(x / 18.0, z / 18.0, 31, 4), rid = Plan.rd(x / 30.0, z / 30.0, 0, 0);
                int h = (int) Math.round(Math.max(0, 1 - d) * 84 + (n - 0.5) * 16);
                p.ground[i] = Math.max(0, h);
                p.top[i] = h > 46 ? "minecraft:snow_block" : h > 34 ? Plan.mix(x, 0, z, 32, "minecraft:snow_block", "minecraft:stone", "minecraft:stone")
                    : h > 6 ? Plan.mix(x, 0, z, 32, "minecraft:stone", "minecraft:andesite", "minecraft:grass_block", "minecraft:gravel") : "minecraft:grass_block";
                p.under[i] = h > 6 ? "minecraft:stone" : "minecraft:dirt";
                if (h > 50 && Plan.hash(x, z, 39) < 0.3) p.set(x, h + 1, z, "minecraft:snow[layers=2]");
                BetaKit.rock(p, x, z, 1, p.ground[i] - 3, 34, "minecraft:stone", "minecraft:deepslate", "minecraft:tuff", "minecraft:stone");
            }
        // the cavern: a wide dome
        int cr = 58, ch = 40;
        for (int x = -cr; x <= cr; x++)
            for (int z = -cr; z <= cr; z++)
                for (int y = 1; y <= ch; y++) {
                    double e = Math.pow(x / (double) cr, 2) + Math.pow(z / (double) cr, 2) + Math.pow((y - 2) / (double) ch, 2);
                    if (e > 1 || p.groundAt(x, z) <= y + 4) continue;
                    p.set(x, y, z, BetaKit.AIR);
                    if (y == ch - 1 || (e > 0.93 && Plan.hash(x, z + y, 35) < 0.04)) p.set(x, y, z, "minecraft:cobweb");
                }
        for (int x = -cr; x <= cr; x++)
            for (int z = -cr; z <= cr; z++)
                if (x * x + z * z < cr * cr) p.set(x, 0, z, Plan.mix(x, 0, z, 33, "minecraft:polished_deepslate", "minecraft:deepslate_tiles", "minecraft:cobbled_deepslate", "minecraft:tuff"));
        keep(p, -cr - 4, -cr - 4, cr + 4, cr + 4);
        // the plaza: polished deepslate with tuff stripes
        for (int x = -16; x <= 16; x++)
            for (int z = -6; z <= 26; z++) p.set(x, 0, z, Math.abs(x) % 6 == 0 ? "minecraft:tuff_bricks" : "minecraft:polished_deepslate");
        // the pale dead tree on the plaza
        for (int y = 1; y <= 9; y++) p.set(2, y, 10, "minecraft:stripped_birch_log");
        for (int[] br : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}})
            for (int k = 1; k <= 4; k++) p.set(2 + br[0] * k, 7 + k / 2, 10 + br[1] * k, "minecraft:stripped_birch_log");
        // gothic buildings around the plaza
        int[][] bs = {{-30, -10, 12, 9}, {30, -10, 12, 9}, {-34, 16, 10, 12}, {34, 16, 10, 12}, {-28, 36, 12, 8}, {28, 36, 12, 8}, {-12, 40, 8, 8}, {12, 40, 8, 8}};
        for (int[] q : bs) {
            int x1 = q[0] - q[2] / 2, x2 = x1 + q[2] - 1, z1 = q[1] - q[3] / 2, z2 = z1 + q[3] - 1, h = 12 + Math.abs(q[0] + q[1]) % 6;
            box(p, x1, 0, z1, x2, h, z2, "minecraft:deepslate_bricks", "minecraft:polished_deepslate");
            p.fill(x1 + 1, 1, z1 + 1, x2 - 1, h, z2 - 1, BetaKit.AIR);
            // pointed windows and buttresses
            for (int x = x1 + 2; x < x2; x += 3) for (int y = 4; y < h - 2; y += 5) { p.set(x, y, z1, "minecraft:tinted_glass"); p.set(x, y + 1, z1, "minecraft:tinted_glass"); p.set(x, y, z2, "minecraft:tinted_glass"); p.set(x, y + 1, z2, "minecraft:tinted_glass"); }
            BetaKit.gable(p, x1, z1, x2, z2, h + 1, "minecraft:deepslate_tiles", "minecraft:deepslate_bricks", q[2] < q[3]);
            int cx = (x1 + x2) / 2;
            p.fill(cx - 1, 1, q[0] < 0 ? z2 : z1, cx + 1, 4, q[0] < 0 ? z2 : z1, BetaKit.AIR);
            BetaKit.tower(p, x1, z1, 2, 1, h + 8, "minecraft:deepslate_bricks", "minecraft:deepslate_tiles", "minecraft:tinted_glass");
        }
        // broken walls and arches
        for (int k = -3; k <= 3; k++) {
            int x = k * 7;
            p.fill(x, 1, -24, x, 14, -24, "minecraft:deepslate_bricks");
            p.fill(x + 1, 13, -24, x + 6, 14, -24, k < 3 ? "minecraft:deepslate_bricks" : BetaKit.AIR);
            if (Math.abs(k) == 2) p.fill(x, 9, -24, x, 14, -24, "minecraft:cracked_deepslate_bricks");
        }
        // the throne hall (north)
        int tz1 = -54, tz2 = -26;
        box(p, -14, 0, tz1, 14, 24, tz2, "minecraft:deepslate_bricks", "minecraft:polished_deepslate");
        p.fill(-13, 1, tz1 + 1, 13, 24, tz2 - 1, BetaKit.AIR);
        p.fill(-3, 1, tz2, 3, 8, tz2, BetaKit.AIR);
        for (int z = tz1 + 3; z <= tz2 - 3; z += 5) for (int x : new int[] {-8, 8}) p.fill(x, 1, z, x, 22, z, "minecraft:polished_deepslate_wall");
        for (int z = tz1 + 1; z < tz2; z++) p.set(0, 1, z, "minecraft:purple_carpet");
        p.fill(-2, 1, tz1 + 2, 2, 2, tz1 + 4, "minecraft:polished_blackstone");
        p.set(0, 3, tz1 + 3, "minecraft:polished_blackstone_stairs[facing=south]");
        p.fill(-1, 3, tz1 + 2, 1, 8, tz1 + 2, "minecraft:amethyst_block");
        p.set(0, 9, tz1 + 2, "minecraft:amethyst_cluster");
        // dim light only: soul lanterns (Clown hoards the night vision materials)
        for (int[] l : new int[][] {{-8, 0}, {8, 0}, {-8, 20}, {8, 20}, {0, -30}, {-10, -40}, {10, -40}}) p.set(l[0], 1, l[1], "minecraft:soul_lantern");
        // the south entrance tunnel into the mountain
        for (int z = cr - 6; z <= 104; z++)
            for (int x = -3; x <= 3; x++) {
                for (int y = 1; y <= 7; y++) if (Math.abs(x) < 3 || y < 7) p.set(x, y, z, BetaKit.AIR);
                p.set(x, 0, z, "minecraft:cobbled_deepslate");
            }
        keep(p, -4, cr - 6, 4, 104);
        // the ice boat tunnel (north): stone bricks, packed ice, lanterns on the walls
        for (int z = -108; z <= tz1 + 1; z++) {
            for (int x = -4; x <= 4; x++)
                for (int y = 0; y <= 6; y++) {
                    boolean wall = Math.abs(x) == 4 || y == 6 || y == 0;
                    p.set(x, y, z, wall ? Plan.mix(x, y, z, 36, "minecraft:stone_bricks", "minecraft:stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:mossy_stone_bricks") : BetaKit.AIR);
                }
            p.fill(-2, 0, z, 2, 0, z, "minecraft:packed_ice");
            p.set(-3, 1, z, "minecraft:stone_brick_slab");
            p.set(3, 1, z, "minecraft:stone_brick_slab");
            if (z % 7 == 0) { p.set(-3, 3, z, "minecraft:lantern"); p.set(3, 3, z, "minecraft:lantern"); }
        }
        keep(p, -5, -110, 5, tz1);
        sign(p, 3, 2, tz1 - 1, "south", "ICE BOAT", "TUNNEL", "to the Great Sea");
        label(p, 0, 20, 10, "Kingdom of the Caves", "aqua");
        p.point("spawn", 0, 1, 104);
        p.point("ambush", 0, 1, 92);
        p.point("hall", 0, 1, 14);
        p.point("throne", 0, 1, tz1 + 8);
        p.point("tunnel", 0, 1, tz1 - 2);
        return p;
    }

    // ================================================================== 3b. Ntopia

    /**
     * Ntopia (video 0:00, 0:28-0:33), the last safe city of the Overworld: a huge white palace
     * city in a valley between jagged mountains. Quartz palaces with teal domes, a round garden
     * of cypress trees in a colonnade, flower gardens with hedges, the long white table where
     * the leaders meet, and the great plaza where the army of 10,000 musters.
     */
    static Site ntopia() {
        Site p = new Site("ntopia", 110);
        p.clearTo = 50;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double d = Math.max(Math.abs(x) / 96.0, Math.abs(z) / 100.0), n = Plan.fbm(x / 9.0, z / 9.0, 81, 4);
                int h = d < 0.78 ? 0 : (int) Math.round(Math.pow((d - 0.78) / 0.22, 1.5) * 60 * (0.6 + n));
                p.ground[i] = h;
                p.top[i] = h > 56 ? "minecraft:snow_block" : h > 6 ? Plan.mix(x, 0, z, 82, "minecraft:stone", "minecraft:andesite", "minecraft:stone", "minecraft:moss_block") : "minecraft:grass_block";
                p.under[i] = h > 6 ? "minecraft:stone" : "minecraft:dirt";
                if (h > 6) BetaKit.rock(p, x, z, 1, h - 3, 83, "minecraft:stone", "minecraft:andesite");
            }
        // white streets: the main axis and a cross street
        for (int z = -90; z <= 90; z++) for (int dx = -4; dx <= 4; dx++) p.set(dx, 0, z, Math.abs(dx) == 4 ? "minecraft:quartz_bricks" : "minecraft:smooth_quartz");
        for (int x = -80; x <= 80; x++) for (int dz = -3; dz <= 3; dz++) p.set(x, 0, 30 + dz, Math.abs(dz) == 3 ? "minecraft:quartz_bricks" : "minecraft:smooth_quartz");
        // the grand palace (north) with three domes
        BetaKit.palace(p, -40, -88, 40, -60, 0, 22);
        BetaKit.dome(p, 0, 23, -74, 11, "minecraft:waxed_oxidized_cut_copper", "minecraft:gold_block");
        BetaKit.dome(p, -28, 23, -74, 7, "minecraft:waxed_oxidized_cut_copper", "minecraft:gold_block");
        BetaKit.dome(p, 28, 23, -74, 7, "minecraft:waxed_oxidized_cut_copper", "minecraft:gold_block");
        p.fill(-4, 1, -60, 4, 8, -60, BetaKit.AIR);
        // the round garden: a colonnade ring with cypress trees inside
        for (int a = 0; a < 360; a++) {
            double t = Math.toRadians(a);
            int x = (int) Math.round(Math.cos(t) * 20), z = -30 + (int) Math.round(Math.sin(t) * 20);
            p.set(x, 0, z, "minecraft:smooth_quartz");
            if (a % 10 == 0) p.fill(x, 1, z, x, 6, z, "minecraft:quartz_pillar");
            p.set(x, 7, z, "minecraft:smooth_quartz_slab");
        }
        for (int k = 0; k < 40; k++) {
            int x = (int) Math.round((Plan.hash(k, 0, 84) - 0.5) * 30), z = -30 + (int) Math.round((Plan.hash(k, 1, 84) - 0.5) * 30);
            if (x * x + (z + 30) * (z + 30) > 15 * 15) continue;
            p.fill(x, 1, z, x, 2, z, "minecraft:spruce_log");
            for (int y = 2; y <= 9; y++) { p.set(x, y, z, "minecraft:spruce_leaves[persistent=true]"); if (y < 8) for (int[] d : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) p.set(x + d[0], y, z + d[1], "minecraft:spruce_leaves[persistent=true]"); }
        }
        // side palaces with domes (the round towers on both sides)
        for (int sx : new int[] {-48, 48}) {
            BetaKit.palace(p, sx - 12, -40, sx + 12, -16, 0, 14);
            BetaKit.dome(p, sx, 15, -28, 8, "minecraft:waxed_oxidized_cut_copper", "minecraft:gold_block");
        }
        // the great plaza for the army (south)
        for (int x = -44; x <= 44; x++) for (int z = 44; z <= 86; z++) p.set(x, 0, z, (x + z) % 2 == 0 ? "minecraft:smooth_quartz" : "minecraft:polished_diorite");
        p.fill(-6, 1, 44, 6, 2, 47, "minecraft:quartz_bricks"); // the speaking platform
        p.set(0, 3, 45, "minecraft:white_banner");
        // flower gardens with hedges and the leaders' table (east of the axis)
        for (int x = 14; x <= 44; x++)
            for (int z = 6; z <= 24; z++) {
                boolean hedge = x == 14 || x == 44 || z == 6 || z == 24;
                p.set(x, 0, z, hedge ? "minecraft:grass_block" : (x + z) % 3 == 0 ? "minecraft:grass_block" : "minecraft:coarse_dirt");
                if (hedge) p.fill(x, 1, z, x, 2, z, "minecraft:azalea_leaves[persistent=true]");
                else if (Math.abs(z - 15) > 3 && Plan.hash(x, z, 85) < 0.6)
                    p.set(x, 1, z, Plan.mix(x, 1, z, 86, "minecraft:allium", "minecraft:pink_tulip", "minecraft:lilac[half=lower]", "minecraft:oxeye_daisy", "minecraft:cornflower"));
            }
        p.fill(14, 1, 14, 14, 2, 16, BetaKit.AIR);
        for (int x = 20; x <= 38; x++) {
            p.set(x, 1, 15, "minecraft:quartz_pillar[axis=x]");
            p.set(x, 2, 15, "minecraft:smooth_quartz_slab");
            if (x % 2 == 0) { p.set(x, 1, 13, "minecraft:quartz_stairs[facing=north]"); p.set(x, 1, 17, "minecraft:quartz_stairs[facing=south]"); }
        }
        // a few more white houses along the streets
        for (int[] q : new int[][] {{-30, 6}, {-30, 50}, {58, 50}, {-58, 50}, {-60, 6}, {60, 6}})
            BetaKit.palace(p, q[0] - 8, q[1] - 7, q[0] + 8, q[1] + 7, 0, 10);
        label(p, 0, 40, -74, "Ntopia", "white");
        p.point("spawn", 0, 1, 92);
        p.point("table", 29, 1, 12);   // at the leaders' table
        p.point("plaza", 0, 1, 66);    // where the army musters
        p.point("stage", 0, 3, 46);    // the speaking platform
        return p;
    }

    // ================================================================== 4. Guardian City (the Great Sea)

    /**
     * Guardian City (video 0:39-1:30): a town on wooden boardwalks over the sea - half-timbered
     * houses with teal roofs, palm trees, prismarine canals, a gold fountain, the mayor's tall
     * white palace - and a giant white aqueduct of arches crossing the sea. South of it, the long
     * sand causeway with its white path, where the army lines up against Clown's fleet. Out at
     * sea, the scouts' big grassy hill island with the beacon.
     */
    static Site guardianCity() {
        Site p = new Site("guardiancity", 124);
        ocean(p, -14, 41);
        p.clearTo = 60;
        int deck = 2;
        // the boardwalk town (north-west)
        int tx1 = -96, tx2 = 16, tz1 = -70, tz2 = 14;
        for (int x = tx1; x <= tx2; x++)
            for (int z = tz1; z <= tz2; z++) {
                if (Plan.en(x + 40, z + 28, 58, 44) > 1) continue;
                p.set(x, deck, z, (x + z) % 7 == 0 ? "minecraft:stripped_spruce_wood" : "minecraft:spruce_planks");
                if (Math.floorMod(x, 6) == 0 && Math.floorMod(z, 6) == 0) for (int y = p.groundAt(x, z) + 1; y < deck; y++) p.set(x, y, z, "minecraft:spruce_log");
            }
        // canals through the town, lined with prismarine
        for (int x = tx1 + 10; x <= tx2 - 10; x++)
            for (int dz = -2; dz <= 2; dz++) {
                int z = -28 + dz;
                if (Plan.en(x + 40, z + 28, 58, 44) > 1) continue;
                p.set(x, deck, z, Math.abs(dz) == 2 ? "minecraft:prismarine_bricks" : BetaKit.AIR);
                if (Math.abs(dz) == 2) p.set(x, deck + 1, z, x % 4 == 0 ? "minecraft:sea_lantern" : "minecraft:prismarine_wall");
            }
        // houses
        int[][] hs = {{-80, -50, 9, 7}, {-66, -52, 8, 7}, {-52, -50, 9, 7}, {-80, -8, 9, 7}, {-66, -6, 8, 7}, {-20, -50, 9, 7}, {-6, -48, 7, 9},
            {-20, -6, 9, 7}, {-6, -8, 7, 9}, {-86, -30, 7, 9}, {4, -28, 7, 9}, {-36, 6, 9, 7}, {-52, 6, 9, 7}, {-36, -62, 9, 7}};
        for (int[] h : hs) BetaKit.tudor(p, h[0], deck, h[1], h[2], h[3], 2, "minecraft:waxed_oxidized_cut_copper", 46);
        // palm trees
        for (int k = 0; k < 16; k++) {
            int x = tx1 + 6 + (int) (Plan.hash(k, 0, 47) * (tx2 - tx1 - 12)), z = tz1 + 6 + (int) (Plan.hash(k, 1, 47) * (tz2 - tz1 - 12));
            if (Plan.en(x + 40, z + 28, 58, 44) > 0.9 || p.get(x, deck + 1, z) != null || Math.abs(z + 28) < 4) continue;
            for (int y = deck + 1; y <= deck + 8; y++) p.set(x + (y > deck + 5 ? 1 : 0), y, z, "minecraft:jungle_log");
            for (int[] d : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {2, 0}, {-2, 0}, {0, 2}, {0, -2}, {0, 0}}) p.set(x + 1 + d[0], deck + 9 - (Math.abs(d[0]) + Math.abs(d[1]) > 1 ? 1 : 0), z + d[1], "minecraft:jungle_leaves[persistent=true]");
        }
        // the fountain square: gold and quartz
        for (int x = -46; x <= -34; x++) for (int z = -34; z <= -22; z++) p.set(x, deck, z, (x + z) % 2 == 0 ? "minecraft:spruce_planks" : "minecraft:stripped_spruce_wood");
        BetaKit.disc(p, -40, deck + 1, -14, 3.5, "minecraft:gold_block");
        BetaKit.disc(p, -40, deck + 1, -14, 2.5, "minecraft:water");
        p.fill(-40, deck + 1, -14, -40, deck + 4, -14, "minecraft:quartz_pillar");
        p.set(-40, deck + 5, -14, "minecraft:end_rod");
        // the dolphin farm: a glass aquarium
        box(p, -60, deck, -20, -50, deck + 6, -12, "minecraft:glass", "minecraft:sea_lantern");
        p.fill(-59, deck + 1, -19, -51, deck + 6, -13, "minecraft:water");
        p.command(-55, deck + 2, -16, "summon minecraft:dolphin %X %Y %Z {PersistenceRequired:1b,Tags:[\"usmp_beta\"]}");
        p.command(-55, deck + 2, -16, "summon minecraft:dolphin %X %Y %Z {PersistenceRequired:1b,Tags:[\"usmp_beta\"]}");
        label(p, -55, deck + 9, -16, "Dolphin Farm", "aqua");
        // the mayor's white palace tower: tiers of quartz and calcite with teal roofs
        int[][] tiers = {{12, 14}, {9, 28}, {6, 42}, {3, 52}};
        int px = -40, pz = -44, prev = deck;
        for (int[] t : tiers) {
            for (int y = prev + 1; y <= t[1]; y++)
                for (int x = -t[0]; x <= t[0]; x++)
                    for (int z = -t[0]; z <= t[0]; z++) {
                        boolean edge = Math.abs(x) == t[0] || Math.abs(z) == t[0];
                        if (!edge) { p.set(px + x, y, pz + z, BetaKit.AIR); continue; }
                        boolean pil = (x + z) % 3 == 0;
                        p.set(px + x, y, pz + z, pil ? "minecraft:quartz_pillar" : (y % 6 == 3 ? "minecraft:light_blue_stained_glass_pane" : "minecraft:calcite"));
                    }
            p.fill(px - t[0] - 1, t[1] + 1, pz - t[0] - 1, px + t[0] + 1, t[1] + 1, pz + t[0] + 1, "minecraft:waxed_oxidized_cut_copper_slab");
            prev = t[1] + 1;
        }
        p.set(px, 54, pz, "minecraft:lightning_rod");
        p.fill(px - 1, deck + 1, pz + 12, px + 1, deck + 4, pz + 12, BetaKit.AIR);
        keep(p, px - 14, pz - 14, px + 14, pz + 14);
        // the white aqueduct across the sea (north)
        BetaKit.arches(p, -112, 112, -84, -14, 26, 12, 5, "minecraft:smooth_quartz");
        keep(p, -114, -86, 114, -78);
        // the causeway: a long sand bar with a white path, where the army stands (south)
        for (int x = -118; x <= 118; x++)
            for (int z = 36; z <= 46; z++) {
                if (!p.in(x, z)) continue;
                int i = p.idx(x, z);
                p.ground[i] = 1;
                p.top[i] = "minecraft:sand";
                p.under[i] = "minecraft:sand";
                p.water[i] = Integer.MIN_VALUE;
                if (z >= 41 && z <= 44) p.top[i] = Math.floorMod(x, 3) == 0 || z == 41 ? "minecraft:polished_diorite" : "minecraft:smooth_stone";
                BetaKit.rock(p, x, z, -14, -2, 48, "minecraft:sand", "minecraft:sandstone");
            }
        keep(p, -118, 36, 118, 46);
        // the scouts' island: a big grassy hill with the beacon on top (north-east)
        int ix = 84, iz = -52, ih = 0;
        for (int x = ix - 26; x <= ix + 26; x++)
            for (int z = iz - 26; z <= iz + 26; z++) {
                if (!p.in(x, z)) continue;
                double e = Plan.en(x - ix, z - iz, 24, 20) + (Plan.fbm(x / 7.0, z / 7.0, 49, 2) - 0.5) * 0.3;
                if (e > 1) continue;
                int i = p.idx(x, z), h = (int) Math.round(Math.pow(1 - e, 0.8) * 22);
                p.ground[i] = h;
                p.top[i] = h < 2 ? "minecraft:sand" : "minecraft:grass_block";
                p.under[i] = "minecraft:dirt";
                p.water[i] = Integer.MIN_VALUE;
                if (h > 3 && Plan.hash(x, z, 50) < 0.15) p.set(x, h + 1, z, Plan.mix(x, 0, z, 51, "minecraft:short_grass", "minecraft:dandelion", "minecraft:poppy"));
                BetaKit.rock(p, x, z, -14, h - 3, 52, "minecraft:stone", "minecraft:dirt");
                ih = Math.max(ih, h);
            }
        keep(p, ix - 26, iz - 26, ix + 26, iz + 26);
        int ig = p.groundAt(ix, iz);
        p.fill(ix - 1, ig, iz - 1, ix + 1, ig, iz + 1, "minecraft:iron_block");
        p.set(ix, ig + 1, iz, "minecraft:beacon");
        // Clown's fleet in the south: three battleships and the flagship
        ship(p, -64, 60, 62);
        ship(p, -30, 60, 74);
        ship(p, 4, 60, 62);
        ship(p, -40, 84, 92, 7, 3);
        label(p, px, 58, pz, "Guardian City", "aqua");
        p.point("spawn", -40, deck + 1, -20);
        p.point("mayor", -40, deck + 1, -30);
        p.point("wall", 6, 2, 43);           // the causeway, facing the flagship
        p.point("beacon", ix, ig + 1, iz + 3);
        p.point("ships", -30, 2, 43);        // on the causeway, looking south at the fleet
        p.point("flagship", 6, 9, 92);       // the top deck of the flagship
        p.point("escape", -110, 0, -20);
        return p;
    }

    /** A redstone battleship: dark oak hull, red sails, TNT and dispensers along the sides. Bow points +x. */
    static void ship(Plan p, int x0, int len, int z0) {
        ship(p, x0, len, z0, 3, 1);
    }

    /**
     * A redstone battleship along +x: hull half-width w, decks stacked, dispenser cannons
     * with TNT along both sides, masts with red sails, the stern cabin and an observer clock.
     */
    static void ship(Plan p, int x0, int len, int z0, int w, int decks) {
        ship(p, x0, len, z0, w, decks, "minecraft:red_wool");
    }

    static void ship(Plan p, int x0, int len, int z0, int w, int decks, String sail) {
        int x1 = x0, x2 = x0 + len - 1, top = decks * 4;
        for (int x = x1; x <= x2; x++) {
            double t = (double) (x - x1) / (len - 1);
            int half = t > 0.82 ? (int) Math.round((1 - t) / 0.18 * w) : w; // the bow
            for (int z = z0 - half; z <= z0 + half; z++) {
                boolean side = Math.abs(z - z0) == half;
                p.set(x, -2, z, "minecraft:dark_oak_planks");
                p.set(x, -1, z, side ? "minecraft:dark_oak_planks" : "minecraft:air");
                for (int d = 0; d < decks; d++) {
                    int y = d * 4;
                    p.set(x, y, z, side ? "minecraft:dark_oak_planks" : "minecraft:spruce_planks");
                    if (side && d < decks - 1) for (int k = 1; k <= 3; k++) p.set(x, y + k, z, k == 2 && x % 3 == 0 ? "minecraft:air" : "minecraft:dark_oak_planks");
                    if (!side && d < decks - 1) for (int k = 1; k <= 3; k++) p.set(x, y + k, z, "minecraft:air");
                }
                if (side) p.set(x, top - 3, z, "minecraft:dark_oak_fence");
            }
            if (x % 4 == 0 && t < 0.82)
                for (int d = 0; d < decks; d++) {
                    int y = d * 4 + (d == decks - 1 ? 1 : 2);
                    p.set(x, y, z0 - w, "minecraft:dispenser[facing=north]");
                    p.set(x, y, z0 + w, "minecraft:dispenser[facing=south]");
                    p.set(x, y, z0 - w + 1, "minecraft:redstone_block");
                    p.set(x, y, z0 + w - 1, "minecraft:tnt");
                }
        }
        int deck = top - 4;
        int masts = Math.max(3, len / 18);
        for (int m = 1; m <= masts; m++) {
            int mx = x1 + len * m / (masts + 1), mh = deck + 12 + (m == (masts + 1) / 2 ? 6 : 0) + decks * 2;
            p.fill(mx, deck + 1, z0, mx, mh, z0, "minecraft:dark_oak_log");
            for (int y = deck + 4; y < mh - 1; y++)
                for (int dz = -w; dz <= w; dz++) if (dz != 0) p.set(mx, y, z0 + dz, sail);
            p.set(mx, mh + 1, z0, "minecraft:red_banner");
        }
        // stern cabin (the captain's), with the redstone clock on top
        p.fill(x1, deck + 1, z0 - w + 1, x1 + 6 + decks, deck + 4, z0 + w - 1, "minecraft:dark_oak_planks");
        p.fill(x1 + 1, deck + 1, z0 - w + 2, x1 + 5 + decks, deck + 3, z0 + w - 2, "minecraft:air");
        p.set(x1 + 2, deck + 5, z0, "minecraft:observer[facing=up]");
        p.set(x1 + 2, deck + 6, z0, "minecraft:observer[facing=down]");
        keep(p, x1 - 1, z0 - w - 1, x2 + 1, z0 + w + 1);
    }

    // ================================================================== 5. The Nether roof

    /**
     * The Nether roof (video 1:42-2:03): flat bedrock to every horizon. The group's shelters
     * (cobblestone and obsidian roofs on pillars, one roofed in gold blocks), and Clown's orbital
     * machine hanging in the sky: an obsidian deck with rail lanes, redstone lines, pistons,
     * observers, a TNT magazine and rows of dispensers pointing down.
     */
    static Site netherRoof() {
        Site p = new Site("netherroof", 100);
        p.clearTo = 60;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                p.ground[i] = Plan.hash(x, z, 51) < 0.10 ? 1 : 0;
                p.top[i] = "minecraft:bedrock";
                p.under[i] = "minecraft:bedrock";
                if (Plan.hash(x, z, 52) < 0.002) p.set(x, p.ground[i] + 1, z, "minecraft:netherrack");
            }
        keep(p, -100, -100, 100, 100);
        // the shelters
        shelter(p, -70, 62, 7, 4, "minecraft:cobblestone", "minecraft:cobblestone");
        shelter(p, -52, 42, 5, 4, "minecraft:cobblestone", "minecraft:cobblestone");
        shelter(p, -28, 22, 7, 4, "minecraft:obsidian", "minecraft:obsidian");
        shelter(p, -10, 36, 7, 4, "minecraft:cobblestone", "minecraft:gold_block");
        p.set(-10, 4, 36, "minecraft:obsidian");
        shelter(p, -40, 4, 5, 3, "minecraft:cobblestone", "minecraft:cobblestone");
        shelter(p, 6, 58, 5, 4, "minecraft:obsidian", "minecraft:cobblestone");
        for (int[] t : new int[][] {{-62, 30, 6}, {-20, 52, 9}, {-44, 70, 5}, {12, 20, 7}}) p.fill(t[0], 1, t[1], t[0], t[2], t[1], "minecraft:cobblestone");
        // the orbital machine
        int mx = 40, mz = -40, my = 40;
        for (int x = mx - 18; x <= mx + 18; x++)
            for (int z = mz - 8; z <= mz + 8; z++) {
                p.set(x, my, z, "minecraft:obsidian");
                p.set(x, my - 1, z, Math.floorMod(x, 3) == 0 && Math.floorMod(z, 3) == 0 ? "minecraft:dispenser[facing=down]" : "minecraft:obsidian");
                boolean side = Math.abs(z - mz) == 8;
                if (side) p.set(x, my + 1, z, Math.floorMod(x, 6) == 0 ? "minecraft:piston[facing=up]" : Math.floorMod(x, 6) == 3 ? "minecraft:observer[facing=up]" : "minecraft:obsidian");
                else if (Math.floorMod(z - mz, 3) == 0) p.set(x, my + 1, z, Math.floorMod(x, 8) == 0 ? "minecraft:rail[shape=east_west]" : "minecraft:powered_rail[shape=east_west,powered=true]");
                else if (Math.floorMod(z - mz, 3) == 1 && Math.floorMod(x + z, 5) != 0) p.set(x, my + 1, z, "minecraft:redstone_wire");
                if (z == mz - 7 || z == mz + 7) p.set(x, my - 2, z, "minecraft:obsidian");
            }
        // the magazine and the core
        p.fill(mx + 12, my + 1, mz - 5, mx + 16, my + 2, mz - 2, "minecraft:tnt");
        p.fill(mx + 12, my + 1, mz + 2, mx + 16, my + 2, mz + 5, "minecraft:tnt");
        p.fill(mx - 15, my + 1, mz - 1, mx - 13, my + 3, mz + 1, "minecraft:crying_obsidian");
        p.set(mx - 14, my + 4, mz - 1, "minecraft:wither_skeleton_skull");
        p.fill(mx - 2, my + 1, mz - 1, mx + 2, my + 1, mz + 1, "minecraft:redstone_block");
        p.set(mx, my + 2, mz, "minecraft:observer[facing=up]");
        // a ladder pillar up to it
        p.fill(mx - 21, 1, mz - 1, mx - 20, my, mz, "minecraft:obsidian");
        for (int y = 1; y <= my; y++) p.set(mx - 20, y, mz + 1, "minecraft:ladder[facing=south]");
        p.fill(mx - 20, my, mz - 1, mx - 19, my, mz + 1, "minecraft:obsidian");
        portal(p, 60, 0, 70);
        label(p, mx, my + 10, mz, "???", "dark_red");
        p.point("spawn", -80, 1, 80);
        p.point("shelter", -28, 1, 22);
        p.point("machine", mx, my + 1, mz + 4);
        p.point("machinetop", mx - 14, my + 4, mz + 1);
        p.point("exit", 61, 1, 72);
        return p;
    }

    /** A shelter thrown up on the bedrock: four pillars and a roof w x w at height h. */
    static void shelter(Plan p, int cx, int cz, int w, int h, String pillars, String roof) {
        int a = w / 2;
        for (int[] c : new int[][] {{-a, -a}, {a, -a}, {-a, a}, {a, a}}) p.fill(cx + c[0], 1, cz + c[1], cx + c[0], h - 1, cz + c[1], pillars);
        p.fill(cx - a, h, cz - a, cx + a, h, cz + a, roof);
        p.fill(cx - a, 1, cz - a, cx - a, 2, cz + a, pillars);
    }

    // ================================================================== 6. The Amplified

    /** Pigpen cipher letters on a 5 x 5 grid (1 = black block). Lines of a # grid or an X, dots for the second half. */
    static int[][] pigpen(char c) {
        // positions in the # grid: A B C / D E F / G H I ; J-R the same with a dot ; S T U V an X ; W X Y Z X with a dot
        String grid = "ABCDEFGHI", dot = "JKLMNOPQR", x1 = "STUV", x2 = "WXYZ";
        int[][] g = new int[5][5];
        int k = grid.indexOf(c);
        boolean d = false;
        if (k < 0 && (k = dot.indexOf(c)) >= 0) d = true;
        if (k >= 0) {
            int row = k / 3, col = k % 3;
            boolean top = row > 0, bottom = row < 2, left = col > 0, right = col < 2;
            for (int i = 0; i < 5; i++) {
                if (top) g[0][i] = 1;
                if (bottom) g[4][i] = 1;
                if (left) g[i][0] = 1;
                if (right) g[i][4] = 1;
            }
        } else {
            int v = x1.indexOf(c);
            if (v < 0) {
                v = x2.indexOf(c);
                d = true;
            }
            // the X: S is the top part (a V), T the left (>), U the right (<), V the bottom (^)
            for (int i = 0; i < 5; i++) {
                int t = i <= 2 ? i : 4 - i;
                switch (v) {
                    case 0 -> g[t][i] = 1;
                    case 1 -> g[i][t] = 1;
                    case 2 -> g[i][4 - t] = 1;
                    default -> g[4 - t][i] = 1;
                }
            }
        }
        if (d) g[2][2] = 1;
        return g;
    }

    /**
     * The Amplified (video 2:04-2:35): towering amplified mountains. In a meadow, eight giant
     * leaning stone monoliths on dirt mounds (three carry pigpen words: TEN, RIA, JIN) around the
     * pigpen key carved in the floor, its X's traced in gold. North, a ravine into the void; its
     * far wall is the white built cliff of the City of the Amplified: a classical city of columns
     * on a checkered floor, braziers, a triumphal arch, the domed capitol, a giant statue with a
     * spear, a courtyard with a big tree, the gold-block bridge and the six stasis chambers.
     */
    static Site amplified() {
        Site p = new Site("amplified", 104);
        p.clearTo = 80;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double n = Plan.fbm(x / 26.0, z / 26.0, 61, 5), ridge = 1 - Math.abs(Plan.fbm(x / 34.0, z / 34.0, 62, 3) * 2 - 1);
                int h = (int) Math.round(n * 38 + Math.pow(ridge, 3) * 46) - 22;
                p.ground[i] = h;
                p.top[i] = h > 44 ? "minecraft:snow_block" : h > 26 ? "minecraft:stone" : "minecraft:grass_block";
                p.under[i] = h > 26 ? "minecraft:stone" : "minecraft:dirt";
            }
        // the meadow (south) and the south rim of the ravine
        flatten(p, -60, 22, 60, 100, 2, 10, "minecraft:grass_block");
        flatten(p, -44, 0, 44, 26, 2, 8, "minecraft:grass_block");
        keep(p, -52, 2, 52, 98);
        BetaKit.pigpenKey(p, -22, 2, 42);
        int[] words = {0, 3, 5};
        String[] word = {"TEN", "RIA", "JIN"};
        for (int k = 0; k < 8; k++) {
            double a = k * Math.PI / 4 + 0.2;
            int mx = (int) Math.round(Math.cos(a) * 46), mz = 64 + (int) Math.round(Math.sin(a) * 31);
            for (int dx = -8; dx <= 8; dx++)
                for (int dz = -8; dz <= 8; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz) + Plan.hash(mx + dx, mz + dz, 65) * 1.5;
                    int hh = (int) Math.round((1 - d / 8.5) * 8);
                    for (int y = 3; y <= 2 + hh; y++)
                        p.set(mx + dx, y, mz + dz, Plan.mix(mx + dx, y, mz + dz, 66, "minecraft:coarse_dirt", "minecraft:coarse_dirt", "minecraft:dirt", "minecraft:rooted_dirt"));
                }
            double lx = (Plan.hash(k, 1, 67) - 0.5) * 4, lz = (Plan.hash(k, 2, 67) - 0.5) * 4, r = 3.6;
            BetaKit.pillar(p, mx, mz, r, 3, 56, lx, lz, "minecraft:smooth_stone", "minecraft:stone");
            for (int w = 0; w < 3; w++) {
                if (words[w] != k) continue;
                int sgn = mz < 64 ? 1 : -1;
                for (int l = 0; l < 3; l++) {
                    int[][] g = pigpen(word[w].charAt(l));
                    for (int row = 0; row < 5; row++) {
                        int y = 46 - l * 7 - row;
                        double ox = (y - 3) * lx / 10.0, oz = (y - 3) * lz / 10.0;
                        for (int c = 0; c < 5; c++) {
                            if (g[row][c] == 0) continue;
                            int x = (int) Math.round(ox + (c - 2) * sgn);
                            double dd = r * r - (x - ox) * (x - ox);
                            if (dd < 0) continue;
                            int z = sgn > 0 ? (int) Math.floor(oz + Math.sqrt(dd)) : (int) Math.ceil(oz - Math.sqrt(dd));
                            p.set(mx + x, y, mz + z, "minecraft:black_concrete");
                        }
                    }
                }
            }
            keep(p, mx - 12, mz - 12, mx + 12, mz + 12);
        }
        // the ravine into the void: the south edge is rough, the north one is the city's wall
        for (int x = -96; x <= 96; x++) {
            int south = -1 + (int) Math.round((Plan.fbm(x / 9.0, 3, 63, 2) - 0.5) * 8);
            int end = Math.max(0, Math.abs(x) - 84); // the ends close up
            for (int z = -22 + end; z <= south - end; z++) {
                int i = p.idx(x, z);
                p.ground[i] = -60;
                p.top[i] = "minecraft:magma_block";
                p.under[i] = "minecraft:basalt";
                p.set(x, -59, z, "minecraft:lava");
            }
        }
        keep(p, -98, -23, 98, 4);
        // the city plateau with its checkered floor
        flatten(p, -96, -104, 96, -23, 6, 8, "minecraft:smooth_quartz");
        for (int x = -96; x <= 96; x++)
            for (int z = -104; z <= -23; z++) {
                int i = p.idx(x, z);
                if (p.ground[i] != 6) continue;
                p.top[i] = (Math.floorMod(x, 4) < 2) == (Math.floorMod(z, 4) < 2) ? "minecraft:smooth_quartz" : "minecraft:smooth_sandstone";
                p.under[i] = "minecraft:stone";
            }
        keep(p, -90, -104, 90, -23);
        // the white wall that falls into the void
        for (int x = -96; x <= 96; x++) {
            for (int y = -60; y <= 6; y++) {
                int k = Math.floorMod(x, 8);
                String b = k == 0 ? "minecraft:quartz_pillar" : k >= 3 && k <= 5 && Math.floorMod(y, 14) >= 3 && Math.floorMod(y, 14) <= 10 ? "minecraft:gray_stained_glass_pane" : "minecraft:smooth_quartz";
                p.set(x, y, -23, b);
                if (k == 0) p.set(x, y, -22, "minecraft:quartz_pillar");
            }
            p.set(x, 7, -23, Math.floorMod(x, 4) == 0 ? "minecraft:smooth_quartz" : "minecraft:diorite_wall");
        }
        // the avenue, the arch, columns and braziers
        for (int z = -24; z >= -70; z--) for (int x = -4; x <= 4; x++) p.top[p.idx(x, z)] = Math.abs(x) == 4 ? "minecraft:cut_sandstone" : "minecraft:smooth_quartz";
        for (int z = -28; z >= -68; z -= 8) {
            column(p, -7, 6, z, 16);
            column(p, 7, 6, z, 16);
        }
        for (int z : new int[] {-26, -70}) {
            brazier(p, -10, 6, z);
            brazier(p, 10, 6, z);
        }
        p.fill(-9, 7, -34, -5, 22, -31, "minecraft:smooth_sandstone");
        p.fill(5, 7, -34, 9, 22, -31, "minecraft:smooth_sandstone");
        p.fill(-9, 18, -34, 9, 24, -31, "minecraft:smooth_sandstone");
        p.fill(-4, 18, -34, 4, 19, -31, BetaKit.AIR);
        p.fill(-9, 23, -34, 9, 23, -34, "minecraft:chiseled_sandstone");
        p.fill(-9, 25, -34, 9, 25, -31, "minecraft:cut_sandstone_slab[type=bottom]");
        // the capitol: steps, a portico of columns, a pediment, the drum and the dome
        for (int k = 0; k < 4; k++) p.fill(-20, 7 + k, -72 - k * 2, 20, 7 + k, -80, "minecraft:smooth_quartz");
        p.fill(-24, 10, -100, 24, 10, -80, "minecraft:smooth_quartz");
        for (int y = 11; y <= 28; y++)
            for (int x = -24; x <= 24; x++)
                for (int z = -100; z <= -84; z++) {
                    boolean edge = Math.abs(x) == 24 || z == -100 || z == -84;
                    if (!edge) { p.set(x, y, z, BetaKit.AIR); continue; }
                    boolean win = Math.floorMod(x, 6) >= 2 && Math.floorMod(x, 6) <= 3 && Math.floorMod(y - 11, 9) >= 2 && Math.floorMod(y - 11, 9) <= 6;
                    p.set(x, y, z, Math.floorMod(x, 6) == 0 ? "minecraft:quartz_pillar" : win ? "minecraft:light_blue_stained_glass_pane" : "minecraft:smooth_quartz");
                }
        p.fill(-1, 11, -84, 1, 15, -84, BetaKit.AIR);
        for (int x = -20; x <= 20; x += 5) column(p, x, 10, -81, 17);
        p.fill(-24, 28, -84, 24, 29, -79, "minecraft:smooth_quartz");
        for (int s = 0; s <= 8; s++) p.fill(-22 + s * 2, 30 + s, -79, 22 - s * 2, 30 + s, -84, "minecraft:smooth_quartz");
        p.fill(-24, 29, -100, 24, 29, -84, "minecraft:smooth_quartz");
        for (int y = 30; y <= 36; y++)
            for (int x = -10; x <= 10; x++)
                for (int z = -10; z <= 10; z++) {
                    double d = Math.sqrt(x * x + z * z);
                    if (d > 9.5) continue;
                    if (d > 8.5) p.set(x, y, -94 + z, Math.floorMod((int) Math.round(Math.atan2(z, x) * 8), 2) == 0 ? "minecraft:quartz_pillar" : "minecraft:light_blue_stained_glass_pane");
                    else p.set(x, y, -94 + z, y == 30 ? "minecraft:smooth_quartz" : BetaKit.AIR);
                }
        BetaKit.disc(p, 0, 37, -94, 9.5, "minecraft:smooth_quartz");
        BetaKit.dome(p, 0, 37, -94, 9, "minecraft:white_concrete", "minecraft:lantern");
        p.fill(0, 47, -94, 0, 49, -94, "minecraft:quartz_pillar");
        p.set(0, 50, -94, "minecraft:lantern");
        keep(p, -26, -104, 26, -70);
        // the statue with the spear
        p.fill(38, 7, -62, 50, 12, -52, "minecraft:cut_sandstone");
        p.fill(38, 12, -62, 50, 12, -52, "minecraft:chiseled_sandstone");
        BetaKit.statue(p, 44, 12, -57, 30, "minecraft:smooth_sandstone", "minecraft:cut_sandstone", "minecraft:sandstone", true, "minecraft:stripped_spruce_log", "minecraft:gold_block");
        // the courtyard with the big tree
        for (int k = 0; k < 12; k++) {
            double a = k * Math.PI / 6;
            column(p, -54 + (int) Math.round(Math.cos(a) * 16), 6, -60 + (int) Math.round(Math.sin(a) * 16), 14);
        }
        for (int x = -66; x <= -42; x++)
            for (int z = -72; z <= -48; z++) {
                double d = Math.sqrt(Math.pow(x + 54, 2) + Math.pow(z + 60, 2));
                if (d > 12) continue;
                p.top[p.idx(x, z)] = d > 10 ? "minecraft:cut_sandstone" : "minecraft:grass_block";
                if (d <= 10 && d > 4 && Plan.hash(x, z, 68) < 0.5) p.set(x, 7, z, Plan.hash(z, x, 68) < 0.6 ? "minecraft:pink_petals" : "minecraft:poppy");
            }
        BetaKit.bigTree(p, -54, 6, -60, 1.6, 14, 10, "minecraft:oak_log", "minecraft:oak_leaves[persistent=true]", 69);
        // the rest of the city: white palaces
        BetaKit.palace(p, -84, -100, -62, -82, 6, 20);
        BetaKit.palace(p, 60, -100, 86, -80, 6, 25);
        BetaKit.palace(p, -86, -44, -66, -28, 6, 15);
        BetaKit.palace(p, 62, -44, 86, -30, 6, 15);
        BetaKit.palace(p, -36, -60, -24, -40, 6, 15);
        BetaKit.palace(p, 20, -52, 32, -36, 6, 15);
        for (int[] b : new int[][] {{-70, -26}, {70, -26}, {-30, -72}, {30, -72}, {-54, -40}}) brazier(p, b[0], 6, b[1]);
        // the six stasis chambers at the edge
        for (int k = 0; k < 6; k++) {
            int x = -20 + k * 4, z = -26;
            p.set(x, 6, z, "minecraft:soul_sand");
            p.set(x, 7, z, "minecraft:water");
            p.set(x, 8, z, "minecraft:spruce_trapdoor[half=bottom,open=true,facing=south]");
            p.set(x - 1, 7, z, "minecraft:glass");
            p.set(x + 1, 7, z, "minecraft:glass");
            p.set(x, 7, z - 1, "minecraft:glass");
            p.set(x, 7, z + 1, "minecraft:glass");
        }
        // the slime flying machine, parked
        for (int x = 14; x <= 18; x++) {
            p.set(x, 7, -26, "minecraft:slime_block");
            p.set(x, 7, -25, "minecraft:honey_block");
        }
        p.set(16, 8, -26, "minecraft:observer[facing=north]");
        p.set(16, 8, -25, "minecraft:sticky_piston[facing=south]");
        // the gold bridge over the void, on a white truss
        for (int z = -24; z <= 4; z++) {
            double t = (z + 24) / 28.0;
            int y = 6 - (int) Math.round(3 * t);
            p.fill(29, y, z, 31, y, z, "minecraft:gold_block");
            p.set(28, y + 1, z, "minecraft:smooth_quartz_slab[type=bottom]");
            p.set(32, y + 1, z, "minecraft:smooth_quartz_slab[type=bottom]");
            int under = (int) Math.round(10 * Math.sin(Math.PI * t));
            for (int k = 1; k <= Math.max(1, under); k++) {
                p.set(28, y - k, z, "minecraft:smooth_quartz");
                p.set(32, y - k, z, "minecraft:smooth_quartz");
            }
            if (Math.floorMod(z, 4) == 0) p.fill(29, y - 1, z, 31, y - 1, z, "minecraft:smooth_quartz");
        }
        // Clown's army's half-built cobblestone bridges
        for (int bx : new int[] {-24, 10}) {
            int len = bx < 0 ? 9 : 13;
            for (int k = 0; k < len; k++) p.set(bx, 2, -2 - k, "minecraft:cobblestone");
        }
        label(p, 0, 44, -60, "City of the Amplified", "white");
        p.point("spawn", 0, 3, 96);
        p.point("monoliths", 0, 3, 64);
        p.point("edge", 0, 3, 8);
        p.point("city", 0, 7, -30);
        p.point("mayor", 0, 11, -82);
        p.point("bridgehead", 0, 3, 5);
        p.point("fallback", 0, 11, -88);
        return p;
    }

    /** Flatten a rectangle to height h, easing over a margin, with a top block where it is flat. */
    static void flatten(Plan p, int x1, int z1, int x2, int z2, int h, int margin, String top) {
        for (int x = x1; x <= x2; x++)
            for (int z = z1; z <= z2; z++) {
                if (!p.in(x, z)) continue;
                int i = p.idx(x, z);
                double t = Plan.smooth(0, margin, Math.min(Math.min(x - x1, x2 - x), Math.min(z - z1, z2 - z)));
                p.ground[i] = (int) Math.round(p.ground[i] * (1 - t) + h * t);
                if (t > 0.5) {
                    p.top[i] = top;
                    p.under[i] = "minecraft:dirt";
                }
            }
    }

    /** A classical column: base, round shaft of smooth sandstone, capital and abacus. */
    static void column(Plan p, int x, int g, int z, int h) {
        p.fill(x - 1, g + 1, z - 1, x + 1, g + 1, z + 1, "minecraft:cut_sandstone");
        for (int y = g + 2; y < g + h - 1; y++) {
            p.set(x, y, z, "minecraft:smooth_sandstone");
            p.set(x - 1, y, z, "minecraft:smooth_sandstone");
            p.set(x + 1, y, z, "minecraft:smooth_sandstone");
            p.set(x, y, z - 1, "minecraft:smooth_sandstone");
            p.set(x, y, z + 1, "minecraft:smooth_sandstone");
        }
        p.fill(x - 1, g + h - 1, z - 1, x + 1, g + h - 1, z + 1, "minecraft:chiseled_sandstone");
        p.fill(x - 2, g + h, z - 2, x + 2, g + h, z + 2, "minecraft:cut_sandstone");
    }

    /** A fire on a stand. */
    static void brazier(Plan p, int x, int g, int z) {
        p.set(x, g + 1, z, "minecraft:chiseled_quartz_block");
        p.set(x, g + 2, z, "minecraft:quartz_pillar");
        p.set(x, g + 3, z, "minecraft:smooth_sandstone");
        p.set(x, g + 4, z, "minecraft:campfire[lit=true]");
    }

    // ================================================================== 7. Treebo Village

    /**
     * Treebo Village (video 2:35-2:59): a jungle valley shut in by tall striped cliffs. Giant
     * trees carry round bamboo treehouses with tiered roofs, joined by bamboo bridges with granite
     * railings and sagging rope bridges. The tavern (red carpet, white tables) rings the
     * biggest tree; the festival hall is carved into the north cliff with tiers of seats. On the
     * ground: the farm with hedges and lanterns, the stone statues of Parrot and Theo, the mine.
     */
    static Site treebo() {
        Site p = new Site("treebo", 110);
        p.clearTo = 80;
        p.blend = 20;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double d = Math.sqrt(x * x + z * z) + (Plan.fbm(x / 16.0, z / 16.0, 71, 3) - 0.5) * 24;
                if (z > 50 && Math.abs(x) < 14) d = Math.min(d, 70); // the way in, from the south
                if (Math.abs(x) <= 34 && z <= -70) d = Math.max(d, 90); // the cliff the hall is cut into
                if (x <= -70 && Math.abs(z) <= 10) d = Math.max(d, 90); // the mine's cliff
                int floor = (int) Math.round((Plan.fbm(x / 20.0, z / 20.0, 72, 3) - 0.5) * 4);
                int h = d > 74 ? floor + (int) Math.min(66, (d - 74) * 3.2) : floor;
                p.ground[i] = h;
                p.top[i] = h - floor > 4 ? "minecraft:grass_block" : Plan.hash(x, z, 73) < 0.08 ? "minecraft:podzol" : Plan.hash(x, z, 74) < 0.05 ? "minecraft:moss_block" : "minecraft:grass_block";
                p.under[i] = h - floor > 4 ? "minecraft:stone" : "minecraft:dirt";
                if (h == floor && Plan.hash(x, z, 75) < 0.10) p.set(x, h + 1, z, Plan.hash(z, x, 75) < 0.7 ? "minecraft:short_grass" : "minecraft:fern");
            }
        // stripes in the cliff faces
        for (int x = -p.r + 1; x < p.r; x++)
            for (int z = -p.r + 1; z < p.r; z++) {
                int g = p.groundAt(x, z), lo = Math.min(Math.min(p.groundAt(x - 1, z), p.groundAt(x + 1, z)), Math.min(p.groundAt(x, z - 1), p.groundAt(x, z + 1)));
                if (g - lo < 2) continue;
                String[] band = {"minecraft:stone", "minecraft:andesite", "minecraft:dripstone_block", "minecraft:stone", "minecraft:tuff"};
                for (int y = lo; y < g; y++)
                    p.set(x, y, z, band[Math.floorMod((int) Math.floor((y + Plan.fbm(x / 9.0, z / 9.0, 76, 2) * 5) / 3), band.length)]);
            }
        keep(p, -76, -76, 76, 76);
        // the giant trees: cx, cz, trunk radius, height, canopy radius
        int[][] T = {{0, 0, 5, 56, 24}, {-42, -22, 4, 50, 19}, {40, -26, 4, 52, 19}, {-38, 30, 4, 46, 17}, {42, 28, 4, 48, 17}, {2, -48, 4, 50, 18}};
        int[] lvl = new int[T.length];
        for (int t = 0; t < T.length; t++) {
            int cx = T[t][0], cz = T[t][1], tr = T[t][2], g = p.groundAt(cx, cz);
            for (int y = 1; y <= 7; y++) {
                double rr = tr + (7 - y) * 0.8;
                for (int x = (int) -rr - 1; x <= rr + 1; x++)
                    for (int z = (int) -rr - 1; z <= rr + 1; z++) {
                        double a = Math.atan2(z, x), root = rr * (0.75 + 0.25 * Math.abs(Math.sin(a * 3)));
                        if (x * x + z * z <= root * root) p.set(cx + x, g + y, cz + z, "minecraft:dark_oak_wood");
                    }
            }
            jungleTree(p, cx, g, cz, tr, T[t][3], T[t][4], 77 + t);
            lvl[t] = g + 18;
            BetaKit.ringHouse(p, cx, cz, tr + 0.5, lvl[t], t == 0 ? 13 : tr + 6);
            if (T[t][3] >= 50) BetaKit.ringHouse(p, cx, cz, tr + 0.5, g + 32, tr + 4);
            // a spiral stair from the ground to the platform
            for (int y = 1; y <= 18; y++) {
                double a = y * 0.42;
                int x = (int) Math.round(Math.cos(a) * (tr + 1.6)), z = (int) Math.round(Math.sin(a) * (tr + 1.6));
                p.set(cx + x, g + y, cz + z, "minecraft:bamboo_planks");
                p.set(cx + x, g + y + 1, cz + z, BetaKit.AIR);
                p.set(cx + x, g + y + 2, cz + z, BetaKit.AIR);
            }
            keep(p, cx - T[t][4], cz - T[t][4], cx + T[t][4], cz + T[t][4]);
        }
        // bamboo bridges from the big tree to the others, rope bridges around the ring
        for (int t = 1; t < T.length; t++) linkTrees(p, T[0], lvl[0], 13, T[t], lvl[t], T[t][2] + 6, false);
        int[][] ring = {{1, 5}, {5, 2}, {2, 4}, {4, 3}, {3, 1}};
        for (int[] q : ring) linkTrees(p, T[q[0]], lvl[q[0]], T[q[0]][2] + 6, T[q[1]], lvl[q[1]], T[q[1]][2] + 6, true);
        // the tavern on the big tree: a ring of red carpet, white tables, lamps
        int ty = lvl[0];
        for (int x = -13; x <= 13; x++)
            for (int z = -13; z <= 13; z++) {
                double d = Math.sqrt(x * x + z * z);
                if (d > 6.5 && d <= 8.5) p.set(x, ty + 1, z, "minecraft:red_carpet");
            }
        for (int k = 0; k < 10; k++) {
            double a = k * Math.PI / 5 + 0.3;
            int x = (int) Math.round(Math.cos(a) * 10.5), z = (int) Math.round(Math.sin(a) * 10.5);
            if (Math.abs(x) <= 1 || Math.abs(z) <= 1) continue;
            p.set(x, ty + 1, z, "minecraft:bamboo_fence");
            p.set(x, ty + 2, z, "minecraft:smooth_quartz_slab[type=bottom]");
            p.set(x, ty + 4, z, "minecraft:red_wool");
            p.set(x, ty + 3, z, "minecraft:lantern[hanging=true]");
        }
        // the festival hall in the north cliff: tiers of seats round a floor, lanterns on chains
        for (int x = -24; x <= 24; x++)
            for (int z = -100; z <= -70; z++) {
                boolean door = z >= -72 && Math.abs(x) > 8;
                if (door) continue;
                int g0 = p.groundAt(0, -60);
                int top = z >= -72 ? g0 + 10 : g0 + 22 - (int) Math.round(Math.pow(x / 24.0, 2) * 6);
                for (int y = g0 + 1; y <= top; y++) p.set(x, y, z, BetaKit.AIR);
                p.set(x, g0, z, "minecraft:bamboo_planks");
                int dw = Math.min(Math.min(x + 24, 24 - x), z + 100);
                if (z < -74 && dw < 8) {
                    int seat = 8 - dw;
                    for (int y = g0 + 1; y <= g0 + seat; y++) p.set(x, y, z, y == g0 + seat ? "minecraft:bamboo_planks" : "minecraft:stripped_bamboo_block");
                    if (Math.floorMod(x * 5 + z * 3, 11) == 0) p.set(x, g0 + seat + 1, z, "minecraft:lantern");
                }
            }
        int hg = p.groundAt(0, -60);
        for (int[] c : new int[][] {{-10, -86}, {10, -86}, {0, -94}, {-10, -78}, {10, -78}}) {
            int ceil = hg + 22 - (int) Math.round(Math.pow(c[0] / 24.0, 2) * 6);
            p.fill(c[0], hg + 15, c[1], c[0], ceil, c[1], "minecraft:iron_chain[axis=y]");
            p.set(c[0], hg + 14, c[1], "minecraft:lantern[hanging=true]");
        }
        p.fill(-5, hg + 1, -98, 5, hg + 2, -94, "minecraft:bamboo_planks");
        p.set(0, hg + 3, -97, "minecraft:red_banner");
        keep(p, -30, -104, 30, -68);
        // the farm: wheat rows between hedges, lanterns on posts
        int fg = p.groundAt(40, 58);
        for (int x = 24; x <= 56; x++)
            for (int z = 46; z <= 70; z++) {
                p.ground[p.idx(x, z)] = fg;
                int k = Math.floorMod(z - 46, 6);
                if (k == 0) {
                    p.top[p.idx(x, z)] = "minecraft:grass_block";
                    p.set(x, fg + 1, z, "minecraft:oak_leaves[persistent=true]");
                    if (Math.floorMod(x, 8) == 0) {
                        p.set(x, fg + 2, z, "minecraft:oak_fence");
                        p.set(x, fg + 3, z, "minecraft:lantern");
                    }
                } else if (k == 3) {
                    p.top[p.idx(x, z)] = "minecraft:moss_block";
                    p.set(x, fg + 1, z, "minecraft:moss_carpet");
                } else {
                    p.top[p.idx(x, z)] = "minecraft:farmland[moisture=7]";
                    p.set(x, fg + 1, z, "minecraft:wheat[age=" + (5 + Math.floorMod(x + z, 3)) + "]");
                }
            }
        keep(p, 22, 44, 58, 72);
        // the statues of Parrot and Theo
        int sg = p.groundAt(0, 46);
        for (int x = -16; x <= 16; x++) for (int z = 38; z <= 54; z++) { p.ground[p.idx(x, z)] = sg; p.top[p.idx(x, z)] = "minecraft:stone_bricks"; }
        p.fill(-12, sg + 1, 42, -2, sg + 3, 48, "minecraft:polished_andesite");
        p.fill(2, sg + 1, 42, 12, sg + 3, 48, "minecraft:polished_andesite");
        BetaKit.statue(p, -7, sg + 3, 45, 18, "minecraft:stone", "minecraft:andesite", "minecraft:cobblestone", false, null, null);
        BetaKit.statue(p, 7, sg + 3, 45, 18, "minecraft:stone", "minecraft:andesite", "minecraft:cobblestone", true, "minecraft:stone", "minecraft:stone");
        sign(p, -7, sg + 4, 49, "south", "King Parrot", "", "");
        sign(p, 7, sg + 4, 49, "south", "Theo", "", "");
        keep(p, -16, 38, 16, 54);
        // the path in, lanterns along it
        for (int z = 56; z <= 104; z++)
            for (int x = -1; x <= 1; x++) p.top[p.idx(x, z)] = "minecraft:dirt_path";
        for (int z = 58; z <= 100; z += 8)
            for (int x : new int[] {-3, 3}) {
                int g = p.groundAt(x, z);
                p.fill(x, g + 1, z, x, g + 2, z, "minecraft:bamboo_fence");
                p.set(x, g + 3, z, "minecraft:lantern");
            }
        // the mine in the west cliff
        int mg = p.groundAt(-66, 0);
        for (int x = -100; x <= -66; x++) {
            p.fill(x, mg + 1, -1, x, mg + 3, 1, BetaKit.AIR);
            p.set(x, mg, 0, "minecraft:rail[shape=east_west]");
            if (Math.floorMod(x, 5) == 0) {
                p.fill(x, mg + 1, -2, x, mg + 3, -2, "minecraft:spruce_log");
                p.fill(x, mg + 1, 2, x, mg + 3, 2, "minecraft:spruce_log");
                p.fill(x, mg + 4, -2, x, mg + 4, 2, "minecraft:spruce_planks");
                p.set(x, mg + 3, 0, "minecraft:lantern[hanging=true]");
            }
        }
        label(p, 0, 78, 0, "Treebo Village", "green");
        p.point("spawn", 0, p.groundAt(0, 96) + 1, 96);
        p.point("statue", 0, sg + 1, 56);
        p.point("mayor", 0, lvl[0] + 1, 10);
        p.point("mine", -64, mg + 1, 0);
        p.point("scout", 54, p.groundAt(54, -54) + 1, -54);
        return p;
    }

    /** A giant jungle tree: trunk, long branches, and lumpy clumps of leaves at their ends. */
    static void jungleTree(Plan p, int cx, int g, int cz, int tr, int h, int cr, long seed) {
        String log = "minecraft:dark_oak_wood", leaf = "minecraft:jungle_leaves[persistent=true]";
        BetaKit.pillar(p, cx, cz, tr, g + 1, g + h, 0, 0, log);
        int n = 7;
        for (int b = 0; b < n; b++) {
            double a = b * 2 * Math.PI / n + Plan.hash(b, cx, seed) * 0.6;
            double reach = cr * (0.55 + Plan.hash(cz, b, seed) * 0.35);
            int by = g + h - 14 + (int) (Plan.hash(b, b, seed) * 12);
            int ex = 0, ez = 0, ey = by;
            for (int k = 0; k <= reach; k++) {
                ex = (int) Math.round(Math.cos(a) * k);
                ez = (int) Math.round(Math.sin(a) * k);
                ey = by + k / 3;
                p.set(cx + ex, ey, cz + ez, log);
                p.set(cx + ex, ey + 1, cz + ez, log);
            }
            blob(p, cx + ex, ey + 3, cz + ez, cr * 0.42, cr * 0.22, leaf, seed + b);
        }
        blob(p, cx, g + h + 2, cz, cr * 0.5, cr * 0.25, leaf, seed + 99);
        // vines hanging off the clumps
        for (int k = 0; k < 40; k++) {
            int x = cx + (int) Math.round((Plan.hash(k, 1, seed) - 0.5) * cr * 1.8), z = cz + (int) Math.round((Plan.hash(1, k, seed) - 0.5) * cr * 1.8);
            int y = g + h + 8;
            while (y > g + h - 20 && (p.get(x, y, z) == null || !p.get(x, y, z).equals(leaf))) y--;
            if (y <= g + h - 20) continue;
            int len = 3 + (int) (Plan.hash(k, k, seed) * 8);
            for (int d = 1; d <= len; d++) if (p.get(x, y - d, z) == null) p.set(x, y - d, z, "minecraft:jungle_leaves[persistent=true]");
        }
    }

    /** A lumpy ellipsoid of leaves. */
    static void blob(Plan p, int cx, int cy, int cz, double rh, double rv, String leaf, long seed) {
        for (int x = (int) -rh - 2; x <= rh + 2; x++)
            for (int z = (int) -rh - 2; z <= rh + 2; z++)
                for (int y = (int) -rv - 1; y <= rv + 1; y++) {
                    double d = (x * x + z * z) / (rh * rh) + (y * y) / (rv * rv);
                    double nz = (Plan.fbm((cx + x) / 4.0, (cz + z + y * 13) / 4.0, seed, 2) - 0.5) * 0.9;
                    if (d + nz <= 1 && p.get(cx + x, cy + y, cz + z) == null) p.set(cx + x, cy + y, cz + z, leaf);
                }
    }

    /** A bridge between two tree platforms, from edge to edge. */
    static void linkTrees(Plan p, int[] a, int ya, int ra, int[] b, int yb, int rb, boolean rope) {
        double dx = b[0] - a[0], dz = b[1] - a[1], len = Math.sqrt(dx * dx + dz * dz);
        double ux = dx / len, uz = dz / len;
        BetaKit.bridge(p, (int) Math.round(a[0] + ux * (ra + 2)), ya, (int) Math.round(a[1] + uz * (ra + 2)),
            (int) Math.round(b[0] - ux * (rb + 2)), yb, (int) Math.round(b[1] - uz * (rb + 2)), rope ? 3 : 1, rope);
    }

    // ================================================================== 8. The Mist

    /**
     * The way into the Mist and the Mist itself (video 3:02-3:47). South: savanna, and the
     * floating stone islands over a walled fortress, where Clown speaks. The big stone hall hides
     * the way down: a wooden tunnel, then a tall gothic stone-brick tunnel with a rail, campfires
     * and chains, coming up in a hall by the frozen sea. On the sea, the scout battleship stuck
     * in the ice. North-west, the Mist city: grey gothic towers and houses of deepslate, tuff and
     * stone with oxidized copper roofs round a snow plaza with dark line patterns. South-east,
     * far away: Ten's dark oak hut with its flared roof, in a marsh of mud paths, water and wheat.
     */
    static Site mist() {
        Site p = new Site("mist", 120);
        p.clearTo = 70;
        p.blend = 14;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                boolean north = z < -4 + (Plan.fbm(x / 14.0, 0, 84, 2) - 0.5) * 10;
                boolean sea = north && x > -18 + (Plan.fbm(0, z / 12.0, 85, 2) - 0.5) * 10 && z < -70 + (Plan.fbm(x / 12.0, 1, 86, 2) - 0.5) * 8;
                if (sea) {
                    p.ground[i] = -9 + (int) Math.round(Plan.fbm(x / 10.0, z / 10.0, 87, 2) * 3);
                    p.top[i] = Plan.hash(x, z, 88) < 0.7 ? "minecraft:gravel" : "minecraft:sand";
                    p.under[i] = "minecraft:sand";
                    p.water[i] = -1;
                    double ridge = Math.abs(Math.sin(x * 0.08 + z * 0.05 + Plan.fbm(x / 8.0, z / 8.0, 89, 2) * 3));
                    p.set(x, 0, z, Plan.mix(x, 0, z, 90, "minecraft:packed_ice", "minecraft:packed_ice", "minecraft:ice", "minecraft:snow_block"));
                    if (ridge < 0.07) for (int y = 1; y <= 1 + (int) (Plan.hash(x, z, 91) * 2.5); y++) p.set(x, y, z, "minecraft:packed_ice");
                    else if (Plan.hash(x, z, 92) < 0.25) p.set(x, 1, z, "minecraft:snow[layers=1]");
                } else if (north) {
                    p.ground[i] = 1 + (int) Math.round((Plan.fbm(x / 18.0, z / 18.0, 81, 3) - 0.5) * 4);
                    p.top[i] = "minecraft:snow_block";
                    p.under[i] = "minecraft:dirt";
                    if (Plan.hash(x, z, 82) < 0.008) p.top[i] = "minecraft:powder_snow";
                } else {
                    p.ground[i] = (int) Math.round((Plan.fbm(x / 24.0, z / 24.0, 81, 4) - 0.5) * 6);
                    p.top[i] = Plan.fbm(x / 7.0, z / 7.0, 93, 2) > 0.66 ? "minecraft:coarse_dirt" : "minecraft:grass_block";
                    double h = Plan.hash(z, x, 94);
                    if (h < 0.10) p.set(x, p.ground[i] + 1, z, h < 0.04 ? "minecraft:tall_dry_grass" : h < 0.07 ? "minecraft:short_dry_grass" : "minecraft:short_grass");
                }
            }
        long s = 83;
        // ---- the fortress under the floating islands
        int fx = -56, fz = 72, fg = p.groundAt(fx, fz);
        flatten(p, fx - 40, fz - 40, fx + 40, fz + 40, fg, 6, "minecraft:grass_block");
        for (int x = fx - 36; x <= fx + 36; x++)
            for (int z = fz - 36; z <= fz + 36; z++) {
                double d = Math.sqrt(Math.pow(x - fx, 2) + Math.pow(z - fz, 2));
                if (Math.abs(d - 33) > 1) continue;
                boolean gate = z > fz && Math.abs(x - fx) <= 3;
                for (int y = fg + 1; y <= fg + 12; y++) if (!gate || y > fg + 6) p.set(x, y, z, Plan.mix(x, y, z, s, "minecraft:stone_bricks", "minecraft:stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:mossy_stone_bricks"));
                if (d >= 33 && Math.floorMod(x + z, 2) == 0) p.set(x, fg + 13, z, "minecraft:stone_brick_wall");
            }
        for (int k = 0; k < 6; k++) {
            double a = k * Math.PI / 3 + 0.5;
            BetaKit.tower(p, fx + (int) Math.round(Math.cos(a) * 33), fz + (int) Math.round(Math.sin(a) * 33), 4, fg, fg + 18, "minecraft:stone_bricks", "minecraft:deepslate_tiles", "minecraft:glass_pane");
        }
        BetaKit.tower(p, fx + 14, fz + 8, 3, fg, fg + 36, "minecraft:light_blue_terracotta", "minecraft:stone_bricks", "minecraft:glass_pane");
        for (int[] h : new int[][] {{-20, 14}, {-12, 22}, {-24, -6}, {16, -10}, {20, 20}, {-4, -20}})
            house(p, fx + h[0], fg, fz + h[1], 7, 6, Plan.hash(h[0], h[1], s) < 0.5 ? "minecraft:acacia_planks" : "minecraft:spruce_planks", "minecraft:spruce_planks", "minecraft:spruce_planks", s);
        keep(p, fx - 40, fz - 40, fx + 40, Math.min(p.r, fz + 40));
        // ---- the floating islands: cx, cz, top, radius
        int[][] isl = {{-56, 70, 40, 18}, {-82, 52, 48, 10}, {-30, 50, 52, 9}, {-86, 92, 34, 9}, {-28, 94, 44, 11}, {-58, 38, 60, 8}};
        for (int[] q : isl) {
            for (int x = q[0] - q[3] - 2; x <= q[0] + q[3] + 2; x++)
                for (int z = q[1] - q[3] - 2; z <= q[1] + q[3] + 2; z++) {
                    double e = Math.sqrt(Math.pow(x - q[0], 2) + Math.pow(z - q[1], 2)) / q[3] + (Plan.fbm(x / 5.0, z / 5.0, s + q[0], 2) - 0.5) * 0.35;
                    if (e > 1) continue;
                    int depth = (int) Math.round(Math.pow(1 - e, 0.7) * q[3] * 1.3 + Plan.hash(x, z, s) * 3) + 2;
                    for (int y = q[2] - depth; y <= q[2]; y++)
                        p.set(x, y, z, y == q[2] ? "minecraft:grass_block" : y > q[2] - 3 ? "minecraft:dirt" : Plan.mix(x, y, z, s, "minecraft:stone", "minecraft:andesite", "minecraft:tuff", "minecraft:stone"));
                }
            // umbrella trees
            for (int t = 0; t < Math.max(1, q[3] / 6); t++) {
                int tx = q[0] + (int) Math.round((Plan.hash(q[0], t, s) - 0.5) * q[3]), tz = q[1] + (int) Math.round((Plan.hash(t, q[1], s) - 0.5) * q[3]);
                if (Math.abs(tx - q[0]) < 8 && Math.abs(tz - q[1]) < 6 && q == isl[0]) continue;
                int th = 6 + t % 3;
                p.fill(tx, q[2] + 1, tz, tx, q[2] + th, tz, "minecraft:stripped_birch_log");
                for (int y = 0; y <= 1; y++) BetaKit.disc(p, tx, q[2] + th + y, tz, 5 - y * 2, "minecraft:oak_leaves[persistent=true]");
            }
        }
        for (int k = 1; k < isl.length; k++) {
            int[] a = isl[0], b = isl[k];
            linkTrees(p, a, a[2], a[3] - 2, b, b[2], b[3] - 2, true);
        }
        int st = isl[0][2];
        p.fill(-62, st + 1, 66, -50, st + 1, 74, "minecraft:stone_bricks");
        for (int[] b : new int[][] {{-62, 66}, {-50, 66}, {-62, 74}, {-50, 74}}) {
            p.fill(b[0], st + 2, b[1], b[0], st + 3, b[1], "minecraft:dark_oak_fence");
            p.set(b[0], st + 4, b[1], "minecraft:red_banner");
        }
        // ---- the stone hall that hides the way down
        int hg = p.groundAt(0, 26);
        flatten(p, -16, 10, 16, 44, hg, 4, "minecraft:grass_block");
        for (int y = hg + 1; y <= hg + 14; y++)
            for (int x = -11; x <= 11; x++)
                for (int z = 16; z <= 38; z++) {
                    boolean edge = Math.abs(x) == 11 || z == 16 || z == 38;
                    if (!edge) { p.set(x, y, z, BetaKit.AIR); continue; }
                    boolean slit = (Math.abs(x) == 11 ? Math.floorMod(z, 4) == 0 : Math.floorMod(x, 4) == 2) && y >= hg + 5 && y <= hg + 10;
                    p.set(x, y, z, y <= hg + 2 ? "minecraft:deepslate_bricks" : slit ? "minecraft:gray_stained_glass_pane" : Plan.mix(x, y, z, s, "minecraft:stone_bricks", "minecraft:stone_bricks", "minecraft:cracked_stone_bricks"));
                }
        for (int z = 16; z <= 38; z += 4)
            for (int x : new int[] {-12, 12}) p.fill(x, hg + 1, z, x, hg + 12, z, "minecraft:polished_deepslate");
        BetaKit.gable(p, -11, 16, 11, 38, hg + 15, "minecraft:deepslate_tiles", "minecraft:stone_bricks", true);
        p.fill(-10, hg, 17, 10, hg, 37, "minecraft:spruce_planks");
        p.fill(-1, hg + 1, 38, 1, hg + 4, 38, BetaKit.AIR);
        keep(p, -16, 10, 16, 44);
        // the shaft down, with a ladder
        int tf = -11;
        for (int y = tf + 1; y < hg; y++) {
            p.set(0, y, 20, "minecraft:ladder[facing=north]");
            p.set(0, y, 21, "minecraft:stone_bricks");
            p.set(-1, y, 20, "minecraft:stone_bricks");
            p.set(1, y, 20, "minecraft:stone_bricks");
            p.set(0, y, 19, y <= tf + 3 ? BetaKit.AIR : "minecraft:stone_bricks");
        }
        p.set(0, hg, 20, "minecraft:spruce_trapdoor[facing=north,half=top,open=false]");
        // the wooden tunnel
        for (int z = 20; z >= -4; z--) {
            p.fill(-2, tf, z, 2, tf, z, "minecraft:oak_planks");
            p.fill(-2, tf + 4, z, 2, tf + 4, z, "minecraft:oak_planks");
            boolean frame = Math.floorMod(z, 4) == 0;
            for (int y = tf + 1; y <= tf + 3; y++) {
                p.set(-2, y, z, frame ? "minecraft:spruce_log" : "minecraft:stripped_oak_wood");
                p.set(2, y, z, frame ? "minecraft:spruce_log" : "minecraft:stripped_oak_wood");
                if (z < 20) p.fill(-1, y, z, 1, y, z, BetaKit.AIR);
            }
            if (frame) p.fill(-2, tf + 4, z, 2, tf + 4, z, "minecraft:spruce_log[axis=x]");
        }
        // the gothic tunnel
        String[] key = {"#####.", "....#.", "###.#.", "#...#.", "#####."};
        for (int z = -5; z >= -50; z--) {
            for (int x = -6; x <= 6; x++)
                for (int y = tf; y <= 2; y++) {
                    boolean in = isIn(x, y, tf);
                    boolean shell = !in && (y == tf || isIn(x - 1, y, tf) || isIn(x + 1, y, tf) || isIn(x, y - 1, tf) || isIn(x, y + 1, tf)) && Math.abs(x) <= 5;
                    if (in) p.set(x, y, z, BetaKit.AIR);
                    else if (shell) {
                        String b = "minecraft:stone_bricks";
                        int band = y - (tf + 4);
                        if (Math.abs(x) == 5 && band >= 0 && band < 5) b = key[band].charAt(Math.floorMod(z, 6)) == '#' ? "minecraft:polished_deepslate" : "minecraft:stone_bricks";
                        if (y == tf) b = Math.abs(x) <= 1 ? "minecraft:deepslate_tiles" : "minecraft:polished_andesite";
                        p.set(x, y, z, b);
                    }
                }
            p.set(0, tf + 1, z, "minecraft:rail[shape=north_south]");
            if (Math.floorMod(z, 10) == 0) {
                p.set(-4, tf + 1, z, "minecraft:campfire[lit=true,facing=east]");
                p.set(4, tf + 1, z, "minecraft:campfire[lit=true,facing=west]");
                p.set(0, -2, z, "minecraft:iron_chain[axis=y]");
                p.set(0, -3, z, "minecraft:lantern[hanging=true]");
            }
        }
        // the hall at the far end, and the stair up to the sea
        for (int z = -66; z <= -50; z++)
            for (int x = -12; x <= 12; x++)
                for (int y = tf; y <= 9; y++) {
                    boolean edge = Math.abs(x) == 12 || z == -66 || z == -50 || y == tf || y == 9;
                    if (z == -50 && isIn(x, y, tf)) continue;
                    p.set(x, y, z, edge ? (Math.floorMod(x, 4) == 0 && y > tf && y < 9 ? "minecraft:polished_deepslate" : "minecraft:stone_bricks") : BetaKit.AIR);
                }
        for (int k = 0; k <= 11; k++) p.fill(-2, tf + 1 + k, -53 - k, 2, tf + 1 + k, -53 - k, "minecraft:stone_bricks");
        p.fill(-2, 1, -64, 2, 1, -65, "minecraft:stone_bricks");
        p.fill(-1, 2, -66, 1, 5, -66, BetaKit.AIR);
        for (int[] c : new int[][] {{-9, -54}, {9, -54}, {-9, -62}, {9, -62}}) p.set(c[0], tf + 1, c[1], "minecraft:campfire[lit=true]");
        p.fill(0, 0, -58, 0, 8, -58, "minecraft:iron_chain[axis=y]");
        p.fill(-13, 10, -67, 13, 10, -49, "minecraft:deepslate_tiles");
        keep(p, -14, -68, 14, -48);
        // ---- the scout battleship stuck in the ice
        int bx = 14, bz = -92;
        for (int x = bx; x <= bx + 34; x++) {
            double t = (x - bx) / 34.0;
            int half = t > 0.8 ? (int) Math.round((1 - t) / 0.2 * 4) : 4;
            for (int z = bz - half; z <= bz + half; z++) {
                boolean side = Math.abs(z - bz) == half;
                for (int y = -6; y <= 1; y++) {
                    boolean bottom = y == -6;
                    if (side || bottom) p.set(x, y, z, Math.floorMod(x + y, 5) == 0 ? "minecraft:red_nether_bricks" : "minecraft:red_concrete");
                    else p.set(x, y, z, y == 1 ? "minecraft:mangrove_planks" : BetaKit.AIR);
                }
                if (side) p.set(x, 2, z, "minecraft:mangrove_fence");
            }
            if (Math.floorMod(x, 4) == 0 && t < 0.8) {
                p.set(x, -2, bz - 3, "minecraft:tnt");
                p.set(x, -2, bz + 3, "minecraft:tnt");
                p.set(x, -2, bz - 4, "minecraft:dispenser[facing=north]");
                p.set(x, -2, bz + 4, "minecraft:dispenser[facing=south]");
            }
        }
        p.fill(bx + 1, 2, bz - 3, bx + 6, 5, bz + 3, "minecraft:mangrove_planks");
        p.fill(bx + 2, 2, bz - 2, bx + 5, 4, bz + 2, BetaKit.AIR);
        p.fill(bx + 18, 2, bz, bx + 18, 9, bz, "minecraft:mangrove_log");
        p.set(bx + 18, 10, bz, "minecraft:red_banner");
        p.fill(bx + 20, 2, bz - 2, bx + 22, 2, bz + 1, "minecraft:tnt");
        keep(p, bx - 2, bz - 7, bx + 36, bz + 7);
        // ---- the Mist city
        int cx = -72, cz = -72;
        for (int x = -118; x <= -26; x++)
            for (int z = -118; z <= -18; z++) {
                int i = p.idx(x, z);
                if (!"minecraft:snow_block".equals(p.top[i]) && !"minecraft:powder_snow".equals(p.top[i])) continue;
                p.ground[i] = 1;
                p.top[i] = "minecraft:snow_block";
                int dx = Math.abs(x - cx), dz = Math.abs(z - cz);
                if (dx <= 18 && dz <= 18 && (Math.max(dx, dz) % 6 == 0 || (dx == dz && dx % 2 == 0))) p.top[i] = "minecraft:polished_deepslate";
                else if ((dx <= 2 || dz <= 2) && (dx > 18 || dz > 18)) p.top[i] = dx == 2 || dz == 2 ? "minecraft:cobbled_deepslate" : "minecraft:deepslate_tiles";
            }
        // the city wall, east and south, with gates on the roads
        for (int z = -118; z <= -18; z++)
            for (int y = 2; y <= 10; y++) if (Math.abs(z - cz) > 2 || y > 6) p.set(-24, y, z, "minecraft:stone_bricks");
        for (int x = -118; x <= -24; x++)
            for (int y = 2; y <= 10; y++) if (Math.abs(x - cx) > 2 || y > 6) p.set(x, y, -16, "minecraft:stone_bricks");
        for (int z = -118; z <= -18; z += 2) p.set(-24, 11, z, "minecraft:stone_brick_wall");
        for (int x = -118; x <= -24; x += 2) p.set(x, 11, -16, "minecraft:stone_brick_wall");
        // gothic houses round the plaza and along the roads
        int[][] gh = {{-96, -96, 11, 9, 16}, {-96, -48, 9, 11, 14}, {-48, -96, 11, 9, 18}, {-46, -46, 9, 9, 13}, {-98, -72, 9, 13, 15},
            {-72, -100, 13, 9, 20}, {-72, -44, 11, 9, 12}, {-48, -72, 9, 13, 16}, {-110, -30, 9, 9, 12}, {-34, -108, 9, 9, 14}, {-112, -104, 9, 9, 13}, {-36, -30, 9, 9, 12}};
        for (int[] h : gh) gothic(p, h[0], 1, h[1], h[2], h[3], h[4], s + h[0] * 7 + h[1]);
        int[][] tw = {{-86, -86, 5, 40}, {-58, -86, 4, 34}, {-86, -58, 4, 30}, {-58, -58, 5, 44}, {-104, -84, 4, 28}, {-40, -60, 4, 26}};
        for (int[] t : tw)
            BetaKit.tower(p, t[0], t[1], t[2], 1, 1 + t[3], Plan.hash(t[0], t[1], s) < 0.5 ? "minecraft:deepslate_bricks" : "minecraft:tuff_bricks", "minecraft:oxidized_cut_copper", "minecraft:gray_stained_glass_pane");
        keep(p, -120, -120, -22, -14);
        // ---- Ten's marsh and hut (far south-east)
        int ox = 84, oz = 84;
        for (int x = 50; x <= 120; x++)
            for (int z = 34; z <= 120; z++) {
                if (!p.in(x, z)) continue;
                int i = p.idx(x, z);
                double d = Math.sqrt(Math.pow(x - ox, 2) + Math.pow(z - oz, 2));
                p.ground[i] = d < 16 ? (int) Math.round(3 * (1 - d / 16)) : 0;
                p.top[i] = "minecraft:grass_block";
                boolean chan = Math.abs(Plan.fbm(x / 18.0, z / 18.0, 95, 2) - 0.5) < 0.03 && d > 16;
                boolean path = Math.abs(x - ox + Math.round(Math.sin(z * 0.2) * 1.5)) <= 1 && z < oz - 6 || Math.abs(z - 52) <= 1 && x >= 60 && x <= 112;
                if (chan && !path) {
                    p.ground[i] = -1;
                    p.top[i] = "minecraft:mud";
                    p.water[i] = 0;
                } else if (path) p.top[i] = Plan.mix(x, 0, z, 96, "minecraft:coarse_dirt", "minecraft:coarse_dirt", "minecraft:rooted_dirt", "minecraft:mud");
                else if (x >= 96 && x <= 114 && z >= 58 && z <= 72 && d > 16) {
                    boolean water = z == 65;
                    p.top[i] = water ? "minecraft:water" : "minecraft:farmland[moisture=7]";
                    if (!water) p.set(x, 1, z, "minecraft:wheat[age=7]");
                } else if (Plan.hash(x, z, 97) < 0.10) p.set(x, p.ground[i] + 1, z, Plan.hash(z, x, 97) < 0.3 ? "minecraft:firefly_bush" : "minecraft:short_grass");
            }
        for (int[] t : new int[][] {{62, 44}, {70, 108}, {110, 96}, {104, 40}, {58, 76}, {114, 118}}) acacia(p, t[0], p.groundAt(t[0], t[1]), t[1], s + t[0]);
        int tg = p.groundAt(ox, oz);
        BetaKit.pagoda(p, ox, tg, oz);
        portal(p, 102, 0, 80);
        keep(p, 50, 34, 120, 120);
        label(p, -56, st + 10, 70, "Floating Islands", "white");
        label(p, cx, 30, cz, "The Mist", "gray");
        p.point("spawn", 0, p.groundAt(0, 104) + 1, 104);
        p.point("lookout", -30, isl[2][2] + 1, 50);
        p.point("stage", -56, st + 2, 70);
        p.point("house", 0, hg + 1, 30);
        p.point("tunnel", 0, Math.max(1, p.groundAt(0, -72) + 1), -72);
        p.point("civ", cx, 2, cz);
        p.point("ten", ox, tg + 2, oz + 2);
        p.point("hill", ox, p.groundAt(ox, oz - 18) + 1, oz - 18);
        return p;
    }

    /** Inside the gothic tunnel's pointed section. */
    static boolean isIn(int x, int y, int tf) {
        return y > tf && y <= -2 - Math.abs(x) && Math.abs(x) <= 4;
    }

    /** A grey gothic house of the Mist: buttresses, tall windows, a steep oxidized copper roof. */
    static void gothic(Plan p, int cx, int g, int cz, int w, int d, int h, long seed) {
        int x1 = cx - w / 2, x2 = x1 + w - 1, z1 = cz - d / 2, z2 = z1 + d - 1;
        String wall = Plan.mix(cx, 0, cz, seed, "minecraft:deepslate_bricks", "minecraft:tuff_bricks", "minecraft:stone_bricks", "minecraft:polished_tuff");
        for (int y = g + 1; y <= g + h; y++)
            for (int x = x1; x <= x2; x++)
                for (int z = z1; z <= z2; z++) {
                    boolean ex = x == x1 || x == x2, ez = z == z1 || z == z2;
                    if (!ex && !ez) { p.set(x, y, z, BetaKit.AIR); continue; }
                    boolean post = (ex && ez) || (ex ? Math.floorMod(z - z1, 3) == 0 : Math.floorMod(x - x1, 3) == 0);
                    boolean win = !post && Math.floorMod(y - g, 6) >= 2 && Math.floorMod(y - g, 6) <= 4;
                    p.set(x, y, z, y == g + 1 ? "minecraft:polished_andesite" : post ? "minecraft:polished_deepslate" : win ? "minecraft:gray_stained_glass_pane" : wall);
                }
        p.fill(x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, "minecraft:spruce_planks");
        boolean alongZ = w < d;
        p.set(alongZ ? cx : x2, g + 1, alongZ ? z2 : cz, BetaKit.AIR);
        p.set(alongZ ? cx : x2, g + 2, alongZ ? z2 : cz, BetaKit.AIR);
        BetaKit.gable(p, x1, z1, x2, z2, g + h + 1, "minecraft:oxidized_cut_copper", wall, alongZ);
        if (Plan.hash(cx, cz, seed) < 0.4) for (int x = x1; x <= x2; x++) { p.set(x, g + h, z1, "minecraft:red_nether_bricks"); p.set(x, g + h, z2, "minecraft:red_nether_bricks"); }
        keep(p, x1 - 2, z1 - 2, x2 + 2, z2 + 2);
    }

    /** A savanna tree: a leaning acacia trunk and a flat crown. */
    static void acacia(Plan p, int x, int g, int z, long seed) {
        int dx = Plan.hash(x, z, seed) < 0.5 ? 1 : -1, h = 5 + (int) (Plan.hash(z, x, seed) * 3);
        int tx = x;
        for (int y = 1; y <= h; y++) {
            if (y > h / 2) tx = x + dx * (y - h / 2);
            p.set(tx, g + y, z, "minecraft:acacia_log");
        }
        for (int y = 0; y <= 1; y++) BetaKit.disc(p, tx, g + h + 1 + y, z, 4 - y * 2, "minecraft:acacia_leaves[persistent=true]");
    }
}
