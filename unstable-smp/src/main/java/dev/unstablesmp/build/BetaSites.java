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

    public static final String[] IDS = {"highwater", "clowncastle", "cavekingdom", "guardiancity", "netherroof", "amplified", "treebo", "mist"};

    public static Site make(String id) {
        return switch (id) {
            case "highwater" -> highWater();
            case "clowncastle" -> clownCastle();
            case "cavekingdom" -> caveKingdom();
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
     * High Water City, captured by ClownPierce at the start of the war: a town on an island in
     * the sea, walled in by Clown, with a cave from the cove up through the island, water
     * columns to the top, and a Nether portal that leads straight to Clown's castle.
     */
    static Site highWater() {
        Site p = new Site("highwater", 84);
        ocean(p, -12, 11);
        p.clearTo = 50;
        // the island
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                double e = Plan.en(x, z, 30, 26) + (Plan.fbm(x / 9.0, z / 9.0, 12, 3) - 0.5) * 0.25;
                if (e > 1.15) continue;
                int i = p.idx(x, z);
                p.ground[i] = e < 1 ? 2 + (int) Math.round((1 - e) * 4) : (int) Math.round(-12 + (1.15 - e) / 0.15 * 12);
                p.top[i] = e < 0.92 ? "minecraft:grass_block" : "minecraft:sand";
                p.under[i] = e < 0.92 ? "minecraft:dirt" : "minecraft:sand";
                p.water[i] = Integer.MIN_VALUE;
                if (e < 1) p.water[i] = Integer.MIN_VALUE;
            }
        // Clown's walls around it: blackstone with red banners
        for (int a = 0; a < 720; a++) {
            double t = a / 720.0 * Math.PI * 2;
            int x = (int) Math.round(Math.cos(t) * 31), z = (int) Math.round(Math.sin(t) * 27);
            int g = Math.max(p.groundAt(x, z), -1);
            for (int y = g + 1; y <= 12; y++) p.set(x, y, z, y % 6 == 0 ? "minecraft:polished_blackstone_bricks" : "minecraft:blackstone");
            if (a % 30 == 0) {
                p.fill(x, 13, z, x, 15, z, "minecraft:blackstone_wall");
                p.set(x, 16, z, "minecraft:soul_lantern");
            } else if (a % 2 == 0) p.set(x, 13, z, "minecraft:blackstone_wall");
            if (a % 60 == 15) p.set(x, 11, z, "minecraft:red_banner");
        }
        keep(p, -33, -29, 33, 29);
        // houses of the old town
        long s = 13;
        int[][] hs = {{-16, -10}, {-6, -14}, {8, -12}, {17, -4}, {15, 9}, {4, 14}, {-9, 12}, {-19, 3}};
        for (int[] h : hs) {
            int g = p.groundAt(h[0], h[1]);
            house(p, h[0], g, h[1], 7, 6, Plan.hash(h[0], h[1], s) < 0.5 ? "minecraft:stone_bricks" : "minecraft:spruce_planks",
                "minecraft:dark_oak_planks", "minecraft:spruce_planks", s);
        }
        // the plaza and the portal to Clown's castle
        int g0 = p.groundAt(0, 0);
        for (int x = -6; x <= 6; x++)
            for (int z = -6; z <= 6; z++) p.set(x, g0, z, Plan.mix(x, 0, z, 14, "minecraft:polished_andesite", "minecraft:stone_bricks", "minecraft:cracked_stone_bricks"));
        portal(p, 0, g0, 0);
        p.fill(-2, g0 + 1, -2, -2, g0 + 6, -2, "minecraft:nether_bricks");
        p.fill(3, g0 + 1, -2, 3, g0 + 6, -2, "minecraft:nether_bricks");
        p.set(-2, g0 + 7, -2, "minecraft:red_banner");
        p.set(3, g0 + 7, -2, "minecraft:red_banner");
        // the cove (west) and the cave up through the island
        for (int x = -46; x <= -24; x++)
            for (int z = -6; z <= 6; z++) {
                int i = p.idx(x, z);
                p.ground[i] = Math.min(p.ground[i], -6);
                p.water[i] = -1;
                p.top[i] = "minecraft:sand";
            }
        for (int x = -30; x <= -4; x++) {
            int cy = -4 + (x + 30) / 5;
            for (int dy = 0; dy <= 2; dy++)
                for (int dz = -1; dz <= 1; dz++) p.set(x, cy + dy, dz, dy == 0 && x > -24 ? "minecraft:air" : "minecraft:water");
        }
        // water columns (bubble columns) from the cave to the top
        for (int[] c : new int[][] {{-6, 0}, {-5, 0}}) {
            p.set(c[0], -5, c[1], "minecraft:soul_sand");
            for (int y = -4; y <= g0; y++) p.set(c[0], y, c[1], "minecraft:bubble_column[drag=false]");
        }
        for (int y = -4; y <= g0; y++) {
            p.set(-7, y, 0, "minecraft:glass");
            p.set(-4, y, 0, "minecraft:glass");
            p.set(-6, y, -1, "minecraft:glass");
            p.set(-5, y, -1, "minecraft:glass");
            p.set(-6, y, 1, "minecraft:glass");
            p.set(-5, y, 1, "minecraft:glass");
        }
        label(p, 0, g0 + 7, 0, "High Water City", "dark_aqua");
        p.point("spawn", -50, 1, 0);       // out at sea, west of the cove
        p.point("cove", -26, -1, 0);
        p.point("columns", -6, g0 + 1, 2);
        p.point("portal", 0, g0 + 1, 2);
        p.point("river", -56, 0, 20);
        return p;
    }

    // ================================================================== 2. Clown's castle (Nether)

    /** ClownPierce's castle in the Nether, with the balcony he gives his speech from. */
    static Site clownCastle() {
        Site p = new Site("clowncastle", 52);
        p.clearTo = 50;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double n = Plan.fbm(x / 12.0, z / 12.0, 21, 3);
                p.ground[i] = (int) Math.round((n - 0.5) * 6);
                p.top[i] = n > 0.62 ? "minecraft:crimson_nylium" : n < 0.3 ? "minecraft:soul_soil" : "minecraft:netherrack";
                p.under[i] = "minecraft:netherrack";
                if (Plan.hash(x, z, 22) < 0.004 && Math.abs(x) > 24) p.set(x, p.ground[i] + 1, z, "minecraft:fire");
            }
        // the plaza where the army stands
        for (int x = -22; x <= 22; x++)
            for (int z = 2; z <= 40; z++) {
                p.ground[p.idx(x, z)] = 0;
                p.set(x, 0, z, Plan.mix(x, 0, z, 23, "minecraft:polished_blackstone_bricks", "minecraft:cracked_polished_blackstone_bricks", "minecraft:blackstone"));
            }
        keep(p, -24, -30, 24, 42);
        // the castle: red nether bricks, gold trim
        box(p, -16, 0, -28, 16, 26, -4, "minecraft:red_nether_bricks", "minecraft:nether_bricks");
        p.fill(-15, 1, -27, 15, 25, -5, "minecraft:air");
        for (int y = 6; y <= 24; y += 6) p.fill(-16, y, -28, 16, y, -4, "minecraft:gold_block");
        for (int y = 6; y <= 24; y += 6) p.fill(-15, y, -27, 15, y, -5, "minecraft:nether_bricks");
        for (int[] t : new int[][] {{-16, -28}, {16, -28}, {-16, -4}, {16, -4}}) {
            for (int y = 0; y <= 34; y++) p.fill(t[0] - 2, y, t[1] - 2, t[0] + 2, y, t[1] + 2, y > 30 ? "minecraft:gold_block" : "minecraft:red_nether_bricks");
            p.set(t[0], 35, t[1], "minecraft:netherite_block");
            p.set(t[0], 36, t[1], "minecraft:soul_lantern");
        }
        for (int x = -15; x <= 15; x += 3)
            for (int y = 8; y <= 22; y += 6) p.fill(x, y, -4, x, y + 2, -4, "minecraft:crimson_trapdoor[facing=north,half=top,open=true]");
        p.fill(-2, 1, -4, 2, 5, -4, "minecraft:air"); // gate
        // the balcony over the plaza
        p.fill(-5, 12, -3, 5, 12, 0, "minecraft:polished_blackstone_bricks");
        p.fill(-5, 13, 0, 5, 13, 0, "minecraft:nether_brick_fence");
        p.fill(-5, 13, -3, -5, 13, 0, "minecraft:nether_brick_fence");
        p.fill(5, 13, -3, 5, 13, 0, "minecraft:nether_brick_fence");
        p.set(0, 13, 0, "minecraft:air");
        for (int x = -4; x <= 4; x += 4) p.set(x, 11, -3, "minecraft:red_banner");
        p.fill(-1, 13, -4, 1, 15, -4, "minecraft:air");
        // a throne inside
        p.fill(-1, 1, -26, 1, 1, -24, "minecraft:gold_block");
        p.set(0, 2, -25, "minecraft:red_nether_brick_stairs[facing=south]");
        p.fill(-1, 2, -26, 1, 5, -26, "minecraft:gold_block");
        // lava falls
        for (int x : new int[] {-20, 20}) p.fill(x, 1, -26, x, 1, -6, "minecraft:lava");
        // the portal back to High Water
        portal(p, 0, 0, 38);
        label(p, 0, 30, -4, "The Castle of the Nether", "red");
        p.point("spawn", 1, 1, 36);
        p.point("hide", -14, 1, 30);
        p.point("balcony", 0, 13, -2);
        p.point("torin", 1, 1, 6);
        return p;
    }

    // ================================================================== 3. Kingdom of the Caves

    /**
     * The Kingdom of the Caves under the biggest mountain on the server: a dark cavern with the
     * castle and the throne inside, and the start of the ice boat tunnel to the Great Sea.
     */
    static Site caveKingdom() {
        Site p = new Site("cavekingdom", 76);
        p.clearTo = 80;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double d = Math.sqrt(x * x + z * z) / 70.0, n = Plan.fbm(x / 16.0, z / 16.0, 31, 4);
                int h = (int) Math.round(Math.max(0, 1 - d) * 62 + (n - 0.5) * 12);
                p.ground[i] = Math.max(0, h);
                p.top[i] = h > 48 ? "minecraft:snow_block" : h > 30 ? "minecraft:stone" : h > 4 ? Plan.mix(x, 0, z, 32, "minecraft:stone", "minecraft:andesite", "minecraft:grass_block") : "minecraft:grass_block";
                p.under[i] = h > 4 ? "minecraft:stone" : "minecraft:dirt";
            }
        // the cavern
        for (int x = -34; x <= 34; x++)
            for (int z = -34; z <= 34; z++)
                for (int y = 1; y <= 24; y++) {
                    double e = Math.pow(x / 34.0, 2) + Math.pow(z / 34.0, 2) + Math.pow((y - 10) / 15.0, 2);
                    if (e > 1) continue;
                    if (p.groundAt(x, z) <= y + 2) continue;
                    p.set(x, y, z, "minecraft:air");
                    if (y == 1) p.set(x, 0, z, Plan.mix(x, 0, z, 33, "minecraft:deepslate_tiles", "minecraft:polished_deepslate", "minecraft:cobbled_deepslate"));
                }
        // fill the mountain body under the cavern ceiling with stone (the terrain only goes 4 deep)
        for (int x = -40; x <= 40; x++)
            for (int z = -40; z <= 40; z++) {
                int g = p.groundAt(x, z);
                for (int y = 1; y < g - 4; y++) if (p.get(x, y, z) == null) p.set(x, y, z, Plan.mix(x, y, z, 34, "minecraft:stone", "minecraft:deepslate", "minecraft:tuff"));
            }
        keep(p, -42, -42, 42, 42);
        // the south entrance tunnel
        for (int z = 30; z <= 76; z++)
            for (int x = -3; x <= 3; x++)
                for (int y = 1; y <= 6; y++) if (Math.abs(x) < 3 || y < 6) p.set(x, y, z, "minecraft:air");
        for (int z = 30; z <= 76; z++) p.fill(-3, 0, z, 3, 0, z, "minecraft:polished_deepslate");
        // the castle in the cavern
        box(p, -12, 0, -26, 12, 16, -8, "minecraft:deepslate_bricks", "minecraft:polished_deepslate");
        p.fill(-11, 1, -25, 11, 16, -9, "minecraft:air");
        for (int[] t : new int[][] {{-12, -26}, {12, -26}, {-12, -8}, {12, -8}}) p.fill(t[0] - 1, 1, t[1] - 1, t[0] + 1, 21, t[1] + 1, "minecraft:deepslate_tiles");
        p.fill(-2, 1, -8, 2, 5, -8, "minecraft:air");
        // throne
        p.fill(-2, 1, -24, 2, 1, -22, "minecraft:polished_blackstone");
        p.set(0, 2, -23, "minecraft:polished_blackstone_stairs[facing=south]");
        p.fill(-1, 2, -24, 1, 6, -24, "minecraft:gold_block");
        p.set(0, 7, -24, "minecraft:amethyst_cluster");
        // only a few lights: Clown hoards the night vision potion materials
        for (int[] l : new int[][] {{-8, -12}, {8, -12}, {-8, -22}, {8, -22}, {0, 20}, {0, 0}})
            p.set(l[0], 1, l[1], "minecraft:soul_lantern");
        // the ice boat tunnel to the Great Sea (north, out of the mountain)
        for (int z = -76; z <= -26; z++) {
            for (int x = -2; x <= 2; x++)
                for (int y = 1; y <= 4; y++) p.set(x, y, z, "minecraft:air");
            p.fill(-1, 0, z, 1, 0, z, "minecraft:blue_ice");
            p.set(-2, 1, z, "minecraft:stone_brick_wall");
            p.set(2, 1, z, "minecraft:stone_brick_wall");
            if (z % 8 == 0) p.set(0, 4, z, "minecraft:soul_lantern[hanging=true]");
        }
        keep(p, -3, -76, 3, -26);
        sign(p, 3, 2, -27, "south", "ICE BOAT", "TUNNEL", "to the Great Sea");
        label(p, 0, 18, -8, "Kingdom of the Caves", "aqua");
        p.point("spawn", 0, 1, 74);
        p.point("ambush", 0, 1, 66);
        p.point("hall", 0, 1, 2);
        p.point("throne", 0, 1, -20);
        p.point("tunnel", 0, 1, -30);
        return p;
    }

    // ================================================================== 4. Guardian City (the Great Sea)

    /**
     * Guardian City, the biggest civilization in the Great Sea (mayor Prism Marina): prismarine
     * platforms on pillars, bridges, walls with holes in them, the dolphin farm, and out at sea
     * the scouts' beacon island and Clown's redstone battleships.
     */
    static Site guardianCity() {
        Site p = new Site("guardiancity", 124);
        ocean(p, -14, 41);
        p.clearTo = 45;
        // platforms
        int[][] pl = {{0, 0, 12}, {-26, -10, 8}, {24, -14, 9}, {-18, 22, 7}, {22, 18, 8}, {0, -34, 7}};
        for (int[] q : pl) {
            for (int x = q[0] - q[2]; x <= q[0] + q[2]; x++)
                for (int z = q[1] - q[2]; z <= q[1] + q[2]; z++) {
                    if (Plan.en(x - q[0], z - q[1], q[2], q[2]) > 1) continue;
                    p.set(x, 2, z, Plan.mix(x, 2, z, 42, "minecraft:prismarine_bricks", "minecraft:prismarine_bricks", "minecraft:dark_prismarine"));
                    if (Math.abs(x - q[0]) % 6 == 0 && Math.abs(z - q[1]) % 6 == 0)
                        for (int y = p.groundAt(x, z) + 1; y < 2; y++) p.set(x, y, z, "minecraft:prismarine");
                }
            // a tower on each
            int th = 10 + q[2];
            for (int y = 3; y <= th; y++)
                for (int x = q[0] - 2; x <= q[0] + 2; x++)
                    for (int z = q[1] - 2; z <= q[1] + 2; z++) {
                        boolean edge = Math.abs(x - q[0]) == 2 || Math.abs(z - q[1]) == 2;
                        if (edge) p.set(x, y, z, y % 4 == 0 ? "minecraft:sea_lantern" : "minecraft:prismarine_bricks");
                    }
            p.fill(q[0] - 3, th + 1, q[1] - 3, q[0] + 3, th + 1, q[1] + 3, "minecraft:dark_prismarine_slab");
            p.set(q[0], th + 2, q[1], "minecraft:conduit");
            p.set(q[0], 3, q[1] + 2, "minecraft:air");
            p.set(q[0], 4, q[1] + 2, "minecraft:air");
        }
        // bridges between the platforms (the "beautiful bridges")
        for (int k = 1; k < pl.length; k++) {
            int[] a = pl[0], b = pl[k];
            int n = (int) Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]));
            for (int t = 0; t <= n; t++) {
                int x = a[0] + (b[0] - a[0]) * t / n, z = a[1] + (b[1] - a[1]) * t / n;
                int arch = (int) Math.round(Math.sin(Math.PI * t / n) * 3);
                p.fill(x - 1, 2 + arch, z - 1, x + 1, 2 + arch, z + 1, "minecraft:dark_prismarine");
                if (t % 4 == 0) p.set(x, 3 + arch, z, "minecraft:prismarine_wall");
            }
        }
        // the walls - with holes in them
        for (int a = 0; a < 900; a++) {
            double t = a / 900.0 * Math.PI * 2;
            int x = (int) Math.round(Math.cos(t) * 52), z = (int) Math.round(Math.sin(t) * 48);
            if (Plan.hash(a / 12, 0, 43) < 0.22) continue; // the holes
            for (int y = p.groundAt(x, z) + 1; y <= 8; y++) p.set(x, y, z, "minecraft:prismarine");
            p.set(x, 9, z, "minecraft:prismarine_wall");
        }
        // the dolphin farm: a glass aquarium on the main platform
        box(p, -8, 2, 4, -2, 7, 10, "minecraft:glass", "minecraft:sea_lantern");
        p.fill(-7, 3, 5, -3, 7, 9, "minecraft:water");
        p.command(-5, 4, 7, "summon minecraft:dolphin %X %Y %Z {PersistenceRequired:1b,Tags:[\"usmp_beta\"]}");
        p.command(-5, 4, 7, "summon minecraft:dolphin %X %Y %Z {PersistenceRequired:1b,Tags:[\"usmp_beta\"]}");
        label(p, -5, 9, 7, "Dolphin Farm", "aqua");
        // the scouts' island with their beacon (north-east, out at sea)
        for (int x = 56; x <= 70; x++)
            for (int z = -72; z <= -58; z++) {
                double e = Plan.en(x - 63, z + 65, 7, 7);
                if (e > 1) continue;
                int i = p.idx(x, z);
                p.ground[i] = (int) Math.round((1 - e) * 5);
                p.top[i] = "minecraft:grass_block";
                p.under[i] = "minecraft:dirt";
                p.water[i] = Integer.MIN_VALUE;
            }
        keep(p, 55, -73, 71, -57);
        int ig = 5;
        p.fill(62, ig, -66, 64, ig, -64, "minecraft:iron_block");
        p.set(63, ig + 1, -65, "minecraft:beacon");
        // three of Clown's redstone battleships (about 60 blocks each), coming in from the south...
        ship(p, -64, 60, 58);
        ship(p, -30, 60, 70);
        ship(p, 4, 60, 58);
        // ...and Clown's flagship behind them: much bigger and taller (about 400 players on it)
        ship(p, -40, 84, 84, 7, 3);
        label(p, 0, 26, 0, "Guardian City", "aqua");
        p.point("spawn", 0, 3, 14);
        p.point("mayor", 2, 3, 4);
        p.point("wall", 6, 10, 48);          // the south wall, facing the flagship
        p.point("beacon", 63, ig + 1, -62);
        p.point("ships", -30, 10, 48);       // on the wall, looking south at the fleet
        p.point("flagship", 6, 9, 84);       // the very top deck of the flagship
        p.point("escape", -84, 0, 0);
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
                for (int dz = -w; dz <= w; dz++) if (dz != 0) p.set(mx, y, z0 + dz, "minecraft:red_wool");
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
     * The Nether roof: bedrock wastes that go on forever, and Clown's orbital TNT machine that
     * fires on whoever travels it (a wither sound, then TNT out of nowhere every ~4 minutes).
     */
    static Site netherRoof() {
        Site p = new Site("netherroof", 70);
        p.clearTo = 40;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                p.ground[i] = Plan.hash(x, z, 51) < 0.12 ? 1 : 0;
                p.top[i] = "minecraft:bedrock";
                p.under[i] = "minecraft:bedrock";
                if (Plan.hash(x, z, 52) < 0.002) p.set(x, p.ground[i] + 1, z, "minecraft:netherrack");
            }
        keep(p, -70, -70, 70, 70);
        // the machine (north-east corner)
        int mx = 44, mz = -44;
        for (int y = 1; y <= 28; y++)
            for (int x = mx - 4; x <= mx + 4; x++)
                for (int z = mz - 4; z <= mz + 4; z++) {
                    boolean edge = Math.abs(x - mx) == 4 || Math.abs(z - mz) == 4;
                    if (edge) p.set(x, y, z, y % 7 == 0 ? "minecraft:redstone_block" : "minecraft:obsidian");
                    else if (y % 4 == 0) p.set(x, y, z, Plan.hash(x, z + y, 53) < 0.5 ? "minecraft:dispenser[facing=up]" : "minecraft:observer[facing=up]");
                }
        p.fill(mx - 1, 29, mz - 1, mx + 1, 34, mz + 1, "minecraft:crying_obsidian");
        p.set(mx, 35, mz, "minecraft:wither_skeleton_skull");
        p.fill(mx - 4, 1, mz + 4, mx - 4, 28, mz + 4, "minecraft:ladder[facing=south]");
        // shelters the group throws up (obsidian roofs)
        p.fill(-30, 3, 20, -26, 3, 24, "minecraft:obsidian");
        for (int[] c : new int[][] {{-30, 20}, {-26, 20}, {-30, 24}, {-26, 24}}) p.fill(c[0], 1, c[1], c[0], 2, c[1], "minecraft:obsidian");
        // the exit portal (south-east)
        portal(p, 50, 0, 56);
        label(p, mx, 38, mz, "???", "dark_red");
        p.point("spawn", -60, 1, 60);
        p.point("shelter", -28, 1, 22);
        p.point("machine", mx, 1, mz + 6);
        p.point("machinetop", mx, 29, mz);
        p.point("exit", 51, 1, 58);
        return p;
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
     * The Amplified: jagged mountains, eight gold monoliths (three carry pigpen writing: TEN,
     * RIA, JIN), the giant ravine to the void and the mayor's city on the other side, with the
     * slime flying machine and the six ender pearl stasis chambers.
     */
    static Site amplified() {
        Site p = new Site("amplified", 84);
        p.clearTo = 75;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double n = Plan.fbm(x / 22.0, z / 22.0, 61, 5), ridge = 1 - Math.abs(Plan.fbm(x / 30.0, z / 30.0, 62, 3) * 2 - 1);
                int h = (int) Math.round(n * 30 + ridge * ridge * 30) - 18;
                p.ground[i] = h;
                p.top[i] = h > 30 ? "minecraft:snow_block" : h > 18 ? "minecraft:stone" : "minecraft:grass_block";
                p.under[i] = h > 18 ? "minecraft:stone" : "minecraft:dirt";
            }
        // the monolith meadow (south) - flattened
        for (int x = -40; x <= 40; x++)
            for (int z = 30; z <= 80; z++) {
                int i = p.idx(x, z);
                double t = Plan.smooth(0, 8, Math.min(Math.min(x + 40, 40 - x), Math.min(z - 30, 80 - z)));
                p.ground[i] = (int) Math.round(p.ground[i] * (1 - t) + 2 * t);
                if (t > 0.5) {
                    p.top[i] = "minecraft:grass_block";
                    p.under[i] = "minecraft:dirt";
                }
            }
        keep(p, -34, 36, 34, 76);
        int[][] mono = {{-24, 44}, {-8, 42}, {8, 42}, {24, 44}, {-24, 62}, {-8, 66}, {8, 66}, {24, 62}};
        String[] words = {"TEN", null, "RIA", null, null, "JIN", null, null};
        for (int m = 0; m < mono.length; m++) {
            int mx = mono[m][0], mz = mono[m][1];
            for (int y = 3; y <= 20; y++) p.fill(mx - 2, y, mz - 1, mx + 2, y, mz + 1, "minecraft:gold_block");
            p.fill(mx - 1, 21, mz, mx + 1, 22, mz, "minecraft:gold_block");
            String w = words[m];
            if (w == null) continue;
            // carve the word on the south face, one letter above the other
            for (int l = 0; l < w.length(); l++) {
                int[][] g = pigpen(w.charAt(l));
                int top = 19 - l * 6;
                for (int r = 0; r < 5; r++)
                    for (int c = 0; c < 5; c++) if (g[r][c] == 1) p.set(mx - 2 + c, top - r, mz + 1, "minecraft:black_concrete");
            }
        }
        // the ravine to the void (east-west, across the whole site)
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -14; z <= 4; z++) {
                int i = p.idx(x, z);
                double w = 9 + (Plan.fbm(x / 10.0, 0, 63, 2) - 0.5) * 6;
                if (Math.abs(z + 5) > w) continue;
                p.ground[i] = -60;
                p.top[i] = "minecraft:magma_block";
                p.under[i] = "minecraft:basalt";
                p.water[i] = Integer.MIN_VALUE;
                p.set(x, -59, z, "minecraft:lava");
            }
        keep(p, -84, -15, 84, 5);
        // the mayor's city on the north side
        for (int x = -40; x <= 40; x++)
            for (int z = -60; z <= -16; z++) {
                int i = p.idx(x, z);
                double t = Plan.smooth(0, 6, Math.min(Math.min(x + 40, 40 - x), Math.min(z + 60, -16 - z)));
                p.ground[i] = (int) Math.round(p.ground[i] * (1 - t) + 6 * t);
                if (t > 0.5) {
                    p.top[i] = "minecraft:stone_bricks";
                    p.under[i] = "minecraft:stone";
                }
            }
        keep(p, -36, -56, 36, -18);
        long s = 64;
        for (int[] h : new int[][] {{-26, -46}, {-12, -50}, {4, -48}, {20, -46}, {-24, -30}, {22, -30}})
            house(p, h[0], 6, h[1], 9, 8, Plan.hash(h[0], h[1], s) < 0.5 ? "minecraft:spruce_planks" : "minecraft:stone_bricks", "minecraft:spruce_planks",
                "minecraft:oak_planks", s);
        // the six stasis chambers at the edge of the ravine
        for (int k = 0; k < 6; k++) {
            int x = -10 + k * 4, z = -18;
            p.set(x, 6, z, "minecraft:soul_sand");
            p.set(x, 7, z, "minecraft:water");
            p.set(x, 8, z, "minecraft:spruce_trapdoor[half=bottom,open=true,facing=south]");
            p.set(x - 1, 7, z, "minecraft:glass");
            p.set(x + 1, 7, z, "minecraft:glass");
            p.set(x, 7, z - 1, "minecraft:glass");
            p.set(x, 7, z + 1, "minecraft:glass");
        }
        // the slime flying machine (parked at the edge)
        for (int x = -2; x <= 2; x++) {
            p.set(x, 7, -16, "minecraft:slime_block");
            p.set(x, 7, -15, "minecraft:honey_block");
        }
        p.set(0, 8, -16, "minecraft:observer[facing=north]");
        p.set(0, 8, -15, "minecraft:sticky_piston[facing=south]");
        label(p, 0, 16, -40, "City of the Amplified", "green");
        p.point("spawn", 0, 3, 80);
        p.point("monoliths", 0, 3, 54);
        p.point("edge", 0, 3, 8);
        p.point("city", 0, 7, -24);
        p.point("mayor", 0, 7, -34);
        p.point("bridgehead", 0, 3, 7);
        p.point("fallback", 0, 7, -58);
        return p;
    }

    // ================================================================== 7. Treebo Village

    /** Treebo Village (mayor DTown Cat): a village of poor players in copper and iron around a giant tree, with the statue of Parrot and Theo. */
    static Site treebo() {
        Site p = new Site("treebo", 66);
        p.clearTo = 70;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                p.ground[i] = (int) Math.round((Plan.fbm(x / 20.0, z / 20.0, 71, 3) - 0.5) * 4);
                p.top[i] = "minecraft:grass_block";
            }
        keep(p, -40, -40, 40, 40);
        // the giant tree
        for (int y = -2; y <= 44; y++) {
            double rr = y < 4 ? 5.5 - y * 0.3 : 3.6;
            for (int x = -6; x <= 6; x++)
                for (int z = -6; z <= 6; z++) if (x * x + z * z <= rr * rr) p.set(x, y, z, "minecraft:dark_oak_wood");
        }
        for (int b = 0; b < 7; b++) {
            double a = b * Math.PI * 2 / 7;
            for (int i = 0; i <= 14; i++) {
                int x = (int) Math.round(Math.cos(a) * i), z = (int) Math.round(Math.sin(a) * i), y = 30 + i / 2 + b % 3;
                p.set(x, y, z, "minecraft:dark_oak_wood");
            }
        }
        for (int x = -22; x <= 22; x++)
            for (int z = -22; z <= 22; z++)
                for (int y = 30; y <= 52; y++) {
                    double d = Math.pow(x / 22.0, 2) + Math.pow(z / 22.0, 2) + Math.pow((y - 42) / 10.0, 2);
                    if (d <= 1 && p.get(x, y, z) == null && (d < 0.7 || Plan.hash(x * 3 + y, z, 72) > 0.3))
                        p.set(x, y, z, "minecraft:dark_oak_leaves[persistent=true]");
                }
        // a spiral stair up the trunk to a platform
        for (int y = 0; y <= 30; y++) {
            double a = y * 0.5;
            int x = (int) Math.round(Math.cos(a) * 6), z = (int) Math.round(Math.sin(a) * 6);
            p.set(x, y, z, "minecraft:spruce_slab[type=top]");
        }
        p.fill(-8, 30, -8, 8, 30, 8, "minecraft:spruce_planks");
        // the village: poor houses with copper roofs
        long s = 73;
        int[][] hs = {{-28, -12}, {-26, 10}, {-14, 28}, {12, 28}, {28, 12}, {28, -12}, {12, -28}, {-12, -28}};
        for (int[] h : hs)
            house(p, h[0], p.groundAt(h[0], h[1]), h[1], 7, 6, Plan.hash(h[0], h[1], s) < 0.5 ? "minecraft:oak_planks" : "minecraft:cobblestone",
                Plan.hash(h[1], h[0], s) < 0.5 ? "minecraft:cut_copper" : "minecraft:exposed_cut_copper", "minecraft:oak_planks", s);
        // festival: lanterns on posts around the tree
        for (int k = 0; k < 16; k++) {
            double a = k * Math.PI / 8;
            int x = (int) Math.round(Math.cos(a) * 16), z = (int) Math.round(Math.sin(a) * 16), g = p.groundAt(x, z);
            p.fill(x, g + 1, z, x, g + 3, z, "minecraft:oak_fence");
            p.set(x, g + 4, z, k % 2 == 0 ? "minecraft:lantern" : "minecraft:red_banner");
        }
        // the statue of Parrot and Theo on a pedestal (two big mannequins)
        int sg = p.groundAt(0, 22);
        p.fill(-3, sg + 1, 20, 3, sg + 1, 24, "minecraft:polished_andesite");
        p.command(-1, sg + 2, 22, "summon minecraft:mannequin %X %Y %Z {Tags:[\"usmp_beta\",\"usmp_build\"],profile:{name:\"ParrotX2\"},immovable:1b,"
            + "attributes:[{id:\"minecraft:scale\",base:2.5d}],Rotation:[0f,0f],description:{text:\"King Parrot\"}}");
        p.command(2, sg + 2, 22, "summon minecraft:mannequin %X %Y %Z {Tags:[\"usmp_beta\",\"usmp_build\"],profile:{name:\"TheobaldTheBird\"},immovable:1b,"
            + "attributes:[{id:\"minecraft:scale\",base:2.5d}],Rotation:[0f,0f],description:{text:\"Theo\"},equipment:{mainhand:{id:\"minecraft:iron_sword\",count:1}}}");
        label(p, 0, 56, 0, "Treebo Village", "green");
        p.point("spawn", 0, 1, 60);
        p.point("statue", 0, sg + 1, 27);
        p.point("mayor", 4, 1, 14);
        p.point("mine", -30, 1, -30);
        p.point("scout", 60, 1, -60);
        return p;
    }

    // ================================================================== 8. The Mist

    /**
     * The way into the Mist and the Mist itself: the floating-island fortress where Clown speaks
     * (with the house hiding the tunnel), the Mist civilization in the snow fog, and Ten's house
     * on the big hill at X 600,000 Z 600,000.
     */
    static Site mist() {
        Site p = new Site("mist", 84);
        p.clearTo = 70;
        for (int x = -p.r; x <= p.r; x++)
            for (int z = -p.r; z <= p.r; z++) {
                int i = p.idx(x, z);
                double n = Plan.fbm(x / 18.0, z / 18.0, 81, 4);
                p.ground[i] = (int) Math.round((n - 0.5) * 10);
                p.top[i] = z < 0 ? "minecraft:snow_block" : "minecraft:grass_block";
                p.under[i] = z < 0 ? "minecraft:packed_ice" : "minecraft:dirt";
                if (z < 0 && Plan.hash(x, z, 82) < 0.04) p.set(x, p.ground[i] + 1, z, "minecraft:powder_snow");
            }
        // the fortress of floating islands (south half)
        long s = 83;
        int[][] isl = {{0, 44, 28, 10}, {-26, 30, 22, 7}, {26, 30, 24, 7}, {-20, 62, 34, 6}, {22, 64, 32, 6}};
        for (int[] q : isl) {
            for (int x = q[0] - q[3]; x <= q[0] + q[3]; x++)
                for (int z = q[1] - q[3]; z <= q[1] + q[3]; z++) {
                    double e = Plan.en(x - q[0], z - q[1], q[3], q[3]);
                    if (e > 1) continue;
                    int depth = (int) Math.round((1 - e) * q[3] * 0.9) + 1;
                    for (int y = q[2] - depth; y <= q[2]; y++) p.set(x, y, z, y == q[2] ? "minecraft:grass_block" : y > q[2] - 3 ? "minecraft:dirt" : "minecraft:stone");
                }
            Nature.oak(p, q[0] + 3, q[1] - 2, s + q[0]);
        }
        p.fill(-6, 29, 40, 6, 29, 48, "minecraft:polished_blackstone_bricks"); // the speech stage on the middle island
        p.set(0, 30, 44, "minecraft:red_banner");
        keep(p, -36, 20, 36, 74);
        // the house with the tunnel down to the Mist
        int hg = p.groundAt(0, 14);
        house(p, 0, hg, 14, 7, 7, "minecraft:spruce_planks", "minecraft:spruce_planks", "minecraft:spruce_planks", s);
        for (int y = hg; y >= hg - 8; y--) p.set(0, y, 14 - (hg - y), "minecraft:air");
        for (int z = 14 - 9; z >= -20; z--)
            for (int dx = -1; dx <= 1; dx++)
                for (int y = hg - 9; y <= hg - 7; y++) p.set(dx, y, z, "minecraft:air");
        p.set(0, hg + 1, 14, "minecraft:spruce_trapdoor[half=bottom,open=false]");
        // the Mist civilization (north): stone buildings in the fog, shields of glass
        for (int[] h : new int[][] {{-30, -30}, {-14, -38}, {2, -32}, {18, -40}, {32, -28}, {-22, -54}, {10, -56}})
            house(p, h[0], p.groundAt(h[0], h[1]), h[1], 8, 7, "minecraft:stone_bricks", "minecraft:spruce_planks", "minecraft:spruce_planks", s);
        for (int y = 1; y <= 22; y++) p.fill(-1, y, -45, 1, y, -45, "minecraft:stone_bricks");
        p.set(0, 23, -45, "minecraft:bell");
        // Ten's hill and house (north-west corner) - "X 600,000 Z 600,000"
        for (int x = -84; x <= -40; x++)
            for (int z = -84; z <= -40; z++) {
                int i = p.idx(x, z);
                double d = Math.sqrt(Math.pow(x + 64, 2) + Math.pow(z + 64, 2)) / 22.0;
                if (d > 1) continue;
                p.ground[i] = Math.max(p.ground[i], (int) Math.round((1 - d * d) * 34));
                p.top[i] = "minecraft:grass_block";
                p.under[i] = "minecraft:dirt";
            }
        keep(p, -84, -84, -44, -44);
        int tg = p.groundAt(-64, -64);
        house(p, -64, tg, -64, 9, 8, "minecraft:stripped_spruce_log", "minecraft:deepslate_tiles", "minecraft:spruce_planks", s);
        p.set(-66, tg + 1, -66, "minecraft:redstone_lamp");
        p.set(-62, tg + 1, -66, "minecraft:comparator");
        p.set(-63, tg + 1, -66, "minecraft:repeater");
        for (int k = 0; k < 20; k++) {
            int x = -64 + (int) Math.round(k * 0.9), z = -48 - (int) Math.round(Math.sin(k * 0.4) * 2);
            p.set(x, p.groundAt(x, z), z, "minecraft:dirt_path");
        }
        sign(p, -60, tg + 1, -59, "south", "X 600,000", "Z 600,000", "");
        label(p, 0, 34, 44, "Floating Islands", "white");
        label(p, 0, 28, -45, "The Mist", "gray");
        p.point("spawn", 0, 1, 80);
        p.point("lookout", 30, 26, 64);
        p.point("stage", 0, 30, 44);
        p.point("house", 0, hg + 1, 14);
        p.point("tunnel", 0, hg - 8, -18);
        p.point("civ", 0, 1, -36);
        p.point("ten", -64, tg + 1, -60);
        p.point("hill", -50, 1, -50);
        return p;
    }
}
