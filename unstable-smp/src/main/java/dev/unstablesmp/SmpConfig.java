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

    /** Party members and allies can't hurt each other. */
    public boolean protectPartyAndAllies = true;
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
            Files.createDirectories(p.getParent());
            Files.writeString(p, GSON.toJson(INSTANCE)); // adds any new keys
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read {}: {} - using defaults", p, e.toString());
        }
    }
}
