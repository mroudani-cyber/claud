package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryManager;
import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * Click menus for everything social, so nobody has to remember commands:
 *   /menu      the hub
 *   /storyparty  your story party (members, invites, leave, kick)
 *   /allies      your allies (add, accept, remove)
 * Every button calls the same code as the commands (the story's own Party.*,
 * and /ally), so the menus can't do anything the story wouldn't allow.
 */
final class Menus {
    private Menus() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("menu").executes(c -> hub(c.getSource().method_9207())));
        // Not "/party": Unstable Kingdoms has its own /party.
        d.register(class_2170.method_9247("storyparty").executes(c -> party(c.getSource().method_9207())));
    }

    private static MinecraftServer server(class_3222 p) {
        return p.method_51469().method_8503();
    }

    // ------------------------------------------------------------------ hub

    static int hub(class_3222 p) {
        boolean k = Journey.kingdomsWorld();
        Gui g = new Gui("Unstable SMP" + (k ? " \u2503 Kingdoms" : " \u2503 Story"), 3, class_124.field_1065);
        if (!k) {
            g.set(10, Gui.item(class_1802.field_8575, "Characters", class_124.field_1065, "Choose who you play"), CharacterMenu::openFirst);
            g.set(11, Gui.item(class_1802.field_8529, "Story", class_124.field_1076, "Start, continue, chapters", "Your story: " + storyState(p)), StoryMenu::open);
            g.set(12, Gui.item(class_1802.field_8529, "Party", class_124.field_1060, partyLine(p), "Play the story together"), Menus::party);
            g.set(16, Gui.item(class_1802.field_8137, "Go to Unstable Kingdoms", class_124.field_1076,
                "After the story", "Your story: " + storyState(p)), pl -> {
                    pl.method_7346();
                    Journey.toKingdoms(pl);
                });
        } else {
            g.set(16, Gui.item(class_1802.field_8137, "Go to Unstable Story", class_124.field_1076, "Back to the story"), pl -> {
                pl.method_7346();
                Journey.toStory(pl);
            });
        }
        if (!k) g.set(15, Gui.item(class_1802.field_8719, "Party Finder", class_124.field_1060, "Join a party that's playing", "Click to browse - /parties"), Finder::open);
        if (!k) g.set(13, Gui.item(class_1802.field_8371, "Squad orders", class_124.field_1065, "Follow, go there, charge, guard", "Same as the G key - /squad"), SquadMenu::open);
        g.set(14, Gui.item(class_1802.field_8107, "Allies", class_124.field_1075,
            Shared.allies(p.method_5667()).size() + " allies", "No friendly fire, both worlds"), Menus::allies);
        g.set(22, Gui.item(class_1802.field_8077, "Close", class_124.field_1061), class_3222::method_7346);
        if (Builder.has("lobby")) g.set(21, Gui.item(class_1802.field_8251, "Lobby", class_124.field_1068, "The spawn piazza", "Click to go - /lobby"), pl -> Builder.warp(pl, "lobby"));
        if (Builder.has("arena")) g.set(23, Gui.item(class_1802.field_8371, "Arena", class_124.field_1061, "The colosseum and castle", "Click to go - /arena"), pl -> Builder.warp(pl, "arena"));
        g.open(p);
        return 1;
    }

    private static String storyState(class_3222 p) {
        try {
            PlayerProgress pr = StoryManager.progress(p);
            if (pr.finished) return "finished";
            if (!pr.started) return "not started";
            return pr.chapter != null ? pr.chapter.title : "in progress";
        } catch (Throwable t) {
            return "?";
        }
    }

    private static String partyLine(class_3222 p) {
        if (!Party.inParty(p)) return "Not in a party";
        return "Party of " + Party.online(p).size() + " online, leader " + Party.leader(p).method_7334().name();
    }

    // ---------------------------------------------------------------- party

    static int party(class_3222 p) {
        if (Journey.kingdomsWorld()) {
            Txt.tell(p, "Story parties are on the Story server. In the Kingdoms, use the Kingdoms /party - and /allies works everywhere.", class_124.field_1080);
            return 0;
        }
        boolean in = Party.inParty(p), lead = Party.isLeader(p);
        Gui g = new Gui(in ? "Your Party" : "Party \u2503 Solo", 6, class_124.field_1060);

        // Members (online ones from the story; leader first).
        int slot = 0;
        if (in) {
            class_3222 leader = Party.leader(p);
            for (class_3222 m : Party.online(p)) {
                if (slot >= 14) break;
                boolean isLeader = m == leader;
                String role = isLeader ? "Leader" : "Member";
                String plays = isLeader ? "Story: " + storyState(m) : (Party.character(m) != null ? "Plays " + Party.character(m).displayName : "Plays the mission's character");
                if (lead && m != p) {
                    g.set(g.inner(slot++), Gui.head(m.method_7334(), m.method_7334().name(), class_124.field_1060, role, plays, "Click to remove from party"),
                        pl -> confirmKick(pl, m));
                } else {
                    g.set(g.inner(slot++), Gui.head(m.method_7334(), m.method_7334().name() + (m == p ? " (you)" : ""), isLeader ? class_124.field_1065 : class_124.field_1060, role, plays), null);
                }
            }
        } else {
            g.set(22, Gui.item(class_1802.field_8529, "You play solo", class_124.field_1080,
                "Your story progress is your own.", "Invite friends, or accept an invite,", "to play the story together."), null);
        }

        // Open invites to me (from the story's own invite list).
        int inv = 21;
        for (UUID from : invitesTo(p)) {
            class_3222 f = server(p).method_3760().method_14602(from);
            if (f == null || inv > 27) continue;
            g.set(g.inner(inv++), Gui.head(f.method_7334(), "Invite from " + f.method_7334().name(), class_124.field_1065, "Click to join their party",
                in ? "(you'll leave your current party)" : "Their story becomes yours"), pl -> {
                    pl.method_7346();
                    Party.join(pl, f);
                });
        }

        if (!in || lead) g.set(g.bottom(1), Gui.item(class_1802.field_8107, "Invite players", class_124.field_1060, "Pick an online player"), Menus::invitePage);
        g.set(g.bottom(3), Gui.item(class_1802.field_8575, "Characters", class_124.field_1065, "Choose who you play"), CharacterMenu::openFirst);
        if (in) g.set(g.bottom(5), Gui.item(class_1802.field_8077, "Leave party", class_124.field_1061, "Back to your own story"), pl -> {
            pl.method_7346();
            Party.leave(pl);
        });
        g.set(g.bottom(4), Gui.item(class_1802.field_8529, "Party chat", class_124.field_1075, "/pc <message>"), null);
        g.set(g.bottom(7), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
        g.open(p);
        return 1;
    }

    private static void confirmKick(class_3222 p, class_3222 target) {
        Gui g = new Gui("Remove " + target.method_7334().name() + "?", 1, class_124.field_1061);
        g.set(2, Gui.item(class_1802.field_8077, "Yes, remove " + target.method_7334().name(), class_124.field_1061), pl -> {
            Party.kick(pl, target);
            party(pl);
        });
        g.set(6, Gui.item(class_1802.field_8137, "No, back", class_124.field_1080), Menus::party);
        g.open(p);
    }

    private static void invitePage(class_3222 p) {
        Gui g = new Gui("Invite to Party", 6, class_124.field_1060);
        int slot = 0;
        for (class_3222 o : server(p).method_3760().method_14571()) {
            if (o == p || !Allies.real(server(p), o) || Party.inParty(o)) continue;
            if (slot >= g.innerCount()) break;
            g.set(g.inner(slot++), Gui.head(o.method_7334(), o.method_7334().name(), class_124.field_1060, "Story: " + storyState(o), "Click to invite"), pl -> {
                Party.invite(pl, o);
                party(pl);
            });
        }
        if (slot == 0) g.set(22, Gui.item(class_1802.field_8529, "Nobody to invite", class_124.field_1080, "Everyone online is already in a party."), null);
        g.set(g.bottom(4), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::party);
        g.open(p);
    }

    @SuppressWarnings("unchecked")
    private static List<UUID> invitesTo(class_3222 p) {
        List<UUID> out = new ArrayList<>();
        try {
            Field f = Party.class.getDeclaredField("INVITES");
            f.setAccessible(true);
            Object[] inv = ((Map<UUID, Object[]>) f.get(null)).get(p.method_5667());
            if (inv != null && (Long) inv[1] > System.currentTimeMillis()) out.add((UUID) inv[0]);
        } catch (Throwable ignored) {
        }
        return out;
    }

    // --------------------------------------------------------------- allies

    static int allies(class_3222 p) {
        Gui g = new Gui("Your Allies", 6, class_124.field_1075);
        int slot = 0;
        for (UUID id : Shared.allies(p.method_5667())) {
            if (slot >= 14) break;
            class_3222 a = server(p).method_3760().method_14602(id);
            String name = Shared.name(id);
            var item = a != null
                ? Gui.head(a.method_7334(), name, class_124.field_1060, "Online", "Click to remove")
                : Gui.head(name, name, class_124.field_1080, "Offline", "Click to remove");
            g.set(g.inner(slot++), item, pl -> confirmUnally(pl, id, name));
        }
        if (slot == 0) g.set(22, Gui.item(class_1802.field_8529, "No allies yet", class_124.field_1080,
            "Allies can't hurt each other,", "in the Story and in the Kingdoms."), null);

        int req = 21;
        for (UUID from : Allies.requestsTo(p)) {
            class_3222 f = server(p).method_3760().method_14602(from);
            if (f == null || req > 27) continue;
            g.set(g.inner(req++), Gui.head(f.method_7334(), "Request from " + f.method_7334().name(), class_124.field_1065, "Click to accept"), pl -> {
                Allies.accept(pl, f);
                allies(pl);
            });
        }
        g.set(g.bottom(1), Gui.item(class_1802.field_8107, "Add an ally", class_124.field_1060, "Pick an online player"), Menus::allyPage);
        g.set(g.bottom(7), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
        g.open(p);
        return 1;
    }

    private static void confirmUnally(class_3222 p, UUID id, String name) {
        Gui g = new Gui("Unally " + name + "?", 1, class_124.field_1061);
        g.set(2, Gui.item(class_1802.field_8077, "Yes, end the alliance", class_124.field_1061), pl -> {
            Allies.remove(pl, name);
            allies(pl);
        });
        g.set(6, Gui.item(class_1802.field_8137, "No, back", class_124.field_1080), Menus::allies);
        g.open(p);
    }

    private static void allyPage(class_3222 p) {
        Gui g = new Gui("Ally Request", 6, class_124.field_1075);
        int slot = 0;
        for (class_3222 o : server(p).method_3760().method_14571()) {
            if (o == p || !Allies.real(server(p), o) || Shared.allied(p.method_5667(), o.method_5667())) continue;
            if (slot >= g.innerCount()) break;
            g.set(g.inner(slot++), Gui.head(o.method_7334(), o.method_7334().name(), class_124.field_1060, "Click to send an ally request"), pl -> {
                Allies.request(pl, o);
                allies(pl);
            });
        }
        if (slot == 0) g.set(22, Gui.item(class_1802.field_8529, "Nobody new online", class_124.field_1080), null);
        g.set(g.bottom(4), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::allies);
        g.open(p);
    }
}
