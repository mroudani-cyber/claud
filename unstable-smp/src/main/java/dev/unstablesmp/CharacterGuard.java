package dev.unstablesmp;

import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.integration.VexBotBridge;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryCast;
import dev.unstablefarlands.story.StoryChapter;
import dev.unstablefarlands.story.StoryManager;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * Keeps every player the character they picked, for the whole storyline - solo, party
 * leaders and party members alike.
 *
 * Two things went wrong in the story before:
 *  - picking a character while a mission was already running (the picker opens right after
 *    joining, or a pick from /characters or the journal mid-mission) left the mission built
 *    for the old character: you kept Wemmbu's place and kit, and your new character walked
 *    around as a bot until you rejoined or it died. Now the mission restarts at once, built
 *    for the character you play.
 *  - the character you play could still be spawned as a bot next to you (a second Eggchan,
 *    a leftover Wemmbu stand-in). Now that bot is removed - and for a party member, they take
 *    its place, kit and all, the moment it appears.
 */
final class CharacterGuard {
    /** player -> "chapter|character" seen last second, while a mission runs. */
    private static final Map<UUID, String> STATE = new HashMap<>();
    private static long ticks;
    private static Method takeOverNow;
    private static boolean noTakeOver;

    private CharacterGuard() {}

    /** The character this player is playing right now, or null (watching / no mission). */
    static StoryCharacter playing(class_3222 p) {
        if (Party.inParty(p) && !Party.isLeader(p)) return Party.takesOver(p) && !Party.spectating(p) ? Party.character(p) : null;
        PlayerProgress pr = StoryManager.progress(p);
        if (pr == null || pr.chapter == null) return null;
        return pr.chapter.playAs != null ? pr.chapter.playAs : StoryManager.pov(pr);
    }

    static void tick(MinecraftServer server) {
        if (++ticks % 20 != 0 || !Mode.story()) return;
        Set<UUID> seen = new HashSet<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!Allies.real(server, p)) continue;
            UUID id = p.method_5667();
            seen.add(id);
            try {
                check(server, p);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("Character check for {} failed: {}", p.method_7334().name(), t.toString());
            }
        }
        STATE.keySet().retainAll(seen);
    }

    private static void check(MinecraftServer server, class_3222 p) {
        UUID id = p.method_5667();
        boolean leader = !Party.inParty(p) || Party.isLeader(p);
        PlayerProgress pr = StoryManager.progress(p);
        boolean running = pr != null && pr.started && !pr.finished && pr.chapter != null && !StoryManager.paused(pr)
            && pr.chapter.part != StoryChapter.Part.P;
        if (!running) {
            STATE.remove(id);
            return;
        }
        StoryCharacter c = playing(p);
        String key = pr.chapter.id() + "|" + (c == null ? "" : c.id());
        String old = STATE.put(id, key);
        // The character changed in the middle of a mission: rebuild the mission for them.
        if (leader && old != null && old.startsWith(pr.chapter.id() + "|") && !old.equals(key) && c != null) {
            Txt.tell(p, "You play " + c.displayName + " now - restarting " + pr.chapter.title + " as " + c.displayName + ".", class_124.field_1076);
            UnstableSmp.LOG.info("[Characters] {} switched to {} during {} - restarting it", p.method_7334().name(), c.ign, pr.chapter.id());
            StoryManager.jump(p, pr.chapter);
            STATE.put(id, pr.chapter.id() + "|" + c.id());
            return;
        }
        if (c == null) return;
        // A party member steps into their character's place as soon as its bot is out.
        if (!leader) takeOver(p);
        // Whoever plays a character: that character must not also be a bot.
        class_3222 bot = VexBotBridge.bot(server, c.ign);
        if (bot != null && bot != p && StoryCast.spawned().contains(c.ign)) {
            StoryCast.despawn(server, c.ign);
            UnstableSmp.LOG.info("[Characters] removed the {} bot - {} plays {}", c.ign, p.method_7334().name(), c.ign);
        }
    }

    private static void takeOver(class_3222 p) {
        if (noTakeOver) return;
        try {
            if (takeOverNow == null) {
                takeOverNow = Party.class.getDeclaredMethod("takeOverNow", class_3222.class);
                takeOverNow.setAccessible(true);
            }
            takeOverNow.invoke(null, p);
        } catch (Throwable t) {
            noTakeOver = true;
            UnstableSmp.LOG.warn("Party take-over unavailable: {}", t.toString());
        }
    }
}
