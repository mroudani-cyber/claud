package dev.unstablesmp;

import dev.unstablekingdoms.world.SiteState;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.class_124;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;

/**
 * One-time world preparation. On the first start of a Kingdoms world (and after every restart until
 * it's finished) every chunk that holds a real build - the capital, Cindercrest, the LAW HQ, Spoke's
 * fortress, every city - plus the land around spawn is generated BEFORE anyone plays, so nobody walks
 * into half-pasted builds or lag spikes later. Players can't join until it's done; the kick message
 * shows the progress. Works in batches of 8x8 chunks with vanilla forceload, so the server's worker
 * threads generate them in parallel and nothing stays loaded afterwards.
 */
final class Pregen {
    private static final int CELL = 8;
    private static List<int[]> cells;     // {chunkX0, chunkZ0} of 8x8 cells still to generate
    private static int index;
    private static int total;
    private static boolean running;
    private static boolean done = true;
    private static int[] current;
    private static long currentSince;
    private static long lastLog;
    private static long ticks;
    private static Path file;

    private Pregen() {
    }

    static boolean locked() {
        return running || RealBuilds.running();
    }

    static int percent() {
        return total == 0 ? 100 : (int) (100L * index / total);
    }

    static void start(MinecraftServer s) {
        SmpConfig cfg = SmpConfig.get();
        if (!cfg.pregen) {
            RealBuilds.start(s);
            return;
        }
        class_3218 w = s.method_3847(class_1937.field_25179);
        if (w == null) return;
        file = s.method_27050(class_5218.field_24188).resolve("unstablesmp-pregen.txt");
        int from = 0;
        try {
            if (Files.exists(file)) {
                String t = Files.readString(file).trim();
                if (t.equals("done")) {
                    UnstableSmp.LOG.info("[Pregen] world already prepared");
                    RealBuilds.start(s);
                    return;
                }
                from = Integer.parseInt(t);
            }
        } catch (Exception ignored) {
        }
        try {
            SiteState.ensure(w);
        } catch (Throwable ignored) {
        }
        Set<Long> chunks = new LinkedHashSet<>();
        int sites = 0;
        try {
            for (SiteState.Placed p : SiteState.placed()) {
                sites++;
                int m = 3; // margin around the build: the land that blends into it
                for (int dx = -m; dx < p.pack().sizeChunksX + m; dx++) {
                    for (int dz = -m; dz < p.pack().sizeChunksZ + m; dz++) {
                        chunks.add(cellKey(p.chunkX() + dx, p.chunkZ() + dz));
                    }
                }
            }
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("[Pregen] could not read the Kingdoms sites: {}", t.toString());
        }
        if (sites == 0 && !cfg.pregenAlways) {
            UnstableSmp.LOG.info("[Pregen] not a Kingdoms world - nothing to prepare");
            RealBuilds.start(s);
            return;
        }
        int r = Math.max(0, cfg.pregenSpawnRadius) >> 4;
        int sx = 0;
        int sz = 0;
        for (int dx = -r; dx <= r; dx++) {
            for (int dz = -r; dz <= r; dz++) {
                chunks.add(cellKey(sx + dx, sz + dz));
            }
        }
        cells = new ArrayList<>();
        for (long k : chunks) cells.add(new int[]{(int) (k >> 32), (int) k});
        // walk them region by region so the disk writes stay together
        cells.sort((a, b) -> {
            int ra = (a[0] >> 5) * 100003 + (a[1] >> 5);
            int rb = (b[0] >> 5) * 100003 + (b[1] >> 5);
            return ra != rb ? Integer.compare(ra, rb) : a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]);
        });
        total = cells.size();
        index = Math.min(from, total);
        if (index >= total) {
            finish(s);
            return;
        }
        running = true;
        done = false;
        UnstableSmp.LOG.info("[Pregen] preparing the world: {} builds, {} chunks ({} batches), starting at batch {}. Players can join when it's done.",
            sites, total * CELL * CELL, total, index);
    }

    /** Snaps a chunk to its 8x8 cell, packed into a key. */
    private static long cellKey(int cx, int cz) {
        int x = Math.floorDiv(cx, CELL) * CELL;
        int z = Math.floorDiv(cz, CELL) * CELL;
        return ((long) x << 32) | (z & 0xffffffffL);
    }

    static void tick(MinecraftServer s) {
        if (!running) {
            RealBuilds.tick(s);
            return;
        }
        ticks++;
        class_3218 w = s.method_3847(class_1937.field_25179);
        if (w == null) return;
        if (current == null) {
            if (index >= total) {
                finish(s);
                return;
            }
            current = cells.get(index);
            currentSince = ticks;
            Tickets.cmd(s, "execute in minecraft:overworld run forceload add " + (current[0] * 16) + " " + (current[1] * 16) + " "
                + ((current[0] + CELL) * 16 - 1) + " " + ((current[1] + CELL) * 16 - 1));
            return;
        }
        boolean all = true;
        for (int dx = 0; dx < CELL && all; dx++) {
            for (int dz = 0; dz < CELL && all; dz++) {
                if (!w.method_8393(current[0] + dx, current[1] + dz)) all = false;
            }
        }
        if (!all && ticks - currentSince < 20 * 90) return;
        if (!all) UnstableSmp.LOG.warn("[Pregen] batch at chunk {},{} took too long - moving on", current[0], current[1]);
        Tickets.cmd(s, "execute in minecraft:overworld run forceload remove " + (current[0] * 16) + " " + (current[1] * 16) + " "
            + ((current[0] + CELL) * 16 - 1) + " " + ((current[1] + CELL) * 16 - 1));
        current = null;
        index++;
        if (index % 25 == 0) {
            write(String.valueOf(index));
        }
        long now = System.currentTimeMillis();
        if (now - lastLog > 15000) {
            lastLog = now;
            UnstableSmp.LOG.info("[Pregen] {}% ({} / {} batches)", percent(), index, total);
        }
    }

    private static void finish(MinecraftServer s) {
        running = false;
        done = true;
        current = null;
        write("done");
        FfaLife.cmd(s, "save-all");
        UnstableSmp.LOG.info("[Pregen] ===== the land is generated. Now pasting the real builds. =====");
        RealBuilds.start(s);
    }

    private static void write(String v) {
        try {
            if (file != null) Files.writeString(file, v + "\n");
        } catch (Exception ignored) {
        }
    }

    /** Kicks a player who tries to join while the world is still being prepared. */
    /** Stops pre-generating now; the rest of the land generates normally as people explore. */
    static boolean skip(MinecraftServer s) {
        if (!running) return false;
        if (current != null) {
            Tickets.cmd(s, "execute in minecraft:overworld run forceload remove " + (current[0] * 16) + " " + (current[1] * 16) + " "
                + ((current[0] + CELL) * 16 - 1) + " " + ((current[1] + CELL) * 16 - 1));
        }
        running = false;
        done = true;
        current = null;
        write("done");
        UnstableSmp.LOG.info("[Pregen] skipped by an admin");
        return true;
    }

    static boolean turnAway(class_3222 p) {
        if (!locked()) return false;
        // ops always get in (to look around or fix things); joinDuringBuild lets everyone in
        boolean op = false;
        try {
            op = p.method_51469().method_8503().method_3760().method_14569(p.method_72498());
        } catch (Throwable ignored) {
        }
        if (op || SmpConfig.get().joinDuringBuild) {
            String what = running ? "generated (" + percent() + "%)" : "built (" + RealBuilds.percent() + "%)";
            FfaLife.later(p.method_51469().method_8503(), 40, () -> Txt.tell(p, "The world is still being " + what
                + ". You can look around, but bots, wars and events start only when it's done.", class_124.field_1065));
            return false;
        }
        try {
            String what = running ? "generated (" + percent() + "%)" : "built - pasting the real Unstable SMP builds (" + RealBuilds.percent() + "%)";
            p.field_13987.method_52396(Txt.text("The world is still being " + what + ".\n"
                + "Every castle, city and build is generated once before anyone plays,\nso nobody gets lag later. Try again in a few minutes.", class_124.field_1065));
        } catch (Throwable ignored) {
        }
        return true;
    }
}
