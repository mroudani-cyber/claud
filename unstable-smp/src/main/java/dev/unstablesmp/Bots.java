package dev.unstablesmp;

import dev.unstablekingdoms.bots.VexBotBridge;
import net.minecraft.class_1799;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/** VexBot (fake players) through the bridge UnstableKingdoms already has. Everything is a no-op without VexBot. */
final class Bots {
    private Bots() {}

    static boolean available() {
        try {
            return VexBotBridge.available();
        } catch (Throwable t) {
            return false;
        }
    }

    static boolean spawn(MinecraftServer server, String name, class_243 at, float yaw, class_3218 level, class_1799[] kit) {
        try {
            return VexBotBridge.spawnWith(server, name, at, yaw, kit, level.method_27983().method_29177().toString());
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("Bot {} could not spawn: {}", name, t.toString());
            return false;
        }
    }

    static void despawn(MinecraftServer server, String name) {
        try {
            VexBotBridge.despawn(server, name);
        } catch (Throwable ignored) {
        }
    }

    static boolean attack(String bot, String target) {
        try {
            return VexBotBridge.attack(bot, target);
        } catch (Throwable t) {
            return false;
        }
    }

    static boolean walkTo(String bot, class_243 to) {
        try {
            return VexBotBridge.walkTo(bot, to, "unstablesmp");
        } catch (Throwable t) {
            return false;
        }
    }

    static boolean walking(String bot) {
        try {
            return VexBotBridge.walking(bot);
        } catch (Throwable t) {
            return false;
        }
    }

    static class_3222 player(MinecraftServer server, String name) {
        try {
            return VexBotBridge.bot(server, name);
        } catch (Throwable t) {
            return null;
        }
    }

    static boolean isBot(MinecraftServer server, String name) {
        try {
            return VexBotBridge.isBot(server, name);
        } catch (Throwable t) {
            return false;
        }
    }

    /** Netherite armor + the given weapon, as a 41-slot inventory. */
    static class_1799[] soldierKit(MinecraftServer server, String weapon) {
        class_1799[] inv = new class_1799[41];
        inv[0] = Kits.item(server, weapon);
        inv[1] = Kits.item(server, "minecraft:golden_apple 16");
        inv[39] = Kits.item(server, Kits.HELMET);
        inv[38] = Kits.item(server, Kits.CHEST);
        inv[37] = Kits.item(server, Kits.LEGS);
        inv[36] = Kits.item(server, Kits.BOOTS);
        inv[40] = Kits.item(server, "minecraft:shield");
        return inv;
    }
}
