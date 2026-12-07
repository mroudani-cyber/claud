package dev.unstablesmp;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import net.fabricmc.loader.api.FabricLoader;

/**
 * Who each Unstable SMP character really is (researched, see characters.json), so a bot answers as that person
 * and not as a generic NPC. The file is copied to config/unstablesmp/characters.json on first start and can be
 * edited there.
 */
final class Personas {
    private static JsonObject data;

    private Personas() {
    }

    private static synchronized JsonObject data() {
        if (data != null) return data;
        Path f = FabricLoader.getInstance().getConfigDir().resolve("unstablesmp").resolve("characters.json");
        try {
            if (!Files.exists(f)) {
                try (InputStream in = Personas.class.getResourceAsStream("/unstablesmp/characters.json")) {
                    if (in != null) {
                        Files.createDirectories(f.getParent());
                        Files.write(f, in.readAllBytes());
                    }
                }
            }
            if (Files.exists(f)) data = JsonParser.parseString(Files.readString(f, StandardCharsets.UTF_8)).getAsJsonObject();
        } catch (Exception e) {
            UnstableSmp.LOG.warn("[Personas] could not read {}: {}", f, e.toString());
        }
        if (data == null) data = new JsonObject();
        return data;
    }

    static void reload() {
        data = null;
    }

    private static String s(JsonObject o, String k) {
        return o.has(k) && !o.get(k).isJsonNull() ? o.get(k).getAsString() : "";
    }

    /** The character this bot plays, or null. */
    static JsonObject of(String bot) {
        String l = bot.toLowerCase(Locale.ROOT);
        JsonArray a = data().has("characters") ? data().getAsJsonArray("characters") : new JsonArray();
        for (JsonElement e : a) {
            JsonObject c = e.getAsJsonObject();
            for (JsonElement m : c.getAsJsonArray("match")) {
                String k = m.getAsString().toLowerCase(Locale.ROOT);
                if (l.equals(k) || l.startsWith(k) && (k.length() >= 5 || l.length() == k.length())) return c;
            }
        }
        return null;
    }

    /** A paragraph for the model: who this bot is, from the research file (character, or else his faction). */
    static String describe(String bot) {
        JsonObject c = of(bot);
        if (c != null) {
            StringBuilder b = new StringBuilder("WHO YOU ARE (from the real Unstable SMP - stay true to it): ").append(s(c, "who"));
            for (String k : new String[]{"personality", "fights", "history", "relationships"}) {
                if (!s(c, k).isEmpty()) b.append(' ').append(s(c, k));
            }
            if (!s(c, "speech").isEmpty()) b.append(" How you talk: ").append(s(c, "speech")).append('.');
            return b.toString();
        }
        String side = Mind.side(bot);
        String l = bot.toLowerCase(Locale.ROOT);
        if (l.contains("bandit") || l.startsWith("blade")) side = "";
        JsonArray f = data().has("factions") ? data().getAsJsonArray("factions") : new JsonArray();
        for (JsonElement e : f) {
            JsonObject x = e.getAsJsonObject();
            if (s(x, "side").equals(side)) return "WHO YOU ARE: " + s(x, "who") + ". " + s(x, "about");
        }
        return "";
    }
}
