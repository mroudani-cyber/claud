package dev.unstablesmp;

import dev.unstablefarlands.characters.StoryCharacter;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * When a player picks a character (SpokeIsHere, ParrotX2, ClownPierce...), there must not be a bot of
 * the same person walking around: the player IS that character now. Bots that wear that name are
 * removed, and kept out while the player plays it.
 */
final class Twins {
    private static final Map<String, Long> REMOVED = new HashMap<>();

    private Twins() {
    }

    static String norm(String n) {
        return n.toLowerCase(Locale.ROOT).replaceAll("[^a-z]", "");
    }

    static void tick(MinecraftServer s) {
        if (!SmpConfig.get().twinGuard) return;
        List<String> bots;
        try {
            bots = dev.unstablekingdoms.bots.VexBotBridge.bots();
        } catch (Throwable t) {
            return;
        }
        if (bots.isEmpty()) return;
        for (class_3222 p : s.method_3760().method_14571()) {
            if (!Allies.real(s, p)) continue;
            StoryCharacter c = Kits.plays(p.method_5667());
            if (c == null || c.ign == null || c.ign.isEmpty()) continue;
            String want = norm(c.ign);
            if (want.length() < 4 || norm(p.method_7334().name()).equals(want) && false) continue;
            for (String b : bots) {
                if (b.equalsIgnoreCase(p.method_7334().name())) continue;
                String n = norm(b);
                if (n.equals(want) || n.startsWith(want) && n.length() - want.length() <= 3) {
                    try {
                        Bots.despawnNow(s, b);
                        long now = System.currentTimeMillis();
                        if (now - REMOVED.getOrDefault(b, 0L) > 60_000L) {
                            UnstableSmp.LOG.info("[Twins] removed bot {}: {} is played by {}", b, c.ign, p.method_7334().name());
                        }
                        REMOVED.put(b, now);
                    } catch (Throwable ignored) {
                    }
                }
            }
        }
    }
}
