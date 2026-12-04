package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.StoryManager;
import java.lang.reflect.Constructor;
import java.lang.reflect.Field;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;

/**
 * UnstableStory keeps parties only in memory. Their shared progress is saved
 * under the party's id, but after a restart nobody is in that party any more,
 * so the progress is orphaned. This saves who is in which party and puts
 * players back into it (same id = same progress) when they log in.
 */
final class PartySaver {
    record Saved(String id, String creator, List<String> members) {}

    private static final Gson GSON = new Gson();
    private static Path file;
    private static String lastJson = "";
    /** Saved parties not (fully) restored yet: id -> party. */
    private static final Map<String, Saved> PENDING = new LinkedHashMap<>();

    private static Map<UUID, Object> byMember;
    private static Constructor<?> newP;
    private static Field fId, fCreator, fMembers;
    private static boolean broken;

    private PartySaver() {}

    @SuppressWarnings("unchecked")
    private static boolean hook() {
        if (byMember != null) return true;
        if (broken) return false;
        try {
            Field f = Party.class.getDeclaredField("BY_MEMBER");
            f.setAccessible(true);
            byMember = (Map<UUID, Object>) f.get(null);
            Class<?> p = Class.forName("dev.unstablefarlands.story.Party$P");
            newP = p.getDeclaredConstructor(UUID.class);
            newP.setAccessible(true);
            fId = p.getDeclaredField("id");
            fCreator = p.getDeclaredField("creator");
            fMembers = p.getDeclaredField("members");
            fId.setAccessible(true);
            fCreator.setAccessible(true);
            fMembers.setAccessible(true);
            return true;
        } catch (Throwable t) {
            broken = true;
            UnstableSmp.LOG.error("Party saving disabled - UnstableStory's party code is not what this version expects: {}", t.toString());
            return false;
        }
    }

    static void start(MinecraftServer server) {
        PENDING.clear();
        lastJson = "";
        if (!SmpConfig.get().saveParties || !hook()) return;
        file = server.method_27050(class_5218.field_24188).resolve("unstablesmp-parties.json");
        try {
            if (Files.exists(file)) {
                List<Saved> list = GSON.fromJson(Files.readString(file), new TypeToken<List<Saved>>() {}.getType());
                if (list != null) for (Saved s : list) if (s.members != null && s.members.size() > 1) PENDING.put(s.id, s);
                UnstableSmp.LOG.info("Loaded {} saved story parties", PENDING.size());
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read {}: {}", file, e.toString());
        }
    }

    @SuppressWarnings("unchecked")
    private static List<UUID> members(Object p) throws IllegalAccessException {
        return (List<UUID>) fMembers.get(p);
    }

    /** Every second: put returning players back in their party, then save. */
    static void tick(MinecraftServer server) {
        if (file == null || byMember == null) return;
        try {
            restore(server);
            save();
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Party save/restore failed: {}", t.toString());
        }
    }

    private static Object live(String id) throws IllegalAccessException {
        for (Object p : byMember.values()) if (fId.get(p).toString().equals(id)) return p;
        return null;
    }

    private static void restore(MinecraftServer server) throws Exception {
        if (PENDING.isEmpty()) return;
        for (class_3222 pl : server.method_3760().method_14571()) {
            UUID me = pl.method_5667();
            if (byMember.containsKey(me) || !Allies.real(server, pl)) continue;
            Saved s = null;
            for (Saved c : PENDING.values()) if (c.members.contains(me.toString())) s = c;
            if (s == null) continue;

            Object p = live(s.id);
            if (p == null) {
                p = newP.newInstance(UUID.fromString(s.creator));
                fId.set(p, UUID.fromString(s.id)); // same id = same saved story progress
                List<UUID> m = members(p);
                m.clear();
                for (String id : s.members) m.add(UUID.fromString(id));
            } else if (!members(p).contains(me)) {
                // Removed from the party while they were offline.
                List<String> keep = new ArrayList<>(s.members);
                keep.remove(me.toString());
                if (keep.size() < 2) PENDING.remove(s.id);
                else PENDING.put(s.id, new Saved(s.id, s.creator, keep));
                continue;
            }
            byMember.put(me, p);
            CharacterMenu.restoreMemberPick(pl);
            Txt.tell(pl, "You're back in your story party.", class_124.field_1065);
            StoryManager.syncAffected(pl);

            // Fully restored once every member is back in the table.
            boolean all = true;
            for (UUID id : members(p)) all &= byMember.containsKey(id);
            if (all) PENDING.remove(s.id);
        }
    }

    private static void save() throws Exception {
        Map<String, Saved> out = new LinkedHashMap<>();
        Set<Object> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        for (Object p : byMember.values()) {
            if (!seen.add(p)) continue;
            List<UUID> m = members(p);
            if (m.size() < 2) continue;
            List<String> ids = new ArrayList<>();
            for (UUID u : m) ids.add(u.toString());
            String id = fId.get(p).toString();
            out.put(id, new Saved(id, fCreator.get(p).toString(), ids));
        }
        // Parties whose members haven't logged in since the restart.
        for (Saved s : PENDING.values()) out.putIfAbsent(s.id, s);
        String json = GSON.toJson(new ArrayList<>(out.values()));
        if (json.equals(lastJson)) return;
        Path tmp = file.resolveSibling(file.getFileName() + ".tmp");
        Files.writeString(tmp, json);
        Files.move(tmp, file, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        lastJson = json;
    }
}
