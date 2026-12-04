package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.StoryManager;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1934;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.server.MinecraftServer;

/**
 * UnstableStory's "watch mode": a party member whose picked character isn't in the
 * current scene is put in spectator mode next to the leader until the character
 * appears (that's why you can't hit them and their open chest closes).
 *
 *  - Tells them clearly and offers [PLAY WITH THE PARTY]: drop the pick and play now.
 *  - The story remembers their real game mode only in memory, so a restart left them
 *    stuck in spectator. This saves it and gives it back when they log in.
 */
final class Watch {
    private static final Gson GSON = new Gson();
    private static Path file;
    private static Map<String, String> saved = new HashMap<>(); // uuid -> game mode to return to
    private static String lastJson = "";
    private static final Set<UUID> TOLD = new HashSet<>();
    private static Map<UUID, class_1934> live;
    private static Method unspectate;
    private static long ticks;

    private Watch() {}

    @SuppressWarnings("unchecked")
    private static boolean hook() {
        if (live != null) return true;
        try {
            Field f = Party.class.getDeclaredField("SPECTATING");
            f.setAccessible(true);
            live = (Map<UUID, class_1934>) f.get(null);
            unspectate = Party.class.getDeclaredMethod("unspectate", class_3222.class);
            unspectate.setAccessible(true);
            return true;
        } catch (Throwable t) {
            UnstableSmp.LOG.error("Watch-mode fixes disabled - story party code not as expected: {}", t.toString());
            return false;
        }
    }

    static void start(MinecraftServer server) {
        file = server.method_27050(class_5218.field_24188).resolve("unstablesmp-watching.json");
        saved = new HashMap<>();
        try {
            if (Files.exists(file)) {
                Map<String, String> m = GSON.fromJson(Files.readString(file), new TypeToken<Map<String, String>>() {}.getType());
                if (m != null) saved.putAll(m);
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read {}: {}", file, e.toString());
        }
        lastJson = GSON.toJson(saved);
    }

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("playnow").executes(c -> playNow(c.getSource().method_9207())));
    }

    /** Stop watching: play the mission's own character with the party, right now. */
    static int playNow(class_3222 p) {
        if (!hook()) return 0;
        if (!Party.inParty(p) || Party.isLeader(p)) {
            Txt.tell(p, "You're not watching anyone's story.", class_124.field_1080);
            return 0;
        }
        try {
            Party.pick(p, null); // back to the mission's own character
            if (live.containsKey(p.method_5667())) unspectate.invoke(null, p);
            class_3222 leader = Party.leader(p);
            if (leader != p && leader.method_51469() != null) {
                p.method_48105(leader.method_51469(), leader.method_23317() + 1.5, leader.method_23318(), leader.method_23321() + 1.5,
                    java.util.Set.of(), p.method_36454(), 0.0F, true);
            }
            StoryManager.syncAffected(p);
            Txt.tell(p, "You're back in the game with your party.", class_124.field_1060);
            return 1;
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("playnow failed: {}", t.toString());
            return 0;
        }
    }

    /** Before a restart: give every watcher their game mode back. */
    static void releaseAll(MinecraftServer server) {
        if (!hook()) return;
        for (class_3222 p : server.method_3760().method_14571()) {
            if (!live.containsKey(p.method_5667())) continue;
            try {
                unspectate.invoke(null, p);
                saved.remove(p.method_5667().toString());
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("Could not stop {} watching: {}", p.method_7334().name(), t.toString());
            }
        }
        if (file != null) {
            try {
                Files.writeString(file, GSON.toJson(saved));
            } catch (Exception ignored) {
            }
        }
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 20 != 0 || file == null || !hook()) return;
        Set<UUID> online = new HashSet<>();
        for (class_3222 p : server.method_3760().method_14571()) {
            UUID id = p.method_5667();
            online.add(id);
            class_1934 mode = live.get(id);
            if (mode != null) {
                saved.put(id.toString(), mode.name());
                if (TOLD.add(id) && Allies.real(server, p)) {
                    p.method_64398(Txt.text("You're watching because your character isn't in this scene. ", class_124.field_1054)
                        .method_10852(Txt.button("[PLAY WITH THE PARTY]", "/playnow", class_124.field_1060))
                        .method_10852(Txt.text("  or wait - you'll join when they appear.", class_124.field_1080)));
                }
            } else {
                TOLD.remove(id);
                String back = saved.remove(id.toString());
                // Story forgot them (server restarted mid-watch): give their game mode back.
                if (back != null && p.field_13974.method_14257() == class_1934.field_9219) {
                    class_1934 gm;
                    try {
                        gm = class_1934.valueOf(back);
                    } catch (IllegalArgumentException e) {
                        gm = class_1934.field_9215;
                    }
                    p.method_7336(gm == class_1934.field_9219 ? class_1934.field_9215 : gm);
                    p.field_6017 = 0.0;
                    Txt.tell(p, "You were left watching when the server restarted - your game mode is back.", class_124.field_1060);
                }
            }
        }
        TOLD.retainAll(online);
        String json = GSON.toJson(saved);
        if (!json.equals(lastJson)) {
            try {
                Files.writeString(file, json);
                lastJson = json;
            } catch (Exception e) {
                UnstableSmp.LOG.warn("Could not write {}: {}", file, e.toString());
            }
        }
    }
}
