package dev.unstablesmp;

import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.story.Party;
import java.nio.file.Path;
import net.minecraft.class_124;
import net.minecraft.class_1802;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/** /smpadmin with nothing after it: the same admin tools as a menu. */
final class AdminMenu {
    private AdminMenu() {}

    static int open(class_3222 p) {
        MinecraftServer server = p.method_51469().method_8503();
        Gui g = new Gui("Admin Panel", 6, class_124.field_1061);
        int i = 0;
        for (class_3222 o : server.method_3760().method_14571()) {
            if (i >= g.innerCount() - 7 || !Allies.real(server, o)) continue;
            String plays = "-";
            try {
                if (Mode.story()) {
                    StoryCharacter c = Party.character(o);
                    plays = c != null ? c.displayName : Party.inParty(o) && !Party.isLeader(o) ? "mission's own" : "leader/solo";
                }
            } catch (Throwable ignored) {
            }
            g.set(g.inner(i++), Gui.head(o.method_7334(), o.method_7334().name(), class_124.field_1068,
                "Plays: " + plays, "Finished story: " + (Shared.finishedStory(o.method_5667()) ? "yes" : "no"), "Click for actions"), pl -> player(pl, o));
        }
        // bottom row: 45..53
        g.set(45, Gui.glow(Gui.item(class_1802.field_8251, "Worlds", class_124.field_1075, "Playing: " + Mode.level() + " (" + Mode.current().name().toLowerCase() + ")",
            "Pick which world the server runs", "and what each world is")), Worlds::open);
        g.set(46, Gui.item(class_1802.field_8529, "Backup now", class_124.field_1060, "Zip the mod's data"), pl -> {
            Path z = Extras.backup(server, "manual");
            Txt.tell(pl, z != null ? "Backup saved: " + z.getFileName() : "Backup failed - see the log.", z != null ? class_124.field_1060 : class_124.field_1061);
        });
        g.set(47, Gui.item(class_1802.field_8674, "Reload config", class_124.field_1054, "config/unstablesmp.json"), pl -> {
            SmpConfig.load();
            Shared.reload(true);
            if (Mode.story()) Army.apply();
            Txt.tell(pl, "Config reloaded.", class_124.field_1060);
        });
        g.set(48, Gui.glow(Gui.item(class_1802.field_8782, "All settings", class_124.field_1065, "Every option of the mod")), pl -> Settings.server(pl, 0));
        g.set(49, Gui.item(class_1802.field_8077, "Close", class_124.field_1061), class_3222::method_7346);
        g.set(50, Gui.item(class_1802.field_8137, "Update & restart", class_124.field_1076, "Same as /update"), pl -> {
            pl.method_7346();
            server.method_3734().method_44252(pl.method_64396(), "update");
        });
        g.set(51, Gui.item(class_1802.field_8557, "Safe restart", class_124.field_1061, "Saves everything, 15s countdown"), pl -> {
            pl.method_7346();
            Restart.schedule(server, "Server restart");
        });
        if (Mode.smp()) g.set(52, Gui.glow(Gui.item(class_1802.field_8371, "SMP map", class_124.field_1061, "Bots, wars, places, map reset")), SmpAdmin::open);
        g.open(p);
        return 1;
    }

    private static void player(class_3222 p, class_3222 t) {
        Gui g = new Gui("Admin ┃ " + t.method_7334().name(), 3, class_124.field_1061);
        g.set(10, Gui.item(class_1802.field_8251, "Teleport to", class_124.field_1060), pl -> {
            pl.method_7346();
            pl.method_48105(t.method_51469(), t.method_23317(), t.method_23318(), t.method_23321(), java.util.Set.of(), pl.method_36454(), pl.method_36455(), true);
        });
        g.set(11, Gui.item(class_1802.field_8719, "Bring here", class_124.field_1060), pl -> {
            pl.method_7346();
            t.method_48105(pl.method_51469(), pl.method_23317(), pl.method_23318(), pl.method_23321(), java.util.Set.of(), t.method_36454(), t.method_36455(), true);
        });
        if (!Journey.kingdomsWorld()) {
            g.set(12, Gui.item(class_1802.field_8575, "Set character", class_124.field_1065, "Pick what " + t.method_7334().name() + " plays"), pl -> characters(pl, t, 0));
            g.set(13, Gui.item(class_1802.field_8077, "Remove from party", class_124.field_1061), pl -> {
                pl.method_7346();
                if (Party.inParty(t)) Party.leave(t);
                Txt.tell(pl, t.method_7334().name() + " is out of their party.", class_124.field_1060);
            });
        }
        boolean fin = Shared.finishedStory(t.method_5667());
        g.set(14, Gui.item(class_1802.field_8137, fin ? "Unmark story finished" : "Mark story finished", class_124.field_1054,
            "Opens / closes Unstable Kingdoms for them"), pl -> {
                if (fin) Shared.unmarkFinished(t.method_5667());
                else Shared.markFinished(t.method_5667());
                player(pl, t);
            });
        g.set(15, Gui.item(class_1802.field_8529, "Reset look", class_124.field_1080, "Back to automatic name + skin"), pl -> {
            Disguise.setOverride(t.method_5667(), null);
            Txt.tell(pl, t.method_7334().name() + " looks like their character again.", class_124.field_1060);
        });
        g.set(22, Gui.item(class_1802.field_8107, "Back", class_124.field_1080), AdminMenu::open);
        g.open(p);
    }

    private static void characters(class_3222 p, class_3222 t, int page) {
        StoryCharacter[] all = StoryCharacter.values();
        Gui g = new Gui("Set " + t.method_7334().name() + "'s character", 6, class_124.field_1065);
        int per = g.innerCount(), pages = (all.length + per - 1) / per, pg = Math.max(0, Math.min(page, pages - 1));
        for (int i = 0; i < per && pg * per + i < all.length; i++) {
            StoryCharacter c = all[pg * per + i];
            net.minecraft.class_1799 head = Gui.skinHead(c.ign);
            head.method_57379(net.minecraft.class_9334.field_49631, Gui.title(c.displayName, class_124.field_1065));
            g.set(g.inner(i), head, pl -> {
                pl.method_7346();
                CharacterMenu.set(t, c);
                Txt.tell(pl, t.method_7334().name() + " now plays " + c.displayName + ".", class_124.field_1060);
            });
        }
        if (pg > 0) g.set(g.bottom(2), Gui.item(class_1802.field_8107, "Previous page", class_124.field_1080), pl -> characters(pl, t, pg - 1));
        if (pg < pages - 1) g.set(g.bottom(6), Gui.item(class_1802.field_8107, "Next page", class_124.field_1080), pl -> characters(pl, t, pg + 1));
        g.set(g.bottom(4), Gui.item(class_1802.field_8077, "None (mission's own)", class_124.field_1061), pl -> {
            pl.method_7346();
            CharacterMenu.set(t, null);
        });
        g.open(p);
    }
}
