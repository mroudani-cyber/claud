package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryChapter;
import dev.unstablefarlands.story.StoryManager;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2561;
import net.minecraft.class_266;
import net.minecraft.class_269;
import net.minecraft.class_2736;
import net.minecraft.class_274;
import net.minecraft.class_2751;
import net.minecraft.class_2757;
import net.minecraft.class_3222;
import net.minecraft.class_5250;
import net.minecraft.class_8646;
import net.minecraft.class_9006;
import net.minecraft.class_9020;
import net.minecraft.server.MinecraftServer;

/**
 * Scoreboard on the right of the screen, per player (sent only to that player, so it
 * works without the mod): your character, mission, step, party health, allies online.
 * /sidebar turns it off and on for yourself.
 */
final class Sidebar {
    private static final String OBJ = "usmp_side";
    private static final class_266 OBJECTIVE = new class_266(new class_269(), OBJ, class_274.field_1468,
        Gui.title("✦ UNSTABLE SMP ✦", class_124.field_1065), class_274.class_275.field_1472, false, class_9020.field_47557);
    private static final Map<UUID, List<String>> SHOWN = new HashMap<>();
    private static final Set<UUID> OFF = new HashSet<>();
    private static long ticks;

    private Sidebar() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("sidebar").executes(c -> {
            class_3222 p = c.getSource().method_9207();
            boolean on = Prefs.toggle(p.method_5667(), Prefs.SIDEBAR);
            if (on) {
                OFF.remove(p.method_5667());
                Txt.tell(p, "Sidebar on.", class_124.field_1060);
            } else {
                OFF.add(p.method_5667());
                hide(p);
                Txt.tell(p, "Sidebar off - /sidebar to show it again.", class_124.field_1080);
            }
            return 1;
        }));
    }

    static void hide(class_3222 p) {
        if (SHOWN.remove(p.method_5667()) != null) p.field_13987.method_14364(new class_2751(OBJECTIVE, class_2751.field_33344));
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 20 != 0) return;
        Set<UUID> online = new HashSet<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            UUID id = p.method_5667();
            online.add(id);
            if (!SmpConfig.get().sidebar || !Prefs.on(id, Prefs.SIDEBAR)) {
                hide(p);
                continue;
            }
            List<String> plain = new ArrayList<>();
            List<class_2561> lines = lines(server, p, plain);
            List<String> old = SHOWN.get(id);
            if (old == null) {
                p.field_13987.method_14364(new class_2751(OBJECTIVE, class_2751.field_33343));
                p.field_13987.method_14364(new class_2736(class_8646.field_45157, OBJECTIVE));
            } else if (old.equals(plain)) {
                continue;
            }
            for (int i = 0; i < lines.size(); i++) {
                p.field_13987.method_14364(new class_2757("l" + (i < 10 ? "0" : "") + i, OBJ, lines.size() - i,
                    Optional.of(lines.get(i)), Optional.empty()));
            }
            for (int i = lines.size(); old != null && i < old.size(); i++) {
                p.field_13987.method_14364(new class_9006("l" + (i < 10 ? "0" : "") + i, OBJ));
            }
            SHOWN.put(id, plain);
        }
        // relogged players get the objective again
        SHOWN.keySet().retainAll(online);
    }

    private static class_5250 kv(String k, String v, class_124 vc) {
        return Gui.plain(k, class_124.field_1080).method_10852(Gui.plain(v, vc));
    }

    private static List<class_2561> lines(MinecraftServer server, class_3222 p, List<String> plain) {
        List<class_2561> out = new ArrayList<>();
        out.add(Gui.plain(" ", class_124.field_1080));
        if (Journey.kingdomsWorld()) {
            out.add(kv("World: ", "Unstable Kingdoms", class_124.field_1076));
        } else {
            try {
                PlayerProgress pr = StoryManager.progress(p);
                StoryCharacter c = Party.inParty(p) && !Party.isLeader(p) ? Party.character(p) : null;
                if (c == null) c = pr.chapter != null && pr.chapter.playAs != null ? pr.chapter.playAs : StoryManager.pov(pr);
                out.add(kv("Playing: ", c.displayName, class_124.field_1065));
                if (pr.finished) {
                    out.add(kv("Story: ", "FINISHED ✔", class_124.field_1060));
                } else if (!pr.started || pr.chapter == null) {
                    out.add(kv("Story: ", "not started", class_124.field_1054));
                    out.add(Gui.plain("/menu to begin", class_124.field_1054));
                } else {
                    String t = pr.chapter.title;
                    out.add(Gui.plain(t.length() > 26 ? t.substring(0, 25) + "…" : t, class_124.field_1076));
                    int steps = 0;
                    try {
                        steps = dev.unstablefarlands.story.script.ChapterScripts.steps(pr.chapter).size();
                    } catch (Throwable ignored) {
                    }
                    out.add(kv("Step: ", (pr.step + 1) + (steps > 0 ? "/" + steps : "") + (StoryManager.paused(pr) ? "  (paused)" : ""), class_124.field_1068));
                    out.add(kv("Done: ", pr.completed.size() + " missions", class_124.field_1068));
                }
            } catch (Throwable t) {
                out.add(kv("Story: ", "-", class_124.field_1080));
            }
            out.add(Gui.plain("  ", class_124.field_1080));
            try {
                if (Party.inParty(p)) {
                    List<class_3222> ms = Party.online(p);
                    out.add(kv("Party ", "(" + ms.size() + ")", class_124.field_1060));
                    int n = 0;
                    for (class_3222 m : ms) {
                        if (n++ >= 5) break;
                        int hp = Math.round(m.method_6032());
                        class_124 hc = hp > 13 ? class_124.field_1060 : hp > 6 ? class_124.field_1054 : class_124.field_1061;
                        String name = m.method_7334().name();
                        out.add(Gui.plain(" ❤" + hp + " ", hc).method_10852(Gui.plain((m == Party.leader(p) ? "★" : "") + name,
                            m == p ? class_124.field_1068 : class_124.field_1080)));
                    }
                } else {
                    out.add(kv("Party: ", "solo", class_124.field_1080));
                }
            } catch (Throwable ignored) {
            }
        }
        int allies = 0;
        for (UUID a : Shared.allies(p.method_5667())) if (server.method_3760().method_14602(a) != null) allies++;
        out.add(kv("Allies online: ", String.valueOf(allies), class_124.field_1075));
        out.add(Gui.plain("   ", class_124.field_1080));
        out.add(Gui.plain("/menu  •  /parties", class_124.field_1063));
        for (class_2561 l : out) plain.add(l.getString());
        return out;
    }
}
