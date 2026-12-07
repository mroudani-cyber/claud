package dev.unstablesmp;

import dev.unstablekingdoms.bots.VexBotBridge;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * 24/7 support, its own entrypoint so it runs next to the rest of the mod.
 *
 * Always-on bot: free hosts stop a server nobody is on. One VexBot stays logged in as a
 * spectator at world spawn (can't be hurt, mobs ignore it, doesn't block sleeping).
 *
 * Memory watchdog: when the heap passes memoryWatchdogPercent, the roaming map bots are
 * cleared and a GC is asked for, so the host doesn't kill the server for running out of memory.
 *
 * config/unstablesmp.json: alwaysOnBot, alwaysOnBotName, memoryWatchdog, memoryWatchdogPercent.
 */
public final class KeepAlive implements ModInitializer {
    private static long ticks;
    private static int failures;
    private static long lastClear;

    @Override
    public void onInitialize() {
        ServerTickEvents.END_SERVER_TICK.register(KeepAlive::tick);
        ServerLifecycleEvents.SERVER_STOPPING.register(server -> {
            try {
                Bots.despawnNow(server, name());
            } catch (Throwable ignored) {
            }
        });
    }

    private static String name() {
        SmpConfig cfg = SmpConfig.get();
        String n = cfg.alwaysOnBotName == null || cfg.alwaysOnBotName.isBlank() ? "AlwaysOn" : cfg.alwaysOnBotName.trim();
        return n.length() > 16 ? n.substring(0, 16) : n;
    }

    private static void tick(MinecraftServer server) {
        ticks++;
        try {
            if (ticks % 200 == 0) watchdog(server);
            if (ticks % 600 == 100) alwaysOn(server); // 5 s after start, then every 30 s
        } catch (Throwable t) {
            if (failures++ % 20 == 0) UnstableSmp.LOG.warn("24/7 tick failed: {}", t.toString());
        }
    }

    private static void watchdog(MinecraftServer server) {
        SmpConfig cfg = SmpConfig.get();
        if (!cfg.memoryWatchdog) return;
        Runtime rt = Runtime.getRuntime();
        long max = rt.maxMemory();
        long used = rt.totalMemory() - rt.freeMemory();
        int pct = Math.max(60, Math.min(98, cfg.memoryWatchdogPercent));
        if (used * 100 < max * pct) return;
        long now = System.currentTimeMillis();
        if (now - lastClear < 60_000L) return;
        lastClear = now;
        UnstableSmp.LOG.warn("Memory at {}% of {} MB - clearing roaming bots to keep the server up",
            used * 100 / max, max >> 20);
        try {
            FfaLife.clearAll(server);
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Could not clear map bots: {}", t.toString());
        }
        System.gc();
    }

    private static void alwaysOn(MinecraftServer server) {
        SmpConfig cfg = SmpConfig.get();
        String name = name();
        if (!cfg.alwaysOnBot || Pregen.locked()) {
            // no bots at all while the world is being generated and the builds pasted
            if (Bots.player(server, name) != null) Bots.despawnNow(server, name);
            return;
        }
        if (!Bots.available()) {
            if (failures++ == 0) UnstableSmp.LOG.warn("Always-on bot needs VexBot installed - it can't keep the server online without it.");
            return;
        }
        class_3222 bot = Bots.player(server, name);
        if (bot == null || !bot.method_5805()) {
            if (bot != null) Bots.despawnNow(server, name);
            class_3218 world = server.method_30002();
            class_243 at = server.method_3739().method_9222().method_1031(0, 2, 0);
            boolean ok;
            try { // straight to VexBot: the always-on bot skips the low-memory spawn block
                ok = VexBotBridge.spawnWith(server, name, at, 0f, new class_1799[0], world.method_27983().method_29177().toString());
            } catch (Throwable t) {
                ok = false;
            }
            if (!ok) {
                if (failures++ % 20 == 0) UnstableSmp.LOG.warn("Always-on bot {} could not join", name);
                return;
            }
            UnstableSmp.LOG.info("Always-on bot {} joined - the server always has someone online", name);
            bot = Bots.player(server, name);
            if (bot == null) return;
        }
        if (bot.field_13974.method_14257() != class_1934.field_9219) bot.method_7336(class_1934.field_9219);
    }
}
