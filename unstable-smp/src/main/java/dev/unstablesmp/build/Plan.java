package dev.unstablesmp.build;

import java.util.HashMap;
import java.util.Map;

/**
 * A build described without Minecraft: terrain (a height and top block per column) plus
 * blocks placed relative to the build's base (y = 0 is the main ground level).
 * Pure Java so the same plan can be previewed outside the game.
 */
public class Plan {
    public final int r;            // half size: columns from -r..r
    public final int[] ground;     // terrain top (relative y) per column
    public final String[] top;     // block on top of the terrain
    public final String[] under;   // block just under the top (dirt, sand...)
    public final int[] water;      // water up to this y (relative), Integer.MIN_VALUE = none
    public final boolean[] keep;   // structure columns: never blended into the world
    public final Map<Long, String> blocks = new HashMap<>();
    public int blend = 24;         // outer ring that fades into the existing world
    public int clearTo = 60;       // air is made up to this height (relative)
    /** Commands run after the blocks, for things that need data (signs, floating text). %X %Y %Z = absolute position of x,y,z. */
    public final java.util.List<Object[]> commands = new java.util.ArrayList<>();

    public void command(int x, int y, int z, String cmd) {
        commands.add(new Object[] {x, y, z, cmd});
    }

    public Plan(int r) {
        this.r = r;
        int n = (2 * r + 1) * (2 * r + 1);
        ground = new int[n];
        top = new String[n];
        under = new String[n];
        water = new int[n];
        keep = new boolean[n];
        java.util.Arrays.fill(top, "minecraft:grass_block");
        java.util.Arrays.fill(under, "minecraft:dirt");
        java.util.Arrays.fill(water, Integer.MIN_VALUE);
    }

    public final int idx(int x, int z) {
        return (x + r) * (2 * r + 1) + (z + r);
    }

    public final boolean in(int x, int z) {
        return x >= -r && x <= r && z >= -r && z <= r;
    }

    public static long key(int x, int y, int z) {
        return ((long) (x & 0xFFFFF) << 40) | ((long) (y & 0xFFFFF) << 20) | (z & 0xFFFFF);
    }

    public static int kx(long k) {
        return (int) (k << 4 >> 44);
    }

    public static int ky(long k) {
        return (int) (k << 24 >> 44);
    }

    public static int kz(long k) {
        return (int) (k << 44 >> 44);
    }

    public void set(int x, int y, int z, String b) {
        if (!in(x, z)) return;
        if (b.indexOf(':') < 0) b = "minecraft:" + b;
        blocks.put(key(x, y, z), b);
    }

    public String get(int x, int y, int z) {
        return blocks.get(key(x, y, z));
    }

    public void fill(int x1, int y1, int z1, int x2, int y2, int z2, String b) {
        for (int x = Math.min(x1, x2); x <= Math.max(x1, x2); x++)
            for (int y = Math.min(y1, y2); y <= Math.max(y1, y2); y++)
                for (int z = Math.min(z1, z2); z <= Math.max(z1, z2); z++) set(x, y, z, b);
    }

    public int groundAt(int x, int z) {
        return in(x, z) ? ground[idx(x, z)] : 0;
    }

    /** Chebyshev distance to the plan's outer edge. */
    public int edge(int x, int z) {
        return r - Math.max(Math.abs(x), Math.abs(z));
    }

    // ------------------------------------------------------------------ helpers

    /** Smooth 2D value noise in [0,1]. */
    public static double noise(double x, double z, long seed) {
        int xi = (int) Math.floor(x), zi = (int) Math.floor(z);
        double xf = x - xi, zf = z - zi;
        double a = hash(xi, zi, seed), b = hash(xi + 1, zi, seed), c = hash(xi, zi + 1, seed), d = hash(xi + 1, zi + 1, seed);
        double u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
        return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
    }

    public static double fbm(double x, double z, long seed, int oct) {
        double sum = 0, amp = 1, norm = 0, f = 1;
        for (int i = 0; i < oct; i++) {
            sum += noise(x * f, z * f, seed + i * 1013) * amp;
            norm += amp;
            amp *= 0.5;
            f *= 2;
        }
        return sum / norm;
    }

    public static double hash(int x, int z, long seed) {
        long h = seed * 0x9E3779B97F4A7C15L + x * 0xC2B2AE3D27D4EB4FL + z * 0x165667B19E3779F9L;
        h ^= h >>> 33;
        h *= 0xFF51AFD7ED558CCDL;
        h ^= h >>> 33;
        h *= 0xC4CEB9FE1A85EC53L;
        h ^= h >>> 33;
        return (h >>> 11) * 0x1.0p-53;
    }

    public static double smooth(double e0, double e1, double v) {
        double t = Math.max(0, Math.min(1, (v - e0) / (e1 - e0)));
        return t * t * (3 - 2 * t);
    }

    /** Elliptical "radius": 1 on the ellipse. */
    public static double en(double x, double z, double a, double b) {
        return Math.sqrt((x / a) * (x / a) + (z / b) * (z / b));
    }

    /** Distance along the ray from the centre to the ellipse: <0 inside, >0 outside. */
    public static double rd(double x, double z, double a, double b) {
        double e = en(x, z, a, b);
        if (e < 1e-9) return -Math.min(a, b);
        return Math.sqrt(x * x + z * z) * (1 - 1 / e);
    }

    /** Pick one of several blocks by a position hash (weathered, natural-looking mixes). */
    public static String mix(int x, int y, int z, long seed, String... weighted) {
        double h = hash(x * 31 + y, z * 17 - y, seed);
        return weighted[(int) (h * weighted.length)];
    }

    /** Facing name for a direction (dx,dz) - the dominant axis. */
    public static String facing(double dx, double dz) {
        if (Math.abs(dx) > Math.abs(dz)) return dx > 0 ? "east" : "west";
        return dz > 0 ? "south" : "north";
    }
}
