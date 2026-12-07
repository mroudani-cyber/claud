package dev.unstablesmp;

import dev.unstablekingdoms.world.Site;
import dev.unstablekingdoms.world.SiteState;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.class_1268;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * What a bot is doing with its life, over minutes instead of seconds: going mining, building itself a
 * base, travelling to a city, joining a kingdom, serving its king, guarding a spot it was told to.
 * The habits in Acts still play out on top (looking around, talking, reacting); a plan just decides
 * where the bot is and what work it does there. Kings can hand out plans by voice or chat.
 */
final class Plans {
    static final String NONE = "";
    private static final String[][] KINGDOM_SITE = {
        {"Cindercrest", "CINDERCREST"}, {"Nutopia Alliance", "CAPITAL"}, {"LAW", "LAW_HQ"}, {"NULL", "SPOKES_FORTRESS"},
        {"Kingdom of the Caves", "ARACHNID"}, {"Pirates", "SMUGGLERS_PASS"}, {"The Mist", "NORTHERN_COUNCIL"}, {"Windgrove", "HIGHWATER"},
        {"Monarchs", "STEAMPUNK"}, {"Canary", "MERCHANT"}, {"Far Lands", "CAPITAL"}, {"Nether Kingdom", "CAPITAL"}
    };
    private static final String[] JOINABLE = {"Cindercrest", "Nutopia Alliance", "LAW", "NULL", "Kingdom of the Caves", "Pirates"};

    private Plans() {
    }

    // ---------------------------------------------------------------- choosing a plan

    static void tick(MinecraftServer s, class_3222 me, Mind.M m) {
        Mind.Ctx c = m.ctx;
        if (c == null || c.duty) return;
        long t = Mind.ticks;
        if (m.plan == null) m.plan = NONE;
        if (!m.plan.isEmpty() && t > m.planUntil && !m.plan.equals("guard")) end(m, "done");
        if (m.plan.isEmpty()) {
            if (t < m.planNext) return;
            m.planNext = t + 20L * (120 + FfaLife.R.nextInt(240));
            choose(s, me, m);
            return;
        }
        if (m.cur != null && m.cur.prio >= 5) return; // reacting to something first
        work(s, me, m);
    }

    private static void choose(MinecraftServer s, class_3222 me, Mind.M m) {
        double r = FfaLife.R.nextDouble();
        class_3222 king = king(s, m.name);
        if (king != null && m.loyal > 0.4 && r < 0.5 + m.loyal * 0.3) {
            set(m, "serve", king.method_7334().name(), null, 20 * 60 * 6);
            return;
        }
        String side = Mind.side(m.name);
        if (side.isEmpty() && m.joined.isEmpty() && r < 0.35) {
            String k = JOINABLE[FfaLife.R.nextInt(JOINABLE.length)];
            class_243 to = siteOf(k);
            if (to != null) {
                m.joined = k;
                FfaLife.TITLES.put(m.name, k + " recruit");
                m.remember("decided to join " + k);
                m.goal = "join " + k;
                set(m, "travel", k, to, 20 * 60 * 15);
                return;
            }
        }
        double mine = 0.2 + m.greed * 0.5 - m.lazy * 0.2;
        double build = m.hasBase || bases() >= SmpConfig.get().botBasesMax ? 0 : 0.15 + (1 - m.lazy) * 0.3;
        double travel = 0.08 + m.curious * 0.35;
        double home = 0.15 + m.lazy * 0.4;
        double sum = mine + build + travel + home;
        double x = FfaLife.R.nextDouble() * sum;
        if ((x -= mine) < 0) {
            class_243 spot = near(me, 18, 40);
            if (spot != null) set(m, "mine", null, spot, 20 * (90 + FfaLife.R.nextInt(150)));
        } else if ((x -= build) < 0) {
            class_243 spot = buildSpot(me);
            if (spot != null) set(m, "build", null, spot, 20 * 60 * 4);
        } else if ((x -= travel) < 0) {
            String k = side.isEmpty() ? JOINABLE[FfaLife.R.nextInt(JOINABLE.length)] : side;
            class_243 to = FfaLife.R.nextBoolean() ? siteOf(k) : null;
            if (to == null) to = near(me, 60, 140);
            if (to != null) set(m, "travel", k, to, 20 * 60 * 10);
        } else if (m.hasBase) {
            set(m, "home", null, new class_243(m.baseX + 2.5, m.baseY, m.baseZ + 2.5), 20 * 60 * 3);
        }
    }

    static void set(Mind.M m, String plan, String who, class_243 spot, int ticks) {
        m.plan = plan;
        m.planWho = who == null ? "" : who;
        if (spot != null) {
            m.planX = spot.field_1352;
            m.planY = spot.field_1351;
            m.planZ = spot.field_1350;
        }
        m.planUntil = Mind.ticks + ticks;
        m.planStep = 0;
        if (!plan.equals("serve") && !plan.equals("guard")) m.goal = switch (plan) {
            case "mine" -> "go mining";
            case "build" -> "build myself a base";
            case "travel" -> "travel to " + (m.planWho.isEmpty() ? "somewhere new" : m.planWho);
            case "home" -> "rest at home";
            default -> m.goal;
        };
        if (plan.equals("serve")) m.goal = "serve " + who;
    }

    static void end(Mind.M m, String why) {
        if (m.plan != null && !m.plan.isEmpty() && "done".equals(why) && m.plan.equals("mine")) m.remember("went mining");
        m.plan = NONE;
        m.planWho = "";
        m.planStep = 0;
    }

    // ---------------------------------------------------------------- doing it

    private static void work(MinecraftServer s, class_3222 me, Mind.M m) {
        class_243 spot = new class_243(m.planX, m.planY, m.planZ);
        double d = Math.sqrt(me.method_5707(spot));
        switch (m.plan) {
            case "serve" -> {
                class_3222 k = s.method_3760().method_14566(m.planWho);
                if (k == null || k.method_51469() != me.method_51469()) {
                    end(m, "king gone");
                    return;
                }
                m.target = m.planWho;
                if (m.cur == null && k.method_5858(me) > 7 * 7) Mind.force(m, "plan_serve", 4);
            }
            case "guard" -> {
                m.home = spot;
                if (m.cur == null && d > 4) Mind.force(m, "plan_go", 4);
                else if (m.cur == null) Mind.force(m, "plan_guard", 3);
            }
            case "mine", "home" -> {
                m.home = spot;
                if (m.cur == null && d > 6) Mind.force(m, "plan_go", 4);
                else if (m.cur == null && m.plan.equals("mine")) Mind.force(m, "plan_mine", 3);
            }
            case "travel" -> {
                if (d < 12) {
                    m.home = spot;
                    m.remember("arrived at " + (m.planWho.isEmpty() ? "a new place" : m.planWho));
                    if (!m.joined.isEmpty() && m.joined.equals(m.planWho)) m.remember("joined " + m.joined);
                    end(m, "arrived");
                    return;
                }
                if (m.cur == null) {
                    // walk in legs of ~40 blocks towards the destination
                    class_243 here = me.method_73189();
                    class_243 dir = spot.method_1020(here);
                    double l = dir.method_1033();
                    class_243 leg = l < 40 ? spot : here.method_1019(dir.method_1021(40 / l));
                    class_243 g = FfaLife.ground(me.method_51469(), leg.field_1352, leg.field_1350);
                    m.home = g == null ? leg : g;
                    Mind.force(m, "plan_travel", 4);
                }
            }
            case "build" -> build(s, me, m, spot);
            default -> end(m, "unknown");
        }
    }

    /** Bots that walk far away from every player finish their trip "off-screen". */
    static void offscreen(MinecraftServer s) {
        for (Mind.M m : Mind.MINDS.values()) {
            if (!"travel".equals(m.plan) || m.ctx != null) continue;
            class_3222 b = s.method_3760().method_14566(m.name);
            if (b == null || !b.method_5805()) continue;
            boolean watched = false;
            for (class_3222 p : s.method_3760().method_14571()) {
                if (p != b && !Bots.isBot(s, p.method_7334().name()) && p.method_51469() == b.method_51469() && p.method_5858(b) < 128 * 128) watched = true;
            }
            if (watched) continue;
            class_243 g = FfaLife.ground(b.method_51469(), m.planX, m.planZ);
            if (g == null) continue;
            FfaLife.cmd(s, String.format(Locale.ROOT, "tp %s %.1f %.1f %.1f", m.name, g.field_1352, g.field_1351, g.field_1350));
            m.home = g;
            m.remember("travelled to " + (m.planWho.isEmpty() ? "a new place" : m.planWho));
            end(m, "arrived");
        }
    }

    // ---------------------------------------------------------------- a real starter base

    /** A 5x5 wooden starter house, placed one block at a time like a player would. */
    private static final List<String[]> HOUSE = new ArrayList<>();

    static {
        String wall = "minecraft:oak_planks";
        String log = "minecraft:oak_log";
        for (int y = 0; y < 3; y++) {
            for (int x = 0; x < 5; x++) {
                for (int z = 0; z < 5; z++) {
                    boolean edge = x == 0 || x == 4 || z == 0 || z == 4;
                    if (!edge) continue;
                    boolean corner = (x == 0 || x == 4) && (z == 0 || z == 4);
                    String b = corner ? log : wall;
                    if (z == 0 && x == 2 && y < 2) b = y == 0 ? "minecraft:oak_door[half=lower,facing=south]" : "minecraft:oak_door[half=upper,facing=south]";
                    if (y == 1 && !corner && (x == 0 || x == 4) && z == 2) b = "minecraft:glass_pane";
                    if (y == 1 && !corner && z == 4 && x == 2) b = "minecraft:glass_pane";
                    HOUSE.add(new String[]{"" + x, "" + y, "" + z, b});
                }
            }
        }
        for (int x = 0; x < 5; x++) {
            for (int z = 0; z < 5; z++) HOUSE.add(new String[]{"" + x, "3", "" + z, "minecraft:oak_slab"});
        }
        HOUSE.add(new String[]{"1", "0", "3", "minecraft:crafting_table"});
        HOUSE.add(new String[]{"3", "0", "3", "minecraft:chest[facing=north]"});
        HOUSE.add(new String[]{"2", "2", "3", "minecraft:wall_torch[facing=north]"});
        HOUSE.add(new String[]{"1", "0", "1", "minecraft:red_bed[part=foot,facing=north]"});
    }

    private static void build(MinecraftServer s, class_3222 me, Mind.M m, class_243 spot) {
        int bx = (int) Math.floor(spot.field_1352), by = (int) Math.floor(spot.field_1351), bz = (int) Math.floor(spot.field_1350);
        if (m.planStep == 0) {
            if (!flat(me.method_51469(), bx, by, bz)) {
                end(m, "bad spot");
                return;
            }
            m.baseX = bx;
            m.baseY = by;
            m.baseZ = bz;
            m.hasBase = true;
            m.planStep = 1;
        }
        m.home = new class_243(bx + 2.5, by, bz - 1.5);
        if (me.method_5707(m.home) > 5 * 5) {
            if (m.cur == null) Mind.force(m, "plan_go", 4);
            return;
        }
        if (Mind.ticks % 8 != 0) return;
        int i = m.planStep - 1;
        if (i >= HOUSE.size()) {
            m.remember("built a base at " + bx + " " + bz);
            Director.speak(s, m.name, Phrases.say(m.name, "build", new java.util.HashMap<>()));
            m.home = new class_243(bx + 2.5, by, bz + 2.5);
            end(m, "built");
            return;
        }
        String[] b = HOUSE.get(i);
        int x = bx + Integer.parseInt(b[0]), y = by + Integer.parseInt(b[1]), z = bz + Integer.parseInt(b[2]);
        m.lookAt = new class_243(x + 0.5, y + 0.5, z + 0.5);
        me.method_6104(class_1268.field_5808);
        FfaLife.cmd(s, "setblock " + x + " " + y + " " + z + " " + b[3] + " keep");
        if (b[3].contains("red_bed[part=foot")) FfaLife.cmd(s, "setblock " + x + " " + y + " " + (z - 1) + " minecraft:red_bed[part=head,facing=north] keep");
        m.planStep++;
    }

    private static boolean flat(class_3218 w, int bx, int by, int bz) {
        if (Protect.protectedAt(w, bx + 2, bz + 2)) return false;
        try {
            if (SiteState.at(bx, by, bz) != null || SiteState.at(bx + 4, by, bz + 4) != null) return false;
        } catch (Throwable ignored) {
        }
        for (int x = -1; x <= 5; x++) {
            for (int z = -2; z <= 5; z++) {
                class_243 g = FfaLife.ground(w, bx + x + 0.5, bz + z + 0.5);
                if (g == null || Math.abs(g.field_1351 - by) > 1) return false;
                class_2338 p = class_2338.method_49638(g);
                if (!w.method_8320(p).method_26215() && x >= 0 && x <= 4 && z >= 0 && z <= 4) return false;
                if (!w.method_8320(p.method_10074()).method_26227().method_15769()) return false; // water/lava below
            }
        }
        return true;
    }

    private static class_243 buildSpot(class_3222 me) {
        for (int i = 0; i < 12; i++) {
            class_243 g = near(me, 14, 36);
            if (g != null && flat(me.method_51469(), (int) Math.floor(g.field_1352), (int) Math.floor(g.field_1351), (int) Math.floor(g.field_1350))) return g;
        }
        return null;
    }

    static int bases() {
        int n = 0;
        for (Mind.M m : Mind.MINDS.values()) if (m.hasBase) n++;
        return n;
    }

    // ---------------------------------------------------------------- helpers

    static class_243 near(class_3222 me, double min, double max) {
        double a = FfaLife.R.nextDouble() * Math.PI * 2;
        double d = min + FfaLife.R.nextDouble() * (max - min);
        return FfaLife.ground(me.method_51469(), me.method_23317() + Math.cos(a) * d, me.method_23321() + Math.sin(a) * d);
    }

    static class_243 siteOf(String kingdom) {
        for (String[] ks : KINGDOM_SITE) {
            if (!ks[0].equalsIgnoreCase(kingdom)) continue;
            try {
                SiteState.Placed p = SiteState.of(Site.valueOf(ks[1]));
                if (p == null) return null;
                double x = p.chunkX() * 16 + p.pack().sizeChunksX * 8;
                double z = p.chunkZ() * 16 + p.pack().sizeChunksZ * 8;
                return new class_243(x, p.baseY() + 2, z);
            } catch (Throwable t) {
                return null;
            }
        }
        return null;
    }

    /** The real player who rules this bot's kingdom, if they're online. */
    static class_3222 king(MinecraftServer s, String bot) {
        String side = Mind.side(bot);
        if (side.isEmpty()) {
            Mind.M m = Mind.MINDS.get(bot);
            side = m == null ? "" : m.joined;
        }
        if (side.isEmpty()) return null;
        for (class_3222 p : s.method_3760().method_14571()) {
            if (Bots.isBot(s, p.method_7334().name())) continue;
            String k = Roles.kingdom(p);
            String t = Roles.title(p);
            if (k != null && k.equals(side) && t != null && t.matches("(?i).*(king|leader|head|captain|sarge).*")) return p;
        }
        return null;
    }

    /** Orders from a king (or anyone the bot trusts) that start a plan. Returns a short act name for Talk, or null. */
    static String order(MinecraftServer s, class_3222 from, String bot, String text) {
        Mind.M m = Mind.mind(bot);
        class_3222 me = s.method_3760().method_14566(bot);
        if (me == null) return null;
        String t = text.toLowerCase(Locale.ROOT);
        class_243 at = from.method_73189();
        if (t.matches("(?s).*\\b(go mine|start mining|mine here|get (some )?ores?|get (some )?(wood|stone|iron|diamonds?)|chop|dig)\\b.*")) {
            set(m, "mine", null, FfaLife.ground(me.method_51469(), at.field_1352 + FfaLife.R.nextInt(9) - 4, at.field_1350 + FfaLife.R.nextInt(9) - 4), 20 * 60 * 4);
            return "mine";
        }
        if (t.matches("(?s).*\\b(build (a |me a |your |yourself a )?(base|house|home|hut|shelter)|make a base)\\b.*")) {
            class_243 spot = buildSpot(me);
            if (spot == null) return "nospot";
            set(m, "build", null, spot, 20 * 60 * 4);
            return "build";
        }
        if (t.matches("(?s).*\\b(guard (this|here|the|that)|hold (this|the) (line|position|spot)|stand guard|protect (this|the base))\\b.*")) {
            set(m, "guard", null, at, 20 * 60 * 20);
            return "guard";
        }
        if (t.matches("(?s).*\\b(go home|go back home|go rest)\\b.*")) {
            if (m.hasBase) set(m, "home", null, new class_243(m.baseX + 2.5, m.baseY, m.baseZ + 2.5), 20 * 60 * 5);
            else end(m, "told");
            return "home";
        }
        for (String[] ks : KINGDOM_SITE) {
            String k = ks[0].toLowerCase(Locale.ROOT);
            String first = k.split(" ")[0];
            if (t.matches("(?s).*\\b(go to|head to|travel to|walk to)\\b.*") && (t.contains(k) || first.length() > 3 && t.contains(first))) {
                class_243 to = siteOf(ks[0]);
                if (to == null) return "nospot";
                set(m, "travel", ks[0], to, 20 * 60 * 15);
                return "travel";
            }
        }
        if (t.matches("(?s).*\\b(serve me|work for me|you work for me|be my (soldier|guard|knight))\\b.*")) {
            set(m, "serve", from.method_7334().name(), null, 20 * 60 * 15);
            return "follow";
        }
        String act = t.matches("(?s).*\\b(dance)\\b.*") ? "dance_alone" : t.matches("(?s).*\\b(bow|kneel)\\b.*") ? "bow_order"
            : t.matches("(?s).*\\b(jump)\\b.*") ? "jump_order" : t.matches("(?s).*\\b(crouch|shift)\\b.*") ? "crouch_back"
            : t.matches("(?s).*\\b(salute)\\b.*") ? "salute_order" : null;
        if (act != null) {
            m.target = from.method_7334().name();
            Mind.force(m, act, 6);
            return "gesture";
        }
        return null;
    }
}
