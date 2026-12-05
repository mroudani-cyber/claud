package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.config.FarLandsConfig;
import dev.unstablefarlands.story.ChapterCast;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryChapter;
import dev.unstablefarlands.story.StoryDirector;
import dev.unstablefarlands.story.StoryEvents;
import dev.unstablefarlands.story.StoryManager;
import dev.unstablefarlands.story.script.ChapterScripts;
import dev.unstablefarlands.story.script.Script;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2561;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * The story's journal as a chest menu, for players who don't have the mod on
 * their game (and anyone who prefers it): start / continue / pause / retry, and
 * the chapter list for the character you play. Every button calls the same story
 * code the J journal calls, with the same rules (leader decides, skipping setting,
 * party characters must be in the mission).
 *
 * Also shows the current objective above the hotbar for players without the mod.
 */
final class StoryMenu {
    private static final Map<UUID, String> LAST_OBJ = new HashMap<>();
    private static long ticks;

    private StoryMenu() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("storymenu").executes(c -> open(c.getSource().method_9207())));
        d.register(class_2170.method_9247("journal").executes(c -> open(c.getSource().method_9207())));
    }

    private static boolean storyMode() {
        return Mode.story() && FarLandsConfig.get().mode == FarLandsConfig.Mode.STORY;
    }

    private static String objective(PlayerProgress pr) {
        if (pr == null || pr.chapter == null) return null;
        List<Script.Step> steps = ChapterScripts.steps(pr.chapter);
        return pr.step >= 0 && pr.step < steps.size() ? steps.get(pr.step).objective() : null;
    }

    // ------------------------------------------------------------- menu

    static int open(class_3222 p) {
        if (!Mode.story()) {
            Txt.tell(p, Mode.smp() ? "The story isn't played on this map - /kits to pick a character and fight." : "The story is on the Story server - /story takes you there.", class_124.field_1080);
            return 0;
        }
        if (!storyMode()) {
            Txt.tell(p, "The story isn't running on this server (mode " + FarLandsConfig.get().mode + ").", class_124.field_1061);
            return 0;
        }
        PlayerProgress pr = StoryManager.progress(p);
        StoryCharacter pov = StoryManager.pov(pr);
        boolean leader = Party.isLeader(p);
        boolean paused = StoryManager.paused(pr);

        Gui g = new Gui("Story", 5, class_124.field_1076);

        // Status
        List<String> st = new ArrayList<>();
        st.add("Playing as: " + pov.displayName);
        if (!pr.started) st.add("Not started yet");
        else if (pr.finished) st.add("Finished!");
        else if (pr.chapter != null) {
            st.add(pr.chapter.part.title + ": " + pr.chapter.title);
            st.add("Step " + (pr.step + 1) + " / " + StoryDirector.stepCount(pr) + (paused ? "  (paused)" : ""));
            String obj = objective(pr);
            if (obj != null && !obj.isBlank()) st.add("▶ " + obj);
        }
        if (Party.inParty(p)) st.add(leader ? "You lead your party" : "Your leader " + Party.leader(p).method_7334().name() + " decides");
        g.set(13, Gui.glow(Gui.item(class_1802.field_8529, "Your story", class_124.field_1065, st.toArray(new String[0]))), null);

        if (!leader) {
            g.set(29, Gui.item(class_1802.field_8077, "The leader runs the story", class_124.field_1080,
                "Starting, pausing and chapters", "are up to " + Party.leader(p).method_7334().name() + "."), null);
        } else if (!pr.started || pr.finished) {
            g.set(29, Gui.item(class_1802.field_8137, pr.finished ? "Play again" : "Start the story", class_124.field_1060,
                pov == StoryCharacter.WEMMBU ? "Begin the main storyline as Wemmbu" : "Pick one of " + pov.displayName + "'s chapters"), pl -> {
                    pl.method_7346();
                    begin(pl);
                });
        } else if (paused) {
            g.set(29, Gui.item(class_1802.field_8137, "Continue", class_124.field_1060, "The mission starts over"), pl -> {
                pl.method_7346();
                Ready.gate(pl, "the mission", StoryManager::unpause);
            });
        } else {
            g.set(29, Gui.item(class_1802.field_8077, "Pause", class_124.field_1054, "Your progress is saved"), pl -> {
                pl.method_7346();
                StoryManager.pause(pl);
            });
            g.set(30, Gui.item(class_1802.field_8107, "Retry mission", class_124.field_1054, "Restart this mission"), pl -> {
                pl.method_7346();
                Ready.gate(pl, "a retry", StoryDirector::retry);
            });
            g.set(31, Gui.item(class_1802.field_8107, "Back to checkpoint", class_124.field_1054, "Return to your last checkpoint"), pl -> {
                pl.method_7346();
                if (!StoryDirector.resume(pl)) Txt.tell(pl, "No checkpoint yet.", class_124.field_1080);
            });
        }
        if (leader) g.set(33, Gui.item(class_1802.field_8529, "Chapters", class_124.field_1075, "Play any of " + pov.displayName + "'s chapters"), StoryMenu::chapters);
        g.set(g.bottom(2), Gui.item(class_1802.field_8575, "Characters", class_124.field_1065, "Choose who you play"), CharacterMenu::openFirst);
        g.set(g.bottom(4), Gui.item(class_1802.field_8529, "Story party", class_124.field_1060), Menus::party);
        g.set(g.bottom(6), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
        g.open(p);
        return 1;
    }

    /** Start for the character you play: Wemmbu = main storyline; others = their chapter list. */
    static void begin(class_3222 p) {
        if (!storyMode()) return;
        if (!Party.isLeader(p)) {
            Txt.tell(p, "Your party's leader starts the story.", class_124.field_1080);
            return;
        }
        PlayerProgress pr = StoryManager.progress(p);
        StoryCharacter pov = StoryManager.pov(pr);
        if (pov == StoryCharacter.WEMMBU) {
            java.util.function.Predicate<class_2168> op = class_2170.method_71774(class_2170.field_31839);
            if (StoryManager.shared() && !op.test(p.method_64396())) {
                Txt.tell(p, "Shared progression is on: only operators can start the server's story.", class_124.field_1061);
                return;
            }
            Ready.gate(p, "the story", StoryManager::start);
        } else {
            chapters(p);
        }
    }

    /** After a character pick (solo player or party leader): get them into the story. */
    static void afterPick(class_3222 p, StoryCharacter picked) {
        if (!storyMode() || !Party.isLeader(p)) return;
        PlayerProgress pr = StoryManager.progress(p);
        if (picked == null || picked == StoryCharacter.WEMMBU) {
            if (!pr.started || pr.finished) begin(p);
            else if (StoryManager.paused(pr)) Ready.gate(p, "the mission", StoryManager::unpause);
            else Txt.tell(p, "Your story continues: " + (pr.chapter != null ? pr.chapter.title : "") + ". /storymenu for more.", class_124.field_1076);
        } else {
            playAs(p, pr, picked);
        }
    }

    /**
     * Only Spoke and ClownPierce have missions of their own; every other character plays the
     * main-story missions they appear in, from their side. Put the player straight into one.
     */
    private static void playAs(class_3222 p, PlayerProgress pr, StoryCharacter c) {
        int[] n = CharacterMenu.counts(c);
        Txt.tell(p, n[0] > 0
            ? "\u2605 " + c.displayName + " HAS THEIR OWN STORY: " + n[0] + " mission" + (n[0] == 1 ? "" : "s") + " as " + c.displayName
                + " - starting it now. (Also in " + n[1] + " main-story missions.)"
            : c.displayName + " has no storyline of their own - you play the " + n[1] + " main-story missions " + c.displayName
                + " is in, from their side.", class_124.field_1076);
        // Already in a mission this character is part of: just keep playing it.
        if (pr.started && !pr.finished && pr.chapter != null && ChapterCast.playable(pr.chapter, c) && (n[0] == 0 || pr.chapter.playAs == c)) {
            if (StoryManager.paused(pr)) Ready.gate(p, "the mission", StoryManager::unpause);
            Txt.tell(p, "You play " + pr.chapter.title + " as " + c.displayName + ".", class_124.field_1076);
            return;
        }
        StoryChapter target = null;
        for (StoryChapter ch : StoryChapter.values()) {
            if (ch.playAs == c) {
                target = ch;
                break;
            }
        }
        if (target == null) {
            // the next main-story mission (from where they are) that this character is in
            List<StoryChapter> main = StoryChapter.story();
            int from = pr.chapter != null && main.contains(pr.chapter) ? main.indexOf(pr.chapter) : 0;
            for (int i = 0; i < main.size() && target == null; i++) {
                StoryChapter ch = main.get((from + i) % main.size());
                if (ch.playAs == null && ChapterCast.playable(ch, c)) target = ch;
            }
        }
        if (target == null || !StoryManager.maySkip(p)) {
            chapters(p);
            return;
        }
        jump(p, target);
    }

    /** Same list the J journal shows (journal order, party characters must fit the mission). */
    private static List<StoryChapter> missions(class_3222 p) {
        StoryCharacter pov = StoryManager.pov(StoryManager.progress(p));
        List<StoryChapter> out = new ArrayList<>();
        for (StoryChapter ch : pov == StoryCharacter.WEMMBU ? StoryChapter.story() : List.of(StoryChapter.values())) {
            if (ChapterCast.playable(ch, pov)) out.add(ch);
        }
        for (StoryCharacter c : Party.characters(p)) out.removeIf(ch -> !ChapterCast.playable(ch, c));
        out.sort(Comparator.<StoryChapter>comparingInt(ch -> bookOrder(ch.part)).thenComparingInt(Enum::ordinal));
        return out;
    }

    private static int bookOrder(StoryChapter.Part part) {
        return switch (part) {
            case M -> -1;
            case A -> 0;
            case K -> 1;
            case F -> 2;
            case L -> 3;
            case B -> 4;
            case C -> 5;
            default -> 6;
        };
    }

    static void chapters(class_3222 p) {
        chapters(p, 0);
    }

    private static void chapters(class_3222 p, int page) {
        PlayerProgress pr = StoryManager.progress(p);
        StoryCharacter pov = StoryManager.pov(pr);
        List<StoryChapter> list = missions(p);
        Gui g = new Gui(pov.displayName + "'s Missions", 6, class_124.field_1076);
        int per = g.innerCount(), pages = Math.max(1, (list.size() + per - 1) / per), pg = Math.max(0, Math.min(page, pages - 1));
        for (int i = 0; i < per && pg * per + i < list.size(); i++) {
            StoryChapter ch = list.get(pg * per + i);
            boolean cur = ch == pr.chapter && pr.started && !pr.finished;
            class_1799 it = Gui.item(cur ? class_1802.field_8137 : class_1802.field_8529, (cur ? "✔ " : "") + ch.title,
                cur ? class_124.field_1060 : class_124.field_1065, ch.part.title, cur ? "▶ You're here" : "▶ Click to play");
            if (cur) Gui.glow(it);
            g.set(g.inner(i), it, pl -> jump(pl, ch));
        }
        if (list.isEmpty()) g.set(22, Gui.item(class_1802.field_8077, "No chapters", class_124.field_1061,
            pov.displayName + " has no missions that fit", "everyone in your party."), null);
        if (pg > 0) g.set(g.bottom(0), Gui.item(class_1802.field_8107, "« Previous", class_124.field_1068), pl -> chapters(pl, pg - 1));
        if (pg < pages - 1) g.set(g.bottom(8), Gui.item(class_1802.field_8107, "Next »", class_124.field_1068), pl -> chapters(pl, pg + 1));
        g.set(g.bottom(4), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), StoryMenu::open);
        g.open(p);
    }

    /** Exactly the journal's "jump", with its checks. */
    private static void jump(class_3222 p, StoryChapter ch) {
        p.method_7346();
        if (!Party.isLeader(p)) {
            Txt.tell(p, "Your party's leader decides that (" + Party.leader(p).method_7334().name() + ").", class_124.field_1061);
            return;
        }
        PlayerProgress pr = StoryManager.progress(p);
        // Starting the very first chapter of the main story is always allowed; jumping elsewhere needs skipping on.
        boolean firstStart = !pr.started && ch == StoryChapter.story().get(0);
        if (firstStart) {
            Ready.gate(p, "the story", StoryManager::start);
            return;
        }
        if (!StoryManager.maySkip(p)) {
            Txt.tell(p, "Choosing chapters is turned off on this server (allowSkipping in the story config).", class_124.field_1061);
            return;
        }
        StoryCharacter pov = StoryManager.pov(pr);
        if (!ChapterCast.playable(ch, pov)) {
            Txt.tell(p, pov.displayName + " isn't in that mission.", class_124.field_1061);
            return;
        }
        for (StoryCharacter c : Party.characters(p)) {
            if (!ChapterCast.playable(ch, c)) {
                Txt.tell(p, c.displayName + " (in your party) isn't in that mission.", class_124.field_1061);
                return;
            }
        }
        Ready.gate(p, "\"" + ch.title + "\"", l -> {
            StoryManager.jump(l, ch);
            Txt.tell(l, "Now playing: " + ch.title, class_124.field_1076);
        });
    }

    // ------------------------------------------------- objective display

    /** Players without the mod have no objective HUD: show it above the hotbar. */
    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 40 != 0 || !storyMode() || SmpConfig.get().objectiveBar) return; // Guide shows it in a bar instead
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            boolean hasMod;
            try {
                hasMod = StoryEvents.canReceive(p);
            } catch (Throwable t) {
                hasMod = true;
            }
            if (hasMod) continue;
            PlayerProgress pr = StoryManager.progress(p);
            if (!pr.started || pr.finished || StoryManager.paused(pr) || pr.chapter == null) continue;
            String obj = objective(pr);
            if (obj == null || obj.isBlank()) continue;
            String last = LAST_OBJ.put(p.method_5667(), obj);
            if (!obj.equals(last) || ticks % 200 == 0) {
                p.method_7353(class_2561.method_43470("▶ " + obj).method_27692(class_124.field_1054), true);
            }
        }
    }
}
