package dev.unstablesmp;

import net.minecraft.class_1799;
import net.minecraft.class_1934;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * The always-online player. Some hosts (free tiers especially) stop the server when nobody is
 * on it; this keeps one bot logged in around the clock, inside the server itself, so no PC has
 * to stay on. The bot is a spectator at world spawn: it can't be hurt, mobs ignore it, it doesn't
 * stop players sleeping, and the story and armies leave it alone like every other bot.
 *
 * config/unstablesmp.json: alwaysOnBot (on/off), alwaysOnBotName.
 */
final class KeepAlive {
    private static long ticks;
    private static int failures;

    private KeepAlive() {}

    static void tick(MinecraftServer server) {
        ticks++;
        if (ticks % (20 * 30) != 100) return; // 5 s after start, then every 30 s
        SmpConfig cfg = SmpConfig.get();
        String name = cfg.alwaysOnBotName == null || cfg.alwaysOnBotName.isBlank() ? "AlwaysOn" : cfg.alwaysOnBotName.trim();
        if (name.length() > 16) name = name.substring(0, 16);
        if (!cfg.alwaysOnBot) {
            if (Bots.player(server, name) != null) Bots.despawn(server, name);
            return;
        }
        if (!Bots.available()) {
            if (failures++ == 0) UnstableSmp.LOG.warn("Always-on bot needs VexBot installed - it can't keep the server online without it.");
            return;
        }
        class_3222 bot = Bots.player(server, name);
        if (bot == null || !bot.method_5805()) {
            if (bot != null) Bots.despawn(server, name);
            class_3218 world = server.method_30002();
            class_243 at = server.method_3739().method_9222(); // world spawn
            if (!Bots.spawn(server, name, at.method_1031(0, 2, 0), 0f, world, new class_1799[0])) {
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
