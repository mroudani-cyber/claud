package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.reflect.TypeToken;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import dev.unstablesmp.build.BetaSites;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1259;
import net.minecraft.class_1282;
import net.minecraft.class_1297;
import net.minecraft.class_1309;
import net.minecraft.class_1802;
import net.minecraft.class_1937;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2398;
import net.minecraft.class_243;
import net.minecraft.class_2561;
import net.minecraft.class_2960;
import net.minecraft.class_3213;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3417;
import net.minecraft.class_3419;
import net.minecraft.class_5218;
import net.minecraft.class_5250;
import net.minecraft.class_5321;
import net.minecraft.class_7924;
import net.minecraft.server.MinecraftServer;

/**
 * BETA (operators only): "The Nether War", a storyline that follows Parrot's
 * "50,000 Player Minecraft War: Nether VS Overworld" - the same events, places, people and
 * numbers, told in our own words. It runs on its own sites (built with /storybeta build) and
 * never touches the real story or the SMP map.
 *
 * /storybeta            the menu
 * /storybeta build      build the 9 sites in a row east of you (one after another)
 * /storybeta play <n>   play chapter n with everyone within 64 blocks of you
 * /storybeta next       skip to the next step   /storybeta stop   end the chapter
 */
final class Beta {
    // ================================================================= cast

    record Actor(String name, String skin, String color, float pitch) {}

    static final Map<String, Actor> CAST = new LinkedHashMap<>();

    static {
        cast("narrator", "Narrator", "", "gray", 1.0f);
        cast("parrot", "Parrot", "ParrotX2", "green", 1.2f);
        cast("saps", "King Saps", "saparata", "gold", 0.9f);
        cast("reina", "Reina", "ReinaDrop", "light_purple", 1.5f);
        cast("theo", "Theo", "TheobaldTheBird", "yellow", 1.4f);
        cast("flame", "Flame", "FlameFrags", "red", 1.1f);
        cast("skrilly", "Skrilly", "", "aqua", 1.6f);
        cast("clown", "ClownPierce", "ClownPierce", "dark_red", 0.7f);
        cast("torin", "Torin the Titan", "", "dark_gray", 0.6f);
        cast("young", "Young", "yungyx", "dark_aqua", 1.0f);
        cast("codm", "CODMaster", "The_Codmaster14", "blue", 1.3f);
        cast("lettuce", "LettuceK", "LettuceK", "dark_green", 1.0f);
        cast("billy", "ShoeBilly", "ShoeBilly_", "dark_purple", 0.8f);
        cast("prism", "Prism Marina", "", "aqua", 1.5f);
        cast("dtown", "DTown Cat", "", "gold", 1.3f);
        cast("sammy", "Pajama Sammy", "", "white", 1.6f);
        cast("ten", "Ten", "", "gray", 1.0f);
        cast("ember", "Ember Rat", "", "red", 1.2f);
        cast("mayor", "The Mayor", "", "green", 1.1f);
        cast("scout", "Scout", "", "gray", 1.2f);
    }

    private static void cast(String key, String name, String skin, String color, float pitch) {
        CAST.put(key, new Actor(name, skin, color, pitch));
    }

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();

    /** world/unstablesmp-beta-cast.json: change names and skins (Minecraft usernames) of the cast. */
    static void loadCast(MinecraftServer server) {
        Path f = server.method_27050(class_5218.field_24188).resolve("unstablesmp-beta-cast.json");
        try {
            if (Files.exists(f)) {
                Map<String, Actor> m = GSON.fromJson(Files.readString(f), new TypeToken<Map<String, Actor>>() {}.getType());
                if (m != null) m.forEach((k, v) -> {
                    if (v != null && v.name() != null) CAST.put(k, new Actor(v.name(), v.skin() == null ? "" : v.skin(), v.color() == null ? "white" : v.color(), v.pitch() <= 0 ? 1f : v.pitch()));
                });
            }
            Files.writeString(f, GSON.toJson(CAST));
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Beta cast file: {}", e.toString());
        }
    }

    static Actor actor(String key) {
        Actor a = CAST.get(key);
        return a != null ? a : new Actor(key, "", "white", 1f);
    }

    // ================================================================= steps

    /** One step of a chapter; run() is called every tick until it returns true. */
    interface Step {
        boolean run(Run r);
    }

    record Chapter(String title, String time, String blurb, List<Step> steps) {}

    // ================================================================= a running chapter

    static final class Run {
        final MinecraftServer server;
        final int chapter;
        final List<Step> steps;
        int index;
        long started = -1; // tick the current step started
        long tick;
        final Set<UUID> players = new java.util.HashSet<>();
        final Map<UUID, Essentials.Loc> back = new HashMap<>();
        String checkpoint;
        String goal; // where the story is sending everyone right now (the leash allows the way there)
        final class_3213 bar = new class_3213(class_2561.method_43473(), class_1259.class_1260.field_5782, class_1259.class_1261.field_5795);
        boolean barOn;
        // the Nether roof strikes
        int strikeEvery; // seconds, 0 = off
        long nextStrike;
        final List<long[]> pending = new ArrayList<>(); // {tick, x*100, y*100, z*100}
        boolean fog;
        final Map<UUID, String> roles = new HashMap<>();          // player -> cast key they play
        final Map<UUID, net.minecraft.class_1799[]> saved = new HashMap<>(); // their own inventory, given back at the end

        String roleOf(class_3222 p) {
            return roles.get(p.method_5667());
        }

        class_3222 playing(String who) {
            for (class_3222 p : online()) if (who.equals(roles.get(p.method_5667()))) return p;
            return null;
        }

        Run(MinecraftServer server, int chapter, List<Step> steps) {
            this.server = server;
            this.chapter = chapter;
            this.steps = steps;
        }

        List<class_3222> online() {
            List<class_3222> l = new ArrayList<>();
            for (UUID id : players) {
                class_3222 p = server.method_3760().method_14602(id);
                if (p != null) l.add(p);
            }
            return l;
        }

        long age() {
            return tick - started;
        }

        boolean first() {
            return tick == started;
        }
    }

    private static Run run;
    private static final Random RNG = new Random();

    private Beta() {}

    static boolean running() {
        return run != null;
    }

    static boolean in(class_3222 p) {
        return run != null && run.players.contains(p.method_5667());
    }

    // ================================================================= places

    static Builder.Place place(String site, String point) {
        return Builder.place("beta_" + site + "_" + point);
    }

    static class_3218 level(MinecraftServer server, Builder.Place pl) {
        return server.method_3847(class_5321.method_29179(class_7924.field_41223, class_2960.method_60654(pl.dim())));
    }

    static boolean built() {
        for (String id : BetaSites.IDS) if (place(id, "spawn") == null) return false;
        return true;
    }

    // ================================================================= commands and menu

    private static boolean op(class_3222 p) {
        return class_2170.method_71774(class_2170.field_31839).test(p.method_64396());
    }

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("storybeta").requires(class_2170.method_71774(class_2170.field_31839))
            .executes(c -> menu(c.getSource().method_9207()))
            .then(class_2170.method_9247("build").executes(c -> build(c.getSource().method_9207())))
            .then(class_2170.method_9247("play").then(class_2170.method_9244("chapter", IntegerArgumentType.integer(1, 99))
                .executes(c -> play(c.getSource().method_9207(), IntegerArgumentType.getInteger(c, "chapter")))))
            .then(class_2170.method_9247("next").executes(c -> {
                if (run != null) advance();
                return 1;
            }))
            .then(class_2170.method_9247("stop").executes(c -> {
                stop("Stopped by " + c.getSource().method_9214());
                return 1;
            }))
            .then(class_2170.method_9247("as").executes(c -> roles(c.getSource().method_9207()))
                .then(class_2170.method_9244("character", StringArgumentType.word())
                    .suggests((c, b) -> {
                        for (String k : CAST.keySet()) if (!k.equals("narrator")) b.suggest(k);
                        return b.buildFuture();
                    })
                    .executes(c -> choose(c.getSource().method_9207(), StringArgumentType.getString(c, "character")))))
            .then(class_2170.method_9247("join").executes(c -> {
                class_3222 p = c.getSource().method_9207();
                if (run != null) join(p);
                return 1;
            })));
    }

    static int menu(class_3222 p) {
        if (!op(p)) {
            Txt.tell(p, "The beta storyline is for operators.", class_124.field_1061);
            return 0;
        }
        List<Chapter> chs = BetaScript.chapters();
        Gui g = new Gui("BETA: The Nether War", 6, class_124.field_1061);
        g.set(4, Gui.glow(Gui.item(class_1802.field_8137, "The Nether War (BETA)", class_124.field_1061,
            "Parrot's 50,000 player war, chapter by chapter", "Same events, places and numbers", "Lines told in our own words", "Operators only")), null);
        int[] slots = {19, 20, 21, 22, 23, 24, 25, 31};
        boolean ready = built();
        for (int i = 0; i < chs.size() && i < slots.length; i++) {
            Chapter ch = chs.get(i);
            int n = i + 1;
            g.set(slots[i], Gui.item(ready ? class_1802.field_8407 : class_1802.field_8407, n + ". " + ch.title(), class_124.field_1065,
                "Video " + ch.time(), ch.blurb(), ready ? "Click to play (everyone within 64 blocks joins)" : "Click: the places build themselves, then it starts"),
                pl -> {
                    pl.method_7346();
                    play(pl, n);
                });
        }
        g.set(g.bottom(1), Gui.item(class_1802.field_8782, ready ? "Rebuild the sites" : "Build the sites", class_124.field_1054,
            "9 sites in a row going east from you", "about 280 blocks apart, at your height", "Takes a few minutes; the server keeps running",
            "Undo each with /smpadmin build undo"), pl -> {
                pl.method_7346();
                build(pl);
            });
        g.set(g.bottom(3), Gui.item(class_1802.field_8255, "Stop the chapter", class_124.field_1061, run == null ? "Nothing is running" : "Chapter " + run.chapter), pl -> {
            pl.method_7346();
            stop("Stopped.");
        });
        g.set(g.bottom(5), Gui.item(class_1802.field_8557, "Next step", class_124.field_1060, "Skip what's happening now"), pl -> {
            if (run != null) advance();
        });
        String mine = WANT.getOrDefault(p.method_5667(), "parrot");
        g.set(g.bottom(6), Gui.glow(Gui.item(class_1802.field_8575, "You play: " + actor(mine).name(), class_124.field_1060,
            "Click to choose who you are", "You say their lines and follow the story", "Nobody else can take the same character")), pl -> roles(pl));
        g.set(g.bottom(7), Gui.item(class_1802.field_8674, "Cast", class_124.field_1075, "Names and skins: world/unstablesmp-beta-cast.json",
            "Put each person's Minecraft username as \"skin\"", "Restart to load changes"), null);
        g.open(p);
        return 1;
    }

    static int build(class_3222 p) {
        if (Builder.queued() > 0) {
            Txt.tell(p, "Already building: " + Builder.status() + ".", class_124.field_1061);
            return 0;
        }
        class_3218 w = p.method_51469();
        int x0 = (int) Math.floor(p.method_23317()), z0 = (int) Math.floor(p.method_23321()), base = (int) Math.floor(p.method_23318()) - 1;
        if (base - 64 < w.method_31607() || base + 80 > w.method_31600()) {
            Txt.tell(p, "Stand somewhere with more room above and below (around y 64-100).", class_124.field_1061);
            return 0;
        }
        for (int i = 0; i < BetaSites.IDS.length; i++) {
            String id = BetaSites.IDS[i];
            Builder.enqueue(new Builder.Queued(w.method_8503(), w, "beta_" + id, () -> BetaSites.make(id), x0 + 140 + i * 280, base, z0));
        }
        Txt.tell(p, "Building the " + BetaSites.IDS.length + " beta sites east of you (x " + (x0 + 140) + " to " + (x0 + 140 + (BetaSites.IDS.length - 1) * 280) + "). Progress shows in chat.", class_124.field_1060);
        Txt.tell(p, "Tip: do this in your story world, not on the SMP map.", class_124.field_1080);
        return 1;
    }

    static int play(class_3222 p, int n) {
        List<Chapter> chs = BetaScript.chapters();
        if (n < 1 || n > chs.size()) {
            Txt.tell(p, "There are " + chs.size() + " chapters.", class_124.field_1061);
            return 0;
        }
        if (!built()) {
            // like the story mod: the places build themselves, then the chapter starts
            if (Builder.queued() == 0) build(p);
            waiting = p.method_5667();
            waitingChapter = n;
            Txt.tell(p, "Building the chapter's places first - chapter " + n + " starts by itself when they're done.", class_124.field_1060);
            return 1;
        }
        if (run != null) stop("A new chapter is starting.");
        loadCast(p.method_51469().method_8503());
        run = new Run(p.method_51469().method_8503(), n, chs.get(n - 1).steps());
        run.roles.put(p.method_5667(), WANT.getOrDefault(p.method_5667(), "parrot")); // the starter is Parrot unless they picked someone
        join(p);
        for (class_3222 o : p.method_51469().method_18456())
            if (o != p && o.method_5858(p) < 64 * 64 && !o.method_7325()) join(o);
        Missions.title(run.online(), Gui.title("THE NETHER WAR", class_124.field_1061), Gui.plain("Chapter " + n + ": " + chs.get(n - 1).title() + "  (BETA)", class_124.field_1065), 70);
        return 1;
    }

    /** Who each player wants to be in the next chapters (Parrot if they never chose). */
    static final Map<UUID, String> WANT = new java.util.concurrent.ConcurrentHashMap<>();

    static int roles(class_3222 p) {
        Gui g = new Gui("Choose who you play", 6, class_124.field_1060);
        int slot = 10;
        for (String k : CAST.keySet()) {
            if (k.equals("narrator") || slot > 43) continue;
            Actor a = actor(k);
            class_3222 taken = run == null ? null : run.playing(k);
            boolean mine = k.equals(WANT.getOrDefault(p.method_5667(), "parrot"));
            var it = Gui.item(class_1802.field_8575, a.name(), class_124.field_1068,
                taken != null && taken != p ? "Played by " + taken.method_7334().name() + " right now" : "Click to play " + a.name(),
                "You say their lines and go where the story goes", "(the story itself doesn't change)");
            g.set(slot, mine ? Gui.glow(it) : it, pl -> {
                pl.method_7346();
                choose(pl, k);
            });
            slot += (slot % 9 == 7) ? 3 : 1;
        }
        g.open(p);
        return 1;
    }

    static int choose(class_3222 p, String key) {
        key = key.toLowerCase();
        if (!CAST.containsKey(key) || key.equals("narrator")) {
            Txt.tell(p, "Unknown character. Try: " + String.join(", ", CAST.keySet()), class_124.field_1061);
            return 0;
        }
        for (Map.Entry<UUID, String> e : WANT.entrySet())
            if (e.getValue().equals(key) && !e.getKey().equals(p.method_5667())) {
                Txt.tell(p, actor(key).name() + " is already taken by another player.", class_124.field_1061);
                return 0;
            }
        WANT.put(p.method_5667(), key);
        Txt.tell(p, "You will play " + actor(key).name() + " (from the next chapter you start or join).", class_124.field_1060);
        if (run != null && run.players.contains(p.method_5667()) && !run.roles.containsValue(key)) {
            String old = run.roles.put(p.method_5667(), key);
            Actor a = actor(key);
            Disguise.BETA_LOOK.put(p.method_5667(), a.skin().isEmpty() ? a.name().replace(" ", "") : a.skin());
            npcGone(run, key);
            Txt.tell(p, "You are now " + a.name() + (old != null ? " (" + actor(old).name() + " is played by the story again)" : "") + ".", class_124.field_1060);
        }
        return 1;
    }

    /** Follow the story: players who go too far from where the story is get brought back. */
    static void leash(Run r) {
        if (r.checkpoint == null) return;
        String[] s = r.checkpoint.split("\\|");
        Builder.Place pl = place(s[0], s[1]);
        class_3218 w = pl == null ? null : level(r.server, pl);
        if (w == null) return;
        Builder.Place goal = r.goal == null ? null : place(r.goal.split("\\|")[0], r.goal.split("\\|")[1]);
        if (goal != null && !goal.dim().equals(pl.dim())) return; // going through a portal: let them
        for (class_3222 p : r.online()) {
            if (p.method_7325() || p.method_68878()) continue; // spectators / creative staff can look around
            boolean away = p.method_51469() != w;
            if (!away) away = far(p.method_23317(), p.method_23321(), pl, goal);
            if (away) {
                p.method_48105(w, pl.x(), pl.y(), pl.z(), Set.of(), p.method_36454(), 0, true);
                unstick(w, p);
                p.method_7353(Txt.text("Stay with the story! (" + actor(r.roleOf(p) == null ? "narrator" : r.roleOf(p)).name() + " wouldn't wander off now)", class_124.field_1065), true);
            }
        }
    }

    /** Further than 110 blocks from the checkpoint, and from the way to the current goal? */
    static boolean far(double x, double z, Builder.Place from, Builder.Place to) {
        double ax = from.x(), az = from.z(), bx = to == null ? ax : to.x(), bz = to == null ? az : to.z();
        double vx = bx - ax, vz = bz - az, len = vx * vx + vz * vz;
        double t = len == 0 ? 0 : Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / len));
        double cx = ax + t * vx - x, cz = az + t * vz - z;
        return cx * cx + cz * cz > 110 * 110;
    }

    /** Squad roles for the other players, in this order (Parrot is whoever started the chapter). */
    static final String[] SQUAD = {"reina", "flame", "skrilly", "lettuce", "theo", "saps", "codm", "billy"};

    static void join(class_3222 p) {
        if (run == null || !run.players.add(p.method_5667())) return;
        run.back.put(p.method_5667(), Essentials.here(p));
        String want = WANT.get(p.method_5667());
        if (!run.roles.containsKey(p.method_5667()) && want != null && !run.roles.containsValue(want)) run.roles.put(p.method_5667(), want);
        if (!run.roles.containsKey(p.method_5667()))
            for (String k : SQUAD)
                if (!run.roles.containsValue(k)) {
                    run.roles.put(p.method_5667(), k);
                    break;
                }
        String role = run.roles.get(p.method_5667());
        // keep their own things safe: the chapter gives its own gear
        var inv = p.method_31548();
        net.minecraft.class_1799[] keep = new net.minecraft.class_1799[inv.method_5439()];
        for (int i = 0; i < keep.length; i++) keep[i] = inv.method_5438(i).method_7972();
        run.saved.putIfAbsent(p.method_5667(), keep);
        if (role != null) {
            Actor a = actor(role);
            Disguise.BETA_LOOK.put(p.method_5667(), a.skin().isEmpty() ? a.name().replace(" ", "") : a.skin());
            npcGone(run, role);
        }
        p.method_5780("usmp_beta_p");
        if (run.barOn) run.bar.method_14088(p);
        Missions.title(List.of(p), Gui.title(role == null ? "BETA" : "YOU ARE " + actor(role).name().toUpperCase(), class_124.field_1060),
            Gui.plain("Your own items come back when the chapter ends", class_124.field_1080), 60);
        Txt.tell(p, "You play " + (role == null ? "yourself" : actor(role).name()) + ". You can't really die here: you go back to the last checkpoint.", class_124.field_1080);
    }

    /** The chapter's gear (replaces the inventory; the player's own comes back at the end). */
    static void loadout(Run r, String... extra) {
        for (class_3222 p : r.online()) {
            var inv = p.method_31548();
            inv.method_5448();
            String[] base = {Kits.SWORD, "minecraft:shield", Kits.GAPPLES, "minecraft:cooked_beef 32", "minecraft:cobblestone 64", Kits.PEARLS, "minecraft:totem_of_undying"};
            int slot = 0;
            for (String s : base) {
                net.minecraft.class_1799 st = Kits.item(r.server, s);
                if (st != null) inv.method_5447(slot++, st);
            }
            for (String s : extra) {
                net.minecraft.class_1799 st = Kits.item(r.server, s);
                if (st != null && slot < 36) inv.method_5447(slot++, st);
            }
            inv.method_5447(39, Kits.item(r.server, Kits.HELMET));
            inv.method_5447(38, Kits.item(r.server, Kits.CHEST));
            inv.method_5447(37, Kits.item(r.server, Kits.LEGS));
            inv.method_5447(36, Kits.item(r.server, Kits.BOOTS));
            p.field_7512.method_7623();
        }
    }

    static void stop(String why) {
        Run r = run;
        if (r == null) return;
        run = null;
        r.bar.method_14094();
        for (class_3222 p : r.online()) {
            p.method_5738("usmp_beta_p");
            Disguise.BETA_LOOK.remove(p.method_5667());
            net.minecraft.class_1799[] keep = r.saved.remove(p.method_5667());
            if (keep != null) restore(p, keep);
            if (r.fog) cmd(r, "effect clear " + p.method_7334().name() + " minecraft:darkness");
            Essentials.Loc l = r.back.get(p.method_5667());
            if (l != null) {
                class_3218 w = level(r.server, new Builder.Place(l.dim(), l.x(), l.y(), l.z(), 0));
                if (w != null) p.method_48105(w, l.x(), l.y(), l.z(), Set.of(), l.yaw(), l.pitch(), true);
            }
            Txt.tell(p, why, class_124.field_1080);
        }
        PENDING.putAll(r.saved); // whoever is offline gets theirs back on return
        for (UUID id : r.saved.keySet()) Disguise.BETA_LOOK.remove(id);
        cleanup(r.server);
    }

    /** Remove the NPCs and the soldiers of the beta (not the statues of the builds). */
    static void cleanup(MinecraftServer server) {
        for (class_3218 w : server.method_3738())
            for (class_1297 e : w.method_27909())
                if (e.method_5752().contains("usmp_beta_temp")) e.method_31472();
    }

    // ================================================================= ticking

    /** Items of players who were offline when a chapter ended: given back when they are next seen. */
    static final Map<UUID, net.minecraft.class_1799[]> PENDING = new java.util.concurrent.ConcurrentHashMap<>();

    static void restore(class_3222 p, net.minecraft.class_1799[] keep) {
        var inv = p.method_31548();
        inv.method_5448();
        for (int i = 0; i < keep.length && i < inv.method_5439(); i++) inv.method_5447(i, keep[i]);
        p.field_7512.method_7623();
    }

    static UUID waiting;
    static int waitingChapter;

    static void tick(MinecraftServer server) {
        if (waiting != null && server.method_3780() % 40 == 0 && Builder.queued() == 0 && built()) {
            class_3222 p = server.method_3760().method_14602(waiting);
            int n = waitingChapter;
            waiting = null;
            if (p != null) play(p, n);
        }
        if (!PENDING.isEmpty() && server.method_3780() % 20 == 0)
            for (class_3222 p : server.method_3760().method_14571()) {
                net.minecraft.class_1799[] keep = PENDING.remove(p.method_5667());
                if (keep != null) {
                    restore(p, keep);
                    p.method_5738("usmp_beta_p");
                    Disguise.BETA_LOOK.remove(p.method_5667());
                    Txt.tell(p, "Your own items are back (the beta chapter ended while you were away).", class_124.field_1080);
                }
            }
        Run r = run;
        if (r == null) return;
        r.tick++;
        if (r.online().isEmpty() && r.tick > 100) {
            stop("Nobody is left in the chapter.");
            return;
        }
        if (r.tick % 40 == 0) leash(r);
        if (r.strikeEvery > 0) strikes(r);
        if (r.fog && r.tick % 40 == 0) for (class_3222 p : r.online()) p.method_6092(new net.minecraft.class_1293(net.minecraft.class_1294.field_38092, 100, 0, true, false));
        if (r.index >= r.steps.size()) {
            for (class_3222 p : r.online()) Gui.ding(p);
            int next = r.chapter + 1;
            boolean more = next <= BetaScript.chapters().size();
            for (class_3222 p : r.online()) {
                Txt.tell(p, "", class_124.field_1080);
                p.method_64398(Txt.text("Chapter " + r.chapter + " complete. ", class_124.field_1060)
                    .method_10852(more ? Txt.button("[NEXT CHAPTER]", "/storybeta play " + next, class_124.field_1065) : Txt.text("That's the end of the video - to be continued.", class_124.field_1065)));
            }
            stop("Back to where you were.");
            return;
        }
        if (r.started < 0) r.started = r.tick;
        boolean done;
        try {
            done = r.steps.get(r.index).run(r);
        } catch (Throwable t) {
            UnstableSmp.LOG.error("Beta step {} of chapter {} failed", r.index, r.chapter, t);
            done = true;
        }
        if (done && run == r) advance();
    }

    static void advance() {
        Run r = run;
        if (r == null) return;
        r.index++;
        r.started = -1;
        if (r.barOn) {
            r.bar.method_14094();
            r.barOn = false;
        }
    }

    // ================================================================= what steps can do

    static void cmd(Run r, String c) {
        class_3218 w = r.server.method_30002();
        Builder.run(r.server, w, 0, 0, 0, c);
    }

    static void cmdAt(Run r, String site, String point, String c) {
        Builder.Place pl = place(site, point);
        if (pl == null) return;
        class_3218 w = level(r.server, pl);
        if (w != null) Builder.run(r.server, w, pl.x(), pl.y(), pl.z(), c);
    }

    static void teleport(Run r, String site, String point) {
        Builder.Place pl = place(site, point);
        if (pl == null) return;
        class_3218 w = level(r.server, pl);
        if (w == null) return;
        int k = 0;
        for (class_3222 p : r.online()) {
            double dx = (k % 3 - 1) * 1.5, dz = (k / 3) * 1.5;
            p.method_48105(w, pl.x() + dx, pl.y(), pl.z() + dz, Set.of(), p.method_36454(), 0, true);
            unstick(w, p);
            k++;
        }
        r.checkpoint = site + "|" + point;
        r.goal = null;
    }

    /** Step up out of blocks (sites blend into the land, so a point can end up under the ground). */
    static void unstick(class_3218 w, class_3222 p) {
        for (int i = 0; i < 64 && !w.method_8587(p, p.method_5829().method_1011(0.05)); i++)
            p.method_48105(w, p.method_23317(), p.method_23318() + 1, p.method_23321(), Set.of(), p.method_36454(), p.method_36455(), true);
    }

    static void say(Run r, String who, String text) {
        Actor a = actor(who);
        class_124 c = class_124.method_533(a.color());
        if (c == null) c = class_124.field_1068;
        class_3222 speaker = who.equals("narrator") ? null : r.playing(who);
        class_5250 line = who.equals("narrator") ? Txt.text(text, class_124.field_1080).method_27692(class_124.field_1056)
            : Txt.text("[" + a.name() + (speaker != null ? " - " + speaker.method_7334().name() : "") + "] ", c).method_10852(Txt.text(text, class_124.field_1068));
        for (class_3222 p : r.online()) {
            p.method_64398(p == speaker ? Txt.text("» ", class_124.field_1060).method_10852(line) : line);
            p.method_7353(who.equals("narrator") ? Txt.text(text, class_124.field_1080) : Txt.text(a.name() + ": ", c).method_10852(Txt.text(text, class_124.field_1068)), true);
        }
    }

    /** A short "voice" (blips at the character's pitch - not their real voice). */
    static void blip(Run r, String who) {
        Actor a = actor(who);
        if (who.equals("narrator")) return;
        float pitch = a.pitch() * (0.9f + RNG.nextFloat() * 0.2f);
        for (class_3222 p : r.online())
            if (Prefs.on(p.method_5667(), Prefs.SOUNDS))
                p.method_51469().method_43128(null, p.method_23317(), p.method_23318(), p.method_23321(), (net.minecraft.class_3414) class_3417.field_18311.comp_349(), class_3419.field_15246, 0.35f, pitch);
    }

    static void npc(Run r, String id, String who, String site, String point, int dx, int dy, int dz, float yaw) {
        if (r.playing(who) != null) return; // a player is this character
        Builder.Place pl = place(site, point);
        if (pl == null) return;
        Actor a = actor(who);
        String profile = a.skin().isEmpty() ? "" : "profile:{name:\"" + a.skin() + "\"},";
        cmdAt(r, site, point, "summon minecraft:mannequin ~" + dx + " ~" + dy + " ~" + dz + " {" + profile + "immovable:1b,Rotation:[" + yaw + "f,0f],"
            + "Tags:[\"usmp_beta\",\"usmp_beta_temp\",\"usmp_npc_" + id + "\"],CustomName:{text:\"" + a.name() + "\",color:\"" + a.color() + "\"},CustomNameVisible:1b,"
            + "description:{text:\"\"}}");
    }

    static void npcGone(Run r, String id) {
        cmd(r, "kill @e[tag=usmp_npc_" + id + "]");
    }

    /** Soldiers of the Nether. kind: soldier, prisoner, elite:<name>, scout */
    static void wave(Run r, String site, String point, int count, String kind, int spread) {
        for (int i = 0; i < count; i++) {
            int dx = RNG.nextInt(spread * 2 + 1) - spread, dz = RNG.nextInt(spread * 2 + 1) - spread;
            String nbt;
            if (kind.startsWith("elite:") && r.playing(kind.substring(6)) != null) return; // a player is this one
            if (kind.startsWith("elite:")) {
                Actor a = actor(kind.substring(6));
                nbt = "minecraft:husk ~" + dx + " ~ ~" + dz + " {CustomName:{text:\"" + a.name() + "\",color:\"" + a.color() + "\"},CustomNameVisible:1b,PersistenceRequired:1b,"
                    + "attributes:[{id:\"minecraft:max_health\",base:100d},{id:\"minecraft:attack_damage\",base:9d}],Health:100f,"
                    + "equipment:{mainhand:{id:\"minecraft:mace\",count:1},head:{id:\"minecraft:netherite_helmet\",count:1},chest:{id:\"minecraft:netherite_chestplate\",count:1},"
                    + "legs:{id:\"minecraft:netherite_leggings\",count:1},feet:{id:\"minecraft:netherite_boots\",count:1}},drop_chances:{mainhand:0f,head:0f,chest:0f,legs:0f,feet:0f},"
                    + "Tags:[\"usmp_beta\",\"usmp_beta_temp\",\"usmp_wave\"]}";
            } else if (kind.equals("rider")) {
                nbt = "minecraft:skeleton_horse ~" + dx + " ~ ~" + dz + " {Tame:1b,PersistenceRequired:1b,Tags:[\"usmp_beta\",\"usmp_beta_temp\"],"
                    + "equipment:{saddle:{id:\"minecraft:saddle\",count:1}},Passengers:[{id:\"minecraft:zombie\",CustomName:{text:\"Horse Legion\",color:\"red\"},"
                    + "PersistenceRequired:1b,equipment:{mainhand:{id:\"minecraft:iron_sword\",count:1},head:{id:\"minecraft:golden_helmet\",count:1}},"
                    + "drop_chances:{mainhand:0f,head:0f},Tags:[\"usmp_beta\",\"usmp_beta_temp\",\"usmp_wave\"]}]}";
            } else if (kind.equals("prisoner")) {
                nbt = "minecraft:zombie ~" + dx + " ~ ~" + dz + " {CustomName:{text:\"Prisoner (bound armor)\",color:\"gray\"},PersistenceRequired:1b,CanPickUpLoot:0b,"
                    + "equipment:{head:{id:\"minecraft:iron_helmet\",count:1,components:{\"minecraft:enchantments\":{\"minecraft:binding_curse\":1}}},chest:{id:\"minecraft:iron_chestplate\",count:1}},"
                    + "drop_chances:{head:0f,chest:0f},Tags:[\"usmp_beta\",\"usmp_beta_temp\",\"usmp_wave\"]}";
            } else {
                nbt = "minecraft:piglin_brute ~" + dx + " ~ ~" + dz + " {CustomName:{text:\"" + (kind.equals("scout") ? "Clown Scout" : "Clown Soldier") + "\",color:\"red\"},"
                    + (kind.equals("crowd") ? "NoAI:1b,Invulnerable:1b,Rotation:[180f,0f]," : "")
                    + "IsImmuneToZombification:1b,PersistenceRequired:1b,equipment:{mainhand:{id:\"minecraft:golden_axe\",count:1},chest:{id:\"minecraft:leather_chestplate\",count:1,"
                    + "components:{\"minecraft:dyed_color\":11546150}}},drop_chances:{mainhand:0f,chest:0f},Tags:[\"usmp_beta\",\"usmp_beta_temp\",\"usmp_wave\"" + (kind.equals("crowd") ? ",\"usmp_crowd\"" : "") + "]}";
            }
            cmdAt(r, site, point, "summon " + nbt);
        }
    }

    static int waveLeft(Run r) {
        int n = 0;
        for (class_3218 w : r.server.method_3738())
            for (class_1297 e : w.method_27909()) if (e.method_5752().contains("usmp_wave") && e.method_5805() && !e.method_5752().contains("usmp_crowd")) n++;
        return n;
    }

    static void showBar(Run r, String text, float progress) {
        if (!r.barOn) {
            r.barOn = true;
            for (class_3222 p : r.online()) r.bar.method_14088(p);
        }
        r.bar.method_5413(Txt.text(text, class_124.field_1065));
        r.bar.method_5408(Math.max(0, Math.min(1, progress)));
    }

    // the Nether roof: a wither sound, then TNT out of nowhere above someone (no block damage)
    private static void strikes(Run r) {
        if (r.tick >= r.nextStrike) {
            r.nextStrike = r.tick + r.strikeEvery * 20L;
            List<class_3222> on = r.online();
            if (!on.isEmpty()) {
                class_3222 t = on.get(RNG.nextInt(on.size()));
                for (class_3222 p : on)
                    p.method_51469().method_43128(null, p.method_23317(), p.method_23318(), p.method_23321(), class_3417.field_14792, class_3419.field_15251, 0.8f, 1f);
                // TNT flies at 851.49 blocks a second: the farther the machine, the longer the wait
                Builder.Place m = place("netherroof", "machine");
                double dist = m == null ? 300 : Math.sqrt(Math.pow(t.method_23317() - m.x(), 2) + Math.pow(t.method_23321() - m.z(), 2)) * 40;
                long delay = 40 + Math.round(dist / 851.49 * 20);
                for (int i = 0; i < 6; i++)
                    r.pending.add(new long[] {r.tick + delay + i * 3, Math.round((t.method_23317() + RNG.nextGaussian() * 3) * 100), Math.round((t.method_23318() + 6) * 100),
                        Math.round((t.method_23321() + RNG.nextGaussian() * 3) * 100)});
            }
        }
        for (var it = r.pending.iterator(); it.hasNext(); ) {
            long[] q = it.next();
            if (r.tick < q[0]) continue;
            it.remove();
            List<class_3222> on = r.online();
            if (on.isEmpty()) continue;
            class_3218 w = on.get(0).method_51469();
            double x = q[1] / 100.0, y = q[2] / 100.0, z = q[3] / 100.0;
            w.method_65096(class_2398.field_11236, x, y, z, 3, 0.5, 0.5, 0.5, 0);
            Builder.run(r.server, w, x, y, z, "summon minecraft:tnt ~ ~ ~ {fuse:12,Tags:[\"usmp_beta\",\"usmp_beta_temp\"]}");
        }
    }

    // ================================================================= deaths

    /** Nobody really dies in the beta: back to the last checkpoint, healed. */
    static boolean allowDeath(class_1309 e, class_1282 src, float amount) {
        if (run == null || !(e instanceof class_3222 p) || !run.players.contains(p.method_5667())) return true;
        p.method_6033(p.method_6063());
        p.method_6012();
        p.method_20803(0);
        p.method_7344().method_7580(20);
        String cp = run.checkpoint;
        if (cp != null) {
            String[] s = cp.split("\\|");
            Builder.Place pl = place(s[0], s[1]);
            class_3218 w = pl == null ? null : level(run.server, pl);
            if (w != null) {
                p.method_48105(w, pl.x(), pl.y(), pl.z(), Set.of(), p.method_36454(), 0, true);
                unstick(w, p);
            }
        }
        Missions.title(List.of(p), Gui.title("KNOCKED OUT", class_124.field_1061), Gui.plain("Back to the checkpoint (beta deaths don't count)", class_124.field_1080), 40);
        return false;
    }
}
