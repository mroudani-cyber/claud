package dev.unstablesmp;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.mojang.authlib.GameProfile;
import com.mojang.authlib.properties.Property;
import com.mojang.authlib.properties.PropertyMap;
import dev.unstablefarlands.characters.StoryCharacter;
import dev.unstablefarlands.story.Party;
import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryChapter;
import dev.unstablefarlands.story.StoryManager;
import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_2703;
import net.minecraft.class_3222;
import net.minecraft.class_5218;
import net.minecraft.class_7828;
import net.minecraft.server.MinecraftServer;

/**
 * Players look like the story character they play - to everyone else: the name above the
 * head, the name in the tab list and the skin (the character's real skin).
 *
 * Only what the OTHER players' games are told changes. On the server the player keeps
 * his real name and account, so the story (which finds its bots by name), commands,
 * chat and saves are untouched. Works for players without the mod too.
 *
 * Who: a party member who took over a character (e.g. Eggchan); a leader / solo player
 * looks like the character the mission is played as (Wemmbu, or their chosen point of
 * view). Admins can set any look with /smpadmin look <player> <name|off>.
 */
final class Disguise {
    private static final Gson GSON = new Gson();
    /** viewer -> (target -> look the viewer's game currently shows; absent = real). */
    private static final Map<UUID, Map<UUID, String>> SHOWN = new HashMap<>();
    private static final Set<UUID> ONLINE = new HashSet<>();
    private static Map<String, String> overrides = new HashMap<>();
    private static Path file;
    private static long ticks;
    private static boolean broken;

    private static Field entityMap, entries;
    private static Method removePlayer, updatePlayer;

    private Disguise() {}

    static void start(MinecraftServer server) {
        file = server.method_27050(class_5218.field_24188).resolve("unstablesmp-looks.json");
        try {
            if (Files.exists(file)) {
                Map<String, String> m = GSON.fromJson(Files.readString(file), new TypeToken<Map<String, String>>() {}.getType());
                if (m != null) overrides = new HashMap<>(m);
            }
        } catch (Exception e) {
            UnstableSmp.LOG.warn("Could not read {}: {}", file, e.toString());
        }
    }

    /** Admin override: a name to look like, or null to go back to automatic. */
    static void setOverride(UUID id, String name) {
        if (name == null) overrides.remove(id.toString());
        else overrides.put(id.toString(), name);
        if (file != null) {
            try {
                Files.writeString(file, GSON.toJson(overrides));
            } catch (Exception e) {
                UnstableSmp.LOG.warn("Could not write {}: {}", file, e.toString());
            }
        }
    }

    private static boolean hook() {
        if (entityMap != null) return true;
        if (broken) return false;
        try {
            Class<?> chunkMap = Class.forName("net.minecraft.class_3898");
            Class<?> tracked = Class.forName("net.minecraft.class_3898$class_3208");
            entityMap = chunkMap.getDeclaredField("field_18242");
            entityMap.setAccessible(true);
            removePlayer = tracked.getDeclaredMethod("method_18733", class_3222.class);
            removePlayer.setAccessible(true);
            updatePlayer = tracked.getDeclaredMethod("method_18736", class_3222.class);
            updatePlayer.setAccessible(true);
            entries = class_2703.class.getDeclaredField("field_12369");
            entries.setAccessible(true);
            return true;
        } catch (Throwable t) {
            broken = true;
            entityMap = null;
            UnstableSmp.LOG.error("Character looks disabled - Minecraft internals not as expected: {}", t.toString());
            return false;
        }
    }

    /** The account name (= skin) this player should look like, or null for himself. */
    /** SMP map: who each player plays (from /kits). */
    /** Beta storyline: the character each player plays (Parrot for whoever started the chapter). */
    static final java.util.Map<java.util.UUID, String> BETA_LOOK = new java.util.concurrent.ConcurrentHashMap<>();
    static final java.util.Map<java.util.UUID, String> KIT_LOOK = new java.util.concurrent.ConcurrentHashMap<>();

    static String lookOf(class_3222 p) {
        String o = overrides.get(p.method_5667().toString());
        if (o != null) return o;
        String beta = BETA_LOOK.get(p.method_5667());
        if (beta != null) return beta;
        if (!SmpConfig.get().characterLook) return null;
        if (Mode.smp()) return KIT_LOOK.get(p.method_5667()); // the character whose kit they took
        if (!Mode.story()) return null;
        try {
            if (Party.inParty(p) && !Party.isLeader(p)) {
                StoryCharacter c = Party.character(p);
                return c != null && Party.takesOver(p) && !Party.spectating(p) ? c.ign : null;
            }
            PlayerProgress pr = StoryManager.progress(p);
            if (pr == null || !pr.started || pr.finished || pr.chapter == null || pr.chapter.part == StoryChapter.Part.P) return null;
            StoryCharacter c = pr.chapter.playAs != null ? pr.chapter.playAs : StoryManager.pov(pr);
            return c != null ? c.ign : null;
        } catch (Throwable t) {
            return null;
        }
    }

    private static GameProfile profile(class_3222 p, String look) {
        GameProfile real = p.method_7334();
        if (look == null) return real;
        String name = look.length() > 16 ? look.substring(0, 16) : look;
        com.google.common.collect.Multimap<String, Property> m = com.google.common.collect.LinkedHashMultimap.create();
        String[] tex = Skins.get(look);
        if (tex != null) m.put("textures", new Property("textures", tex[0], tex[1]));
        else Skins.fetch(look);
        return new GameProfile(real.id(), name, new PropertyMap(m));
    }

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % 10 != 0 || !hook()) return;
        List<class_3222> players = server.method_3760().method_14571();
        Set<UUID> now = new HashSet<>();
        Map<UUID, String> want = new HashMap<>();
        Map<UUID, class_3222> real = new HashMap<>();
        for (class_3222 p : players) {
            if (!Allies.real(server, p)) continue;
            UUID id = p.method_5667();
            now.add(id);
            real.put(id, p);
            String look = lookOf(p);
            // include "has skin yet" so the look is sent again once the skin arrives
            want.put(id, look == null ? null : look + (Skins.get(look) != null ? "+" : ""));
        }
        // Someone (re)joined: Minecraft just told everyone his real profile.
        for (UUID id : now) {
            if (ONLINE.contains(id)) continue;
            SHOWN.remove(id);
            for (Map<UUID, String> m : SHOWN.values()) m.remove(id);
        }
        ONLINE.clear();
        ONLINE.addAll(now);
        SHOWN.keySet().retainAll(now);

        for (class_3222 viewer : real.values()) {
            Map<UUID, String> shown = SHOWN.computeIfAbsent(viewer.method_5667(), k -> new HashMap<>());
            shown.keySet().retainAll(now);
            for (class_3222 target : real.values()) {
                if (target == viewer) continue; // your own game keeps your own look
                UUID tid = target.method_5667();
                String w = want.get(tid), s = shown.get(tid);
                if (w == null ? s == null : w.equals(s)) continue;
                try {
                    show(viewer, target, profile(target, lookOf(target)));
                    if (w == null) shown.remove(tid);
                    else shown.put(tid, w);
                } catch (Throwable t) {
                    UnstableSmp.LOG.warn("Could not update how {} sees {}: {}", viewer.method_7334().name(), target.method_7334().name(), t.toString());
                    shown.put(tid, w); // don't retry every half second
                }
            }
        }
    }

    /** Tell the viewer's game that target has this profile, and re-show the body so the skin changes. */
    private static void show(class_3222 viewer, class_3222 target, GameProfile profile) throws Exception {
        Object tracked = ((Int2ObjectMap<?>) entityMap.get(target.method_51469().method_14178().field_17254)).get(target.method_5628());
        if (tracked != null) removePlayer.invoke(tracked, viewer);
        viewer.field_13987.method_14364(new class_7828(List.of(target.method_5667())));
        class_2703 pkt = new class_2703(EnumSet.allOf(class_2703.class_5893.class), List.of(target));
        class_2703.class_2705 e = pkt.method_46329().get(0);
        entries.set(pkt, List.of(new class_2703.class_2705(e.comp_1106(), profile, e.comp_1108(), e.comp_1109(), e.comp_1110(),
            e.comp_1111(), e.comp_3324(), e.comp_2889(), e.comp_1112())));
        viewer.field_13987.method_14364(pkt);
        if (tracked != null) updatePlayer.invoke(tracked, viewer);
    }
}
