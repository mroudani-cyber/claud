package dev.unstablesmp.build;

/**
 * "The Colosseum of the Far Lands": a Roman amphitheatre (three storeys of arches with
 * half-columns, a blind attic, part of the top ruined like the real one) inside a
 * Carcassonne-style walled castle (round towers with slate cone roofs, twin-tower
 * gatehouse, moat and drawbridge), in rolling hills with forests and a road.
 *
 * x = east, z = south, y = up; (0,0,0) = centre of the arena floor.
 */
public final class ArenaPlan extends Plan {
    static final long SEED = 0x5EEDA7E4L;
    // amphitheatre
    static final double AF = 27, BF = 19;          // arena floor ellipse
    static final double SK = 1.55;                 // seats end at the floor ellipse x SK
    static final double FA = 50, FB = 38;          // outer facade
    // castle
    static final double WA = 84, WB = 76;          // curtain wall (outer face)
    static final int R = 138;

    public final int[] spawnArena = {0, 1, 0};
    public final int[] spawnGate = {0, 1, 96};

    public ArenaPlan() {
        super(R);
        blend = 26;
        clearTo = 58;
        terrain();
        courtyard();
        amphitheatre();
        castle();
        nature();
    }

    // ================================================================ terrain

    /** The road leaves the drawbridge straight, then winds into the hills. */
    private static double roadX(double z) {
        return smooth(92, 118, z) * (9 * Math.sin((z - 92) / 17.0) + 3 * Math.sin((z - 92) / 6.5));
    }

    private double hills(int x, int z) {
        double d = rd(x, z, WA, WB);
        double big = 9 + 30 * fbm(x / 64.0, z / 64.0, SEED, 3);
        double small = (fbm(x / 17.0, z / 17.0, SEED + 5, 2) - 0.5) * 5;
        return smooth(12, 58, d) * big + smooth(12, 28, d) * small;
    }

    private void terrain() {
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++) {
                int i = idx(x, z);
                double dW = rd(x, z, WA, WB);
                if (dW < 3) {
                    ground[i] = 0;
                    keep[i] = true;
                } else if (dW <= 11) { // moat
                    ground[i] = dW < 4 || dW > 10 ? -2 : -5;
                    top[i] = mix(x, 0, z, SEED, "minecraft:gravel", "minecraft:clay", "minecraft:gravel", "minecraft:sand", "minecraft:mud");
                    under[i] = "minecraft:clay";
                    water[i] = -1;
                    keep[i] = true;
                } else {
                    double h = hills(x, z);
                    // the road follows the land, without the small bumps
                    double off = Math.abs(x - roadX(z));
                    if (z > 70) {
                        double road = smooth(12, 58, dW) * (9 + 30 * fbm(roadX(z) / 64.0, z / 64.0, SEED, 3)) * 0.85;
                        h = h + (road - h) * (1 - smooth(3, 8, off));
                    }
                    ground[i] = (int) Math.round(h);
                    double rocky = fbm(x / 26.0, z / 26.0, SEED + 9, 2);
                    double forest = fbm(x / 40.0, z / 40.0, SEED + 77, 2);
                    if (h > 11 && rocky > 0.66) {
                        top[i] = mix(x, 1, z, SEED, "minecraft:stone", "minecraft:andesite", "minecraft:moss_block", "minecraft:stone", "minecraft:tuff");
                        under[i] = "minecraft:stone";
                    } else if (forest > 0.62 && h > 9 && edge(x, z) > blend + 4 && hash(x, z, SEED + 2) < 0.55) {
                        top[i] = hash(x, z, SEED + 12) < 0.75 ? "minecraft:podzol" : "minecraft:coarse_dirt";
                    } else if (hash(x, z, SEED + 3) < 0.015 + 0.05 * smooth(0.6, 0.72, fbm(x / 9.0, z / 9.0, SEED + 4, 1))) {
                        top[i] = "minecraft:coarse_dirt";
                    }
                    if (z > 70 && off <= 2.5) {
                        top[i] = off <= 1.6 || hash(x, z, SEED + 6) < 0.4 ? "minecraft:dirt_path" : "minecraft:gravel";
                        if (hash(x, z, SEED + 8) < 0.06) top[i] = "minecraft:coarse_dirt";
                    }
                }
            }
    }

    // ============================================================== courtyard

    private static String paving(int x, int z) {
        double n = noise(x * 0.25, z * 0.25, SEED + 21);
        if (n < 0.2) return "minecraft:gravel";
        return mix(x, 0, z, SEED + 22, "minecraft:stone_bricks", "minecraft:cobblestone", "minecraft:andesite", "minecraft:stone_bricks",
            "minecraft:polished_andesite", "minecraft:cracked_stone_bricks", n > 0.75 ? "minecraft:mossy_cobblestone" : "minecraft:cobblestone");
    }

    private boolean avenue(int x, int z) {
        return z > 0 && Math.abs(x) <= 4 && rd(x, z, FA, FB) > 0 && rd(x, z, WA, WB) < -1;
    }

    private boolean plaza(int x, int z) {
        return Math.hypot(x, z - 57) <= 10;
    }

    private void courtyard() {
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++) {
                double dF = rd(x, z, FA, FB), dW = rd(x, z, WA, WB);
                if (dF <= 0 || dW >= -3) continue;
                boolean ring = dF <= 6, ew = Math.abs(z) <= 2 && dF > 0;
                if (ring || avenue(x, z) || plaza(x, z) || ew) {
                    set(x, 0, z, paving(x, z));
                    set(x, -1, z, "minecraft:stone");
                    // dressed kerb along the avenue
                    if (avenue(x, z) && Math.abs(x) == 4 && !plaza(x, z)) set(x, 0, z, "minecraft:polished_andesite");
                }
            }
        fountain(0, 57);
        // lamp posts along the ring road and the avenue
        for (int k = 0; k < 44; k++) {
            double t = k / 44.0 * Math.PI * 2;
            int x = (int) Math.round(Math.cos(t) * (FA + 7)), z = (int) Math.round(Math.sin(t) * (FB + 7));
            if (Math.abs(x) <= 6 && z > 0 || Math.abs(z) <= 4) continue;
            lamp(x, z);
        }
        for (int z = 44; z <= 70; z += 7) {
            if (plaza(5, z)) continue;
            lamp(-6, z);
            lamp(6, z);
        }
        // market stalls by the fountain
        stall(-14, 50, "red");
        stall(14, 50, "blue");
        stall(-14, 63, "green");
        stall(14, 63, "orange");
        // timber-frame houses (Tudor / Alsace style)
        house(-62, 38, "north");
        house(62, 38, "north");
        house(-62, -40, "south");
        house(62, -40, "south");
        well(-30, 58);
    }

    private void lamp(int x, int z) {
        set(x, 1, z, "minecraft:stone_brick_wall");
        set(x, 2, z, "minecraft:spruce_fence");
        set(x, 3, z, "minecraft:spruce_fence");
        set(x, 4, z, "minecraft:lantern[hanging=false]");
    }

    private void fountain(int cx, int cz) {
        for (int x = -6; x <= 6; x++)
            for (int z = -6; z <= 6; z++) {
                double d = Math.hypot(x, z);
                if (d <= 4.5) {
                    set(cx + x, 0, cz + z, "minecraft:water");
                    set(cx + x, -1, cz + z, "minecraft:smooth_stone");
                } else if (d <= 5.6) {
                    set(cx + x, 0, cz + z, "minecraft:stone_bricks");
                    set(cx + x, 1, cz + z, "minecraft:smooth_stone_slab[type=bottom]");
                }
            }
        for (int y = 0; y <= 3; y++) set(cx, y, cz, y == 3 ? "minecraft:chiseled_stone_bricks" : "minecraft:stone_bricks");
        for (int x = -1; x <= 1; x++)
            for (int z = -1; z <= 1; z++) if (x != 0 || z != 0) set(cx + x, 2, cz + z, "minecraft:stone_brick_slab[type=bottom]");
        set(cx, 4, cz, "minecraft:water");
        set(cx, 5, cz, "minecraft:smooth_stone_slab[type=bottom]");
    }

    private void stall(int cx, int cz, String color) {
        for (int dx : new int[] {-2, 2})
            for (int dz : new int[] {-1, 1})
                for (int y = 1; y <= 3; y++) set(cx + dx, y, cz + dz, "minecraft:spruce_fence");
        for (int dx = -3; dx <= 3; dx++)
            for (int dz = -2; dz <= 2; dz++) set(cx + dx, 4, cz + dz, "minecraft:" + ((dx + 3) % 2 == 0 ? color : "white") + "_wool");
        for (int dx = -1; dx <= 1; dx++) set(cx + dx, 1, cz, dx == 0 ? "minecraft:barrel[facing=up]" : "minecraft:spruce_slab[type=top]");
        set(cx - 1, 2, cz, "minecraft:" + (color.equals("red") ? "melon" : color.equals("orange") ? "pumpkin" : "hay_block"));
        set(cx + 1, 2, cz, "minecraft:flower_pot");
    }

    private void well(int cx, int cz) {
        for (int x = -2; x <= 2; x++)
            for (int z = -2; z <= 2; z++) {
                boolean rim = Math.abs(x) == 2 || Math.abs(z) == 2;
                set(cx + x, 0, cz + z, rim ? "minecraft:cobblestone" : "minecraft:water");
                set(cx + x, 1, cz + z, rim ? "minecraft:cobblestone_wall" : "minecraft:air");
                if (!rim) set(cx + x, -1, cz + z, "minecraft:water");
            }
        for (int dx : new int[] {-2, 2}) for (int y = 2; y <= 3; y++) set(cx + dx, y, cz, "minecraft:spruce_fence");
        for (int x = -2; x <= 2; x++) {
            set(cx + x, 4, cz - 1, "minecraft:spruce_stairs[facing=south]");
            set(cx + x, 4, cz + 1, "minecraft:spruce_stairs[facing=north]");
            set(cx + x, 4, cz, "minecraft:spruce_slab[type=bottom]");
            set(cx + x, 5, cz, "minecraft:spruce_slab[type=bottom]");
        }
        set(cx, 3, cz, "minecraft:iron_chain[axis=y]");
    }

    /** Half-timbered house: stone base, jettied upper floor, steep dark roof, smoking chimney. */
    private void house(int cx, int cz, String door) {
        int hx = 5, hz = 4; // half sizes of the ground floor
        int dz = door.equals("north") ? -1 : 1;
        for (int x = -hx - 1; x <= hx + 1; x++)
            for (int z = -hz - 2; z <= hz + 2; z++) set(cx + x, 0, cz + z, "minecraft:cobblestone");
        // ground floor
        for (int x = -hx; x <= hx; x++)
            for (int z = -hz; z <= hz; z++)
                for (int y = 1; y <= 4; y++) {
                    boolean edgeX = Math.abs(x) == hx, edgeZ = Math.abs(z) == hz;
                    if (!edgeX && !edgeZ) {
                        set(cx + x, y, cz + z, "minecraft:air");
                        continue;
                    }
                    boolean post = (edgeX && edgeZ) || (edgeZ && x % 3 == 0) || (edgeX && z % 2 == 0);
                    String b = y == 1 ? "minecraft:stone_bricks" : post ? "minecraft:stripped_spruce_log[axis=y]"
                        : y == 4 ? "minecraft:stripped_spruce_log[axis=" + (edgeZ ? "x" : "z") + "]" : "minecraft:calcite";
                    if (y == 2 || y == 3) {
                        if (!post && (edgeZ ? Math.abs(x) % 3 == 1 || Math.abs(x) % 3 == 2 : z % 2 != 0) && Math.abs(x) != hx - 0 && ((x + z) & 1) == 0)
                            b = "minecraft:glass_pane";
                    }
                    set(cx + x, y, cz + z, b);
                }
        // door in the middle of the front wall
        int fz = cz + dz * hz;
        set(cx, 1, fz, "minecraft:spruce_door[facing=" + door + ",half=lower,hinge=left]");
        set(cx, 2, fz, "minecraft:spruce_door[facing=" + door + ",half=upper,hinge=left]");
        set(cx + 1, 3, fz + dz, "minecraft:wall_torch[facing=" + door + "]");
        set(cx, 3, fz, "minecraft:stripped_spruce_log[axis=x]");
        // jettied upper floor (one block wider all round), dark oak frame with braces
        int ux = hx + 1, uz = hz + 1;
        for (int x = -ux; x <= ux; x++)
            for (int z = -uz; z <= uz; z++)
                for (int y = 5; y <= 8; y++) {
                    boolean edgeX = Math.abs(x) == ux, edgeZ = Math.abs(z) == uz;
                    if (y == 5) {
                        set(cx + x, y, cz + z, edgeX || edgeZ ? "minecraft:dark_oak_log[axis=" + (edgeZ ? "x" : "z") + "]" : "minecraft:spruce_planks");
                        continue;
                    }
                    if (!edgeX && !edgeZ) {
                        set(cx + x, y, cz + z, "minecraft:air");
                        continue;
                    }
                    boolean post = (edgeX && edgeZ) || (edgeZ && x % 4 == 0) || (edgeX && z % 3 == 0);
                    boolean brace = !post && y == 6 + Math.floorMod(edgeZ ? x : z, 2);
                    String b = post ? "minecraft:dark_oak_log[axis=y]" : y == 8 ? "minecraft:dark_oak_log[axis=" + (edgeZ ? "x" : "z") + "]"
                        : brace ? "minecraft:dark_oak_planks" : "minecraft:white_terracotta";
                    if (y == 7 && !post && edgeZ && Math.floorMod(x, 4) == 2) b = "minecraft:glass_pane";
                    set(cx + x, y, cz + z, b);
                }
        // flower boxes under the upper windows
        for (int x = -ux + 1; x < ux; x++) if (Math.floorMod(x, 4) == 2) {
            set(cx + x, 6, cz + dz * (uz + 1), "minecraft:spruce_trapdoor[facing=" + door + ",half=top,open=false]");
        }
        // steep gable roof along x, eaves overhanging
        int rz = uz + 1;
        for (int k = 0; k <= rz; k++) {
            int y = 9 + k;
            for (int x = -ux - 1; x <= ux + 1; x++) {
                if (k < rz) {
                    set(cx + x, y, cz - rz + k, "minecraft:deepslate_tile_stairs[facing=south]");
                    set(cx + x, y, cz + rz - k, "minecraft:deepslate_tile_stairs[facing=north]");
                    // gable ends filled with plaster
                    if (Math.abs(x) == ux)
                        for (int z = -rz + k + 1; z <= rz - k - 1; z++) set(cx + x, y, cz + z, Math.abs(z) % 3 == 0 ? "minecraft:dark_oak_log[axis=y]" : "minecraft:white_terracotta");
                } else {
                    set(cx + x, y, cz, "minecraft:deepslate_tile_slab[type=bottom]");
                }
            }
        }
        // chimney with a lit campfire (real smoke)
        int chx = cx + ux - 1, chz = cz - dz * 2;
        for (int y = 1; y <= 9 + rz + 1; y++) set(chx, y, chz, "minecraft:bricks");
        set(chx, 9 + rz + 2, chz, "minecraft:campfire[lit=true,signal_fire=false]");
        // interior: floor, table, bed, light
        for (int x = -hx + 1; x < hx; x++) for (int z = -hz + 1; z < hz; z++) set(cx + x, 0, cz + z, "minecraft:spruce_planks");
        set(cx - 2, 1, cz, "minecraft:crafting_table");
        set(cx + 2, 1, cz - dz, "minecraft:barrel[facing=up]");
        set(cx, 4, cz, "minecraft:lantern[hanging=true]");
    }

    // ============================================================ amphitheatre

    /** Bay position around the facade: 0..1 within one of the 44 bays. */
    private static double bay(double x, double z) {
        double t = Math.atan2(z / FB, x / FA);
        double b = (t + Math.PI) / (2 * Math.PI) * 44;
        return b - Math.floor(b);
    }

    private static int bayIndex(double x, double z) {
        double t = Math.atan2(z / FB, x / FA);
        return (int) Math.floor((t + Math.PI) / (2 * Math.PI) * 44);
    }

    private static String stone(int x, int y, int z) {
        return mix(x, y, z, SEED + 31, "minecraft:smooth_sandstone", "minecraft:smooth_sandstone", "minecraft:smooth_sandstone", "minecraft:sandstone", "minecraft:cut_sandstone");
    }

    /** The real Colosseum lost part of its outer ring: here the north-east top is broken off. */
    private static int ruinTop(double x, double z) {
        double t = Math.atan2(z, x); // 0 = east, -pi/2 = north
        if (t > -1.25 && t < -0.25) {
            double edge = Math.min(t + 1.25, -0.25 - t); // 0 at the ends of the ruined stretch
            return 17 + (int) Math.min(15, edge * 30 * 0.5 + 6 * noise(x * 0.4, z * 0.4, SEED + 41) - 3);
        }
        return 99;
    }

    private void amphitheatre() {
        for (int x = (int) -FA - 2; x <= FA + 2; x++)
            for (int z = (int) -FB - 2; z <= FB + 2; z++) {
                double eF = en(x, z, AF, BF), dFl = rd(x, z, AF, BF), dO = rd(x, z, FA, FB);
                double eS = en(x, z, AF * SK, BF * SK);
                if (dO > 1.3) continue;
                boolean gate = Math.abs(z) <= 2 && eF >= 1; // east and west gladiator gates
                if (eF < 1) {
                    arenaFloor(x, z);
                } else if (dFl < 1.6) {
                    podium(x, z, gate);
                } else if (eS < 1) {
                    seats(x, z, eF, gate);
                } else if (dO <= -3) {
                    corridor(x, z, gate);
                } else if (dO <= 0) {
                    facade(x, z, dO, gate);
                } else {
                    outerDetail(x, z, dO);
                }
            }
        ladders();
        emperorsBox();
        arenaCover();
    }

    private void arenaFloor(int x, int z) {
        double n = noise(x * 0.18, z * 0.18, SEED + 51);
        String s = n < 0.18 ? "minecraft:coarse_dirt" : n > 0.86 ? "minecraft:gravel" : hash(x, z, SEED + 52) < 0.08 ? "minecraft:suspicious_sand" : "minecraft:sand";
        if (s.equals("minecraft:suspicious_sand")) s = "minecraft:sand";
        set(x, 0, z, s);
        set(x, -1, z, "minecraft:sandstone");
        // hypogeum: trapdoors in a cross down the middle, as in the real arena floor
        if ((Math.abs(z) <= 0 && Math.abs(x) <= 16 && Math.floorMod(x, 4) == 0) || (Math.abs(x) <= 0 && Math.abs(z) <= 10 && Math.floorMod(z, 4) == 0 && z != 0))
            set(x, 0, z, "minecraft:spruce_trapdoor[half=top,open=false,facing=north]");
    }

    private void podium(int x, int z, boolean gate) {
        set(x, -1, z, "minecraft:stone");
        if (gate) {
            set(x, 0, z, "minecraft:cut_sandstone");
            for (int y = 1; y <= 4; y++) set(x, y, z, Math.abs(z) == 2 && y == 4 ? "minecraft:iron_bars" : "minecraft:air");
            set(x, 5, z, Math.abs(z) <= 0 ? "minecraft:chiseled_sandstone" : "minecraft:cut_sandstone");
            set(x, 6, z, "minecraft:cut_sandstone");
            return;
        }
        set(x, 0, z, "minecraft:polished_andesite");
        for (int y = 1; y <= 3; y++) set(x, y, z, bayIndex(x, z) % 3 == 0 && y == 2 ? "minecraft:chiseled_stone_bricks" : "minecraft:stone_bricks");
        set(x, 4, z, "minecraft:smooth_stone");
        set(x, 5, z, "minecraft:sandstone_wall");
    }

    private static int seatTop(double eF) {
        double u = Math.max(0, Math.min(1, (eF - 1) / (SK - 1)));
        // a flat walkway half way up (the "praecinctio")
        if (u >= 0.48 && u < 0.56) u = 0.48;
        return 4 + (int) Math.round(u * 22);
    }

    private void seats(int x, int z, double eF, boolean gate) {
        int yt = seatTop(eF);
        double a = Math.atan2(z / BF, x / AF);
        double aisle = Math.abs(((a / (Math.PI / 4)) + 0.5) - Math.round((a / (Math.PI / 4)) + 0.5));
        boolean isAisle = aisle < 0.05 && !gate;
        boolean vomitorium = Math.abs(Math.abs(Math.atan2(z, x)) - Math.PI / 4) < 0.07 || Math.abs(Math.abs(Math.atan2(z, x)) - 3 * Math.PI / 4) < 0.07;
        set(x, -1, z, "minecraft:stone");
        for (int y = 0; y < yt; y++) set(x, y, z, "minecraft:sandstone");
        int out = seatTop(en(x + Math.signum(x) * (Math.abs(x) >= Math.abs(z) * AF / BF ? 1 : 0), z + Math.signum(z) * (Math.abs(x) < Math.abs(z) * AF / BF ? 1 : 0), AF, BF));
        String f = facing(x / AF, z / BF);
        String surface;
        if (yt >= 15 && yt <= 15 && eF > 1) surface = "minecraft:cut_sandstone";
        else if (isAisle) surface = out > yt ? "minecraft:sandstone_stairs[facing=" + f + "]" : "minecraft:cut_sandstone";
        else surface = out > yt ? "minecraft:smooth_sandstone_stairs[facing=" + f + "]" : "minecraft:smooth_sandstone";
        set(x, yt, z, surface);
        if (gate) { // tunnel under the seats
            for (int y = 1; y <= 4; y++) set(x, y, z, "minecraft:air");
            set(x, 0, z, "minecraft:cut_sandstone");
            if (yt < 6) for (int y = 5; y <= 6; y++) set(x, y, z, "minecraft:cut_sandstone");
            if (Math.abs(x) % 6 == 0 && Math.abs(z) == 0) set(x, 4, z, "minecraft:lantern[hanging=true]");
        }
        if (vomitorium && yt > 8) { // passage from the upper corridor out onto the seats
            for (int y = 9; y <= Math.min(11, yt); y++) set(x, y, z, "minecraft:air");
            if (yt <= 12) set(x, Math.min(11, yt) + 0, z, yt <= 11 ? "minecraft:air" : surface);
        }
    }

    private void corridor(int x, int z, boolean gate) {
        set(x, -1, z, "minecraft:stone");
        set(x, 0, z, "minecraft:smooth_sandstone");
        for (int y = 1; y <= 7; y++) set(x, y, z, "minecraft:air");
        set(x, 8, z, "minecraft:smooth_sandstone");
        for (int y = 9; y <= 16; y++) set(x, y, z, "minecraft:air");
        for (int y = 17; y <= 25; y++) set(x, y, z, "minecraft:sandstone");
        set(x, 26, z, "minecraft:cut_sandstone");
        if (bayIndex(x, z) % 4 == 0 && bay(x, z) > 0.45 && bay(x, z) < 0.55) {
            set(x, 7, z, "minecraft:lantern[hanging=true]");
            set(x, 16, z, "minecraft:lantern[hanging=true]");
        }
    }

    private void facade(int x, int z, double dO, boolean gate) {
        double f = bay(x, z);
        int idx = bayIndex(x, z);
        boolean pier = f < 0.36;
        int top = Math.min(31, ruinTop(x, z));
        set(x, -1, z, "minecraft:stone");
        for (int y = 0; y <= top; y++) {
            boolean open = false;
            if (!pier) {
                // ground arcade (walk-through), first storey arcade, then blind arches
                if (y >= 1 && y <= 5 || y == 6 && f > 0.45 && f < 0.92) open = true;
                if (y >= 10 && y <= 14 || y == 15 && f > 0.45 && f < 0.92) open = true;
                if ((y >= 19 && y <= 23 || y == 24 && f > 0.45 && f < 0.92) && dO > -1) open = true;
                // small square attic windows in every other bay
                if (idx % 2 == 0 && (y == 28 || y == 29) && f > 0.55 && f < 0.8) open = true;
            }
            String b = stone(x, y, z);
            if (y == 0) b = "minecraft:smooth_sandstone";
            if (y == 8 || y == 17 || y == 26) b = "minecraft:cut_sandstone";
            set(x, y, z, open ? "minecraft:air" : b);
        }
        if (top < 31) { // broken top: rubble and a few fallen blocks
            if (hash(x, z, SEED + 61) < 0.5) set(x, top + 1, z, "minecraft:sandstone_slab[type=bottom]");
        } else {
            set(x, 32, z, dO > -1 ? "minecraft:smooth_sandstone_slab[type=bottom]" : "minecraft:cut_sandstone");
            // masts that held the velarium (the awning) on top of the attic
            if (idx % 4 == 0 && f < 0.2 && dO > -1.5 && dO <= -0.5) for (int y = 33; y <= 37; y++) set(x, y, z, "minecraft:spruce_fence");
        }
    }

    /** Engaged half-columns on the piers and projecting cornices (outside the facade line). */
    private void outerDetail(int x, int z, double dO) {
        double f = bay(x, z);
        int top = Math.min(31, ruinTop(x, z));
        boolean column = f > 0.08 && f < 0.28;
        if (dO <= 1) {
            for (int y = 1; y <= Math.min(top, 25); y++) {
                boolean cap = y == 7 || y == 16 || y == 25;
                if (column && !(y == 8 || y == 17)) set(x, y, z, cap ? "minecraft:chiseled_sandstone" : y % 9 == 1 ? "minecraft:cut_sandstone" : "minecraft:smooth_sandstone");
            }
            for (int y : new int[] {8, 17, 26}) if (y <= top) set(x, y, z, "minecraft:smooth_sandstone_slab[type=top]");
            set(x, 0, z, "minecraft:smooth_sandstone");
        }
    }

    /** Ladders inside the outer corridor up to the upper walkway (8 places). */
    private void ladders() {
        for (int k = 0; k < 8; k++) {
            double t = (k + 0.5) / 8 * Math.PI * 2;
            double ex = Math.cos(t) * FA, ez = Math.sin(t) * FB;
            double len = Math.hypot(ex, ez);
            int x = (int) Math.round(ex - ex / len * 3.6), z = (int) Math.round(ez - ez / len * 3.6);
            String f = facing(-ex, -ez);
            for (int y = 1; y <= 26; y++) set(x, y, z, "minecraft:ladder[facing=" + f + "]");
            set(x, 27, z, "minecraft:air");
        }
    }

    /** The emperor's box (pulvinar) on the north side. */
    private void emperorsBox() {
        for (int x = -6; x <= 6; x++)
            for (int z = -34; z <= -18; z++) {
                double eF = en(x, z, AF, BF), eS = en(x, z, AF * SK, BF * SK);
                if (eF < 1.08 || eS >= 1) continue;
                int floor = 12;
                for (int y = 0; y < floor; y++) set(x, y, z, "minecraft:sandstone");
                set(x, floor, z, Math.abs(x) <= 1 ? "minecraft:red_carpet" : "minecraft:smooth_quartz");
                if (Math.abs(x) <= 1) set(x, floor - 1, z, "minecraft:smooth_quartz");
                for (int y = floor + 1; y <= floor + 5; y++) set(x, y, z, "minecraft:air");
                boolean corner = Math.abs(x) == 6 && (eF < 1.2 || z == -34);
                if (corner) for (int y = floor + 1; y <= floor + 5; y++) set(x, y, z, y == floor + 5 ? "minecraft:chiseled_quartz_block" : "minecraft:quartz_pillar[axis=y]");
                set(x, floor + 6, z, Math.floorMod(x, 2) == 0 ? "minecraft:red_wool" : "minecraft:yellow_wool");
            }
        int bz = -21; // front railing and throne
        for (int x = -6; x <= 6; x++) if (en(x, bz, AF, BF) >= 1.08) set(x, 13, bz, "minecraft:quartz_slab[type=bottom]");
        set(0, 13, -30, "minecraft:quartz_stairs[facing=north]");
        set(-1, 13, -30, "minecraft:gold_block");
        set(1, 13, -30, "minecraft:gold_block");
    }

    /** Broken columns and fallen stones on the sand: cover for fights. */
    private void arenaCover() {
        int[][] cols = {{-14, -6, 7}, {-11, 8, 4}, {-3, -11, 6}, {4, 11, 3}, {12, -8, 7}, {15, 6, 5}, {-19, 1, 3}, {20, -1, 6}};
        for (int[] c : cols) {
            int x = c[0], z = c[1], h = c[2];
            set(x, 1, z, "minecraft:chiseled_sandstone");
            for (int y = 2; y <= h; y++) set(x, y, z, y == h && h >= 7 ? "minecraft:chiseled_sandstone" : "minecraft:smooth_sandstone");
            if (h >= 7) for (int[] d : new int[][] {{1, 0}, {-1, 0}, {0, 1}, {0, -1}}) set(x + d[0], h, z + d[1], "minecraft:smooth_sandstone_slab[type=top]");
            else { // the fallen part of a broken column lies next to it
                int dir = (int) (hash(x, z, SEED) * 4);
                int dx = new int[] {1, -1, 0, 0}[dir], dz = new int[] {0, 0, 1, -1}[dir];
                for (int i = 2; i <= 2 + (7 - h); i++) set(x + dx * i, 1, z + dz * i, "minecraft:smooth_sandstone");
                set(x + dx * (3 + 7 - h), 1, z + dz * (3 + 7 - h), "minecraft:sandstone_slab[type=bottom]");
            }
        }
        // a sandstone block wall fragment for cover
        for (int x = 2; x <= 7; x++) for (int y = 1; y <= (x % 3 == 0 ? 2 : 3); y++) set(x, y, -3, stone(x, y, -3));
        for (int x = -8; x <= -4; x++) for (int y = 1; y <= (x % 2 == 0 ? 3 : 2); y++) set(x, y, 4, stone(x, y, 4));
    }

    // ================================================================= castle

    private static double wallS(double x, double z) {
        double t = Math.atan2(z / WB, x / WA);
        return (t + Math.PI) * (WA + WB) / 2;
    }

    private static String wallStone(int x, int y, int z) {
        double mossy = y < 4 ? 0.35 : 0.12;
        double h = hash(x * 3 + y, z * 5 - y, SEED + 71);
        if (h < mossy) return "minecraft:mossy_stone_bricks";
        if (h < mossy + 0.1) return "minecraft:cracked_stone_bricks";
        if (h < mossy + 0.16) return "minecraft:andesite";
        if (h < mossy + 0.19) return "minecraft:cobblestone";
        return "minecraft:stone_bricks";
    }

    private static final double[][] TOWERS = towers();

    private static double[][] towers() {
        java.util.List<double[]> out = new java.util.ArrayList<>();
        for (int k = 0; k < 8; k++) {
            double t = k * Math.PI / 4;
            if (k == 2) continue; // south: the gatehouse
            out.add(new double[] {Math.cos(t) * (WA - 1.5), Math.sin(t) * (WB - 1.5), 6.5, 22});
        }
        double gz = WB * Math.sqrt(1 - (10.0 / WA) * (10.0 / WA)) - 1.5;
        out.add(new double[] {-10, gz, 6, 26});
        out.add(new double[] {10, gz, 6, 26});
        return out.toArray(new double[0][]);
    }

    private boolean inTower(int x, int z) {
        for (double[] t : TOWERS) if (Math.hypot(x - t[0], z - t[1]) <= t[2] + 0.5) return true;
        return false;
    }

    private boolean inGate(int x, int z) {
        return Math.abs(x) <= 6 && z >= WB - 8 && z <= WB + 2;
    }

    private void castle() {
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++) {
                double d = rd(x, z, WA, WB);
                if (d < -3 || d > 3.2 || inTower(x, z) || inGate(x, z)) continue;
                double s = wallS(x, z);
                if (d > 0 && d <= 3.2) { // battered footing and the moat's inner bank
                    for (int y = -2; y <= (d < 1.5 ? 2 - (int) d : -1); y++) set(x, y, z, hash(x, z + y, SEED) < 0.4 ? "minecraft:mossy_cobblestone" : "minecraft:cobblestone");
                    continue;
                }
                for (int y = -2; y <= 13; y++) {
                    String b = wallStone(x, y, z);
                    // arrow slits in the outer layer
                    if (d > -1 && y >= 6 && y <= 8 && Math.floorMod((int) Math.round(s), 11) == 0) b = "minecraft:air";
                    set(x, y, z, b);
                }
                set(x, 13, z, d > -2 ? "minecraft:stone_bricks" : "minecraft:stone_brick_slab[type=top]");
                if (d > -1) { // merlons and crenels
                    boolean merlon = Math.floorMod((int) Math.floor(s / 2), 2) == 0;
                    set(x, 14, z, wallStone(x, 14, z));
                    if (merlon) {
                        set(x, 15, z, wallStone(x, 15, z));
                        set(x, 16, z, "minecraft:stone_brick_slab[type=bottom]");
                    }
                } else if (d <= -2) {
                    set(x, 14, z, "minecraft:stone_brick_wall");
                }
            }
        for (double[] t : TOWERS) tower(t[0], t[1], t[2], (int) t[3]);
        gatehouse();
        wallStairs(1);
        wallStairs(-1);
        drawbridge();
    }

    private void tower(double cx, double cz, double rad, int h) {
        double toCenter = Math.atan2(-cz, -cx);
        for (int x = (int) (cx - rad - 2); x <= cx + rad + 2; x++)
            for (int z = (int) (cz - rad - 2); z <= cz + rad + 2; z++) {
                double d = Math.hypot(x - cx, z - cz);
                double ang = Math.atan2(z - cz, x - cx);
                double toC = Math.abs(Math.atan2(Math.sin(ang - toCenter), Math.cos(ang - toCenter)));
                if (d <= rad) {
                    boolean shell = d > rad - 2;
                    for (int y = -3; y <= h; y++) {
                        String b;
                        if (shell) {
                            b = wallStone(x, y, z);
                            // ground door towards the courtyard, doors onto the wall walk
                            if (toC < 0.28 && y >= 1 && y <= 3) b = "minecraft:air";
                            if (y >= 14 && y <= 16 && Math.abs(rd(x, z, WA, WB)) < 2.6) b = "minecraft:air";
                            // arrow slit windows
                            if ((y == 9 || y == 10 || y == 18 || y == 19) && d > rad - 1 && Math.abs(Math.sin(ang * 2)) < 0.12) b = "minecraft:air";
                        } else {
                            b = y == 0 || y == 13 ? "minecraft:spruce_planks" : y < 0 ? "minecraft:stone" : "minecraft:air";
                        }
                        set(x, y, z, b);
                    }
                } else if (d <= rad + 1.2) {
                    // machicolation corbels and crenellated parapet
                    set(x, h - 1, z, "minecraft:stone_brick_stairs[facing=" + facing(cx - x, cz - z) + ",half=top]");
                    set(x, h, z, wallStone(x, h, z));
                    if (Math.floorMod((int) Math.round(ang * 6 / Math.PI), 2) == 0) set(x, h + 1, z, wallStone(x, h + 1, z));
                }
            }
        // ladder inside, against the wall opposite the door
        int lx = (int) Math.round(cx - Math.cos(toCenter) * (rad - 2.5)), lz = (int) Math.round(cz - Math.sin(toCenter) * (rad - 2.5));
        for (int y = 1; y <= h - 1; y++) set(lx, y, lz, "minecraft:ladder[facing=" + facing(Math.cos(toCenter), Math.sin(toCenter)) + "]");
        set(lx, 13, lz, "minecraft:ladder[facing=" + facing(Math.cos(toCenter), Math.sin(toCenter)) + "]");
        // roof floor and slate cone roof
        for (int x = (int) (cx - rad); x <= cx + rad; x++)
            for (int z = (int) (cz - rad); z <= cz + rad; z++) if (Math.hypot(x - cx, z - cz) <= rad - 2) set(x, h, z, "minecraft:spruce_planks");
        set(lx, h, lz, "minecraft:spruce_trapdoor[half=top,open=false,facing=north]");
        double baseR = rad + 0.6;
        int apex = h + 2 + (int) Math.round(baseR * 2.1);
        for (int y = h + 2; y <= apex; y++) {
            double rr = baseR * (1 - (double) (y - h - 2) / (apex - h - 1));
            for (int x = (int) (cx - rr - 1); x <= cx + rr + 1; x++)
                for (int z = (int) (cz - rr - 1); z <= cz + rr + 1; z++) {
                    double d = Math.hypot(x - cx, z - cz);
                    if (d <= rr && d > rr - 1.5) set(x, y, z, hash(x, z + y, SEED + 81) < 0.15 ? "minecraft:cobbled_deepslate" : "minecraft:deepslate_tiles");
                }
        }
        int top = apex + 1;
        set((int) Math.round(cx), top, (int) Math.round(cz), "minecraft:spruce_fence");
        set((int) Math.round(cx), top + 1, (int) Math.round(cz), "minecraft:spruce_fence");
        set((int) Math.round(cx), top + 2, (int) Math.round(cz), "minecraft:red_banner[rotation=4]");
    }

    private void gatehouse() {
        int z0 = (int) Math.round(WB - 7), z1 = (int) Math.round(WB + 1);
        for (int x = -6; x <= 6; x++)
            for (int z = z0; z <= z1; z++)
                for (int y = -2; y <= 19; y++) {
                    boolean passage = Math.abs(x) <= 3 && y >= 1 && (y <= 6 || y == 7 && Math.abs(x) <= 2 || y == 8 && Math.abs(x) <= 1);
                    String b = passage ? "minecraft:air" : wallStone(x, y, z);
                    if (y == 0 && Math.abs(x) <= 3) b = "minecraft:stone_bricks";
                    set(x, y, z, b);
                }
        // arch stones, keystone, portcullis, banners, lanterns
        for (int z : new int[] {z0, z1}) {
            set(-3, 7, z, "minecraft:stone_brick_stairs[facing=west,half=top]");
            set(3, 7, z, "minecraft:stone_brick_stairs[facing=east,half=top]");
            set(-2, 8, z, "minecraft:stone_brick_stairs[facing=west,half=top]");
            set(2, 8, z, "minecraft:stone_brick_stairs[facing=east,half=top]");
            set(0, 9, z, "minecraft:chiseled_stone_bricks");
        }
        for (int x = -3; x <= 3; x++) for (int y = 5; y <= 7; y++) if (!(y == 7 && Math.abs(x) == 3)) set(x, y, z1 - 1, "minecraft:iron_bars");
        for (int x : new int[] {-5, 5}) {
            set(x, 14, z1 + 1, "minecraft:red_wall_banner[facing=south]");
            set(x, 4, z1 + 1, "minecraft:wall_torch[facing=south]");
        }
        set(0, 6, (z0 + z1) / 2, "minecraft:lantern[hanging=true]");
        for (int x = -6; x <= 6; x++) {
            set(x, 19, z1, "minecraft:stone_bricks");
            if (Math.floorMod(x, 2) == 0) set(x, 20, z1, wallStone(x, 20, z1));
            set(x, 19, z0, "minecraft:stone_bricks");
            if (Math.floorMod(x, 2) == 0) set(x, 20, z0, wallStone(x, 20, z0));
        }
        for (int x = -5; x <= 5; x++) for (int z = z0 + 1; z < z1; z++) set(x, 19, z, "minecraft:spruce_planks");
    }

    /** Stone stairs up to the wall walk, against the inside of the wall (east and west). */
    private void wallStairs(int side) {
        for (int i = 0; i < 13; i++) {
            int z = -2 - i, y = 1 + i;
            double wx = WA * Math.sqrt(Math.max(0, 1 - (z / WB) * (z / WB)));
            int x0 = (int) Math.floor(wx - 3.2);
            for (int w = 0; w < 3; w++) {
                int x = side * (x0 - w);
                for (int yy = 0; yy < y; yy++) set(x, yy, z, "minecraft:stone_bricks");
                set(x, y, z, "minecraft:stone_brick_stairs[facing=north]");
            }
        }
    }

    private void drawbridge() {
        int z0 = (int) Math.round(WB + 2), z1 = (int) Math.round(WB + 13);
        for (int z = z0; z <= z1; z++)
            for (int x = -3; x <= 3; x++) {
                set(x, 0, z, Math.abs(x) == 3 ? "minecraft:stripped_dark_oak_log[axis=z]" : "minecraft:spruce_planks");
                if (Math.abs(x) == 3) set(x, 1, z, "minecraft:spruce_fence");
            }
        for (int z = z0 + 3; z <= z1; z += 4)
            for (int x : new int[] {-3, 3}) for (int y = -6; y < 0; y++) set(x, y, z, "minecraft:dark_oak_log[axis=y]");
        for (int x : new int[] {-3, 3}) {
            set(x, 2, z1, "minecraft:spruce_fence");
            set(x, 3, z1, "minecraft:lantern[hanging=false]");
        }
    }

    // ================================================================== nature

    private void nature() {
        for (int x = -r; x <= r; x++)
            for (int z = -r; z <= r; z++) {
                if (edge(x, z) < blend + 3) continue;
                double dW = rd(x, z, WA, WB), dF = rd(x, z, FA, FB);
                int g = groundAt(x, z);
                boolean road = z > 60 && Math.abs(x - roadX(z)) < 7 || Math.abs(x) < 9 && z > 60 && z < 100;
                if (get(x, g + 1, z) != null || get(x, g, z) != null && dW < 3) {
                    // paved or built: no plants
                    if (dW < 3) continue;
                }
                if (dW > 14 && !road) {
                    double forest = fbm(x / 40.0, z / 40.0, SEED + 77, 2);
                    double density = smooth(0.42, 0.68, forest) * 0.11 + 0.006;
                    // trees on a jittered 3x3 grid so they never grow into each other
                    if (Math.floorMod(x, 3) == 0 && Math.floorMod(z, 3) == 0 && hash(x, z, SEED + 91) < density * 9) {
                        int tx = x + (int) (hash(z, x, SEED + 92) * 2), tz = z + (int) (hash(x, z, SEED + 93) * 2);
                        if (top[idx(tx, tz)].equals("minecraft:dirt_path")) continue;
                        double kind = hash(tx, tz, SEED + 94);
                        if (g > 13 || forest > 0.62 && kind < 0.7) Nature.spruce(this, tx, tz, SEED + tx * 31L + tz);
                        else if (kind < 0.62) Nature.oak(this, tx, tz, SEED + tx * 31L + tz);
                        else Nature.birch(this, tx, tz, SEED + tx * 31L + tz);
                        continue;
                    }
                    if (hash(x, z, SEED + 95) < 0.010) Nature.bush(this, x, z, SEED + x);
                    else if (hash(x, z, SEED + 96) < 0.0016) Nature.rock(this, x, z, 1.5 + hash(z, x, SEED) * 1.8, SEED + z);
                    else if (!top[idx(x, z)].contains("stone") && !top[idx(x, z)].contains("path")) Nature.flowers(this, x, z, SEED + 97, forest < 0.45);
                } else if (dW > 11.5 && dW <= 14 && !road) {
                    if (hash(x, z, SEED + 98) < 0.25) Nature.flowers(this, x, z, SEED + 99, false);
                } else if (dW > 3 && dW <= 11 && water[idx(x, z)] != Integer.MIN_VALUE && dW > 5 && dW < 10 && hash(x, z, SEED + 100) < 0.03) {
                    set(x, 0, z, "minecraft:lily_pad");
                } else if (dW < -4 && dF > 7) { // courtyard gardens
                    String paved = get(x, 0, z);
                    if (paved != null) continue;
                    if (Math.abs(x) <= 7 && z > 30) continue;
                    double bed = fbm(x / 11.0, z / 11.0, SEED + 101, 2);
                    if (dF > 10 && dW < -9 && hash(x, z, SEED + 102) < 0.0045 && !nearBuilding(x, z)) {
                        if (hash(z, x, SEED + 103) < 0.6) Nature.oak(this, x, z, SEED + x * 7L + z);
                        else Nature.birch(this, x, z, SEED + x * 7L + z);
                    } else if (bed > 0.6 && !nearBuilding(x, z)) {
                        if (hash(x, z, SEED + 104) < 0.12) Nature.bush(this, x, z, SEED + 105);
                        else Nature.flowers(this, x, z, SEED + 106, true);
                    } else if (!nearBuilding(x, z)) {
                        Nature.flowers(this, x, z, SEED + 107, false);
                    }
                }
            }
    }

    private boolean nearBuilding(int x, int z) {
        for (int dx = -3; dx <= 3; dx++)
            for (int dz = -3; dz <= 3; dz++)
                for (int y = 1; y <= 4; y++) if (get(x + dx, y, z + dz) != null) return true;
        return false;
    }
}
