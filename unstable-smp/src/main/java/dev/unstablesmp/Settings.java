package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import java.lang.reflect.Field;
import net.minecraft.class_124;
import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;

/**
 * /settings: each player's own toggles (saved), and for operators every server option from
 * config/unstablesmp.json as buttons - changes are saved to the file and apply at once.
 */
final class Settings {
    private Settings() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("settings").executes(c -> open(c.getSource().method_9207())));
    }

    private static boolean op(class_3222 p) {
        return class_2170.method_71774(class_2170.field_31839).test(p.method_64396());
    }

    // ------------------------------------------------------------------ player page

    private static final Object[][] MINE = {
        {Prefs.SIDEBAR, class_1802.field_8407, "Sidebar", "The scoreboard on the right"},
        {Prefs.BAR, class_1802.field_8251, "Objective bar", "Story objective at the top of the screen", "(only without the mod on your game)"},
        {Prefs.TITLES, class_1802.field_8529, "Mission titles", "Big titles when a mission starts or ends"},
        {Prefs.TPA, class_1802.field_8634, "Teleport requests", "Let others send you /tpa and /tpahere"},
        {Prefs.FINDER, class_1802.field_8575, "Party join requests", "Let others ask to join your party (/parties)"},
        {Prefs.ARENA, class_1802.field_8371, "Arena fight messages", "Who beat who in the colosseum"},
        {Prefs.SOUNDS, class_1802.field_8643, "Menu sounds", "Clicks and dings in menus"},
    };

    static int open(class_3222 p) {
        Gui g = new Gui("Settings", 4, class_124.field_1075);
        int i = 0;
        for (Object[] row : MINE) {
            String key = (String) row[0];
            boolean on = Prefs.on(p.method_5667(), key);
            String[] lore = new String[row.length - 2];
            for (int k = 3; k < row.length; k++) lore[k - 3] = (String) row[k];
            lore[lore.length - 1] = "Click to turn " + (on ? "off" : "on");
            class_1799 it = Gui.item((class_1792) row[1], row[2] + ": " + (on ? "ON" : "OFF"), on ? class_124.field_1060 : class_124.field_1061, lore);
            g.set(g.inner(i++), on ? Gui.glow(it) : it, pl -> {
                boolean now = Prefs.toggle(pl.method_5667(), key);
                if (key.equals(Prefs.SIDEBAR) && !now) Sidebar.hide(pl);
                open(pl);
            });
        }
        boolean afk = Essentials.afk(p.method_5667());
        g.set(g.inner(7), Gui.item(class_1802.field_8557, "AFK: " + (afk ? "YES" : "no"), afk ? class_124.field_1054 : class_124.field_1080,
            "AFK players don't hold up ready checks", "Click to switch - /afk"), pl -> {
                pl.method_7346();
                pl.method_51469().method_8503().method_3734().method_44252(pl.method_64396(), "afk");
            });
        g.set(g.inner(8), Gui.item(class_1802.field_8789, "Homes", class_124.field_1065, "/sethome [name], /home [name], /homes"), pl -> {
            pl.method_7346();
            pl.method_51469().method_8503().method_3734().method_44252(pl.method_64396(), "homes");
        });
        if (op(p)) g.set(g.bottom(4), Gui.glow(Gui.item(class_1802.field_8782, "Server settings", class_124.field_1061, "Every option of the server", "Operators only")), Settings::server);
        g.set(g.bottom(8), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
        g.open(p);
        return 1;
    }

    // ------------------------------------------------------------------ server page (operators)

    /** field, icon, title, description, values to cycle through (ints) */
    private static final Object[][] SERVER = {
        {"essentials", class_1802.field_8789, "Essentials", "/spawn /home /tpa /back /afk"},
        {"protectBuilds", class_1802.field_8782, "Protect arena + lobby", "Only operators build there"},
        {"protectPartyAndAllies", class_1802.field_8255, "Ally protection", "Allies can't hurt each other"},
        {"partyFriendlyFire", class_1802.field_8845, "Party friendly fire", "Party members can hit each other", "(never deadly)"},
        {"allowArenaDuels", class_1802.field_8371, "Story arena duels", "Allies can fight in the story's arena"},
        {"characterLook", class_1802.field_8575, "Character look", "Players look like their character"},
        {"sidebar", class_1802.field_8407, "Sidebar", "Scoreboard for everyone"},
        {"missionTitles", class_1802.field_8529, "Mission titles", "Start / complete titles and results"},
        {"readyCheck", class_1802.field_8839, "Ready check", "Party gets READY / NOT YET before a mission"},
        {"objectiveBar", class_1802.field_8251, "Objective bar", "For players without the mod"},
        {"saveParties", class_1802.field_8674, "Save parties", "Parties survive restarts"},
        {"autoUpdate", class_1802.field_8668, "Auto-update", "Download new versions by itself"},
        {"armyPercent", class_1802.field_8371, "Army size %", "Story crowds and waves", new int[] {100, 125, 150, 200, 250, 300}},
        {"soldiersPerSide", class_1802.field_8255, "Soldiers per side", "Alive at once on each side", new int[] {15, 20, 30, 40, 60}},
        {"activeSoldiers", class_1802.field_8845, "Fighting soldiers", "Lower it if the server lags", new int[] {24, 30, 40, 60, 80}},
        {"armyPerExtraPlayer", class_1802.field_8575, "Army +% per player", "Extra per extra party member", new int[] {0, 10, 15, 25, 50}},
        {"bossExtraTotemsPerPlayer", class_1802.field_8288, "Boss totems / player", "Extra boss totems per party member", new int[] {0, 1, 2, 3}},
        {"maxHomes", class_1802.field_8789, "Homes per player", "/sethome limit", new int[] {0, 1, 3, 5, 10}},
        {"teleportDelay", class_1802.field_8557, "Teleport countdown (s)", "Stand still before teleporting", new int[] {0, 3, 5, 10}},
        {"combatTagSeconds", class_1802.field_8845, "Combat tag (s)", "No teleporting after a PvP hit", new int[] {0, 10, 15, 30}},
        {"afkMinutes", class_1802.field_8557, "AFK after (min)", "Mark players AFK", new int[] {0, 5, 10, 15}},
    };

    static void server(class_3222 p) {
        if (!op(p)) return;
        SmpConfig cfg = SmpConfig.get();
        Gui g = new Gui("Server settings", 6, class_124.field_1061);
        int i = 0;
        for (Object[] row : SERVER) {
            String field = (String) row[0];
            try {
                Field f = SmpConfig.class.getField(field);
                class_1799 it;
                if (f.getType() == boolean.class) {
                    boolean on = f.getBoolean(cfg);
                    it = Gui.item((class_1792) row[1], row[2] + ": " + (on ? "ON" : "OFF"), on ? class_124.field_1060 : class_124.field_1061,
                        (String) row[3], "Click to turn " + (on ? "off" : "on"));
                    if (on) it = Gui.glow(it);
                } else {
                    int v = f.getInt(cfg);
                    it = Gui.item((class_1792) row[1], row[2] + ": " + v, class_124.field_1065, (String) row[3], "Click for the next value");
                }
                g.set(g.inner(i++), it, pl -> change(pl, row));
            } catch (Exception e) {
                UnstableSmp.LOG.warn("Settings: no option {}", field);
            }
        }
        g.set(g.bottom(2), Gui.item(class_1802.field_8674, "Reload from file", class_124.field_1054, "After editing config/unstablesmp.json"), pl -> {
            pl.method_51469().method_8503().method_3734().method_44252(pl.method_64396(), "smpadmin reload");
            server(pl);
        });
        g.set(g.bottom(6), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Settings::open);
        g.open(p);
    }

    private static void change(class_3222 p, Object[] row) {
        if (!op(p)) return;
        SmpConfig cfg = SmpConfig.get();
        try {
            Field f = SmpConfig.class.getField((String) row[0]);
            String shown;
            if (f.getType() == boolean.class) {
                f.setBoolean(cfg, !f.getBoolean(cfg));
                shown = f.getBoolean(cfg) ? "ON" : "OFF";
            } else {
                int[] vals = (int[]) row[4];
                int cur = f.getInt(cfg), next = vals[0];
                for (int v : vals) if (v > cur) {
                    next = v;
                    break;
                }
                f.setInt(cfg, next);
                shown = String.valueOf(next);
            }
            SmpConfig.save();
            if (!Journey.kingdomsWorld()) Army.apply();
            UnstableSmp.LOG.info("[Settings] {} set {} to {}", p.method_7334().name(), row[0], shown);
            Txt.tell(p, row[2] + " is now " + shown + " (saved).", class_124.field_1060);
        } catch (Exception e) {
            Txt.tell(p, "Couldn't change that: " + e.getMessage(), class_124.field_1061);
        }
        server(p);
    }
}
