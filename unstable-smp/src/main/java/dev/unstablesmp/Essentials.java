package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Supplier;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2186;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.class_5321;
import net.minecraft.class_7924;
import net.minecraft.server.MinecraftServer;

/**
 * The everyday commands a server needs, made safe for the story:
 *  /spawn, /sethome [name], /home [name], /delhome <name>, /homes,
 *  /tpa <player>, /tpahere <player>, /tpaccept [player], /tpdeny [player], /tpcancel,
 *  /back, /afk.
 *
 * Every teleport (these, /lobby and /arena) goes through {@link #go}: not during a running
 * story mission, not right after a PvP hit (combat tag), a short stand-still countdown that a
 * move or a hit cancels, and a cooldown. So nobody can teleport out of a fight, skip a mission
 * area or drag a friend out of the party's mission.
 */
final class Essentials {
    record Loc(String dim, double x, double y, double z, float yaw, float pitch) {}

    private record Pending(Supplier<Loc> to, String what, double x, double y, double z, float health, long at) {}

    private record Req(boolean here, long until) {}

    private static final Gson GSON = new Gson();
    private static Map<String, Map<String, Loc>> homes = new HashMap<>(); // uuid -> name -> place
    private static Path homesFile;
    private static boolean homesDirty;
    private static final Map<UUID, Pending> PENDING = new HashMap<>();
    private static final Map<UUID, Long> COOLDOWN = new HashMap<>();
    private static final Map<UUID, Long> COMBAT = new HashMap<>();
    private static final Map<UUID, Loc> BACK = new HashMap<>();
    private static final Map<UUID, Map<UUID, Req>> REQUESTS = new HashMap<>(); // target -> requester -> request
    private static final Set<UUID> AFK = new HashSet<>();
    private static final Map<UUID, double[]> LAST_POS = new HashMap<>();
    private static final Map<UUID, Long> LAST_MOVE = new HashMap<>();
    private static long ticks;

    private Essentials() {}

    // ------------------------------------------------------------------ setup

    static void start(MinecraftServer server) {
        homesFile = server.method_27050(class_5218.field_24188).resolve("unstablesmp-homes.json");
        try {
            if (Files.exists(homesFile)) {
                Map<String, Map<String, Loc>> m = GSON.fromJson(Files.readString(homesFile), new TypeToken<Map<String, Map<String, Loc>>>() {}.getType());
                if (m != null) homes = new HashMap<>(m);
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read homes: {}", e.toString());
        }
    }

    private static boolean enabled(class_3222 p) {
        if (SmpConfig.get().essentials) return true;
        Txt.tell(p, "That command is turned off on this server.", class_124.field_1061);
        return false;
    }

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("spawn").executes(c -> spawn(c.getSource().method_9207())));
        d.register(class_2170.method_9247("sethome").executes(c -> setHome(c.getSource().method_9207(), "home"))
            .then(class_2170.method_9244("name", StringArgumentType.word()).executes(c -> setHome(c.getSource().method_9207(), StringArgumentType.getString(c, "name")))));
        d.register(class_2170.method_9247("home").executes(c -> home(c.getSource().method_9207(), null))
            .then(class_2170.method_9244("name", StringArgumentType.word()).suggests((c, b) -> {
                Map<String, Loc> m = homes.get(c.getSource().method_9207().method_5667().toString());
                if (m != null) m.keySet().forEach(b::suggest);
                return b.buildFuture();
            }).executes(c -> home(c.getSource().method_9207(), StringArgumentType.getString(c, "name")))));
        d.register(class_2170.method_9247("delhome").then(class_2170.method_9244("name", StringArgumentType.word()).suggests((c, b) -> {
            Map<String, Loc> m = homes.get(c.getSource().method_9207().method_5667().toString());
            if (m != null) m.keySet().forEach(b::suggest);
            return b.buildFuture();
        }).executes(c -> delHome(c.getSource().method_9207(), StringArgumentType.getString(c, "name")))));
        d.register(class_2170.method_9247("homes").executes(c -> listHomes(c.getSource().method_9207())));
        d.register(class_2170.method_9247("tpa").then(class_2170.method_9244("player", class_2186.method_9305())
            .executes(c -> request(c.getSource().method_9207(), class_2186.method_9315(c, "player"), false))));
        d.register(class_2170.method_9247("tpahere").then(class_2170.method_9244("player", class_2186.method_9305())
            .executes(c -> request(c.getSource().method_9207(), class_2186.method_9315(c, "player"), true))));
        d.register(class_2170.method_9247("tpaccept").executes(c -> answer(c.getSource().method_9207(), null, true))
            .then(class_2170.method_9244("player", class_2186.method_9305()).executes(c -> answer(c.getSource().method_9207(), class_2186.method_9315(c, "player"), true))));
        d.register(class_2170.method_9247("tpdeny").executes(c -> answer(c.getSource().method_9207(), null, false))
            .then(class_2170.method_9244("player", class_2186.method_9305()).executes(c -> answer(c.getSource().method_9207(), class_2186.method_9315(c, "player"), false))));
        d.register(class_2170.method_9247("tpcancel").executes(c -> cancel(c.getSource().method_9207())));
        d.register(class_2170.method_9247("back").executes(c -> back(c.getSource().method_9207())));
        d.register(class_2170.method_9247("afk").executes(c -> {
            class_3222 p = c.getSource().method_9207();
            setAfk(p, !AFK.contains(p.method_5667()));
            return 1;
        }));
    }

    // ------------------------------------------------------------------ the one way to teleport

    static Loc here(class_3222 p) {
        return new Loc(p.method_51469().method_27983().method_29177().toString(), p.method_23317(), p.method_23318(), p.method_23321(), p.method_36454(), p.method_36455());
    }

    static class_3218 world(MinecraftServer server, String dim) {
        try {
            return server.method_3847(class_5321.method_29179(class_7924.field_41223, class_2960.method_60654(dim)));
        } catch (Exception e) {
            return null;
        }
    }

    /** Seconds of combat tag left, 0 = free. */
    static int combatLeft(class_3222 p) {
        Long t = COMBAT.get(p.method_5667());
        return t == null ? 0 : (int) Math.max(0, (t - System.currentTimeMillis() + 999) / 1000);
    }

    /** A player hit another player (called from the damage hook when the hit lands). */
    static void tag(class_3222 a, class_3222 b) {
        int s = SmpConfig.get().combatTagSeconds;
        if (s <= 0 || a == b) return;
        long until = System.currentTimeMillis() + s * 1000L;
        COMBAT.put(a.method_5667(), until);
        COMBAT.put(b.method_5667(), until);
        // a teleport that was counting down is cancelled
        for (class_3222 p : new class_3222[] {a, b})
            if (PENDING.remove(p.method_5667()) != null) Txt.tell(p, "Teleport cancelled - you're in a fight.", class_124.field_1061);
    }

    /** Can this player teleport right now? Tells them why not. */
    static boolean mayTeleport(class_3222 p) {
        if (Builder.inMission(p)) {
            Txt.tell(p, "Not during a story mission - finish it or pause it first (/storymenu).", class_124.field_1061);
            return false;
        }
        int c = combatLeft(p);
        if (c > 0) {
            Txt.tell(p, "You're in a fight - no teleporting for " + c + "s.", class_124.field_1061);
            return false;
        }
        Long cd = COOLDOWN.get(p.method_5667());
        if (cd != null && cd > System.currentTimeMillis()) {
            Txt.tell(p, "Wait " + ((cd - System.currentTimeMillis()) / 1000 + 1) + "s before teleporting again.", class_124.field_1061);
            return false;
        }
        if (p.method_29504() || p.method_7325()) {
            Txt.tell(p, "You can't teleport right now.", class_124.field_1061);
            return false;
        }
        return true;
    }

    /** Teleport after the stand-still countdown. The target is looked up when it happens (players move). */
    static boolean go(class_3222 p, Supplier<Loc> to, String what) {
        if (!mayTeleport(p)) return false;
        int delay = SmpConfig.get().teleportDelay;
        if (delay <= 0 || class_2170.method_71774(class_2170.field_31839).test(p.method_64396())) { // operators teleport instantly
            arrive(p, to.get(), what);
            return true;
        }
        PENDING.put(p.method_5667(), new Pending(to, what, p.method_23317(), p.method_23318(), p.method_23321(), p.method_6032(), ticks + delay * 20L));
        Txt.tell(p, "Teleporting to " + what + " in " + delay + "s - don't move.", class_124.field_1065);
        return true;
    }

    private static void arrive(class_3222 p, Loc l, String what) {
        if (l == null) {
            Txt.tell(p, "That place is gone.", class_124.field_1061);
            return;
        }
        class_3218 w = world(p.method_51469().method_8503(), l.dim);
        if (w == null) {
            Txt.tell(p, "That place is in a world that isn't loaded.", class_124.field_1061);
            return;
        }
        BACK.put(p.method_5667(), here(p));
        p.method_48105(w, l.x, l.y, l.z, java.util.Set.of(), l.yaw, l.pitch, true);
        p.field_6017 = 0;
        COOLDOWN.put(p.method_5667(), System.currentTimeMillis() + SmpConfig.get().teleportCooldown * 1000L);
        Gui.ding(p);
    }

    // ------------------------------------------------------------------ commands

    private static int spawn(class_3222 p) {
        if (!enabled(p)) return 0;
        if (Builder.has("lobby")) return Builder.warp(p, "lobby");
        MinecraftServer server = p.method_51469().method_8503();
        return go(p, () -> {
            var r = server.method_74945();
            var pos = r.comp_4915().comp_2208();
            return new Loc(r.comp_4915().comp_2207().method_29177().toString(), pos.method_10263() + 0.5, pos.method_10264(), pos.method_10260() + 0.5, r.comp_4916(), 0);
        }, "spawn") ? 1 : 0;
    }

    private static int setHome(class_3222 p, String name) {
        if (!enabled(p)) return 0;
        name = name.toLowerCase(java.util.Locale.ROOT);
        if (!name.matches("[a-z0-9_-]{1,16}")) {
            Txt.tell(p, "Home names: letters, numbers, - and _ (up to 16).", class_124.field_1061);
            return 0;
        }
        if (Builder.inMission(p)) {
            Txt.tell(p, "You can't set a home inside a story mission.", class_124.field_1061);
            return 0;
        }
        Map<String, Loc> m = homes.computeIfAbsent(p.method_5667().toString(), k -> new LinkedHashMap<>());
        int max = SmpConfig.get().maxHomes;
        if (!m.containsKey(name) && m.size() >= max) {
            Txt.tell(p, max == 0 ? "Homes are turned off on this server." : "You have " + max + " homes already - /delhome one first.", class_124.field_1061);
            return 0;
        }
        m.put(name, here(p));
        homesDirty = true;
        Txt.tell(p, "Home \"" + name + "\" set. /home " + name + " brings you back.", class_124.field_1060);
        return 1;
    }

    private static int home(class_3222 p, String name) {
        if (!enabled(p)) return 0;
        Map<String, Loc> m = homes.get(p.method_5667().toString());
        if (m == null || m.isEmpty()) {
            Txt.tell(p, "You have no home yet - /sethome sets one where you stand.", class_124.field_1061);
            return 0;
        }
        String n = name != null ? name.toLowerCase(java.util.Locale.ROOT) : m.containsKey("home") ? "home" : m.keySet().iterator().next();
        Loc l = m.get(n);
        if (l == null) {
            Txt.tell(p, "No home called \"" + n + "\". Yours: " + String.join(", ", m.keySet()), class_124.field_1061);
            return 0;
        }
        return go(p, () -> l, "home \"" + n + "\"") ? 1 : 0;
    }

    private static int delHome(class_3222 p, String name) {
        Map<String, Loc> m = homes.get(p.method_5667().toString());
        if (m == null || m.remove(name.toLowerCase(java.util.Locale.ROOT)) == null) {
            Txt.tell(p, "No home called \"" + name + "\".", class_124.field_1061);
            return 0;
        }
        homesDirty = true;
        Txt.tell(p, "Home \"" + name + "\" removed.", class_124.field_1080);
        return 1;
    }

    private static int listHomes(class_3222 p) {
        Map<String, Loc> m = homes.get(p.method_5667().toString());
        if (m == null || m.isEmpty()) {
            Txt.tell(p, "No homes yet - /sethome [name].", class_124.field_1080);
            return 0;
        }
        var line = Txt.text("Homes (" + m.size() + "/" + SmpConfig.get().maxHomes + "): ", class_124.field_1065);
        for (String n : m.keySet()) line = line.method_10852(Txt.button("[" + n + "] ", "/home " + n, class_124.field_1060));
        p.method_64398(line);
        return 1;
    }

    private static int request(class_3222 p, class_3222 t, boolean here) {
        if (!enabled(p)) return 0;
        if (t == p) {
            Txt.tell(p, "That's you.", class_124.field_1061);
            return 0;
        }
        if (!Allies.real(p.method_51469().method_8503(), t)) {
            Txt.tell(p, "You can't teleport to story characters.", class_124.field_1061);
            return 0;
        }
        if (!Prefs.on(t.method_5667(), Prefs.TPA)) {
            Txt.tell(p, t.method_7334().name() + " isn't taking teleport requests.", class_124.field_1061);
            return 0;
        }
        if (Builder.inMission(t)) {
            Txt.tell(p, t.method_7334().name() + " is in a story mission - ask to join their party instead (/parties).", class_124.field_1061);
            return 0;
        }
        if (!here && !mayTeleport(p)) return 0;
        Map<UUID, Req> in = REQUESTS.computeIfAbsent(t.method_5667(), k -> new LinkedHashMap<>());
        Req old = in.get(p.method_5667());
        if (old != null && old.until > System.currentTimeMillis()) {
            Txt.tell(p, "You already asked " + t.method_7334().name() + " - wait for an answer.", class_124.field_1080);
            return 0;
        }
        in.put(p.method_5667(), new Req(here, System.currentTimeMillis() + SmpConfig.get().tpaTimeout * 1000L));
        String n = p.method_7334().name();
        t.method_64398(Txt.text("» " + n + (here ? " asks you to teleport to them. " : " wants to teleport to you. "), class_124.field_1065)
            .method_10852(Txt.button("[ACCEPT]", "/tpaccept " + n, class_124.field_1060)).method_10852(Txt.text(" ", class_124.field_1080))
            .method_10852(Txt.button("[DENY]", "/tpdeny " + n, class_124.field_1061)));
        Txt.tell(p, "Asked " + t.method_7334().name() + ". It expires in " + SmpConfig.get().tpaTimeout + "s. /tpcancel to take it back.", class_124.field_1080);
        return 1;
    }

    private static int answer(class_3222 t, class_3222 from, boolean yes) {
        Map<UUID, Req> in = REQUESTS.get(t.method_5667());
        long now = System.currentTimeMillis();
        if (in != null) in.values().removeIf(r -> r.until < now);
        if (in == null || in.isEmpty()) {
            Txt.tell(t, "No teleport requests.", class_124.field_1080);
            return 0;
        }
        UUID who = from != null ? from.method_5667() : new ArrayList<>(in.keySet()).get(in.size() - 1);
        Req r = in.remove(who);
        class_3222 p = t.method_51469().method_8503().method_3760().method_14602(who);
        if (r == null || p == null) {
            Txt.tell(t, "That request isn't there any more.", class_124.field_1080);
            return 0;
        }
        if (!yes) {
            Txt.tell(t, "Denied.", class_124.field_1080);
            Txt.tell(p, t.method_7334().name() + " said no to your teleport request.", class_124.field_1061);
            return 1;
        }
        // whoever moves is checked now, and the destination is read when the countdown ends
        class_3222 mover = r.here ? t : p, dest = r.here ? p : t;
        UUID destId = dest.method_5667();
        MinecraftServer server = t.method_51469().method_8503();
        if (Builder.inMission(dest)) {
            Txt.tell(mover, dest.method_7334().name() + " is in a story mission now.", class_124.field_1061);
            return 0;
        }
        boolean ok = go(mover, () -> {
            class_3222 d = server.method_3760().method_14602(destId);
            return d == null || Builder.inMission(d) ? null : here(d);
        }, dest.method_7334().name());
        if (ok && mover != t) Txt.tell(t, "Accepted - " + p.method_7334().name() + " is on the way.", class_124.field_1060);
        return ok ? 1 : 0;
    }

    private static int cancel(class_3222 p) {
        int n = 0;
        for (Map<UUID, Req> in : REQUESTS.values()) if (in.remove(p.method_5667()) != null) n++;
        if (PENDING.remove(p.method_5667()) != null) n++;
        Txt.tell(p, n > 0 ? "Cancelled." : "Nothing to cancel.", class_124.field_1080);
        return n > 0 ? 1 : 0;
    }

    private static int back(class_3222 p) {
        if (!enabled(p)) return 0;
        Loc l = BACK.get(p.method_5667());
        if (l == null) {
            Txt.tell(p, "Nowhere to go back to yet.", class_124.field_1080);
            return 0;
        }
        return go(p, () -> l, "where you were") ? 1 : 0;
    }

    /** Remember where a player died, for /back - not inside story missions (the story brings you back itself). */
    static void died(class_3222 p) {
        if (!Builder.inMission(p)) BACK.put(p.method_5667(), here(p));
    }

    // ------------------------------------------------------------------ AFK

    static boolean afk(UUID id) {
        return AFK.contains(id);
    }

    private static void setAfk(class_3222 p, boolean on) {
        if (on == AFK.contains(p.method_5667())) return;
        if (on) AFK.add(p.method_5667());
        else AFK.remove(p.method_5667());
        LAST_MOVE.put(p.method_5667(), System.currentTimeMillis());
        var msg = Txt.text("* " + p.method_7334().name() + (on ? " is AFK" : " is back"), class_124.field_1080);
        for (class_3222 o : p.method_51469().method_8503().method_3760().method_14571()) o.method_64398(msg);
    }

    // ------------------------------------------------------------------ tick

    static void tick(MinecraftServer server) {
        ticks++;
        if (homesDirty && ticks % 20 == 0 && homesFile != null) {
            homesDirty = false;
            try {
                Files.writeString(homesFile, GSON.toJson(homes));
            } catch (Exception e) {
                UnstableSmp.LOG.warn("Could not save homes: {}", e.toString());
            }
        }
        // teleport countdowns: a step or a hit cancels
        for (var e : new ArrayList<>(PENDING.entrySet())) {
            class_3222 p = server.method_3760().method_14602(e.getKey());
            Pending q = e.getValue();
            if (p == null || p.method_29504()) {
                PENDING.remove(e.getKey());
                continue;
            }
            double dx = p.method_23317() - q.x, dy = p.method_23318() - q.y, dz = p.method_23321() - q.z;
            if (dx * dx + dy * dy + dz * dz > 0.6 * 0.6 || p.method_6032() < q.health - 0.01f) {
                PENDING.remove(e.getKey());
                Txt.tell(p, "Teleport cancelled - you moved or got hurt.", class_124.field_1061);
                continue;
            }
            long left = q.at - ticks;
            if (left <= 0) {
                PENDING.remove(e.getKey());
                if (Builder.inMission(p)) {
                    Txt.tell(p, "Teleport cancelled - your story mission started.", class_124.field_1061);
                    continue;
                }
                arrive(p, q.to.get(), q.what);
            } else if (left % 20 == 0) {
                p.method_7353(Txt.text("Teleporting in " + left / 20 + "s...", class_124.field_1065), true);
            }
        }
        if (ticks % 20 != 0) return;
        long now = System.currentTimeMillis();
        COMBAT.values().removeIf(t -> t < now);
        COOLDOWN.values().removeIf(t -> t < now);
        for (Map<UUID, Req> in : REQUESTS.values()) in.values().removeIf(r -> r.until < now);
        REQUESTS.values().removeIf(Map::isEmpty);
        // AFK: no movement and no turning for afkMinutes
        int mins = SmpConfig.get().afkMinutes;
        Set<UUID> online = new HashSet<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            UUID id = p.method_5667();
            online.add(id);
            double[] now3 = {p.method_23317(), p.method_23318(), p.method_23321(), p.method_36454(), p.method_36455()};
            double[] last = LAST_POS.put(id, now3);
            boolean moved = last == null || Math.abs(last[0] - now3[0]) + Math.abs(last[1] - now3[1]) + Math.abs(last[2] - now3[2]) > 0.1
                || Math.abs(last[3] - now3[3]) + Math.abs(last[4] - now3[4]) > 1;
            if (moved) {
                LAST_MOVE.put(id, now);
                if (AFK.contains(id) && last != null) setAfk(p, false);
            } else if (mins > 0 && !AFK.contains(id) && now - LAST_MOVE.getOrDefault(id, now) > mins * 60_000L) {
                setAfk(p, true);
            }
        }
        // forget players who left (AFK and countdowns; homes and /back stay)
        AFK.retainAll(online);
        LAST_POS.keySet().retainAll(online);
        LAST_MOVE.keySet().retainAll(online);
    }
}
