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

    private static final Map<String, Long> TRIED = new ConcurrentHashMap<>();

    /**
     * Not cached by the story yet: look the account up at Mojang (in the background) and keep
     * its signed skin in config/unstablesmp/skins/. get() finds it on a later call.
     */
    static void fetch(String ign) {
        String key = ign.toLowerCase(Locale.ROOT);
        if (get(key) != null || !key.matches("[a-z0-9_]{1,16}")) return;
        long now = System.currentTimeMillis();
        Long last = TRIED.get(key);
        if (last != null && now - last < 10 * 60_000L) return;
        TRIED.put(key, now);
        Thread t = new Thread(() -> {
            try {
                var http = java.net.http.HttpClient.newBuilder().connectTimeout(java.time.Duration.ofSeconds(10)).build();
                var r1 = http.send(java.net.http.HttpRequest.newBuilder(java.net.URI.create("https://api.mojang.com/users/profiles/minecraft/" + key))
                    .timeout(java.time.Duration.ofSeconds(15)).build(), java.net.http.HttpResponse.BodyHandlers.ofString());
                if (r1.statusCode() != 200) return;
                String id = JsonParser.parseString(r1.body()).getAsJsonObject().get("id").getAsString();
                var r2 = http.send(java.net.http.HttpRequest.newBuilder(java.net.URI.create("https://sessionserver.mojang.com/session/minecraft/profile/" + id + "?unsigned=false"))
                    .timeout(java.time.Duration.ofSeconds(15)).build(), java.net.http.HttpResponse.BodyHandlers.ofString());
                if (r2.statusCode() != 200) return;
                for (var e : JsonParser.parseString(r2.body()).getAsJsonObject().getAsJsonArray("properties")) {
                    JsonObject o = e.getAsJsonObject();
                    if (!"textures".equals(o.get("name").getAsString())) continue;
                    JsonObject out = new JsonObject();
                    out.addProperty("value", o.get("value").getAsString());
                    if (o.has("signature")) out.addProperty("signature", o.get("signature").getAsString());
                    Path f = Path.of("config", "unstablesmp", "skins", key + ".json");
                    Files.createDirectories(f.getParent());
                    Files.writeString(f, out.toString());
                    CACHE.remove(key);
                }
            } catch (Exception e) {
                UnstableSmp.LOG.debug("Skin lookup for {} failed: {}", key, e.toString());
            }
        }, "UnstableSMP-Skin");
        t.setDaemon(true);
        t.start();
    }

    private static String[] read(String key) {
        try {
            Path f = Path.of("config", "unstablefarlands", "skins", key + ".json");
            if (!Files.exists(f)) f = Path.of("config", "unstablesmp", "skins", key + ".json");
            if (!Files.exists(f)) return NONE;
            JsonObject o = JsonParser.parseString(Files.readString(f)).getAsJsonObject();
            return new String[] {o.get("value").getAsString(), o.has("signature") ? o.get("signature").getAsString() : null};
        } catch (Exception e) {
            return NONE;
        }
    }
}
