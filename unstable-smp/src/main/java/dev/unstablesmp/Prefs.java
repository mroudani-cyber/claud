package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;

/** Each player's own settings (/settings), saved in world/unstablesmp-prefs.json. Everything is on until turned off. */
final class Prefs {
    static final String SIDEBAR = "sidebar", BAR = "objectiveBar", TPA = "tpaRequests", SOUNDS = "menuSounds", ARENA = "arenaMessages",
        TITLES = "missionTitles", FINDER = "joinRequests";
    private static final Gson GSON = new Gson();
    private static Map<String, Set<String>> off = new HashMap<>(); // uuid -> settings turned off
    private static Path file;
    private static boolean dirty;

    private Prefs() {}

    static void start(MinecraftServer server) {
        file = server.method_27050(class_5218.field_24188).resolve("unstablesmp-prefs.json");
        try {
            if (Files.exists(file)) {
                Map<String, Set<String>> m = GSON.fromJson(Files.readString(file), new TypeToken<Map<String, Set<String>>>() {}.getType());
                if (m != null) off = new HashMap<>(m);
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read player settings: {}", e.toString());
        }
    }

    static boolean on(UUID id, String key) {
        Set<String> s = off.get(id.toString());
        return s == null || !s.contains(key);
    }

    static boolean toggle(UUID id, String key) {
        Set<String> s = off.computeIfAbsent(id.toString(), k -> new HashSet<>());
        boolean nowOn = !s.remove(key);
        if (!nowOn) s.add(key);
        if (s.isEmpty()) off.remove(id.toString());
        dirty = true;
        return nowOn;
    }

    static void tick() {
        if (!dirty || file == null) return;
        dirty = false;
        try {
            Files.writeString(file, GSON.toJson(off));
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not save player settings: {}", e.toString());
        }
    }
}
