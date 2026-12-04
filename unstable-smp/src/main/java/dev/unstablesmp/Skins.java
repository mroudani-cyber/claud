package dev.unstablesmp;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Reads the character skins UnstableStory caches in config/unstablefarlands/skins/
 * (the real accounts' signed textures it dresses its bots in), so menu heads show
 * exactly the faces players meet in the story.
 */
final class Skins {
    private static final Map<String, String[]> CACHE = new ConcurrentHashMap<>();
    private static final String[] NONE = new String[0];

    private Skins() {}

    static String[] get(String ign) {
        String key = ign.toLowerCase(Locale.ROOT);
        String[] v = CACHE.get(key);
        if (v == null || v == NONE) {
            v = read(key);
            CACHE.put(key, v); // re-read later if the story hasn't fetched it yet
        }
        return v == NONE ? null : v;
    }

    private static String[] read(String key) {
        try {
            Path f = Path.of("config", "unstablefarlands", "skins", key + ".json");
            if (!Files.exists(f)) return NONE;
            JsonObject o = JsonParser.parseString(Files.readString(f)).getAsJsonObject();
            return new String[] {o.get("value").getAsString(), o.has("signature") ? o.get("signature").getAsString() : null};
        } catch (Exception e) {
            return NONE;
        }
    }
}
