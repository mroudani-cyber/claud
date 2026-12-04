package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;

/**
 * Data both servers share: allies and who finished the story.
 * Stored as one small JSON file; re-read before every change and every few
 * seconds so the Story server and the Kingdoms server see each other's updates.
 */
public final class Shared {
    static final class Data {
        Map<String, Set<String>> allies = new HashMap<>();
        Set<String> finishedStory = new HashSet<>();
        Map<String, String> names = new HashMap<>();
    }

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static Path file;
    private static Data data = new Data();
    private static long lastModified = -1;

    private Shared() {}

    static void open(MinecraftServer server) {
        String dir = SmpConfig.get().sharedDataDir;
        Path base = dir == null || dir.isBlank() ? server.method_27050(class_5218.field_24188) : Path.of(dir);
        file = base.resolve("unstablesmp-shared.json");
        reload(true);
    }

    static synchronized void reload(boolean force) {
        if (file == null) return;
        try {
            if (!Files.exists(file)) {
                data = new Data();
                lastModified = -1;
                return;
            }
            long m = Files.getLastModifiedTime(file).toMillis();
            if (!force && m == lastModified) return;
            Data d = GSON.fromJson(Files.readString(file), Data.class);
            data = d == null ? new Data() : d;
            if (data.allies == null) data.allies = new HashMap<>();
            if (data.finishedStory == null) data.finishedStory = new HashSet<>();
            if (data.names == null) data.names = new HashMap<>();
            lastModified = m;
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read {}: {}", file, e.toString());
        }
    }

    private static synchronized void save() {
        if (file == null) return;
        try {
            Files.createDirectories(file.getParent());
            Path tmp = file.resolveSibling(file.getFileName() + ".tmp");
            Files.writeString(tmp, GSON.toJson(data));
            Files.move(tmp, file, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
            lastModified = Files.getLastModifiedTime(file).toMillis();
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not write {}: {}", file, e.toString());
        }
    }

    // ---- names (so /ally list can show offline allies) ----
    static synchronized void rememberName(UUID id, String name) {
        if (!name.equals(data.names.get(id.toString()))) {
            reload(false);
            data.names.put(id.toString(), name);
            save();
        }
    }

    static synchronized String name(UUID id) {
        return data.names.getOrDefault(id.toString(), id.toString().substring(0, 8));
    }

    // ---- allies ----
    static synchronized boolean allied(UUID a, UUID b) {
        Set<String> s = data.allies.get(a.toString());
        return s != null && s.contains(b.toString());
    }

    static synchronized void ally(UUID a, UUID b) {
        reload(false);
        data.allies.computeIfAbsent(a.toString(), k -> new HashSet<>()).add(b.toString());
        data.allies.computeIfAbsent(b.toString(), k -> new HashSet<>()).add(a.toString());
        save();
    }

    static synchronized void unally(UUID a, UUID b) {
        reload(false);
        Set<String> s = data.allies.get(a.toString());
        if (s != null) s.remove(b.toString());
        s = data.allies.get(b.toString());
        if (s != null) s.remove(a.toString());
        save();
    }

    static synchronized Set<UUID> allies(UUID a) {
        Set<UUID> out = new HashSet<>();
        for (String s : data.allies.getOrDefault(a.toString(), Set.of())) {
            try {
                out.add(UUID.fromString(s));
            } catch (IllegalArgumentException ignored) {
            }
        }
        return out;
    }

    // ---- story completion ----
    static synchronized boolean finishedStory(UUID id) {
        return data.finishedStory.contains(id.toString());
    }

    static synchronized void unmarkFinished(UUID id) {
        reload(false);
        if (data.finishedStory.remove(id.toString())) save();
    }

    static synchronized void markFinished(UUID id) {
        if (!data.finishedStory.contains(id.toString())) {
            reload(false);
            data.finishedStory.add(id.toString());
            save();
        }
    }
}
