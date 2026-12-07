package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import dev.unstablefarlands.characters.StoryCharacter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.minecraft.class_1937;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * NULL takes people. A Nether portal tears open next to the player, NULL soldiers step out of it,
 * close in and beat them down; when they've got them, the player is dragged through the portal into
 * the Null Prison (the real build from the recreation map, in the Nether) and the portal closes
 * behind them. Spoke is waiting in the prison's central tower and starts talking: why they're here,
 * what he wants. The player answers by chat or by voice (Simple Voice Chat -> speech-to-text), and
 * Spoke answers back out loud, knowing exactly what's going on. Agree to his deal and you walk out;
 * refuse and you're thrown in a cell (pearls taken - like on the show) and have to break out.
 *
 * NULL always has a reason: you killed their soldiers, you rule a kingdom they want, you carry gear
 * Spoke wants on his side, or you've been seen near their fortress. /null capture|release|status.
 */
final class Capture {
    // the Null Prison is pasted with its central tower at Nether -1500,-1500 (see RealBuilds)
    static final int PX = -1500;
    static final int PZ = -1500;
    static final int[][] CELLS = {{-145, -153}, {0, -153}, {153, -153}, {-145, 0}, {153, 0}, {-145, 152}, {0, 152}, {153, 152}};

    enum Phase { PORTAL, HUNT, TAKEN, TALK, DONE }

    static final class Scene {
        final UUID player;
        final String name;
        final String reason;
        final String why;            // short code for the reason
        final List<String> soldiers = new ArrayList<>();
        final List<String> guards = new ArrayList<>();
        String spoke;
        Phase phase = Phase.PORTAL;
        int t;
        class_2338 portal;
        boolean axisX;
        class_3218 world;
        class_243 from;
        String fromDim;
        int refusals;
        int said;
        long talkUntil;
        String outcome;

        Scene(class_3222 p, String why, String reason) {
            this.player = p.method_5667();
            this.name = p.method_7334().name();
            this.why = why;
            this.reason = reason;
        }
    }

    static final Map<UUID, Scene> SCENES = new HashMap<>();
    static final Map<UUID, Long> LAST = new HashMap<>();
    private static int ticks;

    private Capture() {
    }

    // ------------------------------------------------------------------ talking

    /** Extra persona text for a bot that is part of a capture scene with this player. */
    static String context(String bot, class_3222 p) {
        Scene sc = SCENES.get(p.method_5667());
        if (sc == null || sc.phase == Phase.DONE) return "";
        if (bot.equals(sc.spoke)) {
            return " RIGHT NOW: you are SpokeIsHere, leader of NULL. Your NULL soldiers just dragged " + sc.name
                + " through a portal into your Null Prison in the Nether; they are standing in front of you in the central tower, guarded."
                + " Why you took them: " + sc.reason + "."
                + " You are calm, cold and in control, a negotiator, never shouting. You want them to agree to your deal: swear loyalty to NULL"
                + (sc.why.equals("king") ? " and hand their kingdom over" : sc.why.equals("gear") ? " and fight for you with that gear" : sc.why.equals("revenge") ? " and repay the soldiers they killed by serving you" : "")
                + ". If they agree you let them walk out. If they refuse you threaten the cells. React to exactly what they said."
                + (sc.refusals > 0 ? " They have refused " + sc.refusals + " time" + (sc.refusals > 1 ? "s" : "") + " already; you're running out of patience." : "")
                + " You may use up to two sentences here.";
        }
        if (sc.guards.contains(bot) || sc.soldiers.contains(bot)) {
            return " RIGHT NOW: you are a NULL soldier guarding the prisoner " + sc.name + " for Spoke. NULL soldiers are cold and machine-like: very few words, no emotion, you only obey Spoke.";
        }
        return "";
    }

    static boolean longer(String bot, class_3222 p) {
        Scene sc = SCENES.get(p.method_5667());
        return sc != null && bot.equals(sc.spoke) && sc.phase == Phase.TALK;
    }

    /** Called with everything the player says (chat or voice) - decides how the conversation ends. */
    static void heard(MinecraftServer s, class_3222 p, String bot, String text) {
        Scene sc = SCENES.get(p.method_5667());
        if (sc == null || sc.phase != Phase.TALK) return;
        String t = " " + text.toLowerCase(Locale.ROOT).replaceAll("[^a-z' ]", " ") + " ";
        sc.said++;
        boolean yes = t.matches(".*\\b(yes|yeah|yea|yep|ok|okay|fine|deal|i'?ll join|i join|i accept|accept|i agree|agreed|sure|alright|i swear|you win|i'?m in|count me in)\\b.*")
            && !t.matches(".*\\b(no deal|not ok|never|no way)\\b.*");
        boolean no = t.matches(".*\\b(no|nope|never|no way|no deal|not happening|i refuse|refuse|get lost|screw you|f off|shut up|make me|kill me|go away|nah)\\b.*");
        if (yes) {
            sc.outcome = "join";
            sc.talkUntil = System.currentTimeMillis() + 9000;      // let Spoke answer, then release
        } else if (no) {
            sc.refusals++;
            if (sc.refusals >= 3) {
                sc.outcome = "cell";
                sc.talkUntil = System.currentTimeMillis() + 9000;
            }
        }
    }

    // ------------------------------------------------------------------ starting a capture

    static String start(MinecraftServer s, class_3222 p, boolean forced) {
        if (SCENES.containsKey(p.method_5667())) return "already being taken";
        String side = "";
        try {
            side = Roles.kingdom(p);
        } catch (Throwable ignored) {
        }
        if (side != null && side.startsWith("NULL")) return "they are NULL themselves";
        try {
            StoryCharacter c = Kits.plays(p.method_5667());
            if (c != null && c.ign != null && c.ign.toLowerCase(Locale.ROOT).startsWith("spoke")) return "they play Spoke";
        } catch (Throwable ignored) {
        }
        if (!forced && p.method_51469().method_27983() != class_1937.field_25179) return "not in the overworld";
        String[] r = reason(s, p);
        Scene sc = new Scene(p, r[0], r[1]);
        sc.world = p.method_51469();
        sc.from = p.method_73189();
        sc.fromDim = sc.world.method_27983().method_29177().toString();
        if (!openPortal(s, sc, p)) return "no room for a portal here";
        SCENES.put(p.method_5667(), sc);
        LAST.put(p.method_5667(), System.currentTimeMillis());
        UnstableSmp.LOG.info("[NULL] taking {} - {}", sc.name, sc.reason);
        return null;
    }

    /** Why NULL wants this player - always a real reason taken from what they've done. */
    static String[] reason(MinecraftServer s, class_3222 p) {
        String n = p.method_7334().name();
        int nullKills = 0;
        try {
            for (Map.Entry<String, Mind.M> e : Mind.MINDS.entrySet()) {
                if (!Mind.side(e.getKey()).equals("NULL")) continue;
                Mind.Rel rel = e.getValue().rel.get(n);
                if (rel != null) nullKills += rel.hits;
            }
        } catch (Throwable ignored) {
        }
        String kingdom = null;
        try {
            String role = Roles.title(p);
            if (role != null && role.toLowerCase(Locale.ROOT).matches(".*\\b(king|queen|ruler|leader|emperor)\\b.*")) kingdom = Roles.kingdom(p);
        } catch (Throwable ignored) {
        }
        if (kingdom != null && !kingdom.isEmpty()) return new String[]{"king", "they rule " + kingdom + ", and NULL wants " + kingdom + " to kneel"};
        if (nullKills >= 3) return new String[]{"revenge", "they have been killing NULL soldiers (" + nullKills + " hits on your men)"};
        String gear = null;
        for (int i = 0; i < p.method_31548().method_5439(); i++) {
            String id = net.minecraft.class_7923.field_41178.method_10221(p.method_31548().method_5438(i).method_7909()).toString();
            if (id.contains("mace")) gear = "a mace";
            else if (gear == null && id.contains("netherite")) gear = "netherite";
            else if (gear == null && id.contains("totem")) gear = "totems";
        }
        if (gear != null) return new String[]{"gear", "they carry " + gear + ", and you want strong fighters on NULL's side"};
        return new String[]{"watched", "your scouts have watched them for days; they know too much about NULL and they'd be useful to you"};
    }

    static boolean openPortal(MinecraftServer s, Scene sc, class_3222 p) {
        class_3218 w = sc.world;
        class_243 pos = p.method_73189();
        for (int tries = 0; tries < 24; tries++) {
            double a = FfaLife.R.nextDouble() * Math.PI * 2;
            double d = 6 + FfaLife.R.nextInt(4);
            int x = (int) Math.floor(pos.field_1352 + Math.cos(a) * d);
            int z = (int) Math.floor(pos.field_1350 + Math.sin(a) * d);
            class_243 g = FfaLife.ground(w, x + 0.5, z + 0.5);
            if (g == null) continue;
            int y = (int) Math.floor(g.field_1351);
            boolean axisX = Math.abs(pos.field_1350 - z) > Math.abs(pos.field_1352 - x);   // face the player
            // need a 4x5 space of air (replaceable) and solid ground under it
            boolean ok = true;
            for (int i = 0; i < 4 && ok; i++) {
                for (int h = 0; h < 5 && ok; h++) {
                    class_2338 b = axisX ? new class_2338(x + i - 1, y + h, z) : new class_2338(x, y + h, z + i - 1);
                    class_2680 st = w.method_8320(b);
                    if (!st.method_26215() && !RealBuilds.soft(st)) ok = false;
                }
                class_2338 under = axisX ? new class_2338(x + i - 1, y - 1, z) : new class_2338(x, y - 1, z + i - 1);
                if (w.method_8320(under).method_26215()) ok = false;
            }
            if (!ok) continue;
            sc.portal = new class_2338(x, y, z);
            sc.axisX = axisX;
            String dim = sc.fromDim;
            String x0 = axisX ? (x - 1) + "" : x + "", z0 = axisX ? z + "" : (z - 1) + "";
            String x1 = axisX ? (x + 2) + "" : x + "", z1 = axisX ? z + "" : (z + 2) + "";
            FfaLife.cmd(s, "execute in " + dim + " run fill " + x0 + " " + y + " " + z0 + " " + x1 + " " + (y + 4) + " " + z1 + " minecraft:obsidian");
            String ix0 = axisX ? x + "" : x + "", iz0 = axisX ? z + "" : z + "";
            String ix1 = axisX ? (x + 1) + "" : x + "", iz1 = axisX ? z + "" : (z + 1) + "";
            FfaLife.cmd(s, "execute in " + dim + " run fill " + ix0 + " " + (y + 1) + " " + iz0 + " " + ix1 + " " + (y + 3) + " " + iz1
                + " minecraft:nether_portal[axis=" + (axisX ? "x" : "z") + "]");
            FfaLife.cmd(s, "execute in " + dim + " run playsound minecraft:block.portal.trigger hostile @a " + x + " " + (y + 2) + " " + z + " 2 0.6");
            FfaLife.cmd(s, "execute in " + dim + " run particle minecraft:reverse_portal " + x + " " + (y + 2) + " " + z + " 1 2 1 0.2 300");
            return true;
        }
        return false;
    }

    static void closePortal(MinecraftServer s, Scene sc) {
        if (sc.portal == null) return;
        int x = sc.portal.method_10263(), y = sc.portal.method_10264(), z = sc.portal.method_10260();
        String x0 = sc.axisX ? (x - 1) + "" : x + "", z0 = sc.axisX ? z + "" : (z - 1) + "";
        String x1 = sc.axisX ? (x + 2) + "" : x + "", z1 = sc.axisX ? z + "" : (z + 2) + "";
        FfaLife.cmd(s, "execute in " + sc.fromDim + " run fill " + x0 + " " + y + " " + z0 + " " + x1 + " " + (y + 4) + " " + z1 + " minecraft:air");
        FfaLife.cmd(s, "execute in " + sc.fromDim + " run playsound minecraft:block.glass.break hostile @a " + x + " " + (y + 2) + " " + z + " 2 0.5");
        sc.portal = null;
    }

    // ------------------------------------------------------------------ the scene

    static void tick(MinecraftServer s) {
        ticks++;
        if (SCENES.isEmpty()) {
            if (ticks % 1200 == 0) natural(s);
            return;
        }
        for (Scene sc : new ArrayList<>(SCENES.values())) {
            try {
                step(s, sc);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[NULL] scene for {} broke: {}", sc.name, t.toString());
                end(s, sc, "abort");
            }
        }
    }

    /** Now and then NULL comes for someone who gave them a reason. */
    static void natural(MinecraftServer s) {
        SmpConfig cfg = SmpConfig.get();
        if (!cfg.nullCaptures) return;
        double perCheck = cfg.nullCapturesPerHour / 60.0;
        for (class_3222 p : s.method_3760().method_14571()) {
            String n = p.method_7334().name();
            if (Bots.isBot(s, n) || p.method_7325() || p.method_6032() <= 0) continue;
            long last = LAST.getOrDefault(p.method_5667(), 0L);
            if (System.currentTimeMillis() - last < cfg.nullCaptureCooldownMinutes * 60_000L) continue;
            if (p.method_51469().method_27983() != class_1937.field_25179) continue;
            class_243 at = p.method_73189();
            if (Math.abs(at.field_1352) < 300 && Math.abs(at.field_1350) < 300) continue;    // not at spawn
            String[] r = reason(s, p);
            double chance = perCheck * (r[0].equals("watched") ? 0.4 : 1.0);
            if (FfaLife.R.nextDouble() < chance) start(s, p, false);
        }
    }

    static void step(MinecraftServer s, Scene sc) {
        sc.t++;
        class_3222 p = s.method_3760().method_14602(sc.player);
        if (p == null || p.method_6032() <= 0) {
            end(s, sc, "abort");
            return;
        }
        switch (sc.phase) {
            case PORTAL -> {
                if (sc.t == 30) {
                    // the soldiers step out of the portal
                    class_243 out = new class_243(sc.portal.method_10263() + 0.5, sc.portal.method_10264() + 1, sc.portal.method_10260() + 0.5);
                    int n = 3 + FfaLife.R.nextInt(2);
                    for (int i = 0; i < n; i++) {
                        String name = FfaLife.name("NULL");
                        final int k = i;
                        FfaLife.later(s, i * 12, () -> {
                            class_3222 pl = s.method_3760().method_14602(sc.player);
                            if (pl == null || sc.phase == Phase.DONE) return;
                            if (FfaLife.spawn(s, sc.world, name, out, FfaLife.real(s, FfaLife.troop("NUL"), FfaLife.soldier("diamond")))) {
                                sc.soldiers.add(name);
                                FfaLife.TITLES.put(name, "NULL soldier");
                                Bots.walkTo(name, pl.method_73189());
                                if (k == 0) FfaLife.later(s, 20, () -> Director.speak(s, name, pick(GRAB)));
                            }
                        });
                    }
                }
                if (sc.t > 90) {
                    sc.phase = Phase.HUNT;
                    sc.t = 0;
                    for (String b : sc.soldiers) Bots.attack(b, sc.name);
                }
            }
            case HUNT -> {
                int alive = 0, close = 0;
                for (String b : sc.soldiers) {
                    class_3222 bp = Director.bot(s, b);
                    if (bp == null || bp.method_6032() <= 0) continue;
                    alive++;
                    if (bp.method_5858(p) < 9) close++;
                    if (sc.t % 40 == 0) Bots.attack(b, sc.name);
                }
                if (sc.t > 30 && alive == 0) {
                    // they beat every soldier: NULL backs off (and Spoke will remember this one)
                    end(s, sc, "escaped");
                    return;
                }
                if (sc.portal == null || p.method_73189().method_1025(new class_243(sc.portal.method_10263(), sc.portal.method_10264(), sc.portal.method_10260())) > 64 * 64) {
                    end(s, sc, "escaped");
                    return;
                }
                boolean down = p.method_6032() <= Math.max(6f, p.method_6063() * 0.35f);
                if (down || close >= 2 && sc.t > 20 * 12 || sc.t > 20 * 75 && close >= 1) {
                    take(s, sc, p);
                }
            }
            case TAKEN -> {
                if (sc.t == 50) {
                    // Spoke speaks first
                    opening(s, sc, p);
                    sc.phase = Phase.TALK;
                    sc.t = 0;
                    sc.talkUntil = System.currentTimeMillis() + SmpConfig.get().nullCaptureTalkSeconds * 1000L;
                }
            }
            case TALK -> {
                class_3222 spoke = sc.spoke == null ? null : Director.bot(s, sc.spoke);
                if (spoke != null && sc.t % 20 == 0) Director.look(sc.spoke, sc.name);
                if (System.currentTimeMillis() > sc.talkUntil) {
                    if (sc.outcome == null) sc.outcome = sc.said == 0 ? "cell" : sc.refusals > 0 ? "cell" : "join";
                    finish(s, sc, p);
                }
            }
            case DONE -> {
            }
        }
    }

    static void take(MinecraftServer s, Scene sc, class_3222 p) {
        class_3218 nether = s.method_3847(class_1937.field_25180);
        if (nether == null) {
            end(s, sc, "abort");
            return;
        }
        class_243 spot = floor(nether, PX, PZ, 140);
        if (spot == null) spot = new class_243(PX + 0.5, 100, PZ + 0.5);
        String n = sc.name;
        FfaLife.cmd(s, "effect give " + n + " minecraft:blindness 4 0 true");
        FfaLife.cmd(s, "effect give " + n + " minecraft:nausea 8 0 true");
        FfaLife.cmd(s, "effect give " + n + " minecraft:slowness 6 3 true");
        FfaLife.cmd(s, "execute at " + n + " run playsound minecraft:block.portal.travel player " + n + " ~ ~ ~ 0.6 1");
        final class_243 dest = spot;
        FfaLife.later(s, 20, () -> {
            FfaLife.cmd(s, "execute in minecraft:the_nether run tp " + n + " " + dest.field_1352 + " " + dest.field_1351 + " " + dest.field_1350 + " 0 0");
            FfaLife.cmd(s, "effect give " + n + " minecraft:regeneration 10 1 true");
            closePortal(s, sc);
            for (String b : sc.soldiers) Bots.despawn(s, b);
            sc.soldiers.clear();
            // Spoke in front of them, two guards at the sides
            String spokeName = spokeName(s);
            class_243 sp = floor(nether, PX, PZ + 4, (int) dest.field_1351 + 3);
            if (sp == null) sp = new class_243(dest.field_1352, dest.field_1351, dest.field_1350 + 4);
            if (spokeName != null && FfaLife.spawn(s, nether, spokeName, sp, FfaLife.real(s, new String[]{"SpokeIsHere", "Spoke", "spoke"}, FfaLife.soldier("netherite")))) {
                sc.spoke = spokeName;
                FfaLife.TITLES.put(spokeName, "leader of NULL");
            } else if (spokeName != null && Director.bot(s, spokeName) != null) {
                sc.spoke = spokeName;
                FfaLife.cmd(s, "execute in minecraft:the_nether run tp " + spokeName + " " + sp.field_1352 + " " + sp.field_1351 + " " + sp.field_1350);
            }
            for (int i = 0; i < 2; i++) {
                String g = FfaLife.name("NULL");
                class_243 gp = floor(nether, PX + (i == 0 ? -5 : 5), PZ - 2, (int) dest.field_1351 + 3);   // further than Spoke: he is the one who hears you
                if (gp == null) gp = dest;
                if (FfaLife.spawn(s, nether, g, gp, FfaLife.real(s, FfaLife.troop("NUL"), FfaLife.soldier("diamond")))) {
                    sc.guards.add(g);
                    FfaLife.TITLES.put(g, "NULL prison guard");
                }
            }
            if (sc.spoke != null) Director.look(sc.spoke, n);
            for (String g : sc.guards) Director.look(g, n);
            sc.phase = Phase.TAKEN;
            sc.t = 0;
            try {
                Mind.event(s, "war", "NULL", n, dest, "captured by NULL", 32);
            } catch (Throwable ignored) {
            }
        });
        sc.phase = Phase.DONE; // paused until the teleport above runs
        FfaLife.later(s, 21, () -> {
            if (sc.phase == Phase.DONE && SCENES.containsKey(sc.player)) {
                sc.phase = Phase.TAKEN;
                sc.t = 0;
            }
        });
    }

    static String spokeName(MinecraftServer s) {
        // a real player playing Spoke? then he's not a bot here - NULL's second in command talks instead
        for (class_3222 p : s.method_3760().method_14571()) {
            String n = p.method_7334().name();
            if (!Bots.isBot(s, n) && n.toLowerCase(Locale.ROOT).startsWith("spoke")) return null;
            try {
                StoryCharacter c = Kits.plays(p.method_5667());
                if (c != null && c.ign != null && c.ign.toLowerCase(Locale.ROOT).startsWith("spoke")) return "NULL_Commander";
            } catch (Throwable ignored) {
            }
        }
        return "SpokeIsHere";
    }

    static void opening(MinecraftServer s, Scene sc, class_3222 p) {
        if (sc.spoke == null) {
            sc.talkUntil = 0;
            return;
        }
        String fallback = switch (sc.why) {
            case "king" -> pick(new String[]{
                "you rule a kingdom, and kingdoms kneel to NULL eventually. you can kneel now, or later in a cell.",
                "relax. if i wanted you dead you'd be dead. i want your kingdom. swear to NULL and you walk out of here.",
                "a king, alone, in my prison. let's talk about what happens to your people next."});
            case "revenge" -> pick(new String[]{
                "you killed a lot of my soldiers. that's a debt. you can pay it by fighting for NULL.",
                "my men don't come back from the places you've been. so now you work for me. or you rot here."});
            case "gear" -> pick(new String[]{
                "nice gear. it's wasted on someone fighting against me. join NULL and keep it.",
                "you're strong. i don't kill strong people, i recruit them. swear to NULL, or meet the cells."});
            default -> pick(new String[]{
                "i've had people watching you for a while. you know too much, and that makes you useful. join NULL.",
                "don't bother with the walls, nobody breaks out of here. so let's talk. you work for me now, or you don't leave."});
        };
        if (SmpConfig.get().localModelChat && Local.ready()) {
            String persona = Talk.persona(s, sc.spoke, p);
            String prompt = sc.name + " was just dragged in front of you by your soldiers and is looking at you. Speak first: tell them why they're here and what you want from them.";
            Thread th = new Thread(() -> {
                String line;
                try {
                    line = Talk.clean(Local.line(persona, prompt));
                } catch (Exception e) {
                    line = null;
                }
                String l = line == null || line.isBlank() ? fallback : line;
                s.execute(() -> {
                    if (sc.spoke == null || Director.bot(s, sc.spoke) == null) return;
                    Talk.hist(sc.spoke, sc.name, sc.spoke + ": " + l);
                    Director.speak(s, sc.spoke, l);
                });
            }, "UnstableSMP-NULL");
            th.setDaemon(true);
            th.start();
        } else {
            Talk.hist(sc.spoke, sc.name, sc.spoke + ": " + fallback);
            Director.speak(s, sc.spoke, fallback);
        }
    }

    static void finish(MinecraftServer s, Scene sc, class_3222 p) {
        if ("join".equals(sc.outcome)) {
            if (sc.spoke != null) Director.speak(s, sc.spoke, pick(new String[]{"good. you'll get your orders. get him out of here.", "smart choice. don't make me regret it.", "welcome to NULL. walk out before i change my mind."}));
            FfaLife.later(s, 60, () -> {
                FfaLife.cmd(s, "effect give " + sc.name + " minecraft:blindness 2 0 true");
                FfaLife.cmd(s, "execute in " + sc.fromDim + " run tp " + sc.name + " " + sc.from.field_1352 + " " + sc.from.field_1351 + " " + sc.from.field_1350);
                FfaLife.TITLES.put(sc.name, "sworn to NULL");
                try {
                    Mind.event(s, "chat", "SpokeIsHere", sc.name, sc.from, "swore loyalty to NULL", 0);
                } catch (Throwable ignored) {
                }
                end(s, sc, "joined");
            });
        } else {
            if (sc.spoke != null) Director.speak(s, sc.spoke, pick(new String[]{"take them to the cells. we'll talk again when they've had time to think.", "cells. no pearls. let's see how long that attitude lasts.", "fine. you'll change your mind down there."}));
            FfaLife.later(s, 60, () -> {
                class_3218 nether = s.method_3847(class_1937.field_25180);
                int[] c = CELLS[FfaLife.R.nextInt(CELLS.length)];
                class_243 cell = nether == null ? null : floor(nether, PX + c[0], PZ + c[1], 126);
                if (cell != null) FfaLife.cmd(s, "execute in minecraft:the_nether run tp " + sc.name + " " + cell.field_1352 + " " + cell.field_1351 + " " + cell.field_1350);
                if (SmpConfig.get().nullCaptureTakesPearls) FfaLife.cmd(s, "clear " + sc.name + " minecraft:ender_pearl");
                end(s, sc, "cell");
            });
        }
        sc.phase = Phase.DONE;
    }

    static void end(MinecraftServer s, Scene sc, String how) {
        sc.phase = Phase.DONE;
        closePortal(s, sc);
        for (String b : sc.soldiers) Bots.despawn(s, b);
        final List<String> leave = new ArrayList<>(sc.guards);
        if (sc.spoke != null && Bots.isBot(s, sc.spoke)) leave.add(sc.spoke);
        FfaLife.later(s, 20 * 20, () -> {
            for (String b : leave) Bots.despawn(s, b);
        });
        SCENES.remove(sc.player);
        UnstableSmp.LOG.info("[NULL] capture of {} ended: {}", sc.name, how);
    }

    /** A standing spot (solid below, two air) at or below startY. */
    static class_243 floor(class_3218 w, int x, int z, int startY) {
        try {
            w.method_8497(x >> 4, z >> 4);   // make sure the chunk is there
        } catch (Throwable ignored) {
        }
        for (int y = Math.min(startY, 126); y > 2; y--) {
            class_2680 a = w.method_8320(new class_2338(x, y, z));
            class_2680 b = w.method_8320(new class_2338(x, y + 1, z));
            class_2680 g = w.method_8320(new class_2338(x, y - 1, z));
            if (a.method_26215() && b.method_26215() && !g.method_26215() && !id(g).contains("lava") && !id(g).contains("fire")) {
                return new class_243(x + 0.5, y, z + 0.5);
            }
        }
        return null;
    }

    static String id(class_2680 st) {
        return RealBuilds.id(st);
    }

    static final String[] GRAB = {"target found.", "you're coming with us.", "don't run.", "by order of NULL.", "spoke wants you."};

    static String pick(String[] a) {
        return a[FfaLife.R.nextInt(a.length)];
    }

    // ------------------------------------------------------------------ /null

    @SuppressWarnings({"unchecked", "rawtypes"})
    static void register(CommandDispatcher<class_2168> d) {
        com.mojang.brigadier.builder.LiteralArgumentBuilder root = class_2170.method_9247("null");
        root.requires(class_2170.method_71774(class_2170.field_31839));
        root.then(class_2170.method_9247("capture").then(class_2170.method_9244("player", StringArgumentType.word()).executes(c -> {
            class_2168 src = (class_2168) c.getSource();
            MinecraftServer s = src.method_9211();
            class_3222 p = s.method_3760().method_14566(StringArgumentType.getString(c, "player"));
            if (p == null) {
                say(src, "No such player online.");
                return 0;
            }
            String why = start(s, p, true);
            say(src, why == null ? "NULL is coming for " + p.method_7334().name() + "." : "Can't: " + why);
            return why == null ? 1 : 0;
        })));
        root.then(class_2170.method_9247("release").then(class_2170.method_9244("player", StringArgumentType.word()).executes(c -> {
            class_2168 src = (class_2168) c.getSource();
            MinecraftServer s = src.method_9211();
            class_3222 p = s.method_3760().method_14566(StringArgumentType.getString(c, "player"));
            Scene sc = p == null ? null : SCENES.get(p.method_5667());
            if (sc != null) end(s, sc, "released by an admin");
            say(src, sc == null ? "Nobody to release." : "Released.");
            return 1;
        })));
        root.then(class_2170.method_9247("status").executes(c -> {
            StringBuilder b = new StringBuilder("NULL captures: ");
            if (SCENES.isEmpty()) b.append("none");
            for (Scene sc : SCENES.values()) b.append(sc.name).append(" (").append(sc.phase).append(", ").append(sc.reason).append(") ");
            say((class_2168) c.getSource(), b.toString());
            return 1;
        }));
        d.register(root);
    }

    private static void say(class_2168 src, String text) {
        src.method_9226(() -> Txt.text(text, net.minecraft.class_124.field_1065), false);
    }
}
