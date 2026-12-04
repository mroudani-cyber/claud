package dev.unstablesmp;

import dev.unstablefarlands.config.FarLandsConfig;

/**
 * Bigger story battles. Called from UnstableStory itself (hooks added by the build's
 * PatchStory): every crowd and reinforcement wave, and the per-faction cap, are scaled by
 * armyPercent. The story's own soldier settings are raised from config/unstablesmp.json.
 * The story still thins fights out by itself when the server lags.
 */
public final class Army {
    private Army() {}

    private static int pct() {
        return Math.max(25, Math.min(400, SmpConfig.get().armyPercent));
    }

    /** Faction cap (story: 30, big factions 75). */
    public static int cap(int cap) {
        return Math.max(1, Math.round(cap * pct() / 100f * partyFactor()));
    }

    /** Biggest party online (set every 5 s). */
    private static volatile int partySize = 1;
    private static long ticks;

    static void tick(net.minecraft.server.MinecraftServer server) {
        if (++ticks % 100 != 0) return;
        int best = 1;
        try {
            for (net.minecraft.class_3222 p : server.method_3760().method_14571()) {
                if (Allies.real(server, p) && dev.unstablefarlands.story.Party.inParty(p))
                    best = Math.max(best, dev.unstablefarlands.story.Party.online(p).size());
            }
        } catch (Throwable ignored) {
        }
        partySize = best;
    }

    private static float partyFactor() {
        int per = Math.max(0, SmpConfig.get().armyPerExtraPlayer);
        return Math.min(2f, 1f + per * (partySize - 1) / 100f);
    }

    /** Soldiers in one crowd / reinforcement wave. Civilians stay as they are. Grows with party size. */
    public static int crowd(int count, Object side) {
        if (count <= 0 || side == null || "CIVILIAN".equals(side.toString())) return count;
        return Math.max(1, Math.round(count * pct() / 100f * partyFactor()));
    }

    /** Push our numbers into the story's settings (at server start and on /smpadmin reload). */
    static void apply() {
        try {
            SmpConfig c = SmpConfig.get();
            FarLandsConfig f = FarLandsConfig.get();
            f.maxPerSide = Math.max(4, Math.min(60, c.soldiersPerSide));
            f.activeSoldiers = Math.max(4, Math.min(200, c.activeSoldiers));
            f.nullArmyPercent = Math.max(5, Math.min(200, pct()));
            f.maxStoryBots = Math.max(f.maxStoryBots, Math.min(300, 2 * f.maxPerSide * 3 + 60));
            UnstableSmp.LOG.info("Story armies: {}% size, {} per side at once, {} fighting, up to {} bots",
                pct(), f.maxPerSide, f.activeSoldiers, f.maxStoryBots);
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Could not set the story's army settings: {}", t.toString());
        }
    }
}
