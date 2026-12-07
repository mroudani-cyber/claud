package dev.unstablesmp;

import dev.unstablekingdoms.world.SitePack;
import dev.unstablekingdoms.world.SiteState;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import net.minecraft.class_1937;
import net.minecraft.class_2246;
import net.minecraft.class_2338;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2505;
import net.minecraft.class_2507;
import net.minecraft.class_2512;
import net.minecraft.class_2680;
import net.minecraft.class_2902;
import net.minecraft.class_3218;
import net.minecraft.class_5218;
import net.minecraft.class_5321;
import net.minecraft.class_7923;
import net.minecraft.server.MinecraftServer;

/**
 * Pastes the real Unstable SMP builds (cut out of the "Unstable Recreation" map: Zam Empire, Wemmbu's
 * civ, ClownPierce's Nether kingdom, the Null prison, the LAW prison, Warden civ, Mist civ, the
 * orbitals...) into the world, at the coordinates they have on the real map, and then blends the
 * ground around every build - these and the Kingdoms sites - so nothing looks cut out or pasted:
 * the terrain slopes from the build's edge into the generated land over a ring of blocks.
 *
 * Runs once, after the world pre-generation, while players are still kept out. Progress is saved to
 * world/unstablesmp-realbuilds.txt so a restart picks up where it stopped. The builds come from
 * config/unstablesmp/UnstableSMP-builds.zip (made from the recreation map; one folder per build,
 * 200 chunks per part file).
 */
final class RealBuilds {
    private static final int FLAGS = 2 | 16 | 32;      // tell clients, no neighbour updates, no drops
    private static final int CELL = 4;

    private static boolean running;
    private static ZipFile zip;
    private static Path stateFile;
    private static final Set<String> done = new LinkedHashSet<>();
    private static final List<Job> jobs = new ArrayList<>();
    private static int jobIndex;
    private static int totalUnits;
    private static int doneUnits;
    private static long lastLog;
    private static long ticks;
    private static final Map<String, class_2680> STATES = new HashMap<>();

    private RealBuilds() {
    }

    static boolean running() {
        return running;
    }

    static int percent() {
        return totalUnits == 0 ? 100 : Math.min(99, (int) (100L * doneUnits / totalUnits));
    }

    // ------------------------------------------------------------------ setup

    static void start(MinecraftServer s) {
        SmpConfig cfg = SmpConfig.get();
        if (!cfg.realBuilds || running) return;
        stateFile = s.method_27050(class_5218.field_24188).resolve("unstablesmp-realbuilds.txt");
        done.clear();
        try {
            if (Files.exists(stateFile)) {
                for (String l : Files.readAllLines(stateFile)) if (!l.isBlank()) done.add(l.trim());
            }
        } catch (Exception ignored) {
        }
        if (done.contains("ALL")) return;
        jobs.clear();
        jobIndex = 0;
        totalUnits = 0;
        doneUnits = 0;
        Set<String> skip = new HashSet<>();
        for (String n : cfg.realBuildsSkip.split(",")) if (!n.isBlank()) skip.add(n.trim());

        // 1. the real builds from the recreation map
        Path zp = Path.of(cfg.realBuildsFile);
        if (Files.exists(zp)) {
            try {
                zip = new ZipFile(zp.toFile());
                TreeMap<String, List<String>> parts = new TreeMap<>();
                for (Enumeration<? extends ZipEntry> e = zip.entries(); e.hasMoreElements(); ) {
                    String n = e.nextElement().getName();
                    int i = n.indexOf('/');
                    if (i > 0 && n.endsWith(".nbt.gz")) parts.computeIfAbsent(n.substring(0, i), k -> new ArrayList<>()).add(n);
                }
                for (Map.Entry<String, List<String>> e : parts.entrySet()) {
                    if (skip.contains(e.getKey())) continue;
                    e.getValue().sort(null);
                    if (!done.contains("paste:" + e.getKey())) jobs.add(new Paste(e.getKey(), e.getValue()));
                    if (!done.contains("blend:" + e.getKey())) jobs.add(new Blend(e.getKey(), null, e.getValue()));
                }
            } catch (Exception ex) {
                UnstableSmp.LOG.warn("[RealBuilds] could not open {}: {}", zp, ex.toString());
            }
        } else {
            UnstableSmp.LOG.info("[RealBuilds] {} not found - only blending the Kingdoms sites. Put UnstableSMP-builds.zip there to add the real builds.", zp);
        }
        // 2. blend the ground around every Kingdoms site (removes the square cut-outs)
        if (cfg.realBuildsBlendKingdoms) {
            try {
                for (SiteState.Placed p : SiteState.placed()) {
                    String key = "site_" + p.site().name().toLowerCase();
                    if (done.contains("blend:" + key) || skip.contains(key)) continue;
                    Set<Long> f = new HashSet<>();
                    SitePack pk = p.pack();
                    for (int i = 0; i < pk.sizeChunksX; i++) {
                        for (int j = 0; j < pk.sizeChunksZ; j++) {
                            if (pk.hasChunk(i, j)) f.add(key(p.chunkX() + i, p.chunkZ() + j));
                        }
                    }
                    if (!f.isEmpty()) jobs.add(new Blend(key, f, null));
                }
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[RealBuilds] could not read the Kingdoms sites: {}", t.toString());
            }
        }
        if (jobs.isEmpty()) {
            mark("ALL");
            return;
        }
        for (Job j : jobs) totalUnits += j.units();
        running = true;
        UnstableSmp.LOG.info("[RealBuilds] {} jobs: pasting the real Unstable SMP builds and blending their ground. Players can join when it's done.", jobs.size());
    }

    static void tick(MinecraftServer s) {
        if (!running) return;
        ticks++;
        long until = System.nanoTime() + SmpConfig.get().realBuildsMsPerTick * 1_000_000L;
        try {
            while (System.nanoTime() < until) {
                if (jobIndex >= jobs.size()) {
                    finish(s);
                    return;
                }
                Job j = jobs.get(jobIndex);
                if (j.step(s, until)) {
                    mark(j.doneKey());
                    doneUnits += j.units();
                    jobIndex++;
                    FfaLife.cmd(s, "save-all");
                } else {
                    break;
                }
            }
        } catch (Throwable t) {
            Job j = jobIndex < jobs.size() ? jobs.get(jobIndex) : null;
            UnstableSmp.LOG.warn("[RealBuilds] {} failed, skipping it: {}", j == null ? "?" : j.doneKey(), t.toString());
            if (j != null) {
                j.abort(s);
                mark(j.doneKey());
            }
            jobIndex++;
        }
        long now = System.currentTimeMillis();
        if (now - lastLog > 15000) {
            lastLog = now;
            Job j = jobIndex < jobs.size() ? jobs.get(jobIndex) : null;
            UnstableSmp.LOG.info("[RealBuilds] {}% - {}", percent(), j == null ? "finishing" : j.doneKey());
        }
    }

    private static void finish(MinecraftServer s) {
        running = false;
        mark("ALL");
        try {
            if (zip != null) zip.close();
        } catch (Exception ignored) {
        }
        zip = null;
        STATES.clear();
        FfaLife.cmd(s, "save-all");
        UnstableSmp.LOG.info("[RealBuilds] ===== every real build is in the world and blended. Players can join now. =====");
    }

    private static void mark(String k) {
        done.add(k);
        try {
            if (stateFile != null) Files.writeString(stateFile, String.join("\n", done) + "\n");
        } catch (Exception ignored) {
        }
    }

    // ------------------------------------------------------------------ helpers

    static long key(int x, int z) {
        return ((long) x << 32) | (z & 0xffffffffL);
    }

    static int kx(long k) {
        return (int) (k >> 32);
    }

    static int kz(long k) {
        return (int) k;
    }

    static class_3218 world(MinecraftServer s, String dim) {
        class_5321<class_1937> k = dim.endsWith("the_nether") ? class_1937.field_25180 : dim.endsWith("the_end") ? class_1937.field_25181 : class_1937.field_25179;
        return s.method_3847(k);
    }

    static class_2487 readPart(String entry) throws Exception {
        try (InputStream in = zip.getInputStream(zip.getEntry(entry))) {
            return class_2507.method_10629(in, class_2505.method_53898());
        }
    }

    static class_2680 state(class_2487 p) {
        String k = p.toString();
        class_2680 st = STATES.get(k);
        if (st == null) {
            try {
                st = class_2512.method_10681(class_7923.field_41175, p);
            } catch (Throwable t) {
                st = class_2246.field_10124.method_9564();
            }
            STATES.put(k, st);
        }
        return st;
    }

    static class_2680 named(String id) {
        class_2487 c = new class_2487();
        c.method_10582("Name", id);
        return state(c);
    }

    static String id(class_2680 st) {
        return class_7923.field_41175.method_10221(st.method_26204()).toString();
    }

    /** Leaves, logs, plants, snow layers, water - things that aren't "the ground". */
    static boolean soft(class_2680 st) {
        if (st.method_26215()) return true;
        String n = id(st);
        return n.endsWith("_leaves") || n.endsWith("_log") || n.endsWith("_wood") || n.endsWith("_stem") || n.contains("grass") && !n.endsWith("grass_block")
            || n.endsWith("fern") || n.endsWith("flower") || n.endsWith("_tulip") || n.endsWith("bush") || n.endsWith("_sapling") || n.equals("minecraft:snow")
            || n.endsWith("vine") || n.endsWith("vines") || n.endsWith("water") || n.endsWith("kelp") || n.endsWith("kelp_plant") || n.contains("seagrass")
            || n.endsWith("mushroom") || n.endsWith("_roots") || n.endsWith("dandelion") || n.endsWith("poppy") || n.endsWith("orchid") || n.endsWith("allium")
            || n.endsWith("bluet") || n.endsWith("daisy") || n.endsWith("cornflower") || n.endsWith("lily_of_the_valley") || n.endsWith("lilac") || n.endsWith("peony")
            || n.endsWith("rose_bush") || n.endsWith("sunflower") || n.endsWith("sugar_cane") || n.endsWith("bamboo") || n.endsWith("lily_pad") || n.endsWith("moss_carpet")
            || n.endsWith("pink_petals") || n.endsWith("glow_lichen") || n.endsWith("cocoa") || n.endsWith("bee_nest") || n.endsWith("azalea") || n.endsWith("mangrove_propagule");
    }

    static int ground(class_3218 w, class_2338.class_2339 m, int x, int z) {
        int y = w.method_8624(class_2902.class_2903.field_13203, x, z) - 1;
        int min = w.method_31607();
        while (y > min && soft(w.method_8320(m.method_10103(x, y, z)))) y--;
        return y;
    }

    interface Job {
        boolean step(MinecraftServer s, long until) throws Exception;

        int units();

        String doneKey();

        default void abort(MinecraftServer s) {
        }
    }

    // ------------------------------------------------------------------ paste

    static final class Paste implements Job {
        final String name;
        final List<String> parts;
        int part;
        class_2487 root;
        class_3218 w;
        String dim;
        int dx, dz;
        List<List<class_2487>> cells;
        int cell = -1;
        int chunkInCell;
        boolean waiting;
        long since;
        int[] cellBox;

        Paste(String name, List<String> parts) {
            this.name = name;
            this.parts = parts;
        }

        public int units() {
            return parts.size() * 2;
        }

        public String doneKey() {
            return "paste:" + name;
        }

        public boolean step(MinecraftServer s, long until) throws Exception {
            while (System.nanoTime() < until) {
                if (root == null) {
                    if (part >= parts.size()) return true;
                    root = readPart(parts.get(part));
                    dim = root.method_68564("dim", "minecraft:overworld");
                    w = world(s, dim);
                    dx = root.method_68083("dx", 0);
                    dz = root.method_68083("dz", 0);
                    if (w == null) {
                        root = null;
                        part++;
                        continue;
                    }
                    // group the chunks into 4x4 cells, so each cell is loaded once
                    TreeMap<Long, List<class_2487>> g = new TreeMap<>();
                    class_2499 ch = root.method_68569("chunks");
                    for (int i = 0; i < ch.size(); i++) {
                        class_2487 c = ch.method_68582(i);
                        int cx = c.method_68083("x", 0) + (dx >> 4);
                        int cz = c.method_68083("z", 0) + (dz >> 4);
                        if (dim.endsWith("overworld")) {
                            try {
                                if (SiteState.at(cx * 16 + 8, 80, cz * 16 + 8) != null) continue; // a Kingdoms site already stands here
                            } catch (Throwable ignored) {
                            }
                        }
                        g.computeIfAbsent(key(Math.floorDiv(cx, CELL), Math.floorDiv(cz, CELL)), k -> new ArrayList<>()).add(c);
                    }
                    cells = new ArrayList<>(g.values());
                    cell = -1;
                }
                if (cell < 0 || chunkInCell >= cells.get(cell).size()) {
                    if (cellBox != null) forceload(s, false);
                    cellBox = null;
                    cell++;
                    chunkInCell = 0;
                    if (cell >= cells.size()) {
                        root = null;
                        cells = null;
                        part++;
                        continue;
                    }
                    List<class_2487> c = cells.get(cell);
                    int x0 = Integer.MAX_VALUE, z0 = Integer.MAX_VALUE, x1 = Integer.MIN_VALUE, z1 = Integer.MIN_VALUE;
                    for (class_2487 k : c) {
                        int cx = k.method_68083("x", 0) + (dx >> 4), cz = k.method_68083("z", 0) + (dz >> 4);
                        x0 = Math.min(x0, cx);
                        z0 = Math.min(z0, cz);
                        x1 = Math.max(x1, cx);
                        z1 = Math.max(z1, cz);
                    }
                    cellBox = new int[]{x0, z0, x1, z1};
                    forceload(s, true);
                    waiting = true;
                    since = ticks;
                    return false;
                }
                if (waiting) {
                    boolean all = true;
                    for (int x = cellBox[0]; x <= cellBox[2] && all; x++) {
                        for (int z = cellBox[1]; z <= cellBox[3] && all; z++) if (!w.method_8393(x, z)) all = false;
                    }
                    if (!all && ticks - since < 20 * 120) return false;
                    waiting = false;
                }
                pasteChunk(s, cells.get(cell).get(chunkInCell++));
            }
            return false;
        }

        void forceload(MinecraftServer s, boolean add) {
            FfaLife.cmd(s, "execute in " + dim + " run forceload " + (add ? "add " : "remove ") + cellBox[0] * 16 + " " + cellBox[1] * 16 + " "
                + (cellBox[2] * 16 + 15) + " " + (cellBox[3] * 16 + 15));
        }

        public void abort(MinecraftServer s) {
            if (cellBox != null && w != null) forceload(s, false);
        }

        void pasteChunk(MinecraftServer s, class_2487 c) {
            int bx = c.method_68083("x", 0) * 16 + dx;
            int bz = c.method_68083("z", 0) * 16 + dz;
            int y0 = c.method_68083("y0", -4);
            class_2338.class_2339 m = new class_2338.class_2339();
            class_2680 air = class_2246.field_10124.method_9564();
            class_2499 secs = c.method_68569("sections");
            int top = Math.max(y0, w.method_31607() >> 4) * 16 - 1;
            int minY = w.method_31607();
            int maxY = w.method_31600();
            for (int si = 0; si < secs.size(); si++) {
                class_2487 sec = secs.method_68582(si);
                int sy = sec.method_68083("Y", 0) * 16;
                if (sy < minY || sy > maxY) continue;
                class_2487 bs = sec.method_68568("block_states");
                class_2499 pal = bs.method_68569("palette");
                int n = pal.size();
                if (n == 0) continue;
                class_2680[] ps = new class_2680[n];
                for (int i = 0; i < n; i++) ps[i] = state(pal.method_68582(i));
                long[] data = bs.method_10565("data").orElse(null);
                int bits = n <= 1 || data == null ? 0 : Math.max(4, 32 - Integer.numberOfLeadingZeros(n - 1));
                int per = bits == 0 ? 0 : 64 / bits;
                long mask = bits == 0 ? 0 : (1L << bits) - 1;
                for (int i = 0; i < 4096; i++) {
                    int v = bits == 0 ? 0 : (int) ((data[i / per] >>> ((i % per) * bits)) & mask);
                    class_2680 st = v < n ? ps[v] : air;
                    m.method_10103(bx + (i & 15), sy + (i >> 8), bz + ((i >> 4) & 15));
                    if (w.method_8320(m) != st) w.method_8652(m, st, FLAGS);
                }
                top = Math.max(top, sy + 15);
            }
            // the source was empty above its last section: clear whatever the generator put there
            if (!dim.endsWith("the_nether")) {
                for (int x = 0; x < 16; x++) {
                    for (int z = 0; z < 16; z++) {
                        int h = w.method_8624(class_2902.class_2903.field_13202, bx + x, bz + z);
                        for (int y = top + 1; y < h; y++) {
                            m.method_10103(bx + x, y, bz + z);
                            if (!w.method_8320(m).method_26215()) w.method_8652(m, air, FLAGS);
                        }
                    }
                }
            }
            // chests, signs, banners, shulkers... (command blocks stay empty)
            class_2499 bes = c.method_68569("block_entities");
            for (int i = 0; i < bes.size(); i++) {
                class_2487 be = bes.method_68582(i).method_10553();
                String id = be.method_68564("id", "");
                if (id.contains("command_block") || id.contains("structure_block") || id.contains("jigsaw")) continue;
                int x = be.method_68083("x", 0) + dx, y = be.method_68083("y", 0), z = be.method_68083("z", 0) + dz;
                be.method_10551("x");
                be.method_10551("y");
                be.method_10551("z");
                be.method_10551("id");
                be.method_10551("keepPacked");
                if (be.method_33133()) continue;
                FfaLife.cmd(s, "execute in " + dim + " run data merge block " + x + " " + y + " " + z + " " + be);
            }
        }
    }

    // ------------------------------------------------------------------ blend

    static final class Blend implements Job {
        final String name;
        Set<Long> foot;
        final List<String> parts;
        class_3218 w;
        boolean nether;
        List<long[]> cells;      // {cellX, cellZ}
        Map<Long, List<Long>> ringByCell;
        int cell = -1;
        boolean waiting;
        long since;
        int[] box;
        Map<Long, Integer> groundCache = new HashMap<>();
        int R;

        Blend(String name, Set<Long> foot, List<String> parts) {
            this.name = name;
            this.foot = foot;
            this.parts = parts;
        }

        public int units() {
            return parts == null ? 6 : Math.max(2, parts.size());
        }

        public String doneKey() {
            return "blend:" + name;
        }

        void prepare(MinecraftServer s) throws Exception {
            R = Math.max(6, SmpConfig.get().realBuildsBlend);
            String dim = "minecraft:overworld";
            if (foot == null) {
                foot = new HashSet<>();
                for (String p : parts) {
                    class_2487 r = readPart(p);
                    dim = r.method_68564("dim", dim);
                    int dx = r.method_68083("dx", 0) >> 4, dz = r.method_68083("dz", 0) >> 4;
                    class_2499 ch = r.method_68569("chunks");
                    for (int i = 0; i < ch.size(); i++) {
                        class_2487 c = ch.method_68582(i);
                        int cx = c.method_68083("x", 0) + dx, cz = c.method_68083("z", 0) + dz;
                        try {
                            if (SiteState.at(cx * 16 + 8, 80, cz * 16 + 8) != null) continue;
                        } catch (Throwable ignored) {
                        }
                        foot.add(key(cx, cz));
                    }
                }
            }
            nether = !dim.endsWith("overworld");
            w = world(s, dim);
            ringByCell = new TreeMap<>();
            int rc = (2 * R + 15) / 16;
            Set<Long> ring = new HashSet<>();
            for (long f : foot) {
                for (int a = -rc; a <= rc; a++) {
                    for (int b = -rc; b <= rc; b++) {
                        long k = key(kx(f) + a, kz(f) + b);
                        if (!foot.contains(k)) ring.add(k);
                    }
                }
            }
            for (long k : ring) ringByCell.computeIfAbsent(key(Math.floorDiv(kx(k), CELL), Math.floorDiv(kz(k), CELL)), q -> new ArrayList<>()).add(k);
            cells = new ArrayList<>();
            for (long k : ringByCell.keySet()) cells.add(new long[]{kx(k), kz(k)});
        }

        public boolean step(MinecraftServer s, long until) throws Exception {
            if (cells == null) {
                prepare(s);
                if (nether || w == null) return true;    // Nether/End builds keep their own surroundings
            }
            while (System.nanoTime() < until) {
                if (!waiting) {
                    if (box != null) load(s, false);
                    box = null;
                    cell++;
                    if (cell >= cells.size()) return true;
                    long[] c = cells.get(cell);
                    int rc = (2 * R + 15) / 16;
                    box = new int[]{(int) c[0] * CELL - rc, (int) c[1] * CELL - rc, (int) c[0] * CELL + CELL - 1 + rc, (int) c[1] * CELL + CELL - 1 + rc};
                    load(s, true);
                    waiting = true;
                    since = ticks;
                    return false;
                }
                boolean all = true;
                for (int x = box[0]; x <= box[2] && all; x++) {
                    for (int z = box[1]; z <= box[3] && all; z++) if (!w.method_8393(x, z)) all = false;
                }
                if (!all && ticks - since < 20 * 120) return false;
                waiting = false;
                long[] c = cells.get(cell);
                for (long k : ringByCell.get(key((int) c[0], (int) c[1]))) blendChunk(kx(k), kz(k));
                if (groundCache.size() > 200000) groundCache.clear();
            }
            return false;
        }

        void load(MinecraftServer s, boolean add) {
            FfaLife.cmd(s, "execute in minecraft:overworld run forceload " + (add ? "add " : "remove ") + box[0] * 16 + " " + box[1] * 16 + " "
                + (box[2] * 16 + 15) + " " + (box[3] * 16 + 15));
        }

        public void abort(MinecraftServer s) {
            if (box != null) load(s, false);
        }

        int groundAt(class_2338.class_2339 m, int x, int z) {
            long k = key(x, z);
            Integer g = groundCache.get(k);
            if (g == null) {
                g = ground(w, m, x, z);
                groundCache.put(k, g);
            }
            return g;
        }

        void blendChunk(int cx, int cz) {
            class_2338.class_2339 m = new class_2338.class_2339();
            int rc = (2 * R + 15) / 16;
            class_2680 air = class_2246.field_10124.method_9564();
            for (int lx = 0; lx < 16; lx++) {
                for (int lz = 0; lz < 16; lz++) {
                    int x = cx * 16 + lx, z = cz * 16 + lz;
                    // nearest point of the build's footprint
                    double best = Double.MAX_VALUE;
                    int px = 0, pz = 0;
                    for (int a = -rc; a <= rc; a++) {
                        for (int b = -rc; b <= rc; b++) {
                            int fx = cx + a, fz = cz + b;
                            if (!foot.contains(key(fx, fz))) continue;
                            int qx = Math.max(fx * 16, Math.min(fx * 16 + 15, x));
                            int qz = Math.max(fz * 16, Math.min(fz * 16 + 15, z));
                            double d = Math.hypot(qx - x, qz - z);
                            if (d < best) {
                                best = d;
                                px = qx;
                                pz = qz;
                            }
                        }
                    }
                    if (best > 2 * R) continue;
                    // the ramp's width wanders (low-frequency noise) so the edge never follows the chunk grid,
                    // and big height differences get a longer, gentler ramp
                    double reff = R * (0.65 + 0.7 * vnoise(x / 29.0, z / 29.0));
                    if (best > reff + R) continue;
                    int hs = groundAt(m, px, pz);
                    int ht = groundAt(m, x, z);
                    if (hs == ht) continue;
                    reff = Math.min(2.0 * R, Math.max(reff, Math.abs(hs - ht) * 1.6));
                    if (best > reff) continue;
                    double t = Math.min(1.0, best / reff);
                    double sm = t * t * (3 - 2 * t);
                    double noise = (((x * 73856093) ^ (z * 19349663)) & 1023) / 1023.0 - 0.5;
                    int h = (int) Math.round(hs + (ht - hs) * sm + noise * 1.2);
                    class_2680 topOld = w.method_8320(m.method_10103(x, ht, z));
                    class_2680 edgeTop = w.method_8320(m.method_10103(px, hs, pz));
                    class_2680 top = surface(t < 0.5 ? edgeTop : topOld, topOld);
                    class_2680 fill = filler(top);
                    if (h > ht) {
                        for (int y = ht + 1; y <= h; y++) {
                            class_2680 st = y == h ? top : y >= h - 3 ? fill : named("minecraft:stone");
                            m.method_10103(x, y, z);
                            w.method_8652(m, st, FLAGS);
                        }
                        if (ht >= 0 && !topOld.method_26215() && id(topOld).equals("minecraft:grass_block")) {
                            w.method_8652(m.method_10103(x, ht, z), fill, FLAGS);
                        }
                    } else if (h < ht) {
                        int sky = w.method_8624(class_2902.class_2903.field_13202, x, z);
                        for (int y = h + 1; y < sky; y++) {
                            m.method_10103(x, y, z);
                            class_2680 st = w.method_8320(m);
                            if (st.method_26215()) continue;
                            if (y <= ht || soft(st)) w.method_8652(m, air, FLAGS);
                        }
                        w.method_8652(m.method_10103(x, h, z), top, FLAGS);
                    }
                    groundCache.put(key(x, z), h);
                }
            }
        }

        /** Smooth value noise in 0..1. */
        static double vnoise(double x, double z) {
            int ix = (int) Math.floor(x), iz = (int) Math.floor(z);
            double fx = x - ix, fz = z - iz;
            fx = fx * fx * (3 - 2 * fx);
            fz = fz * fz * (3 - 2 * fz);
            double a = lat(ix, iz), b = lat(ix + 1, iz), c = lat(ix, iz + 1), d = lat(ix + 1, iz + 1);
            return (a + (b - a) * fx) + ((c + (d - c) * fx) - (a + (b - a) * fx)) * fz;
        }

        static double lat(int x, int z) {
            long h = x * 0x9E3779B97F4A7C15L ^ z * 0xC2B2AE3D27D4EB4FL;
            h ^= h >>> 29;
            h *= 0xBF58476D1CE4E5B9L;
            h ^= h >>> 32;
            return (h & 0xffff) / 65535.0;
        }

        static class_2680 surface(class_2680 want, class_2680 fallback) {
            String n = id(want);
            if (n.endsWith("grass_block") || n.endsWith("sand") || n.endsWith("podzol") || n.endsWith("mycelium") || n.endsWith("snow_block")
                || n.endsWith("coarse_dirt") || n.endsWith("dirt") || n.endsWith("gravel") || n.endsWith("mud") || n.endsWith("moss_block")
                || n.endsWith("terracotta") || n.endsWith("stone") || n.endsWith("andesite") || n.endsWith("diorite") || n.endsWith("granite")
                || n.endsWith("deepslate") || n.endsWith("tuff") || n.endsWith("calcite") || n.endsWith("clay")) return want;
            String f = id(fallback);
            if (f.endsWith("sand")) return fallback;
            return named("minecraft:grass_block");
        }

        static class_2680 filler(class_2680 top) {
            String n = id(top);
            if (n.endsWith("red_sand")) return named("minecraft:red_sandstone");
            if (n.endsWith("sand")) return named("minecraft:sandstone");
            if (n.endsWith("snow_block")) return named("minecraft:dirt");
            if (n.endsWith("stone") || n.endsWith("andesite") || n.endsWith("diorite") || n.endsWith("granite") || n.endsWith("deepslate")
                || n.endsWith("tuff") || n.endsWith("calcite") || n.endsWith("terracotta")) return top;
            if (n.endsWith("gravel")) return named("minecraft:gravel");
            return named("minecraft:dirt");
        }
    }
}
