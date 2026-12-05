package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.mojang.brigadier.CommandDispatcher;
import dev.unstablesmp.build.ArenaPlan;
import dev.unstablesmp.build.LobbyPlan;
import dev.unstablesmp.build.Plan;
import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.EOFException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.GZIPInputStream;
import java.util.zip.GZIPOutputStream;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2246;
import net.minecraft.class_2259;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_2561;
import net.minecraft.class_2680;
import net.minecraft.class_2902;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.class_5321;
import net.minecraft.class_7923;
import net.minecraft.class_7924;
import net.minecraft.server.MinecraftServer;

/**
 * Places a {@link Plan} into the world a little every tick (about 20 ms per tick, so the
 * server keeps running), blends its outer ring into the terrain that is already there,
 * and writes every block it replaces to an undo file.
 *
 *  /smpadmin build arena|lobby          shows what will happen, with [BUILD HERE]
 *  /smpadmin build arena|lobby confirm  builds centred on you (you stand on its ground)
 *  /smpadmin build undo                 puts the last build's blocks back
 *  /smpadmin build cancel               stops a build halfway (undo still works)
 *  /arena, /arena gate, /lobby          warps
 */
final class Builder {
    private static final Gson GSON = new Gson();
    private static final long BUDGET_NS = 20_000_000L;

    private static Job job;
    private static final Map<String, class_2680> STATES = new HashMap<>();

    record Place(String dim, double x, double y, double z, float yaw) {}

    private static Map<String, Place> places;

    // ------------------------------------------------------------------ commands

    static com.mojang.brigadier.builder.LiteralArgumentBuilder<class_2168> adminNode() {
        var n = class_2170.method_9247("build");
        for (String what : new String[] {"arena", "lobby"}) {
            n.then(class_2170.method_9247(what).executes(c -> preview(c.getSource().method_9207(), what))
                .then(class_2170.method_9247("confirm").executes(c -> start(c.getSource().method_9207(), what))));
        }
        n.then(class_2170.method_9247("undo").executes(c -> undo(c.getSource().method_9207())));
        n.then(class_2170.method_9247("cancel").executes(c -> {
            if (job == null) {
                c.getSource().method_9213(class_2561.method_43470("Nothing is being built."));
                return 0;
            }
            job.stop("Cancelled by " + c.getSource().method_9214() + ".");
            return 1;
        }));
        return n;
    }

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("arena").executes(c -> warp(c.getSource().method_9207(), "arena"))
            .then(class_2170.method_9247("gate").executes(c -> warp(c.getSource().method_9207(), "arena_gate"))));
        d.register(class_2170.method_9247("lobby").executes(c -> warp(c.getSource().method_9207(), "lobby")));
    }

    /** Built areas (arena, lobby): {dim, x, z, radius}. */
    static java.util.List<Place> regions() {
        java.util.List<Place> l = new ArrayList<>();
        if (places != null) for (var e : places.entrySet()) if (e.getKey().startsWith("region_")) l.add(e.getValue());
        return l;
    }

    static boolean has(String place) {
        return places != null && places.containsKey(place);
    }

    static int warp(class_3222 p, String name) {
        Place pl = places == null ? null : places.get(name);
        if (pl == null) {
            Txt.tell(p, name.startsWith("arena") ? "There's no arena yet - an admin can build one with /smpadmin build arena."
                : "There's no lobby yet - an admin can build one with /smpadmin build lobby.", class_124.field_1061);
            return 0;
        }
        class_3218 w = p.method_51469().method_8503().method_3847(class_5321.method_29179(class_7924.field_41223, class_2960.method_60654(pl.dim)));
        if (w == null) {
            Txt.tell(p, "That place is in a world that isn't loaded.", class_124.field_1061);
            return 0;
        }
        String what = name.equals("lobby") ? "the lobby" : name.equals("arena") ? "the arena" : "the castle gate";
        return Essentials.go(p, () -> {
            Place now = places.get(name);
            return now == null ? null : new Essentials.Loc(now.dim, now.x, now.y, now.z, now.yaw, 0);
        }, what) ? 1 : 0;
    }

    /** A story mission is running for this player (their own or their party's) and isn't paused. */
    static boolean inMission(class_3222 p) {
        try {
            dev.unstablefarlands.story.PlayerProgress pr = dev.unstablefarlands.story.StoryManager.progress(p);
            return pr != null && pr.started && !pr.finished && !dev.unstablefarlands.story.StoryManager.paused(pr)
                && dev.unstablefarlands.story.StoryDirector.objective(pr) != null;
        } catch (Throwable t) {
            return false;
        }
    }

    // ------------------------------------------------------------------ arena fights

    /**
     * Dying on the arena floor doesn't count: no lost items, no respawn screen. The loser is
     * healed and put back at the gate, and everyone nearby hears who won.
     */
    static boolean inColosseum(class_3222 p) {
        Place a = places == null ? null : places.get("arena");
        if (a == null || !p.method_51469().method_27983().method_29177().toString().equals(a.dim)) return false;
        double dx = p.method_23317() - a.x, dz = p.method_23321() - a.z, dy = p.method_23318() - a.y;
        return dx * dx / (34.0 * 34) + dz * dz / (26.0 * 26) <= 1 && dy >= -6 && dy <= 32;
    }

    static boolean allowDeath(net.minecraft.class_1309 e, net.minecraft.class_1282 src, float amount) {
        if (!(e instanceof class_3222 p) || places == null) return true;
        Place a = places.get("arena");
        if (!inColosseum(p) || inMission(p)) return true; // story deaths are the story's business
        p.method_6033(p.method_6063());
        p.field_6017 = 0;
        p.method_20803(0);
        p.method_6012();
        p.method_7344().method_7580(20);
        Place gate = places.getOrDefault("arena_gate", a);
        p.method_48105(p.method_51469(), gate.x, gate.y, gate.z, java.util.Set.of(), gate.yaw, 0, true);
        String killer = src.method_5529() instanceof class_3222 k ? k.method_7334().name() : null;
        var msg = Txt.text("\u2694 ", class_124.field_1061).method_10852(Txt.text(p.method_7334().name(), class_124.field_1068))
            .method_10852(Txt.text(killer != null ? " was beaten by " : " was knocked out", class_124.field_1080));
        if (killer != null) msg = msg.method_10852(Txt.text(killer, class_124.field_1065));
        for (class_3222 o : p.method_51469().method_18456()) if ((o.method_5858(p) < 120 * 120 && Prefs.on(o.method_5667(), Prefs.ARENA)) || o == src.method_5529()) o.method_64398(msg);
        p.method_64398(Txt.text("You keep your items - arena fights don't count as deaths.", class_124.field_1080));
        return false;
    }

    private static int preview(class_3222 p, String what) {
        int r = what.equals("arena") ? 138 : 64;
        Txt.tell(p, "", class_124.field_1080);
        p.method_64398(Txt.text("» ", class_124.field_1065).method_10852(Txt.text("Build the " + what + " here?", class_124.field_1065).method_27692(class_124.field_1067)));
        Txt.tell(p, "It covers " + (2 * r + 1) + " x " + (2 * r + 1) + " blocks centred on you, at the height you stand on.", class_124.field_1080);
        Txt.tell(p, "Everything in that square is replaced (hills are shaped, trees cleared); the outer edge blends into the land.", class_124.field_1080);
        Txt.tell(p, "It takes a minute or two; the server keeps running. /smpadmin build undo puts the old land back (chest contents are not restored).", class_124.field_1080);
        p.method_64398(Txt.button("[BUILD HERE]", "/smpadmin build " + what + " confirm", class_124.field_1060));
        return 1;
    }

    private static int start(class_3222 p, String what) {
        if (job != null) {
            Txt.tell(p, "Already building the " + job.name + " (" + job.percent() + "%). /smpadmin build cancel to stop it.", class_124.field_1061);
            return 0;
        }
        MinecraftServer server = p.method_51469().method_8503();
        class_3218 w = p.method_51469();
        int cx = (int) Math.floor(p.method_23317()), cz = (int) Math.floor(p.method_23321());
        int base = (int) Math.floor(p.method_23318()) - 1;
        if (base - 20 < w.method_31607() || base + 70 > w.method_31600()) {
            Txt.tell(p, "Stand somewhere with more room above and below.", class_124.field_1061);
            return 0;
        }
        Txt.tell(p, "Planning the " + what + "...", class_124.field_1080);
        Thread t = new Thread(() -> {
            Plan plan;
            try {
                plan = what.equals("arena") ? new ArenaPlan() : new LobbyPlan();
            } catch (Throwable e) {
                UnstableSmp.LOG.error("Planning the {} failed", what, e);
                return;
            }
            server.execute(() -> {
                try {
                    job = new BuildJob(server, w, what, plan, cx, base, cz);
                    broadcastAdmins(server, "Building the " + what + " at " + cx + " " + base + " " + cz + " (" + plan.blocks.size() + " structure blocks).");
                } catch (Exception e) {
                    UnstableSmp.LOG.error("Could not start the {} build", what, e);
                    Txt.tell(p, "Could not start: " + e.getMessage(), class_124.field_1061);
                }
            });
        }, "usmp-plan");
        t.setDaemon(true);
        t.start();
        return 1;
    }

    /** A build waiting its turn (the beta story builds its sites one after another). */
    record Queued(MinecraftServer server, class_3218 w, String name, java.util.function.Supplier<Plan> make, int cx, int base, int cz) {}

    private static final java.util.ArrayDeque<Queued> QUEUE = new java.util.ArrayDeque<>();
    private static boolean planning;

    static void enqueue(Queued q) {
        QUEUE.add(q);
    }

    static int queued() {
        return QUEUE.size() + (planning ? 1 : 0) + (job != null ? 1 : 0);
    }

    static String status() {
        return job == null ? (planning ? "planning" : "idle") : job.name + " " + job.percent() + "%";
    }

    static Place place(String name) {
        return places == null ? null : places.get(name);
    }

    private static void startQueued() {
        Queued q = QUEUE.poll();
        if (q == null) return;
        planning = true;
        Thread t = new Thread(() -> {
            Plan plan;
            try {
                plan = q.make().get();
            } catch (Throwable e) {
                UnstableSmp.LOG.error("Planning {} failed", q.name(), e);
                q.server().execute(() -> planning = false);
                return;
            }
            q.server().execute(() -> {
                planning = false;
                try {
                    job = new BuildJob(q.server(), q.w(), q.name(), plan, q.cx(), q.base(), q.cz());
                    broadcastAdmins(q.server(), "Building " + q.name() + " at " + q.cx() + " " + q.base() + " " + q.cz() + " (" + plan.blocks.size() + " blocks). " + QUEUE.size() + " more after it.");
                } catch (Exception e) {
                    UnstableSmp.LOG.error("Could not start {}", q.name(), e);
                }
            });
        }, "usmp-plan");
        t.setDaemon(true);
        t.start();
    }

    private static int undo(class_3222 p) {
        if (job != null) {
            Txt.tell(p, "A build is running - /smpadmin build cancel first.", class_124.field_1061);
            return 0;
        }
        MinecraftServer server = p.method_51469().method_8503();
        Path dir = dir(server);
        Path last = null;
        try (var s = Files.list(dir)) {
            last = s.filter(f -> f.getFileName().toString().endsWith(".undo.gz")).max(java.util.Comparator.comparing(Path::getFileName)).orElse(null);
        } catch (Exception ignored) {
        }
        if (last == null) {
            Txt.tell(p, "There's no build to undo.", class_124.field_1061);
            return 0;
        }
        try {
            job = new Undo(server, last);
            broadcastAdmins(server, "Undoing " + last.getFileName() + "...");
        } catch (Exception e) {
            Txt.tell(p, "Undo failed: " + e.getMessage(), class_124.field_1061);
        }
        return 1;
    }

    // ------------------------------------------------------------------ ticking

    static void tick(MinecraftServer server) {
        if (places == null) loadPlaces(server);
        if (job == null && !planning && !QUEUE.isEmpty()) startQueued();
        if (job == null) return;
        try {
            boolean doneNow = job.step(System.nanoTime() + BUDGET_NS);
            if (job.ticks % 10 == 0 || doneNow) unstick(server, job.world(), job.cx(), job.cz(), job.r());
            if (doneNow) {
                Job j = job;
                job = null;
                j.finish();
            } else if (job.ticks++ % 100 == 0 && job.ticks > 1) {
                broadcastAdmins(server, job.name + ": " + job.percent() + "%");
            }
        } catch (Exception e) {
            UnstableSmp.LOG.error("Build failed", e);
            job.stop("Build stopped with an error: " + e + " - /smpadmin build undo puts the land back.");
        }
    }

    /** Server stopping: close the undo file properly so /smpadmin build undo still works after the restart. */
    static void shutdown() {
        if (job == null) return;
        UnstableSmp.LOG.warn("[Builder] the server stopped during the {} - it was left half done; /smpadmin build undo restores the land", job.name);
        job.close();
        job = null;
    }

    /** Anyone standing where blocks were just placed is lifted out instead of suffocating. */
    private static void unstick(MinecraftServer server, class_3218 w, int cx, int cz, int r) {
        if (w == null) return;
        for (class_3222 p : server.method_3760().method_14571()) {
            if (p.method_51469() != w || Math.abs(p.method_23317() - cx) > r + 1 || Math.abs(p.method_23321() - cz) > r + 1) continue;
            class_2338 feet = p.method_24515();
            if (w.method_8587(p, p.method_5829().method_1011(0.05))) continue; // not inside anything
            int top = w.method_8624(class_2902.class_2903.field_13197, feet.method_10263(), feet.method_10260());
            p.method_48105(w, p.method_23317(), top, p.method_23321(), java.util.Set.of(), p.method_36454(), p.method_36455(), true);
            p.field_6017 = 0;
        }
    }

    private static void broadcastAdmins(MinecraftServer server, String msg) {
        UnstableSmp.LOG.info("[Builder] {}", msg);
        for (class_3222 p : server.method_3760().method_14571())
            if (server.method_3760().method_14569(p.method_72498())) Txt.tell(p, "[Builder] " + msg, class_124.field_1065);
    }

    static Path dir(MinecraftServer server) {
        Path d = server.method_27050(class_5218.field_24188).resolve("unstablesmp-builds");
        try {
            Files.createDirectories(d);
        } catch (Exception ignored) {
        }
        return d;
    }

    static class_2680 state(String s) {
        return STATES.computeIfAbsent(s, k -> {
            try {
                return class_2259.method_41957(class_7923.field_41175, k, false).comp_622();
            } catch (Exception e) {
                UnstableSmp.LOG.warn("[Builder] unknown block {} - using stone", k);
                return class_2246.field_10340.method_9564();
            }
        });
    }

    // ------------------------------------------------------------------ places

    private static Path placesFile(MinecraftServer server) {
        return server.method_27050(class_5218.field_24188).resolve("unstablesmp-places.json");
    }

    private static void loadPlaces(MinecraftServer server) {
        places = new LinkedHashMap<>();
        try {
            Path f = placesFile(server);
            if (Files.exists(f)) {
                Map<String, Place> m = GSON.fromJson(Files.readString(f), new TypeToken<Map<String, Place>>() {}.getType());
                if (m != null) places.putAll(m);
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read places", e);
        }
    }

    private static void savePlace(MinecraftServer server, String name, Place p) {
        if (places == null) loadPlaces(server);
        places.put(name, p);
        try {
            Files.writeString(placesFile(server), GSON.toJson(places));
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not save places", e);
        }
    }

    private static void removePlacesNear(MinecraftServer server, String dim, int x, int z, int r) {
        if (places == null) return;
        if (places.values().removeIf(p -> p.dim.equals(dim) && Math.abs(p.x - x) <= r && Math.abs(p.z - z) <= r)) {
            try {
                Files.writeString(placesFile(server), GSON.toJson(places));
            } catch (Exception ignored) {
            }
        }
    }

    static void run(MinecraftServer server, class_3218 w, double x, double y, double z, String cmd) {
        try {
            class_2168 src = server.method_3739().method_9227(w).method_9208(new class_243(x, y, z)).method_9217();
            server.method_3734().method_44252(src, cmd);
        } catch (Exception e) {
            UnstableSmp.LOG.warn("[Builder] command failed: {}", cmd, e);
        }
    }

    // ------------------------------------------------------------------ jobs

    private static class Job {
        final MinecraftServer server;
        final class_3218 w;
        final String name;
        int ticks;
        long done, total;

        Job(MinecraftServer server, class_3218 w, String name) {
            this.server = server;
            this.w = w;
            this.name = name;
        }

        class_3218 world() {
            return w;
        }

        int cx() {
            return 0;
        }

        int cz() {
            return 0;
        }

        int r() {
            return -1;
        }

        int percent() {
            return total == 0 ? 0 : (int) Math.min(99, done * 100 / total);
        }

        boolean step(long until) throws Exception {
            return true;
        }

        void finish() throws Exception {}

        void close() {}

        void stop(String why) {
            close();
            job = null;
            broadcastAdmins(server, why);
        }
    }

    /** Builds a plan column by column, chunk by chunk. */
    private static final class BuildJob extends Job {
        final Plan plan;
        final int cx, base, cz;
        final Map<Integer, List<long[]>> byColumn = new HashMap<>(); // column -> {y, stateIndex}
        final List<String> stateNames = new ArrayList<>();
        final int[] order;
        int next;
        final DataOutputStream undo;
        final Map<class_2680, Integer> palette = new HashMap<>();
        final Path undoFile;
        final class_2338.class_2339 pos = new class_2338.class_2339();
        final java.util.BitSet touched = new java.util.BitSet(); // y offsets changed in this column (first old state wins)
        int colMin;
        final List<int[]> shapes = new ArrayList<>(); // fences, walls, panes: connect them once all neighbours are there
        final boolean[] connects;
        int shapeNext;

        BuildJob(MinecraftServer server, class_3218 w, String name, Plan plan, int cx, int base, int cz) throws Exception {
            super(server, w, name);
            this.plan = plan;
            this.cx = cx;
            this.base = base;
            this.cz = cz;
            Map<String, Integer> names = new HashMap<>();
            for (var e : plan.blocks.entrySet()) {
                long k = e.getKey();
                int x = Plan.kx(k), y = Plan.ky(k), z = Plan.kz(k);
                int si = names.computeIfAbsent(e.getValue(), s -> {
                    stateNames.add(s);
                    return stateNames.size() - 1;
                });
                byColumn.computeIfAbsent(plan.idx(x, z), i -> new ArrayList<>()).add(new long[] {y, si});
            }
            for (List<long[]> l : byColumn.values()) l.sort((a, b) -> Long.compare(a[0], b[0]));
            connects = new boolean[stateNames.size()];
            for (int k = 0; k < stateNames.size(); k++) {
                String s = stateNames.get(k);
                state(s); // cache the states
                connects[k] = s.contains("fence") && !s.contains("gate") || s.contains("_wall") && !s.contains("wall_") || s.contains("pane") || s.contains("iron_bars");
            }
            // chunk by chunk so every chunk is loaded once
            int r = plan.r, side = 2 * r + 1;
            List<Integer> cols = new ArrayList<>(side * side);
            for (int x = -r; x <= r; x++)
                for (int z = -r; z <= r; z++) cols.add(plan.idx(x, z));
            cols.sort((a, b) -> {
                int ax = a / side - r + cx, az = a % side - r + cz, bx = b / side - r + cx, bz = b % side - r + cz;
                int c = Integer.compare(ax >> 4, bx >> 4);
                if (c == 0) c = Integer.compare(az >> 4, bz >> 4);
                return c;
            });
            order = cols.stream().mapToInt(Integer::intValue).toArray();
            total = order.length;
            undoFile = dir(server).resolve(String.format("%1$tY%1$tm%1$td-%1$tH%1$tM%1$tS-%2$s.undo.gz", new java.util.Date(), name));
            undo = new DataOutputStream(new BufferedOutputStream(new GZIPOutputStream(Files.newOutputStream(undoFile)), 1 << 16));
            undo.writeUTF(w.method_27983().method_29177().toString());
            undo.writeInt(cx);
            undo.writeInt(cz);
            undo.writeInt(r);
        }

        @Override
        int cx() {
            return cx;
        }

        @Override
        int cz() {
            return cz;
        }

        @Override
        int r() {
            return plan.r;
        }

        private void put(int x, int y, int z, class_2680 s) throws Exception {
            pos.method_10103(x, y, z);
            class_2680 old = w.method_8320(pos);
            if (old == s) return;
            boolean first = !touched.get(y - colMin);
            touched.set(y - colMin);
            if (old.method_31709()) w.method_8544(pos);
            w.method_8652(pos, s, 2 | 32);
            if (!first) return;
            Integer id = palette.get(old);
            undo.writeInt(x);
            undo.writeInt(y);
            undo.writeInt(z);
            if (id == null) {
                id = palette.size();
                palette.put(old, id);
                undo.writeInt(-id - 1);
                undo.writeUTF(class_2259.method_9685(old));
            } else {
                undo.writeInt(id);
            }
        }

        @Override
        boolean step(long until) throws Exception {
            class_2680 air = class_2246.field_10124.method_9564(), water = state("minecraft:water");
            int r = plan.r, side = 2 * r + 1, minY = w.method_31607() + 1, maxY = w.method_31600() - 1;
            while (next < order.length) {
                int i = order[next++];
                done++;
                int px = i / side - r, pz = i % side - r;
                int x = px + cx, z = pz + cz;
                touched.clear();
                colMin = minY - 1;
                w.method_8497(x >> 4, z >> 4); // load (or generate) the chunk
                int worldTop = w.method_8624(class_2902.class_2903.field_13203, x, z) - 1 - base; // highest solid, no leaves
                int treeTop = w.method_8624(class_2902.class_2903.field_13197, x, z) - 1 - base;
                double t = plan.keep[i] ? 1 : Plan.smooth(0, plan.blend, plan.edge(px, pz));
                int g = (int) Math.round(worldTop + (plan.ground[i] - worldTop) * t);
                // terrain
                int from = Math.min(g - 4, worldTop);
                for (int y = from; y <= g; y++) {
                    if (base + y < minY) continue;
                    String b = y == g ? plan.top[i] : y >= g - 2 ? plan.under[i] : "minecraft:stone";
                    if (y < g - 2 && y <= worldTop - 3 && t < 1) continue; // keep the world's own rock under the blend
                    put(x, base + y, z, state(b));
                }
                int wl = plan.water[i];
                boolean wet = wl != Integer.MIN_VALUE && t > 0.99;
                int clear = t > 0.15 ? Math.max(Math.max(treeTop, worldTop), (int) Math.round(plan.clearTo * t)) : Math.max(treeTop, worldTop);
                for (int y = g + 1; y <= clear; y++) {
                    if (base + y > maxY) break;
                    if (t <= 0.15 && y > worldTop) break; // edge of the blend: leave trees and grass alone
                    put(x, base + y, z, wet && y <= wl ? water : air);
                }
                if (wet) for (int y = g + 1; y <= wl; y++) put(x, base + y, z, water);
                // structure
                List<long[]> l = byColumn.get(i);
                if (l != null) {
                    for (long[] b : l) {
                        int y = (int) b[0];
                        if (!plan.keep[i] && t < 1) y += g - plan.ground[i]; // natural things follow blended ground
                        if (base + y < minY || base + y > maxY) continue;
                        put(x, base + y, z, state(stateNames.get((int) b[1])));
                        if (connects[(int) b[1]]) shapes.add(new int[] {x, base + y, z});
                    }
                }
                if ((next & 31) == 0 && System.nanoTime() > until) return false;
            }
            while (shapeNext < shapes.size()) {
                int[] q = shapes.get(shapeNext++);
                pos.method_10103(q[0], q[1], q[2]);
                class_2680 s = w.method_8320(pos), u = net.minecraft.class_2248.method_9510(s, w, pos);
                if (u != s) w.method_8652(pos, u, 2 | 16 | 32);
                if ((shapeNext & 255) == 0 && System.nanoTime() > until) return false;
            }
            return true;
        }

        @Override
        void finish() throws Exception {
            close();
            for (Object[] c : plan.commands) {
                int x = cx + (int) c[0], y = base + (int) c[1], z = cz + (int) c[2];
                String cmd = ((String) c[3]).replace("%X", String.valueOf(x)).replace("%Y", String.valueOf(y)).replace("%Z", String.valueOf(z));
                run(server, w, x + 0.5, y, z + 0.5, cmd);
            }
            String dim = w.method_27983().method_29177().toString();
            removePlacesNear(server, dim, cx, cz, plan.r);
            savePlace(server, "region_" + name, new Place(dim, cx, base, cz, plan.r)); // for build protection
            if (plan instanceof ArenaPlan a) {
                savePlace(server, "arena", new Place(dim, cx + a.spawnArena[0] + 0.5, base + a.spawnArena[1], cz + a.spawnArena[2] + 0.5, 0));
                savePlace(server, "arena_gate", new Place(dim, cx + a.spawnGate[0] + 0.5, base + a.spawnGate[1], cz + a.spawnGate[2] + 0.5, 180));
            } else if (plan instanceof dev.unstablesmp.build.BetaSites.Site site) {
                for (var e : site.points.entrySet()) {
                    int[] q = e.getValue();
                    savePlace(server, "beta_" + site.id + "_" + e.getKey(), new Place(dim, cx + q[0] + 0.5, base + q[1], cz + q[2] + 0.5, 0));
                }
            } else if (plan instanceof LobbyPlan l) {
                savePlace(server, "lobby", new Place(dim, cx + l.spawn[0] + 0.5, base + l.spawn[1], cz + l.spawn[2] + 0.5, 180));
                if (w == server.method_30002()) run(server, w, 0, 0, 0, "setworldspawn " + (cx + l.spawn[0]) + " " + (base + l.spawn[1]) + " " + (cz + l.spawn[2]));
            }
            if (plan instanceof dev.unstablesmp.build.BetaSites.Site) {
                broadcastAdmins(server, "Beta site " + name + " is built." + (QUEUE.isEmpty() ? " All beta sites are ready - /storybeta" : ""));
                return;
            }
            broadcastAdmins(server, "The " + name + " is built! " + (name.equals("arena") ? "/arena (floor) or /arena gate" : "/lobby - it is now the world spawn")
                + ". Undo with /smpadmin build undo.");
            for (class_3222 p : server.method_3760().method_14571()) Gui.ding(p);
        }

        @Override
        void close() {
            try {
                undo.close();
            } catch (Exception ignored) {
            }
        }
    }

    /** Reads an undo file back in, newest change last, so the first recorded state wins. */
    private static final class Undo extends Job {
        final DataInputStream in;
        final Path file;
        final List<class_2680> palette = new ArrayList<>();
        final class_2338.class_2339 pos = new class_2338.class_2339();
        final int cx, cz, r;
        final String dim;

        Undo(MinecraftServer server, Path file) throws Exception {
            super(server, null, "undo");
            this.file = file;
            in = new DataInputStream(new BufferedInputStream(new GZIPInputStream(Files.newInputStream(file)), 1 << 16));
            dim = in.readUTF();
            cx = in.readInt();
            cz = in.readInt();
            r = in.readInt();
            total = Files.size(file) * 8; // rough: about 8 changes per compressed byte
        }

        @Override
        int cx() {
            return cx;
        }

        @Override
        int cz() {
            return cz;
        }

        @Override
        int r() {
            return r;
        }

        @Override
        class_3218 world() {
            return server.method_3847(class_5321.method_29179(class_7924.field_41223, class_2960.method_60654(dim)));
        }

        @Override
        boolean step(long until) throws Exception {
            class_3218 w = world();
            if (w == null) throw new IllegalStateException("world " + dim + " is not loaded");
            int n = 0;
            while (true) {
                int x, y, z, id;
                class_2680 s;
                try {
                    x = in.readInt();
                    y = in.readInt();
                    z = in.readInt();
                    id = in.readInt();
                    if (id < 0) {
                        s = state(in.readUTF());
                        palette.add(s);
                    } else {
                        s = palette.get(id);
                    }
                } catch (java.io.IOException e) {
                    // end of the file - or the end of what was saved if the server stopped mid-build
                    if (!(e instanceof EOFException)) UnstableSmp.LOG.warn("[Builder] undo file ends early ({}) - restored what it holds", e.toString());
                    return true;
                }
                pos.method_10103(x, y, z);
                if (w.method_8320(pos).method_31709()) w.method_8544(pos);
                w.method_8652(pos, s, 2 | 32);
                done++;
                if ((++n & 255) == 0 && System.nanoTime() > until) return false;
            }
        }

        @Override
        void finish() throws Exception {
            close();
            class_3218 w = world();
            if (w != null) run(server, w, cx, 0, cz, "kill @e[type=minecraft:text_display,tag=usmp_build,x=" + (cx - r) + ",y=-64,z=" + (cz - r)
                + ",dx=" + (2 * r) + ",dy=400,dz=" + (2 * r) + "]");
            removePlacesNear(server, dim, cx, cz, r);
            try {
                Files.move(file, file.resolveSibling(file.getFileName().toString().replace(".undo.gz", ".undone.gz")));
            } catch (Exception ignored) {
            }
            broadcastAdmins(server, "Undo finished - the land is back the way it was.");
        }

        @Override
        void close() {
            try {
                in.close();
            } catch (Exception ignored) {
            }
        }
    }
}
