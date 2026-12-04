package dev.unstablesmp.build;

/** Hand-shaped trees, bushes and rocks (no two alike). */
public final class Nature {
    private Nature() {}

    private static void leaf(Plan p, int x, int y, int z, String leaf) {
        if (p.get(x, y, z) == null && y > p.groundAt(x, z)) p.set(x, y, z, leaf);
    }

    private static void blob(Plan p, double cx, double cy, double cz, double rx, double ry, double rz, String leaf, long seed) {
        for (int x = (int) Math.floor(cx - rx); x <= cx + rx; x++)
            for (int y = (int) Math.floor(cy - ry); y <= cy + ry; y++)
                for (int z = (int) Math.floor(cz - rz); z <= cz + rz; z++) {
                    double d = Math.pow((x - cx) / rx, 2) + Math.pow((y - cy) / ry, 2) + Math.pow((z - cz) / rz, 2);
                    // ragged edge: outer shell is thinned out by noise
                    if (d <= 0.62 || (d <= 1.0 && Plan.hash(x * 7 + y, z * 13 - y, seed) > (d - 0.62) * 1.6)) leaf(p, x, y, z, leaf);
                }
    }

    private static void log(Plan p, int x, int y, int z, String wood, String axis) {
        p.set(x, y, z, "minecraft:" + wood + "_log[axis=" + axis + "]");
    }

    /** Broad oak with a few branches and a lumpy crown. */
    public static void oak(Plan p, int x, int z, long seed) {
        int g = p.groundAt(x, z), h = 5 + (int) (Plan.hash(x, z, seed) * 3);
        String leaf = "minecraft:oak_leaves[persistent=true]";
        for (int y = 1; y <= h; y++) log(p, x, g + y, z, "oak", "y");
        int branches = 2 + (int) (Plan.hash(z, x, seed + 1) * 3);
        for (int b = 0; b < branches; b++) {
            double a = Plan.hash(b, x + z, seed + 2) * Math.PI * 2;
            int len = 2 + (int) (Plan.hash(b, z, seed + 3) * 2), by = g + h - 2 + b % 2;
            int bx = x, bz = z;
            for (int i = 1; i <= len; i++) {
                int nx = x + (int) Math.round(Math.cos(a) * i), nz = z + (int) Math.round(Math.sin(a) * i);
                log(p, nx, by + i / 2, nz, "oak", Math.abs(Math.cos(a)) > Math.abs(Math.sin(a)) ? "x" : "z");
                bx = nx;
                bz = nz;
            }
            blob(p, bx, by + len / 2.0 + 1, bz, 2.6, 2.0, 2.6, leaf, seed + b);
        }
        blob(p, x, g + h + 1, z, 3.4, 2.6, 3.4, leaf, seed + 9);
    }

    /** Slim birch with a tall narrow crown. */
    public static void birch(Plan p, int x, int z, long seed) {
        int g = p.groundAt(x, z), h = 6 + (int) (Plan.hash(x, z, seed) * 3);
        for (int y = 1; y <= h; y++) log(p, x, g + y, z, "birch", "y");
        blob(p, x, g + h - 0.5, z, 2.3, 3.4, 2.3, "minecraft:birch_leaves[persistent=true]", seed);
    }

    /** Spruce: stacked rings that alternate wide/narrow, like the real tree's whorls. */
    public static void spruce(Plan p, int x, int z, long seed) {
        int g = p.groundAt(x, z), h = 10 + (int) (Plan.hash(x, z, seed) * 7);
        String leaf = "minecraft:spruce_leaves[persistent=true]";
        for (int y = 1; y <= h; y++) log(p, x, g + y, z, "spruce", "y");
        int start = 3;
        for (int y = start; y <= h + 1; y++) {
            double t = (double) (y - start) / (h + 1 - start);
            double rad = (1 - t) * (3.2 + Plan.hash(x, z, seed + 5)) + 0.6;
            if ((y - start) % 2 == 1) rad -= 1.1;
            for (int dx = -4; dx <= 4; dx++)
                for (int dz = -4; dz <= 4; dz++) {
                    double d = Math.sqrt(dx * dx + dz * dz);
                    if (d <= rad && !(d > rad - 0.8 && Plan.hash(x + dx, z + dz + y, seed) < 0.35)) leaf(p, x + dx, g + y, z + dz, leaf);
                }
        }
        leaf(p, x, g + h + 2, z, leaf);
    }

    /** Italian cypress: a tall dark flame. */
    public static void cypress(Plan p, int x, int z, long seed) {
        int g = p.groundAt(x, z), h = 9 + (int) (Plan.hash(x, z, seed) * 4);
        String leaf = "minecraft:spruce_leaves[persistent=true]";
        for (int y = 1; y <= h; y++) log(p, x, g + y, z, "spruce", "y");
        for (int y = 2; y <= h + 2; y++) {
            double t = (double) (y - 2) / h;
            double rad = 1.6 * Math.sin(Math.PI * Math.min(1, t * 1.15 + 0.12)) + 0.2;
            for (int dx = -2; dx <= 2; dx++)
                for (int dz = -2; dz <= 2; dz++) if (Math.sqrt(dx * dx + dz * dz) <= rad) leaf(p, x + dx, g + y, z + dz, leaf);
        }
    }

    /** Olive-like tree: short twisted trunk, wide flat silvery crown. */
    public static void olive(Plan p, int x, int z, long seed) {
        int g = p.groundAt(x, z);
        int dx = Plan.hash(x, z, seed) < 0.5 ? 1 : -1, dz = Plan.hash(z, x, seed) < 0.5 ? 1 : -1;
        log(p, x, g + 1, z, "oak", "y");
        log(p, x, g + 2, z, "oak", "y");
        log(p, x + dx, g + 3, z, "oak", "x");
        log(p, x + dx, g + 4, z + dz, "oak", "y");
        blob(p, x + dx, g + 5, z + dz, 3.2, 1.6, 3.0, "minecraft:azalea_leaves[persistent=true]", seed);
        blob(p, x - dx, g + 4.5, z, 2.0, 1.2, 2.0, "minecraft:oak_leaves[persistent=true]", seed + 1);
    }

    /** Low round bush (azalea or oak). */
    public static void bush(Plan p, int x, int z, long seed) {
        int g = p.groundAt(x, z);
        boolean az = Plan.hash(x, z, seed) < 0.4;
        String leaf = az ? (Plan.hash(z, x, seed) < 0.5 ? "minecraft:flowering_azalea_leaves[persistent=true]" : "minecraft:azalea_leaves[persistent=true]")
            : "minecraft:oak_leaves[persistent=true]";
        double r = 1.2 + Plan.hash(x + 1, z, seed) * 0.9;
        blob(p, x, g + 1, z, r, 1.1, r, leaf, seed);
    }

    /** Weathered boulder half sunk into the ground. */
    public static void rock(Plan p, int x, int z, double size, long seed) {
        int g = p.groundAt(x, z);
        for (int dx = (int) -size - 1; dx <= size + 1; dx++)
            for (int dy = -2; dy <= size; dy++)
                for (int dz = (int) -size - 1; dz <= size + 1; dz++) {
                    double d = Math.sqrt(dx * dx + dy * dy * 1.6 + dz * dz) + Plan.noise((x + dx) * 0.6, (z + dz + dy) * 0.6, seed) * 1.4;
                    if (d <= size) {
                        boolean topFace = dy >= size - 1.5;
                        p.set(x + dx, g + dy, z + dz, topFace && Plan.hash(dx, dz, seed) < 0.35 ? "minecraft:mossy_cobblestone"
                            : Plan.mix(x + dx, dy, z + dz, seed, "minecraft:stone", "minecraft:andesite", "minecraft:stone", "minecraft:cobblestone", "minecraft:tuff"));
                    }
                }
    }

    /** Wildflowers and grass tufts. */
    public static void flowers(Plan p, int x, int z, long seed, boolean meadow) {
        if (p.get(x, p.groundAt(x, z) + 1, z) != null) return;
        double h = Plan.hash(x, z, seed);
        String f;
        if (h < (meadow ? 0.10 : 0.03)) {
            String[] fl = {"poppy", "dandelion", "cornflower", "oxeye_daisy", "azure_bluet", "allium", "lily_of_the_valley"};
            // flowers grow in patches of one kind
            f = fl[(int) (Plan.noise(x * 0.08, z * 0.08, seed + 3) * fl.length) % fl.length];
        } else if (h < 0.30) {
            f = "short_grass";
        } else if (h < 0.34) {
            f = "fern";
        } else {
            return;
        }
        p.set(x, p.groundAt(x, z) + 1, z, "minecraft:" + f);
    }
}
