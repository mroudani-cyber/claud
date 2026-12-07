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
    private static final Map<String, Integer> failures = new HashMap<>();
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
        if (running) return;
        if (!cfg.realBuilds) {
            UnstableSmp.LOG.info("[RealBuilds] off (realBuilds=false in config/unstablesmp) - not pasting the real builds");
            return;
        }
        // v2: the 2.5.0 file could say "done" for builds that had only crashed (out of memory), so it is ignored
        stateFile = s.method_27050(class_5218.field_24188).resolve("unstablesmp-realbuilds-v2.txt");
        done.clear();
        try {
            if (Files.exists(stateFile)) {
                for (String l : Files.readAllLines(stateFile)) if (!l.isBlank()) done.add(l.trim());
            }
        } catch (Exception ignored) {
        }
        done.remove("ALL");
        failures.clear();
        jobs.clear();
        jobIndex = 0;
        totalUnits = 0;
        doneUnits = 0;
        Set<String> skip = new HashSet<>();
        for (String n : cfg.realBuildsSkip.split(",")) if (!n.isBlank()) skip.add(n.trim());

        // 1. the real builds from the recreation map
        Path zp = Path.of(cfg.realBuildsFile).toAbsolutePath().normalize();
        int inZip = 0;
        if (Files.exists(zp)) {
            try {
                zip = new ZipFile(zp.toFile());
                TreeMap<String, List<String>> parts = new TreeMap<>();
                for (Enumeration<? extends ZipEntry> e = zip.entries(); e.hasMoreElements(); ) {
                    String n = e.nextElement().getName();
                    int i = n.indexOf('/');
                    if (i > 0 && n.endsWith(".nbt.gz")) parts.computeIfAbsent(n.substring(0, i), k -> new ArrayList<>()).add(n);
                }
                inZip = parts.size();
                UnstableSmp.LOG.info("[RealBuilds] found {} with {} builds", zp, inZip);
                if (inZip == 0) UnstableSmp.LOG.warn("[RealBuilds] {} has no build folders inside - upload the zip exactly as downloaded, do not unzip or re-zip it", zp);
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
            UnstableSmp.LOG.warn("[RealBuilds] {} NOT FOUND - the real builds can't be pasted. Upload UnstableSMP-builds.zip to exactly that path (config/unstablesmp/ next to the mods folder) and restart.", zp);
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
            UnstableSmp.LOG.info("[RealBuilds] every build is already in this world ({} in the zip). Use /realbuilds redo to paste them again.", inZip);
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
                } else {
                    break;
                }
            }
        } catch (Throwable t) {
            Job j = jobIndex < jobs.size() ? jobs.get(jobIndex) : null;
            String k = j == null ? "?" : j.doneKey();
            int n = failures.merge(k, 1, Integer::sum);
            if (j != null) j.abort(s);
            if (t instanceof OutOfMemoryError) {
                System.gc();
            }
            if (j != null && n < 3) {
                // retry it from the start (pasting is idempotent); NOT marked done
                UnstableSmp.LOG.warn("[RealBuilds] {} failed ({}), retrying ({}/3)", k, t.toString(), n);
                jobs.set(jobIndex, j.fresh());
            } else {
                // give up for this run, but leave it unmarked so the next restart tries it again
                UnstableSmp.LOG.warn("[RealBuilds] {} failed 3 times, skipping it for now (will retry next restart): {}", k, t.toString());
                doneUnits += j == null ? 0 : j.units();
                jobIndex++;
            }
        }
        long now = System.currentTimeMillis();
        if (now - lastLog > 15000) {
            lastLog = now;
            Job j = jobIndex < jobs.size() ? jobs.get(jobIndex) : null;
            UnstableSmp.LOG.info("[RealBuilds] {}% - {}", percent(), j == null ? "finishing" : j.doneKey());
        }
    }

    /** Marks every remaining build as done and opens the server. */
    static boolean skip(MinecraftServer s) {
        if (!running) return false;
        for (int i = jobIndex; i < jobs.size(); i++) {
            try {
                jobs.get(i).abort(s);
            } catch (Throwable ignored) {
            }
            mark(jobs.get(i).doneKey());
        }
        jobIndex = jobs.size();
        finish(s);
        return true;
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

    static void register(com.mojang.brigadier.CommandDispatcher<net.minecraft.class_2168> d) {
        com.mojang.brigadier.builder.LiteralArgumentBuilder root = net.minecraft.class_2170.method_9247("realbuilds");
        root.requires(net.minecraft.class_2170.method_71774(net.minecraft.class_2170.field_31839));
        root.then(net.minecraft.class_2170.method_9247("skip").executes(c -> {
            net.minecraft.class_2168 src = (net.minecraft.class_2168) c.getSource();
            MinecraftServer s = src.method_9211();
            boolean p = Pregen.skip(s);
            boolean b = skip(s);
            say(src, p || b ? "Skipped" + (p ? " the land pre-generation" : "") + (p && b ? " and" : "") + (b ? " the remaining builds" : "")
                + ". Players can join now. (/realbuilds redo pastes the builds later.)" : "Nothing is being built right now.");
            return 1;
        }));
        root.then(net.minecraft.class_2170.method_9247("status").executes(c -> {
            net.minecraft.class_2168 src = (net.minecraft.class_2168) c.getSource();
            Path zp = Path.of(SmpConfig.get().realBuildsFile).toAbsolutePath().normalize();
            say(src, running ? "Building: " + percent() + "% (job " + (jobIndex + 1) + "/" + jobs.size() + ")"
                    : "Not running. Builds done in this world: " + done.stream().filter(k -> k.startsWith("paste:")).count()
                    + ". Zip " + (Files.exists(zp) ? "found" : "NOT FOUND") + " at " + zp);
            return 1;
        }));
        root.then(net.minecraft.class_2170.method_9247("redo").executes(c -> {
            net.minecraft.class_2168 src = (net.minecraft.class_2168) c.getSource();
            if (running) {
                say(src, "Already building (" + percent() + "%).");
                return 0;
            }
            done.clear();
            try {
                if (stateFile != null) Files.deleteIfExists(stateFile);
            } catch (Exception ignored) {
            }
            start(src.method_9211());
            say(src, running ? "Pasting every real build again. Players are kicked until it's done." : "Nothing to build - check the console.");
            if (running) FfaLife.cmd(src.method_9211(), "kick @a The world is being rebuilt with the real Unstable SMP builds. Rejoin in a few minutes.");
            return 1;
        }));
        d.register(root);

        // /builds - where the real builds are (they sit at their real Unstable SMP coordinates, mostly far from spawn)
        com.mojang.brigadier.builder.LiteralArgumentBuilder b = net.minecraft.class_2170.method_9247("builds");
        b.executes(c -> {
            net.minecraft.class_2168 src = (net.minecraft.class_2168) c.getSource();
            Map<String, String[]> w = where();
            if (w.isEmpty()) {
                say(src, "No real builds found (the builds zip is missing).");
                return 0;
            }
            boolean op = net.minecraft.class_2170.method_71774(net.minecraft.class_2170.field_31839).test(src);
            src.method_9226(() -> Txt.text("The real Unstable SMP builds (" + w.size() + ") - at their real coordinates:", net.minecraft.class_124.field_1065), false);
            for (Map.Entry<String, String[]> e : w.entrySet()) {
                String[] v = e.getValue();
                String dim = v[0].replace("minecraft:", "").replace("the_", "");
                net.minecraft.class_5250 line = Txt.text(" " + pretty(e.getKey()) + "  ", net.minecraft.class_124.field_1068)
                    .method_10852(Txt.text(v[1] + ", " + v[2] + (dim.equals("overworld") ? "" : " (" + dim + ")"), net.minecraft.class_124.field_1080));
                if (op) line = line.method_10852(Txt.button("  [tp]", "/builds tp " + e.getKey(), net.minecraft.class_124.field_1060));
                final net.minecraft.class_5250 l = line;
                src.method_9226(() -> l, false);
            }
            return 1;
        });
        b.then(net.minecraft.class_2170.method_9247("tp").requires(net.minecraft.class_2170.method_71774(net.minecraft.class_2170.field_31839))
            .then(net.minecraft.class_2170.method_9244("name", com.mojang.brigadier.arguments.StringArgumentType.word()).executes(c -> {
                net.minecraft.class_2168 src = (net.minecraft.class_2168) c.getSource();
                String[] v = where().get(com.mojang.brigadier.arguments.StringArgumentType.getString(c, "name"));
                net.minecraft.class_3222 p = src.method_44023();
                if (v == null || p == null) {
                    say(src, "Unknown build. Type /builds for the list.");
                    return 0;
                }
                String who = p.method_7334().name();
                FfaLife.cmd(src.method_9211(), "execute in " + v[0] + " run spreadplayers " + v[1] + " " + v[2] + " 0 3 "
                    + (v[0].contains("nether") ? "under 118 " : "") + "false " + who);
                return 1;
            })));
        d.register(b);
    }

    private static final Map<String, String[]> WHERE = new java.util.TreeMap<>();

    /** build -> {dimension, x, z} of its middle, read once from the builds zip. */
    static synchronized Map<String, String[]> where() {
        if (!WHERE.isEmpty()) return WHERE;
        Path zp = Path.of(SmpConfig.get().realBuildsFile);
        if (!Files.exists(zp)) return WHERE;
        boolean own = zip == null;
        try {
            if (own) zip = new ZipFile(zp.toFile());
            TreeMap<String, String> first = new TreeMap<>();
            for (Enumeration<? extends ZipEntry> e = zip.entries(); e.hasMoreElements(); ) {
                String n = e.nextElement().getName();
                int i = n.indexOf('/');
                if (i > 0 && n.endsWith(".nbt.gz")) first.merge(n.substring(0, i), n, (a1, b1) -> a1.compareTo(b1) <= 0 ? a1 : b1);
            }
            for (Map.Entry<String, String> e : first.entrySet()) {
                String[] dim = {"minecraft:overworld"};
                List<Long> ps = positions(e.getValue(), dim);
                if (ps.isEmpty()) continue;
                long sx = 0, sz = 0;
                for (long k : ps) {
                    sx += kx(k);
                    sz += kz(k);
                }
                WHERE.put(e.getKey(), new String[]{dim[0], Long.toString(sx * 16 / ps.size() + 8), Long.toString(sz * 16 / ps.size() + 8)});
            }
        } catch (Exception ex) {
            UnstableSmp.LOG.warn("[RealBuilds] could not list the builds: {}", ex.toString());
        } finally {
            if (own && zip != null) {
                try {
                    zip.close();
                } catch (Exception ignored) {
                }
                zip = null;
            }
        }
        return WHERE;
    }

    static String pretty(String n) {
        StringBuilder b = new StringBuilder();
        for (String w : n.split("_")) if (!w.isEmpty()) b.append(Character.toUpperCase(w.charAt(0))).append(w.substring(1)).append(' ');
        return b.toString().trim();
    }

    private static void say(net.minecraft.class_2168 src, String text) {
        src.method_9226(() -> Txt.text(text, net.minecraft.class_124.field_1065), false);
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

    private static long lastGc;

    /** Below 70% of the heap? If not, ask for a GC (at most every 10 s) and wait. */
    static boolean memoryOk() {
        Runtime rt = Runtime.getRuntime();
        long used = rt.totalMemory() - rt.freeMemory();
        if (used < rt.maxMemory() * 0.70) return true;
        long now = System.currentTimeMillis();
        if (now - lastGc > 10000) {
            lastGc = now;
            STATES.clear();
            System.gc();
        }
        return false;
    }

    /** Streams a part file and returns only its chunk positions (moved by the build's dx/dz). */
    static List<Long> positions(String entry, String[] dimOut) throws Exception {
        List<Long> out = new ArrayList<>();
        try (java.io.DataInputStream in = new java.io.DataInputStream(new java.io.BufferedInputStream(
            new java.util.zip.GZIPInputStream(zip.getInputStream(zip.getEntry(entry)), 65536), 65536))) {
            if (in.readByte() != 10) return out;
            in.readUTF();
            int dx = 0, dz = 0;
            while (true) {
                byte t = in.readByte();
                if (t == 0) break;
                String k = in.readUTF();
                if (t == 8 && k.equals("dim")) dimOut[0] = in.readUTF();
                else if (t == 3 && k.equals("dx")) dx = in.readInt();
                else if (t == 3 && k.equals("dz")) dz = in.readInt();
                else if (t == 9 && k.equals("chunks")) {
                    byte et = in.readByte();
                    int n = in.readInt();
                    for (int i = 0; i < n; i++) {
                        if (et != 10) {
                            skip(in, et);
                            continue;
                        }
                        int x = 0, z = 0;
                        while (true) {
                            byte tt = in.readByte();
                            if (tt == 0) break;
                            String kk = in.readUTF();
                            if (tt == 3 && kk.equals("x")) x = in.readInt();
                            else if (tt == 3 && kk.equals("z")) z = in.readInt();
                            else skip(in, tt);
                        }
                        out.add(key(x + (dx >> 4), z + (dz >> 4)));
                    }
                } else skip(in, t);
            }
        }
        return out;
    }

    private static final byte[] SKIP = new byte[8192];

    static void skipN(java.io.DataInputStream in, long n) throws java.io.IOException {
        while (n > 0) {
            int r = (int) Math.min(n, SKIP.length);
            in.readFully(SKIP, 0, r);
            n -= r;
        }
    }

    static void skip(java.io.DataInputStream in, byte t) throws java.io.IOException {
        switch (t) {
            case 1 -> skipN(in, 1);
            case 2 -> skipN(in, 2);
            case 3, 5 -> skipN(in, 4);
            case 4, 6 -> skipN(in, 8);
            case 7 -> skipN(in, in.readInt());
            case 8 -> skipN(in, in.readUnsignedShort());
            case 9 -> {
                byte et = in.readByte();
                int n = in.readInt();
                switch (et) {
                    case 0 -> { }
                    case 1 -> skipN(in, n);
                    case 2 -> skipN(in, 2L * n);
                    case 3, 5 -> skipN(in, 4L * n);
                    case 4, 6 -> skipN(in, 8L * n);
                    default -> {
                        for (int i = 0; i < n; i++) skip(in, et);
                    }
                }
            }
            case 10 -> {
                while (true) {
                    byte tt = in.readByte();
                    if (tt == 0) break;
                    skipN(in, in.readUnsignedShort());
                    skip(in, tt);
                }
            }
            case 11 -> skipN(in, 4L * in.readInt());
            case 12 -> skipN(in, 8L * in.readInt());
            default -> throw new java.io.IOException("bad NBT tag " + t);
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

        Job fresh();
    }

    // ------------------------------------------------------------------ paste

    static final class Paste implements Job {
        final String name;
        final List<String> parts;
        int part;
        java.io.DataInputStream in;     // the part being streamed: one chunk is read at a time
        int remaining;
        class_2487 pending;             // the first chunk of the next cell (read ahead)
        class_3218 w;
        String dim = "minecraft:overworld";
        int dx, dz;
        List<class_2487> cell;          // chunks of the current 8x8 cell (at most 64)
        int idx;
        boolean waiting;
        long since;
        int[] cellBox;
        int[] prefetch;

        Paste(String name, List<String> parts) {
            this.name = name;
            this.parts = parts;
        }

        public Job fresh() {
            return new Paste(name, parts);
        }

        public int units() {
            return parts.size() * 2;
        }

        public String doneKey() {
            return "paste:" + name;
        }

        /** Opens a part and reads its header up to the start of the chunk list. */
        boolean open(MinecraftServer s) throws Exception {
            in = new java.io.DataInputStream(new java.io.BufferedInputStream(
                new java.util.zip.GZIPInputStream(zip.getInputStream(zip.getEntry(parts.get(part))), 65536), 65536));
            if (in.readByte() != 10) return false;
            in.readUTF();
            while (true) {
                byte t = in.readByte();
                if (t == 0) return false;
                String k = in.readUTF();
                if (t == 8 && k.equals("dim")) dim = in.readUTF();
                else if (t == 3 && k.equals("dx")) dx = in.readInt();
                else if (t == 3 && k.equals("dz")) dz = in.readInt();
                else if (t == 9 && k.equals("chunks")) {
                    in.readByte();
                    remaining = in.readInt();
                    w = world(s, dim);
                    return w != null;
                } else skip(in, t);
            }
        }

        void close() {
            try {
                if (in != null) in.close();
            } catch (Exception ignored) {
            }
            in = null;
            pending = null;
            remaining = 0;
        }

        class_2487 next() throws Exception {
            if (pending != null) {
                class_2487 c = pending;
                pending = null;
                return c;
            }
            if (remaining <= 0) return null;
            remaining--;
            return class_2487.field_21029.method_23262(in, class_2505.method_53898());
        }

        int cx(class_2487 c) {
            return c.method_68083("x", 0) + (dx >> 4);
        }

        int cz(class_2487 c) {
            return c.method_68083("z", 0) + (dz >> 4);
        }

        /** Reads the next run of chunks that share an 8x8 cell (the files are sorted that way). */
        List<class_2487> readCell() throws Exception {
            List<class_2487> out = new ArrayList<>();
            long key = Long.MIN_VALUE;
            while (true) {
                class_2487 c = next();
                if (c == null) break;
                long k = key(cx(c) >> 3, cz(c) >> 3);
                if (key != Long.MIN_VALUE && k != key) {
                    pending = c;
                    break;
                }
                key = k;
                if (dim.endsWith("overworld")) {
                    try {
                        if (SiteState.at(cx(c) * 16 + 8, 80, cz(c) * 16 + 8) != null) continue; // a Kingdoms site already stands here
                    } catch (Throwable ignored) {
                    }
                }
                out.add(c);
                if (out.size() >= 64) break;
            }
            return out;
        }

        public boolean step(MinecraftServer s, long until) throws Exception {
            while (System.nanoTime() < until) {
                if (cell == null || idx >= cell.size()) {
                    if (cellBox != null) forceload(s, false);
                    cellBox = null;
                    cell = null;
                    if (in == null) {
                        if (part >= parts.size()) {
                            dropPrefetch(s);
                            return true;
                        }
                        if (!memoryOk()) return false;
                        if (!open(s)) {
                            close();
                            part++;
                            continue;
                        }
                    }
                    List<class_2487> c = readCell();
                    if (c.isEmpty()) {
                        if (pending == null && remaining <= 0) {
                            close();
                            part++;
                        }
                        continue;
                    }
                    cell = c;
                    idx = 0;
                    int x0 = Integer.MAX_VALUE, z0 = Integer.MAX_VALUE, x1 = Integer.MIN_VALUE, z1 = Integer.MIN_VALUE;
                    for (class_2487 k : c) {
                        x0 = Math.min(x0, cx(k));
                        z0 = Math.min(z0, cz(k));
                        x1 = Math.max(x1, cx(k));
                        z1 = Math.max(z1, cz(k));
                    }
                    cellBox = new int[]{x0, z0, x1, z1};
                    // drop the old prefetch ticket first, THEN add this cell's own ticket (they overlap when the prefetch was this cell)
                    if (prefetch != null) {
                        Tickets.cmd(s, "execute in " + dim + " run forceload remove " + prefetch[0] * 16 + " " + prefetch[1] * 16 + " " + (prefetch[0] * 16 + 127) + " " + (prefetch[1] * 16 + 127));
                        prefetch = null;
                    }
                    forceload(s, true);
                    // start generating the NEXT area now, so the generator threads work while this one is pasted
                    if (pending != null) {
                        prefetch = new int[]{(cx(pending) >> 3) * 8, (cz(pending) >> 3) * 8};
                        Tickets.cmd(s, "execute in " + dim + " run forceload add " + prefetch[0] * 16 + " " + prefetch[1] * 16 + " " + (prefetch[0] * 16 + 127) + " " + (prefetch[1] * 16 + 127));
                    }
                    waiting = true;
                    since = ticks;
                    return false;
                }
                if (waiting) {
                    for (class_2487 k : cell) if (!w.method_8393(cx(k), cz(k)) && ticks - since < 20 * 120) return false;
                    waiting = false;
                }
                pasteChunk(s, cell.get(idx));
                cell.set(idx, null);    // free it right away
                idx++;
            }
            return false;
        }

        void forceload(MinecraftServer s, boolean add) {
            Tickets.cmd(s, "execute in " + dim + " run forceload " + (add ? "add " : "remove ") + cellBox[0] * 16 + " " + cellBox[1] * 16 + " "
                + (cellBox[2] * 16 + 15) + " " + (cellBox[3] * 16 + 15));
        }

        public void abort(MinecraftServer s) {
            if (cellBox != null && w != null) forceload(s, false);
            dropPrefetch(s);
            close();
        }

        void dropPrefetch(MinecraftServer s) {
            if (prefetch == null) return;
            Tickets.cmd(s, "execute in " + dim + " run forceload remove " + prefetch[0] * 16 + " " + prefetch[1] * 16 + " " + (prefetch[0] * 16 + 127) + " " + (prefetch[1] * 16 + 127));
            prefetch = null;
        }

        /** Writes one chunk straight into the loaded chunk: no world lookups, empty sky sections skipped. */
        void pasteChunk(MinecraftServer s, class_2487 c) {
            int ccx = cx(c), ccz = cz(c);
            if (!w.method_8393(ccx, ccz)) return;
            net.minecraft.class_2818 ch = w.method_8497(ccx, ccz);
            int bx = ccx * 16, bz = ccz * 16;
            int y0 = c.method_68083("y0", -4);
            class_2338.class_2339 m = new class_2338.class_2339();
            class_2680 air = class_2246.field_10124.method_9564();
            class_2499 secs = c.method_68569("sections");
            int minY = w.method_31607();
            int maxY = w.method_31600();
            int top = Math.max(y0 * 16, minY) - 1;
            for (int si = 0; si < secs.size(); si++) {
                class_2487 sec = secs.method_68582(si);
                int sy = sec.method_68083("Y", 0) * 16;
                if (sy < minY || sy > maxY) continue;
                top = Math.max(top, sy + 15);
                class_2487 bs = sec.method_68568("block_states");
                class_2499 pal = bs.method_68569("palette");
                int n = pal.size();
                if (n == 0) continue;
                net.minecraft.class_2826 target = ch.method_38259(w.method_31602(sy));
                class_2680[] ps = new class_2680[n];
                for (int i = 0; i < n; i++) ps[i] = state(pal.method_68582(i));
                if (n == 1 && ps[0].method_26215() && target.method_38292()) continue;   // air over air: nothing to do
                long[] data = bs.method_10565("data").orElse(null);
                int bits = n <= 1 || data == null ? 0 : Math.max(4, 32 - Integer.numberOfLeadingZeros(n - 1));
                int per = bits == 0 ? 0 : 64 / bits;
                long mask = bits == 0 ? 0 : (1L << bits) - 1;
                for (int i = 0; i < 4096; i++) {
                    int v = bits == 0 ? 0 : (int) ((data[i / per] >>> ((i % per) * bits)) & mask);
                    class_2680 st = v < n ? ps[v] : air;
                    int lx = i & 15, ly = i >> 8, lz = (i >> 4) & 15;
                    if (target.method_12254(lx, ly, lz) == st) continue;
                    ch.method_12010(m.method_10103(bx + lx, sy + ly, bz + lz), st, FLAGS);
                }
            }
            // the source was empty above its last section: clear what the generator put there
            if (!dim.endsWith("the_nether")) {
                for (int sy = ((top + 1) >> 4) << 4; sy <= maxY; sy += 16) {
                    net.minecraft.class_2826 target = ch.method_38259(w.method_31602(sy));
                    if (target.method_38292()) continue;
                    for (int i = 0; i < 4096; i++) {
                        int lx = i & 15, ly = i >> 8, lz = (i >> 4) & 15;
                        if (sy + ly <= top || target.method_12254(lx, ly, lz).method_26215()) continue;
                        ch.method_12010(m.method_10103(bx + lx, sy + ly, bz + lz), air, FLAGS);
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

        final Set<Long> givenFoot;

        Blend(String name, Set<Long> foot, List<String> parts) {
            this.name = name;
            this.foot = foot;
            this.givenFoot = foot;
            this.parts = parts;
        }

        public Job fresh() {
            return new Blend(name, givenFoot, parts);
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
                String[] d = {dim};
                for (String p : parts) {
                    // only the chunk positions are read (streamed), never the blocks: no memory spike
                    for (long k : positions(p, d)) {
                        try {
                            if (SiteState.at(kx(k) * 16 + 8, 80, kz(k) * 16 + 8) != null) continue;
                        } catch (Throwable ignored) {
                        }
                        foot.add(k);
                    }
                }
                dim = d[0];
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
            Tickets.cmd(s, "execute in minecraft:overworld run forceload " + (add ? "add " : "remove ") + box[0] * 16 + " " + box[1] * 16 + " "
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
