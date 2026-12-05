package dev.unstablesmp;

import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryChapter;
import dev.unstablefarlands.story.StoryManager;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_2561;
import net.minecraft.class_3222;
import net.minecraft.class_5903;
import net.minecraft.class_5904;
import net.minecraft.class_5905;
import net.minecraft.server.MinecraftServer;

/**
 * Big title when a mission starts ("CHAPTER 4 - The Last Stand"), and a results screen
 * when it is completed: time, kills, deaths and the party's MVP. Results also go to Discord.
 * Uses Minecraft's own titles, so players without the mod see it too.
 */
final class Missions {
    private static final class Run {
        StoryChapter chapter;
        int completed = -1;
        boolean finished;
        long started;
        final Map<UUID, int[]> stats = new HashMap<>(); // player -> {kills, deaths}
    }

    private static final Map<UUID, Run> RUNS = new HashMap<>(); // leader -> mission run
    private static long ticks;

    private Missions() {}

    private static UUID key(class_3222 p) {
        try {
            return Party.leader(p).method_5667();
        } catch (Throwable t) {
            return p.method_5667();
        }
    }

    /** AFTER_DEATH: count kills (anything killed by a real player) and real players' deaths. */
    static void afterDeath(class_1309 dead, class_1282 source) {
        if (Journey.kingdomsWorld()) return;
        try {
            if (source.method_5529() instanceof class_3222 killer && killer != dead && Allies.real(killer.method_51469().method_8503(), killer)) {
                Run r = RUNS.get(key(killer));
                if (r != null) r.stats.computeIfAbsent(killer.method_5667(), k -> new int[2])[0]++;
            }
            if (dead instanceof class_3222 p && Allies.real(p.method_51469().method_8503(), p)) {
                Run r = RUNS.get(key(p));
                if (r != null) r.stats.computeIfAbsent(p.method_5667(), k -> new int[2])[1]++;
            }
        } catch (Throwable ignored) {
        }
    }

    /** Mission titles respect each player's /settings. */
    private static void missionTitle(Collection<class_3222> to, class_2561 title, class_2561 sub, int stay) {
        java.util.List<class_3222> want = new java.util.ArrayList<>();
        for (class_3222 p : to) if (Prefs.on(p.method_5667(), Prefs.TITLES)) want.add(p);
        title(want, title, sub, stay);
    }

    static void title(Collection<class_3222> to, class_2561 title, class_2561 sub, int stay) {
        for (class_3222 p : to) {
            p.field_13987.method_14364(new class_5905(10, stay, 20));
            p.field_13987.method_14364(new class_5903(sub));
            p.field_13987.method_14364(new class_5904(title));
        }
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 10 != 0 || Journey.kingdomsWorld() || !SmpConfig.get().missionTitles) return;
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            try {
                if (Party.inParty(p) && !Party.isLeader(p)) continue;
                PlayerProgress pr = StoryManager.progress(p);
                Run r = RUNS.computeIfAbsent(p.method_5667(), k -> new Run());
                Collection<class_3222> team = StoryManager.affectedPlayers(p);
                if (r.completed < 0) { // first look after login / restart: just remember
                    r.completed = pr.completed.size();
                    r.chapter = pr.chapter;
                    r.finished = pr.finished;
                    r.started = ticks;
                    continue;
                }
                if (pr.completed.size() > r.completed && r.chapter != null) results(server, p, r, team);
                if (pr.finished && !r.finished) {
                    missionTitle(team, Gui.title("THE END", class_124.field_1065), Gui.plain("You finished Unstable Story", class_124.field_1054), 100);
                }
                if (pr.started && !pr.finished && pr.chapter != null && pr.chapter != r.chapter) {
                    StoryChapter ch = pr.chapter;
                    StoryCharacter as = ch.playAs != null ? ch.playAs : StoryManager.pov(pr);
                    String head = ch.part == StoryChapter.Part.P ? "SIDE MISSION" : "CHAPTER " + ch.number();
                    missionTitle(team, Gui.title(ch.title, class_124.field_1065),
                        Gui.plain(head + "  •  " + StoryChapter.campaignTitle(ch.campaign()) + "  •  as " + as.displayName, class_124.field_1080), 70);
                    r.stats.clear();
                    r.started = ticks;
                }
                r.completed = pr.completed.size();
                r.chapter = pr.chapter;
                r.finished = pr.finished;
            } catch (Throwable t) {
                // never break the tick over a title
            }
        }
    }

    private static void results(MinecraftServer server, class_3222 leader, Run r, Collection<class_3222> team) {
        long secs = (ticks - r.started) / 20;
        String time = (secs / 60) + ":" + String.format("%02d", secs % 60);
        int kills = 0, deaths = 0;
        UUID mvp = null;
        int best = -1;
        for (Map.Entry<UUID, int[]> e : r.stats.entrySet()) {
            kills += e.getValue()[0];
            deaths += e.getValue()[1];
            int score = e.getValue()[0] * 2 - e.getValue()[1];
            if (score > best) {
                best = score;
                mvp = e.getKey();
            }
        }
        missionTitle(team, Gui.title("MISSION COMPLETE", class_124.field_1060),
            Gui.plain(r.chapter.title + "  •  " + time + "  •  " + kills + " kills", class_124.field_1054), 80);
        String mvpName = mvp == null ? null : Shared.name(mvp);
        List<String> lines = new ArrayList<>();
        for (class_3222 m : team) {
            int[] s = r.stats.getOrDefault(m.method_5667(), new int[2]);
            lines.add(m.method_7334().name() + ": " + s[0] + " kills, " + s[1] + " deaths");
        }
        for (class_3222 m : team) {
            m.method_64398(Gui.plain(Gui.LINE + Gui.LINE.substring(0, 6), class_124.field_1063));
            m.method_64398(Gui.title("  ✔ MISSION COMPLETE: ", class_124.field_1060).method_10852(Gui.plain(r.chapter.title, class_124.field_1065)));
            m.method_64398(Gui.plain("  Time " + time + "   Kills " + kills + "   Deaths " + deaths, class_124.field_1068));
            if (team.size() > 1) {
                for (String l : lines) m.method_64398(Gui.plain("   " + l, class_124.field_1080));
                if (mvpName != null) m.method_64398(Gui.plain("  ★ MVP: ", class_124.field_1054).method_10852(Gui.plain(mvpName, class_124.field_1065)));
            }
            m.method_64398(Gui.plain(Gui.LINE + Gui.LINE.substring(0, 6), class_124.field_1063));
        }
        StringBuilder names = new StringBuilder();
        for (class_3222 m : team) names.append(names.length() > 0 ? ", " : "").append(m.method_7334().name());
        Extras.discord("✔ **" + names + "** completed **" + r.chapter.title + "** in " + time + " (" + kills + " kills, " + deaths + " deaths"
            + (team.size() > 1 && mvpName != null ? ", MVP " + mvpName : "") + ")");
        r.stats.clear();
        r.started = ticks;
    }
}
