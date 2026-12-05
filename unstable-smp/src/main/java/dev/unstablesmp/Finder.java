package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.story.ChapterCast;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryManager;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * Party finder: /parties lists every party (leader, mission, members, characters still
 * free in that mission). Click one to ask to join; the leader gets [INVITE].
 * Leaders can close their party with /parties close (and /parties open).
 */
final class Finder {
    private static final Set<UUID> CLOSED = new HashSet<>();
    private static final Map<String, Long> ASKED = new HashMap<>(); // "from>leader" -> time

    private Finder() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("parties").executes(c -> open(c.getSource().method_9207()))
            .then(class_2170.method_9247("close").executes(c -> setOpen(c.getSource().method_9207(), false)))
            .then(class_2170.method_9247("open").executes(c -> setOpen(c.getSource().method_9207(), true))));
    }

    private static int setOpen(class_3222 p, boolean open) {
        if (!Party.inParty(p) || !Party.isLeader(p)) {
            Txt.tell(p, "Only a party leader can do that.", class_124.field_1061);
            return 0;
        }
        if (open) CLOSED.remove(p.method_5667());
        else CLOSED.add(p.method_5667());
        Txt.tell(p, open ? "Your party is open - others can ask to join in /parties." : "Your party is closed - it's hidden in /parties.", class_124.field_1060);
        return 1;
    }

    static int open(class_3222 p) {
        if (Journey.kingdomsWorld()) {
            Txt.tell(p, "Story parties are on the Unstable Story server.", class_124.field_1080);
            return 0;
        }
        MinecraftServer server = p.method_51469().method_8503();
        Gui g = new Gui("Party Finder", 6, class_124.field_1060);
        int i = 0;
        Set<UUID> seen = new HashSet<>();
        for (class_3222 o : server.method_3760().method_14571()) {
            if (i >= g.innerCount() || !Allies.real(server, o)) continue;
            try {
                if (!Party.inParty(o) || !Party.isLeader(o) || !seen.add(o.method_5667()) || CLOSED.contains(o.method_5667())) continue;
                g.set(g.inner(i++), entry(o), pl -> ask(pl, o));
            } catch (Throwable ignored) {
            }
        }
        if (i == 0) {
            g.set(22, Gui.item(class_1802.field_8529, "No open parties right now", class_124.field_1080,
                "Start one: invite friends from /storyparty", "Leaders hide theirs with /parties close"), null);
        }
        g.set(g.bottom(3), Gui.item(class_1802.field_8107, "My party", class_124.field_1060, "Invite players, members, characters"), Menus::party);
        g.set(g.bottom(5), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
        g.open(p);
        return 1;
    }

    private static net.minecraft.class_1799 entry(class_3222 leader) {
        List<String> lore = new ArrayList<>();
        PlayerProgress pr = StoryManager.progress(leader);
        List<class_3222> members = Party.online(leader);
        StoryCharacter pov = pr.chapter != null && pr.chapter.playAs != null ? pr.chapter.playAs : StoryManager.pov(pr);
        lore.add("Mission: " + (pr.finished ? "story finished" : !pr.started || pr.chapter == null ? "not started" : pr.chapter.title));
        lore.add("Leader plays: " + pov.displayName);
        StringBuilder names = new StringBuilder();
        Set<StoryCharacter> taken = new LinkedHashSet<>();
        taken.add(pov);
        for (class_3222 m : members) {
            names.append(names.length() > 0 ? ", " : "").append(m.method_7334().name());
            StoryCharacter c = Party.character(m);
            if (c != null) taken.add(c);
        }
        lore.add("Members (" + members.size() + "): " + names);
        if (pr.started && !pr.finished && pr.chapter != null) {
            List<String> free = new ArrayList<>();
            try {
                for (StoryCharacter c : ChapterCast.of(pr.chapter)) {
                    if (!taken.contains(c) && free.size() < 6) free.add(c.displayName);
                }
            } catch (Throwable ignored) {
            }
            if (!free.isEmpty()) lore.add("Free characters: " + String.join(", ", free));
        }
        lore.add("Click to ask to join");
        return Gui.head(leader.method_7334(), leader.method_7334().name() + "'s party", class_124.field_1060, lore.toArray(new String[0]));
    }

    private static void ask(class_3222 p, class_3222 leader) {
        p.method_7346();
        if (Party.inParty(p)) {
            Txt.tell(p, "Leave your party first (/storyparty).", class_124.field_1061);
            return;
        }
        if (!Prefs.on(leader.method_5667(), Prefs.FINDER)) {
            Txt.tell(p, leader.method_7334().name() + " isn't taking join requests right now.", class_124.field_1061);
            return;
        }
        String k = p.method_5667() + ">" + leader.method_5667();
        long now = System.currentTimeMillis();
        if (now - ASKED.getOrDefault(k, 0L) < 30_000) {
            Txt.tell(p, "You already asked - give " + leader.method_7334().name() + " a moment.", class_124.field_1080);
            return;
        }
        ASKED.put(k, now);
        leader.method_64398(Txt.text("» " + p.method_7334().name() + " wants to join your party. ", class_124.field_1065)
            .method_10852(Txt.button("[INVITE]", "/flstory party invite " + p.method_7334().name(), class_124.field_1060)));
        Txt.tell(p, "Asked " + leader.method_7334().name() + " - you'll get an invite with a [JOIN] button.", class_124.field_1060);
    }
}
