package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * config/unstablesmp.json - written with defaults on first start.
 *
 * The Story and the Kingdoms run in two different worlds (the two mods switch
 * each other off per world), so a server network is two Fabric servers with the
 * same mods: one "story" world, one "kingdoms" world. Players are moved between
 * them with Minecraft's built-in transfer (server.properties: accepts-transfers=true).
 */
public final class SmpConfig {
    /** Address players are sent to for Unstable Kingdoms (empty = not set up). */
    public String kingdomsHost = "";
    public int kingdomsPort = 25566;
    /** Address players are sent back to for Unstable Story. */
    public String storyHost = "";
    public int storyPort = 25565;

    /**
     * Folder shared by both servers (same machine). Allies and "who finished the
     * story" are kept here so both servers agree. Empty = inside this server's
     * world folder (then each server keeps its own list).
     */
    public String sharedDataDir = "";

    /** Kingdoms server: send players who haven't finished the story back to it. Needs sharedDataDir. */
    public boolean requireStoryForKingdoms = false;

    /**
     * Keep one player online all the time: a server-side bot (VexBot) that sits in spectator
     * mode at spawn, so hosts that stop an empty server see someone online. Runs inside the
     * server itself - no PC needed. Check your host's rules first: some hosts forbid this.
     */
    public boolean alwaysOnBot = true;
    /** The always-online bot's name (shows in the player list). */
    public String alwaysOnBotName = "AlwaysOn";

    /** Party members and allies can't hurt each other. */
    public boolean protectPartyAndAllies = true;
    /** ...except party members, who CAN hit each other (so you can fight the friend playing Eggchan). */
    public boolean partyFriendlyFire = true;

    /** Players look like the character they play (name above the head, tab list and skin) to everyone else. */
    public boolean characterLook = true;

    /** Scoreboard on the right with character, mission, party health (players can hide it with /sidebar). */
    public boolean sidebar = true;
    /** Big titles when a mission starts, results screen (time, kills, MVP) when it's completed. */
    public boolean missionTitles = true;
    /** Party members get a READY / NOT YET menu before the leader's mission starts (starts by itself after 10 s). */
    public boolean readyCheck = true;
    /** Players without the mod on their own game get the story objective in a bar at the top of the screen. */
    public boolean objectiveBar = true;
    /** Extra army size per extra player in the biggest party online, in percent (max x2). 0 = off. */
    public int armyPerExtraPlayer = 15;

    /** Story army size in percent: crowds, reinforcement waves, NULL armies and faction caps. 100 = the story's own numbers. */
    public int armyPercent = 150;
    /** Soldiers alive at once on each side (the story's own default is 15, max 60). */
    public int soldiersPerSide = 30;
    /** Soldiers that actively fight at once (the story's own default is 24). Lower it if the server lags. */
    public int activeSoldiers = 40;
    /** Story arena duels still work between allies. */
    public boolean allowArenaDuels = true;

    /** Keep Story parties (and their shared progress) across server restarts. */
    public boolean saveParties = true;

    /** Extra totems a story boss gets for each extra real player in the party fighting it. 0 = off. */
    public int bossExtraTotemsPerPlayer = 1;
    /** Cap on extra totems per boss fight. */
    public int bossExtraTotemsMax = 6;

    /** Download new versions automatically (servers and players' games). Used from the next restart. */
    public boolean autoUpdate = true;
    /** Public GitHub repo whose releases carry UnstableSMP-x.y.z.jar. */
    public String updateRepo = "Rayanboonty/3Dmodel";
    /** Also take releases marked "pre-release" (for testing). */
    public boolean updatePrereleases = false;

    /** Discord webhook URL for announcements (story finished, server updated). Empty = off. */
    public String discordWebhook = "";
    /** How many data backups (world/unstablesmp-backups) to keep. */
    public int backupsToKeep = 20;

    // ------------------------------------------------------------ essentials
    /** /spawn, /home, /sethome, /tpa, /tpahere, /back, /afk. Off = none of them. */
    public boolean essentials = true;
    /** Homes each player can set (/sethome name). */
    public int maxHomes = 3;
    /** Seconds a player has to stand still before /spawn, /home, /back, /tpa, /lobby, /arena teleport them. 0 = instant. */
    public int teleportDelay = 3;
    /** Seconds between two teleports of the same player. */
    public int teleportCooldown = 5;
    /** After hitting or being hit by a player, no teleporting for this many seconds (no running from fights). 0 = off. */
    public int combatTagSeconds = 10;
    /** /tpa requests expire after this many seconds. */
    public int tpaTimeout = 60;
    /** Players who don't move for this many minutes are marked AFK (they don't hold up ready checks). 0 = off. */
    public int afkMinutes = 5;
    /** Only operators can break or place blocks in the arena and lobby the mod built. */
    public boolean protectBuilds = true;
    /** Shortest time between two clicks on a menu button, in milliseconds (stops spam-clicking). */
    public int menuClickCooldownMs = 250;

    // ------------------------------------------------------------ worlds and the SMP map
    /** The world folder that is your Unstable SMP map and gets reset. */
    public String mapResetWorld = "world";
    /** Put the SMP map back to its original copy (folder "<world>-original") every this many days. 0 = never. */
    public int mapResetDays = 4;
    /** Minutes between two /kits for the same player (operators: none). */
    public int kitCooldownMinutes = 3;
    /** Seconds between two shots of the same cannon. */
    public int weaponCooldownSeconds = 20;
    /** Rings of TNT in an orbital strike. */
    public int orbitalPower = 6;
    /** Cannons (orbital TNT, wither skulls) break blocks. Off = they still hurt players but leave the map alone. */
    public boolean smpCannonsBreakBlocks = false;
    /** Bots on each side of a war (needs VexBot). */
    public int warArmySize = 10;
    /** A war ends after this many minutes. */
    public int warMinutes = 10;
    /** "Poor player" bots living in the places you set on the SMP map (needs VexBot). */
    public int citizenBots = 5;
    /** Strong geared bots travelling the SMP map (needs VexBot). */
    public int roamerBots = 2;
    /** Strong roaming bots fight players they meet. */
    public boolean roamersAttack = true;

    private static SmpConfig INSTANCE = new SmpConfig();
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();

    public static SmpConfig get() {
        return INSTANCE;
    }

    public static void load() {
        Path p = Path.of("config", "unstablesmp.json");
        try {
            if (Files.exists(p)) {
                SmpConfig c = GSON.fromJson(Files.readString(p), SmpConfig.class);
                if (c != null) INSTANCE = c;
            }
            INSTANCE.clamp();
            Files.createDirectories(p.getParent());
            Files.writeString(p, GSON.toJson(INSTANCE)); // adds any new keys
        } catch (Exception e) {
            // a typo in the file: keep running on what we had, and don't overwrite their file
            UnstableSmp.LOG.warn("Could not read {}: {} - fix the file and /smpadmin reload. Using the previous settings.", p, e.toString());
        }
    }

    /** Write the current settings (used by the in-game settings menu). */
    public static void save() {
        Path p = Path.of("config", "unstablesmp.json");
        try {
            INSTANCE.clamp();
            Files.createDirectories(p.getParent());
            Files.writeString(p, GSON.toJson(INSTANCE));
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not save {}: {}", p, e.toString());
        }
    }

    /** Numbers out of range would lag or break the server: keep them sane. */
    void clamp() {
        armyPercent = Math.max(25, Math.min(400, armyPercent));
        soldiersPerSide = Math.max(5, Math.min(60, soldiersPerSide));
        activeSoldiers = Math.max(5, Math.min(120, activeSoldiers));
        armyPerExtraPlayer = Math.max(0, Math.min(100, armyPerExtraPlayer));
        bossExtraTotemsPerPlayer = Math.max(0, Math.min(5, bossExtraTotemsPerPlayer));
        bossExtraTotemsMax = Math.max(0, Math.min(20, bossExtraTotemsMax));
        backupsToKeep = Math.max(1, Math.min(200, backupsToKeep));
        maxHomes = Math.max(0, Math.min(50, maxHomes));
        teleportDelay = Math.max(0, Math.min(30, teleportDelay));
        teleportCooldown = Math.max(0, Math.min(600, teleportCooldown));
        combatTagSeconds = Math.max(0, Math.min(120, combatTagSeconds));
        tpaTimeout = Math.max(10, Math.min(600, tpaTimeout));
        afkMinutes = Math.max(0, Math.min(120, afkMinutes));
        menuClickCooldownMs = Math.max(0, Math.min(2000, menuClickCooldownMs));
        mapResetDays = Math.max(0, Math.min(365, mapResetDays));
        kitCooldownMinutes = Math.max(0, Math.min(1440, kitCooldownMinutes));
        weaponCooldownSeconds = Math.max(1, Math.min(600, weaponCooldownSeconds));
        orbitalPower = Math.max(1, Math.min(12, orbitalPower));
        warArmySize = Math.max(0, Math.min(40, warArmySize));
        warMinutes = Math.max(1, Math.min(60, warMinutes));
        citizenBots = Math.max(0, Math.min(40, citizenBots));
        roamerBots = Math.max(0, Math.min(20, roamerBots));
        if (mapResetWorld == null || mapResetWorld.isBlank()) mapResetWorld = "world";
        if (updateRepo == null) updateRepo = "";
        if (discordWebhook == null) discordWebhook = "";
        if (kingdomsHost == null) kingdomsHost = "";
        if (alwaysOnBotName == null) alwaysOnBotName = "AlwaysOn";
        if (storyHost == null) storyHost = "";
        if (sharedDataDir == null) sharedDataDir = "";
    }
}
