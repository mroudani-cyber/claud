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

    /** Nicer names and a line of help for the options; anything else shows its config name. */
    private static final java.util.Map<String, String[]> INFO = new java.util.HashMap<>();
    private static final java.util.Map<String, int[]> STEPS = new java.util.HashMap<>();

    private static void info(String f, String title, String help, int... steps) {
        INFO.put(f, new String[] {title, help});
        if (steps.length > 0) STEPS.put(f, steps);
    }

    static {
        info("essentials", "Essentials", "/spawn /home /tpa /back /afk");
        info("protectBuilds", "Protect arena + lobby", "Only operators build there");
        info("protectPartyAndAllies", "Ally protection", "Allies can't hurt each other");
        info("partyFriendlyFire", "Party friendly fire", "Party members can hit (never deadly)");
        info("allowArenaDuels", "Story arena duels", "Allies can fight in the story's arena");
        info("characterLook", "Character look", "Players look like their character");
        info("sidebar", "Sidebar", "Scoreboard for everyone");
        info("missionTitles", "Mission titles", "Start / complete titles and results");
        info("readyCheck", "Ready check", "READY / NOT YET before a mission");
        info("objectiveBar", "Objective bar", "For players without the mod");
        info("saveParties", "Save parties", "Parties survive restarts");
        info("autoUpdate", "Auto-update", "Download new versions by itself");
        info("updatePrereleases", "Test versions", "Also take pre-releases");
        info("requireStoryForKingdoms", "Story before Kingdoms", "Kingdoms only after finishing the story");
        info("armyPercent", "Army size %", "Story crowds and waves", 100, 125, 150, 200, 250, 300);
        info("soldiersPerSide", "Soldiers per side", "Alive at once on each side", 15, 20, 30, 40, 60);
        info("activeSoldiers", "Fighting soldiers", "Lower it if the server lags", 24, 30, 40, 60, 80);
        info("armyPerExtraPlayer", "Army +% per player", "Extra per extra party member", 0, 10, 15, 25, 50);
        info("bossExtraTotemsPerPlayer", "Boss totems / player", "Extra boss totems per member", 0, 1, 2, 3);
        info("bossExtraTotemsMax", "Boss totems max", "Cap on extra boss totems", 0, 3, 6, 10);
        info("backupsToKeep", "Backups kept", "Newest backups kept", 5, 10, 20, 50);
        info("maxHomes", "Homes per player", "/sethome limit", 0, 1, 3, 5, 10);
        info("teleportDelay", "Teleport countdown (s)", "Stand still before teleporting", 0, 3, 5, 10);
        info("teleportCooldown", "Teleport cooldown (s)", "Between two teleports", 0, 5, 15, 30, 60);
        info("combatTagSeconds", "Combat tag (s)", "No teleporting after a PvP hit", 0, 10, 15, 30);
        info("tpaTimeout", "/tpa expires (s)", "Requests time out", 30, 60, 120);
        info("afkMinutes", "AFK after (min)", "Mark players AFK", 0, 5, 10, 15);
        info("menuClickCooldownMs", "Menu click cooldown (ms)", "Stops spam-clicking", 0, 150, 250, 500);
        info("mapResetDays", "Map reset (days)", "SMP map back to its original", 0, 1, 2, 3, 4, 7, 14);
        info("kitCooldownMinutes", "Kit cooldown (min)", "Between two /kits", 0, 1, 3, 5, 10, 30);
        info("weaponCooldownSeconds", "Cannon cooldown (s)", "Orbital, wither, wolf, arrow", 5, 10, 20, 30, 60);
        info("orbitalPower", "Orbital strike size", "TNT rings of an orbital strike", 2, 4, 6, 8, 10);
        info("warArmySize", "War army size", "Bots on each side of a war", 0, 5, 10, 15, 20, 30);
        info("warMinutes", "War length (min)", "A war ends after this", 3, 5, 10, 15);
        info("citizenBots", "Citizen bots", "Poor players living on the map", 0, 3, 5, 10, 15, 20);
        info("roamerBots", "Strong roaming bots", "Geared bots travelling the map", 0, 1, 2, 3, 5, 8);
        info("roamersAttack", "Roamers attack players", "Strong bots fight players they meet");
        info("smpCannonsBreakBlocks", "Cannons break blocks", "Orbital / wither damage the map");
    }

    private static final int[] DEFAULT_STEPS = {0, 1, 2, 3, 5, 10, 15, 20, 30, 50, 100, 150, 200, 300};

    static void server(class_3222 p) {
        server(p, 0);
    }

    /** Every boolean and number in config/unstablesmp.json, 28 per page. Text options are shown; edit them in the file. */
    static void server(class_3222 p, int page) {
        if (!op(p)) return;
        SmpConfig cfg = SmpConfig.get();
        java.util.List<Field> fields = new java.util.ArrayList<>();
        for (Field f : SmpConfig.class.getFields())
            if (!java.lang.reflect.Modifier.isStatic(f.getModifiers()) && (f.getType() == boolean.class || f.getType() == int.class || f.getType() == String.class)) fields.add(f);
        int per = 28, pages = Math.max(1, (fields.size() + per - 1) / per);
        int pg = Math.max(0, Math.min(page, pages - 1));
        Gui g = new Gui("All settings " + (pg + 1) + "/" + pages, 6, class_124.field_1061);
        for (int i = 0; i < per && pg * per + i < fields.size(); i++) {
            Field f = fields.get(pg * per + i);
            String[] inf = INFO.getOrDefault(f.getName(), new String[] {f.getName(), "config: " + f.getName()});
            try {
                class_1799 it;
                if (f.getType() == boolean.class) {
                    boolean on = f.getBoolean(cfg);
                    it = Gui.item(on ? class_1802.field_8839 : class_1802.field_8197, inf[0] + ": " + (on ? "ON" : "OFF"),
                        on ? class_124.field_1060 : class_124.field_1061, inf[1], "Click to turn " + (on ? "off" : "on"));
                    if (on) it = Gui.glow(it);
                } else if (f.getType() == int.class) {
                    it = Gui.item(class_1802.field_8557, inf[0] + ": " + f.getInt(cfg), class_124.field_1065, inf[1], "Click for the next value");
                } else {
                    String v = String.valueOf(f.get(cfg));
                    boolean secret = f.getName().toLowerCase().contains("webhook");
                    it = Gui.item(class_1802.field_8407, inf[0], class_124.field_1080,
                        "= " + (v.isEmpty() ? "(empty)" : secret ? "(set)" : v.length() > 30 ? v.substring(0, 29) + "…" : v), "Text: edit config/unstablesmp.json", "then Reload from file");
                }
                final int fpg = pg;
                g.set(g.inner(i), it, f.getType() == String.class ? null : pl -> change(pl, f, fpg));
            } catch (Exception e) {
                UnstableSmp.LOG.warn("Settings: can't show {}", f.getName());
            }
        }
        if (pg > 0) g.set(g.bottom(0), Gui.item(class_1802.field_8107, "Previous page", class_124.field_1068), pl -> server(pl, pg - 1));
        if (pg < pages - 1) g.set(g.bottom(8), Gui.item(class_1802.field_8107, "Next page", class_124.field_1068), pl -> server(pl, pg + 1));
        g.set(g.bottom(2), Gui.item(class_1802.field_8674, "Reload from file", class_124.field_1054, "After editing config/unstablesmp.json"), pl -> {
            pl.method_51469().method_8503().method_3734().method_44252(pl.method_64396(), "smpadmin reload");
            server(pl, pg);
        });
        g.set(g.bottom(4), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), AdminMenu::open);
        g.set(g.bottom(6), Gui.item(class_1802.field_8251, "Worlds", class_124.field_1075), Worlds::open);
        g.open(p);
    }

    private static void change(class_3222 p, Field f, int page) {
        if (!op(p)) return;
        SmpConfig cfg = SmpConfig.get();
        try {
            String shown;
            if (f.getType() == boolean.class) {
                f.setBoolean(cfg, !f.getBoolean(cfg));
                shown = f.getBoolean(cfg) ? "ON" : "OFF";
            } else {
                int[] vals = STEPS.getOrDefault(f.getName(), DEFAULT_STEPS);
                int cur = f.getInt(cfg), next = vals[0];
                for (int v : vals) if (v > cur) {
                    next = v;
                    break;
                }
                f.setInt(cfg, next);
                SmpConfig.save(); // clamps
                shown = String.valueOf(f.getInt(cfg));
            }
            SmpConfig.save();
            if (Mode.story()) Army.apply();
            UnstableSmp.LOG.info("[Settings] {} set {} to {}", p.method_7334().name(), f.getName(), shown);
            Txt.tell(p, INFO.getOrDefault(f.getName(), new String[] {f.getName()})[0] + " is now " + shown + " (saved).", class_124.field_1060);
        } catch (Exception e) {
            Txt.tell(p, "Couldn't change that: " + e.getMessage(), class_124.field_1061);
        }
        server(p, page);
    }
}
