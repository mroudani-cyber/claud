package dev.unstablesmp.build;

/** Building pieces for the beta sites, matched to what the video shows. Pure Java. */
final class BetaKit {
    private BetaKit() {}

    static final String AIR = "minecraft:air";

    /** Solid rock for a column between y1 and y2 (cliffs and mountain bodies the terrain doesn't cover). */
    static void rock(Plan p, int x, int z, int y1, int y2, long seed, String... mix) {
        for (int y = y1; y <= y2; y++) if (p.get(x, y, z) == null) p.set(x, y, z, Plan.mix(x, y, z, seed, mix));
    }

    /**
     * Gable roof over x1..x2, z1..z2 starting at height y, ridge along x (or along z when alongZ),
     * one block overhang, with a ridge of the trim block.
     */
    static void gable(Plan p, int x1, int z1, int x2, int z2, int y, String roof, String trim, boolean alongZ) {
        int w = alongZ ? x2 - x1 : z2 - z1;
        for (int s = 0; s <= (w + 2) / 2; s++) {
            int yy = y + s;
            if (alongZ) {
                p.fill(x1 - 1 + s, yy, z1 - 1, x1 - 1 + s, yy, z2 + 1, roof);
                p.fill(x2 + 1 - s, yy, z1 - 1, x2 + 1 - s, yy, z2 + 1, roof);
                // gable ends
                for (int x = x1 + s; x <= x2 - s; x++) {
                    p.set(x, yy, z1, trim);
                    p.set(x, yy, z2, trim);
                }
            } else {
                p.fill(x1 - 1, yy, z1 - 1 + s, x2 + 1, yy, z1 - 1 + s, roof);
                p.fill(x1 - 1, yy, z2 + 1 - s, x2 + 1, yy, z2 + 1 - s, roof);
                for (int z = z1 + s; z <= z2 - s; z++) {
                    p.set(x1, yy, z, trim);
                    p.set(x2, yy, z, trim);
                }
            }
        }
    }

    /**
     * A half-timbered house like High Water's and Guardian City's: stone foundation, a timber
     * frame (posts every 3 blocks), light plaster between, glass windows, a steep coloured roof.
     */
    static void tudor(Plan p, int cx, int g, int cz, int w, int d, int floors, String roof, long seed) {
        int x1 = cx - w / 2, x2 = x1 + w - 1, z1 = cz - d / 2, z2 = z1 + d - 1, top = g + floors * 4;
        String frame = "minecraft:stripped_spruce_log", fill = Plan.hash(cx, cz, seed) < 0.5 ? "minecraft:birch_planks" : "minecraft:white_terracotta";
        p.fill(x1, g, z1, x2, g, z2, "minecraft:stone_bricks");
        for (int y = g + 1; y <= top; y++)
            for (int x = x1; x <= x2; x++)
                for (int z = z1; z <= z2; z++) {
                    boolean edgeX = x == x1 || x == x2, edgeZ = z == z1 || z == z2;
                    if (!edgeX && !edgeZ) {
                        p.set(x, y, z, AIR);
                        continue;
                    }
                    boolean post = (edgeX && edgeZ) || (edgeX ? (z - z1) % 3 == 0 : (x - x1) % 3 == 0);
                    boolean beam = (y - g) % 4 == 0;
                    String b = y == g + 1 ? "minecraft:stone_bricks" : post || beam ? frame : fill;
                    if (!post && !beam && (y - g) % 4 == 2 && y > g + 1) b = "minecraft:glass_pane";
                    p.set(x, y, z, b);
                }
        for (int f = 1; f < floors; f++) p.fill(x1 + 1, g + f * 4, z1 + 1, x2 - 1, g + f * 4, z2 - 1, "minecraft:spruce_planks");
        p.fill(x1 + 1, g, z1 + 1, x2 - 1, g, z2 - 1, "minecraft:spruce_planks");
        // door on the long side facing +z
        p.set(cx, g + 1, z2, "minecraft:spruce_door[half=lower,facing=south]");
        p.set(cx, g + 2, z2, "minecraft:spruce_door[half=upper,facing=south]");
        gable(p, x1, z1, x2, z2, top + 1, roof, "minecraft:dark_oak_planks", w < d);
        p.set(cx, top, cz, "minecraft:lantern[hanging=true]");
        BetaSites.keep(p, x1 - 2, z1 - 2, x2 + 2, z2 + 2);
    }

    /** Round tower (cylinder) of radius r from y1 to y2, hollow, with a cone roof. */
    static void tower(Plan p, int cx, int cz, int r, int y1, int y2, String wall, String roof, String window) {
        for (int y = y1; y <= y2; y++)
            for (int x = -r; x <= r; x++)
                for (int z = -r; z <= r; z++) {
                    double d = Math.sqrt(x * x + z * z);
                    if (d > r + 0.5) continue;
                    if (d > r - 0.5) p.set(cx + x, y, cz + z, (y - y1) % 6 == 3 && (x == 0 || z == 0) && window != null ? window : wall);
                    else p.set(cx + x, y, cz + z, y == y1 ? "minecraft:spruce_planks" : AIR);
                }
        for (int s = 0; s <= r + 1; s++) {
            int rr = r + 1 - s;
            for (int x = -rr; x <= rr; x++)
                for (int z = -rr; z <= rr; z++)
                    if (Math.sqrt(x * x + z * z) <= rr + 0.5) p.set(cx + x, y2 + 1 + s * 2, cz + z, roof);
            for (int x = -rr; x <= rr; x++)
                for (int z = -rr; z <= rr; z++)
                    if (Math.sqrt(x * x + z * z) <= rr + 0.5 && rr > 0) p.set(cx + x, y2 + 2 + s * 2, cz + z, roof);
        }
        BetaSites.keep(p, cx - r - 2, cz - r - 2, cx + r + 2, cz + r + 2);
    }

    /** Solid cylinder, optionally leaning: the centre moves (lx, lz) per 10 blocks up. */
    static void pillar(Plan p, int cx, int cz, double r, int y1, int y2, double lx, double lz, String... mix) {
        for (int y = y1; y <= y2; y++) {
            double ox = (y - y1) * lx / 10.0, oz = (y - y1) * lz / 10.0;
            for (int x = (int) -Math.ceil(r + 1); x <= Math.ceil(r + 1); x++)
                for (int z = (int) -Math.ceil(r + 1); z <= Math.ceil(r + 1); z++) {
                    double dx = x - ox + 0.5 - (ox - Math.floor(ox)), dz = z - oz;
                    if (Math.sqrt((x - ox) * (x - ox) + (z - oz) * (z - oz)) <= r)
                        p.set(cx + x, y, cz + z, mix.length == 1 ? mix[0] : (y % 4 == 0 ? mix[1] : mix[0]));
                }
        }
    }

    /** A line of arches (aqueduct / colonnade) from (x1,z) to (x2,z), deck at height top. */
    static void arches(Plan p, int x1, int x2, int z, int base, int top, int span, int depth, String block) {
        for (int x = x1; x <= x2; x++) {
            int k = Math.floorMod(x - x1, span);
            double t = (double) k / span;                // 0 at a pier
            int open = k == 0 || k == 1 ? -1 : (int) Math.round(base + (top - 3 - base) * Math.sin(Math.PI * Math.min(1, (k - 1.0) / (span - 2))));
            for (int dz = 0; dz < depth; dz++) {
                int zz = z + dz;
                for (int y = base; y <= top; y++) {
                    if (k > 1 && y < open) continue;
                    p.set(x, y, zz, block);
                }
                if (dz == 0 || dz == depth - 1) p.set(x, top + 1, zz, x % 2 == 0 ? block : "minecraft:quartz_slab");
            }
        }
    }

    /** Disc of a block at height y. */
    static void disc(Plan p, int cx, int y, int cz, double r, String b) {
        for (int x = (int) -r; x <= r; x++)
            for (int z = (int) -r; z <= r; z++)
                if (x * x + z * z <= r * r) p.set(cx + x, y, cz + z, b);
    }

    /** Big tree: trunk of radius tr up to h, wide round canopy. */
    static void bigTree(Plan p, int cx, int g, int cz, double tr, int h, double cr, String log, String leaves, long seed) {
        pillar(p, cx, cz, tr, g + 1, g + h, 0, 0, log);
        for (int y = -4; y <= 6; y++) {
            double rr = cr * Math.sqrt(Math.max(0, 1 - Math.pow(y / 6.5, 2)));
            for (int x = (int) -rr; x <= rr; x++)
                for (int z = (int) -rr; z <= rr; z++)
                    if (x * x + z * z <= rr * rr && Plan.hash(cx + x, cz + z + y * 31, seed) < 0.9 && p.get(cx + x, g + h + y, cz + z) == null)
                        p.set(cx + x, g + h + y, cz + z, leaves);
        }
        // a few branches
        for (int a = 0; a < 4; a++) {
            double t = a * Math.PI / 2 + 0.6;
            for (int s = 0; s < cr * 0.7; s++) p.set(cx + (int) Math.round(Math.cos(t) * s), g + h - 3 + s / 3, cz + (int) Math.round(Math.sin(t) * s), log);
        }
    }

    /** Hemisphere dome of radius r sitting at height y. */
    static void dome(Plan p, int cx, int y, int cz, int r, String b, String top) {
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++)
                for (int h = 0; h <= r; h++) {
                    double d = Math.sqrt(x * x + z * z + h * h);
                    if (d <= r + 0.5 && d > r - 0.7) p.set(cx + x, y + h, cz + z, b);
                }
        p.set(cx, y + r + 1, cz, top);
    }

    /** A white palace block: quartz walls with pillars, windows, a flat roof with a balustrade. */
    static void palace(Plan p, int x1, int z1, int x2, int z2, int g, int h) {
        for (int y = g + 1; y <= g + h; y++)
            for (int x = x1; x <= x2; x++)
                for (int z = z1; z <= z2; z++) {
                    boolean edge = x == x1 || x == x2 || z == z1 || z == z2;
                    if (!edge) { p.set(x, y, z, AIR); continue; }
                    boolean pil = ((x - x1) % 4 == 0 && (z == z1 || z == z2)) || ((z - z1) % 4 == 0 && (x == x1 || x == x2));
                    boolean win = !pil && (y - g) % 5 >= 2 && (y - g) % 5 <= 3;
                    p.set(x, y, z, pil ? "minecraft:quartz_pillar" : win ? "minecraft:light_blue_stained_glass_pane" : y == g + h ? "minecraft:chiseled_quartz_block" : "minecraft:smooth_quartz");
                }
        p.fill(x1, g, z1, x2, g, z2, "minecraft:polished_diorite");
        p.fill(x1, g + h + 1, z1, x2, g + h + 1, z2, "minecraft:smooth_quartz");
        for (int x = x1; x <= x2; x++) { p.set(x, g + h + 2, z1, "minecraft:diorite_wall"); p.set(x, g + h + 2, z2, "minecraft:diorite_wall"); }
        for (int z = z1; z <= z2; z++) { p.set(x1, g + h + 2, z, "minecraft:diorite_wall"); p.set(x2, g + h + 2, z, "minecraft:diorite_wall"); }
        for (int y = g + 5; y < g + h; y += 5) p.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:smooth_quartz");
        BetaSites.keep(p, x1 - 1, z1 - 1, x2 + 1, z2 + 1);
    }

    /** 3 x 5 block letters A-Z, rows top to bottom, '#' = block. */
    static final String[] FONT = {
        ".#.#.#####.##.#", "##.#.###.#.###.", ".###..#..#...##", "##.#.##.##.###.", "####..##.#..###", "####..##.#..#..",
        ".###..#.##.#.##", "#.##.#####.##.#", "###.#..#..#.###", "..#..#..##.#.#.", "#.##.###.#.##.#", "#..#..#..#..###",
        "#.########.##.#", "##.#.##.##.##.#", ".#.#.##.##.#.#.", "##.#.###.#..#..", ".#.#.##.###..##", "##.#.###.#.##.#",
        ".###...#...###.", "###.#..#..#..#.", "#.##.##.##.####", "#.##.##.##.#.#.", "#.##.########.#", "#.##.#.#.#.##.#",
        "#.##.#.#..#..#.", "###..#.#.#..###"};

    /** A letter laid flat on the floor, read facing north: rows run +z, columns +x. */
    static void floorLetter(Plan p, char c, int x0, int y, int z0, String b) {
        String g = FONT[c - 'A'];
        for (int r = 0; r < 5; r++)
            for (int k = 0; k < 3; k++) if (3 * r + k < g.length() && g.charAt(3 * r + k) == '#') p.set(x0 + k, y, z0 + r, b);
    }

    /**
     * The pigpen key carved in the floor (video 2:05): stone bricks, black lines, the two # grids
     * (A-I, J-R with dots) and the two X's (S-V, W-Z with dots) traced in gold. 44 x 44.
     */
    static void pigpenKey(Plan p, int x0, int y, int z0) {
        String bg = "minecraft:stone_bricks", ink = "minecraft:black_concrete", gold = "minecraft:gold_block";
        p.fill(x0 - 2, y, z0 - 2, x0 + 45, y, z0 + 45, bg);
        for (int f = 0; f < 4; f++) {
            int fx = x0 + (f % 2) * 24, fz = z0 + (f / 2) * 24;
            boolean dots = f % 2 == 1;
            if (f < 2) {
                for (int i = 0; i < 20; i++)
                    for (int l : new int[] {6, 13}) {
                        p.set(fx + l, y, fz + i, ink);
                        p.set(fx + i, y, fz + l, ink);
                    }
                for (int k = 0; k < 9; k++) {
                    int cx = fx + (k % 3) * 7, cz = fz + (k / 3) * 7;
                    floorLetter(p, (char) ((dots ? 'J' : 'A') + k), cx + 2, y, cz, ink);
                    if (dots) p.set(cx, y, cz + 2, ink);
                }
            } else {
                for (int i = 0; i < 20; i++) {
                    for (int d : new int[] {-1, 1}) {
                        p.set(fx + i + d, y, fz + i, ink);
                        p.set(fx + 19 - i + d, y, fz + i, ink);
                    }
                }
                for (int i = 0; i < 20; i++) {
                    p.set(fx + i, y, fz + i, gold);
                    p.set(fx + 19 - i, y, fz + i, gold);
                }
                int[][] at = {{8, 1, 6, 3}, {2, 7, 0, 9}, {15, 7, 19, 9}, {8, 14, 6, 16}};
                for (int k = 0; k < 4; k++) {
                    floorLetter(p, (char) ((dots ? 'W' : 'S') + k), fx + at[k][0], y, fz + at[k][1], ink);
                    if (dots) p.set(fx + at[k][2], y, fz + at[k][3], ink);
                }
            }
        }
    }

    /**
     * A blocky statue of a player (Minecraft proportions, 32 model pixels tall, scaled to height h),
     * facing south, the right arm raised with a spear when spear is true.
     */
    static void statue(Plan p, int cx, int g, int cz, int h, String skin, String body, String legs, boolean spear, String shaft, String tip) {
        double sc = h / 32.0;
        int ext = (int) Math.ceil(48 * sc);
        for (int y = 0; y <= ext; y++)
            for (int x = (int) Math.floor(-9 * sc); x <= Math.ceil(9 * sc); x++)
                for (int z = (int) Math.floor(-5 * sc); z <= Math.ceil(5 * sc); z++) {
                    double mx = (x + 0.5) / sc, my = (y + 0.5) / sc, mz = (z + 0.5) / sc;
                    String b = null;
                    boolean inZ = mz >= -2 && mz < 2;
                    if (mx >= -4 && mx < 4 && inZ && my < 12) b = legs;
                    else if (mx >= -4 && mx < 4 && inZ && my < 24) b = body;
                    else if (mx >= -8 && mx < -4 && inZ && my >= 12 && my < 24) b = my >= 20 ? body : skin;
                    else if (mx >= 4 && mx < 8 && inZ && (spear ? my >= 20 && my < 32 : my >= 12 && my < 24)) b = spear ? (my < 24 ? body : skin) : (my >= 20 ? body : skin);
                    else if (mx >= -4 && mx < 4 && mz >= -4 && mz < 4 && my >= 24 && my < 32) b = skin;
                    else if (spear && mx >= 5 && mx < 7 && mz >= -1 && mz < 1 && my >= 6 && my < 48) b = my >= 42 ? tip : shaft;
                    if (b != null) p.set(cx + x, g + 1 + y, cz + z, b);
                }
        BetaSites.keep(p, cx - 10, cz - 6, cx + 10, cz + 6);
    }

    /**
     * Treebo treehouse: a round bamboo platform around a trunk with granite railings, a round
     * room of bamboo with windows and a tiered, flared roof.
     */
    static void ringHouse(Plan p, int cx, int cz, double tr, int y, int R) {
        for (int x = -R - 3; x <= R + 3; x++)
            for (int z = -R - 3; z <= R + 3; z++) {
                double d = Math.sqrt(x * x + z * z);
                if (d <= tr || d > R + 2.5) continue;
                p.set(cx + x, y, cz + z, "minecraft:bamboo_planks");
                if (d > R + 1.5) p.set(cx + x, y + 1, cz + z, Math.floorMod(x * 7 + z * 3, 5) == 0 ? "minecraft:lantern" : "minecraft:granite");
                boolean wall = Math.abs(d - R) < 0.5;
                boolean door = Math.abs(x) <= 1 || Math.abs(z) <= 1;
                if (wall && !door)
                    for (int k = 1; k <= 4; k++)
                        p.set(cx + x, y + k, cz + z, k == 2 && Math.floorMod(x + z, 3) == 0 ? "minecraft:glass_pane" : (Math.floorMod(x - z, 4) == 0 ? "minecraft:bamboo_block" : "minecraft:bamboo_mosaic"));
                // roof tiers
                if (d <= R + 2.5) p.set(cx + x, y + 5, cz + z, d > R + 1.5 ? "minecraft:bamboo_mosaic_slab[type=bottom]" : "minecraft:bamboo_mosaic");
                if (d <= R - 1 && d > tr) p.set(cx + x, y + 6, cz + z, "minecraft:bamboo_mosaic");
                if (Math.abs(d - (R - 2)) < 0.5) for (int k = 7; k <= 8; k++) p.set(cx + x, y + k, cz + z, "minecraft:bamboo_mosaic");
                if (d <= R && d > tr) p.set(cx + x, y + 9, cz + z, d > R - 1 ? "minecraft:bamboo_mosaic_slab[type=bottom]" : "minecraft:bamboo_mosaic");
                if (d <= R - 3 && d > tr) p.set(cx + x, y + 10, cz + z, "minecraft:bamboo_mosaic");
            }
        p.set(cx + R - 1, y + 4, cz, "minecraft:lantern[hanging=true]");
        p.set(cx - R + 1, y + 4, cz, "minecraft:lantern[hanging=true]");
        for (int k = 1; k <= 3; k++) p.set(cx, y - k, cz + (int) Math.ceil(tr) + 2, "minecraft:bamboo_fence");
        BetaSites.keep(p, cx - R - 3, cz - R - 3, cx + R + 3, cz + R + 3);
    }

    /**
     * A bridge from (x1,y1,z1) to (x2,y2,z2): a 3-wide deck that sags in the middle.
     * Plank bridges get granite railings, rope bridges spruce fences.
     */
    static void bridge(Plan p, int x1, int y1, int z1, int x2, int y2, int z2, double sag, boolean rope) {
        double dx = x2 - x1, dz = z2 - z1, len = Math.sqrt(dx * dx + dz * dz);
        double nx = -dz / len, nz = dx / len;
        String deck = rope ? "minecraft:spruce_planks" : "minecraft:bamboo_planks", rail = rope ? "minecraft:spruce_fence" : "minecraft:granite";
        for (double s = 0; s <= len; s += 0.4) {
            double t = s / len;
            double x = x1 + dx * t, z = z1 + dz * t;
            int y = (int) Math.round(y1 + (y2 - y1) * t - sag * Math.sin(Math.PI * t));
            for (int o = -1; o <= 1; o++) {
                int bx = (int) Math.round(x + nx * o), bz = (int) Math.round(z + nz * o);
                p.set(bx, y, bz, deck);
                p.set(bx, y + 1, bz, AIR);
                p.set(bx, y + 2, bz, AIR);
            }
            for (int o : new int[] {-2, 2}) {
                int rx = (int) Math.round(x + nx * o), rz = (int) Math.round(z + nz * o);
                if (p.get(rx, y, rz) == null || !p.get(rx, y, rz).equals(deck)) p.set(rx, y + 1, rz, rail);
            }
        }
    }

    /** Ten's hut (video 3:40): a raised dark oak room under a huge flared roof, open to the north. */
    static void pagoda(Plan p, int cx, int g, int cz) {
        String pl = "minecraft:dark_oak_planks", log = "minecraft:dark_oak_log";
        p.fill(cx - 6, g, cz - 6, cx + 6, g + 1, cz + 6, pl);
        for (int x = -6; x <= 6; x++) p.set(cx + x, g + 1, cz - 7, "minecraft:dark_oak_stairs[facing=south]");
        for (int y = g + 2; y <= g + 7; y++)
            for (int x = -6; x <= 6; x++)
                for (int z = -6; z <= 6; z++) {
                    boolean edge = Math.abs(x) == 6 || Math.abs(z) == 6;
                    if (!edge) { p.set(cx + x, y, cz + z, AIR); continue; }
                    boolean post = Math.abs(x) % 6 == 0 && Math.abs(z) % 6 == 0 || (z == -6 && Math.abs(x) == 2);
                    if (post) p.set(cx + x, y, cz + z, log);
                    else if (z == -6) { if (y == g + 7) p.set(cx + x, y, cz + z, pl); }
                    else p.set(cx + x, y, cz + z, y == g + 4 && Math.floorMod(x + z, 3) == 0 ? "minecraft:spruce_trapdoor[facing=north,half=top,open=true]" : pl);
                }
        // the roof: layers that step in, every layer edged with slabs, corners turned up
        for (int k = 0; k < 9; k++) {
            int R = 11 - (int) Math.round(k * 1.25), y = g + 8 + k;
            for (int x = -R; x <= R; x++)
                for (int z = -R; z <= R; z++) {
                    boolean ring = Math.max(Math.abs(x), Math.abs(z)) == R;
                    p.set(cx + x, y, cz + z, ring ? "minecraft:dark_oak_slab[type=bottom]" : pl);
                }
            for (int[] c : new int[][] {{-R, -R}, {R, -R}, {-R, R}, {R, R}}) p.set(cx + c[0], y + 1, cz + c[1], "minecraft:dark_oak_fence");
            if (R <= 1) break;
        }
        p.fill(cx, g + 17, cz, cx, g + 19, cz, log);
        for (int z = -9; z <= -5; z += 2) p.set(cx, g + 7, cz + z, "minecraft:lantern[hanging=true]");
        p.set(cx, g + 2, cz + 4, "minecraft:crafting_table");
        p.set(cx - 3, g + 2, cz + 4, "minecraft:redstone_lamp");
        p.set(cx + 3, g + 2, cz + 4, "minecraft:chest[facing=north]");
        BetaSites.keep(p, cx - 12, cz - 12, cx + 12, cz + 12);
    }
}
