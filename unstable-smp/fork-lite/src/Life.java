package dev.unstablesmp;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.message.v1.ServerMessageEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.class_1297;
import net.minecraft.class_1541;
import net.minecraft.class_243;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.server.MinecraftServer;

/** Wires the bot minds and the bundled AI model into the server. */
public final class Life implements ModInitializer {
    private static MinecraftServer server;

    /** The story is gone, so are its commands (story, campaign, chapters, quests...). */
    @SuppressWarnings("unchecked")
    static void removeCommands(MinecraftServer s, java.util.List<String> names) {
        if (names == null || names.isEmpty()) return;
        try {
            com.mojang.brigadier.tree.RootCommandNode<?> root = s.method_3734().method_9235().getRoot();
            java.util.List<String> gone = new java.util.ArrayList<>();
            for (String field : new String[]{"children", "literals", "arguments"}) {
                java.lang.reflect.Field f = com.mojang.brigadier.tree.CommandNode.class.getDeclaredField(field);
                f.setAccessible(true);
                java.util.Map<String, ?> map = (java.util.Map<String, ?>) f.get(root);
                for (String n : names) {
                    if (map.remove(n) != null && field.equals("children")) gone.add(n);
                }
            }
            if (!gone.isEmpty()) UnstableSmp.LOG.info("[Commands] removed story commands: {}", gone);
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("[Commands] could not remove story commands: {}", t.toString());
        }
    }

    @Override
    public void onInitialize() {
        // the cannons (Wemmbu's orbital strike, wither, wolf, arrow, Null army horn) were never hooked up to right-click
        try {
            Weapons.register();
        } catch (Throwable t) {
            UnstableSmp.LOG.warn("[Weapons] could not register the cannons: {}", t.toString());
        }
        ServerLifecycleEvents.SERVER_STARTED.register(s -> {
            // bots riding horses/ghasts that the mod moves count as "floating" and get kicked by vanilla's flying check,
            // which looks like the bot vanishing the moment it goes up. allow-flight turns that kick off.
            if (SmpConfig.get().allowFlightForBots && s instanceof net.minecraft.class_3176 ded) {
                try {
                    ded.method_73595(true);
                    UnstableSmp.LOG.info("[Bots] allow-flight on, so riding bots aren't kicked for flying (allowFlightForBots=false to keep it off)");
                } catch (Throwable t) {
                    UnstableSmp.LOG.warn("[Bots] could not turn allow-flight on: {} - set allow-flight=true in server.properties", t.toString());
                }
            }
            server = s;
            Mind.load(s);
            SmpConfig cfg = SmpConfig.get();
            removeCommands(s, cfg.removedCommands);
            if (!cfg.kingdomsMissionsOffV1) { // once: no Kingdoms story mission chain popping up in the open FFA
                for (String k : new String[]{"feature.faction_missions", "faction_missions"}) {
                    try {
                        String r = dev.unstablekingdoms.game.Config.set(k, "false");
                        UnstableSmp.LOG.info("[Kingdoms] {} -> {}", k, r);
                    } catch (Throwable ignored) {
                    }
                }
                cfg.kingdomsMissionsOffV1 = true;
                try {
                    SmpConfig.save();
                } catch (Throwable ignored) {
                }
            }
            try {
                Pregen.start(s);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[Pregen] could not start: {}", t.toString());
            }
            try {
                LocalBrain.start();
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[LocalBrain] could not start: {}", t.toString());
            }
            UnstableSmp.LOG.info("[Mind] {} behaviours loaded; bot minds {}", Acts.count(), SmpConfig.get().minds ? "on" : "off");
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> {
            Mind.save();
            try {
                LocalBrain.stop();
            } catch (Throwable ignored) {
            }
        });
        ServerTickEvents.END_SERVER_TICK.register(s -> {
            try {
                Pregen.tick(s);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[Pregen] tick: {}", t.toString());
            }
            if (Pregen.locked()) return;
            try {
                if (s.method_3780() % 40 == 0) Twins.tick(s);
            } catch (Throwable ignored) {
            }
            try {
                Capture.tick(s);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[NULL] tick: {}", t.toString());
            }
            try {
                Convo.tick(s);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[Convo] tick: {}", t.toString());
            }
            try {
                Bots.tick(s);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[Bots] tick: {}", t.toString());
            }
            try {
                Hunts.tick(s);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("[FFA] hunts tick: {}", t.toString());
            }
            try {
                Mind.tick(s);
            } catch (Throwable t) {
                if (Mind.ticks % 1200 == 0) UnstableSmp.LOG.warn("[Mind] tick: {}", t.toString());
            }
        });
        Convo.register();
        CommandRegistrationCallback.EVENT.register((d, reg, env) -> {
            Mind.register(d);
            Capture.register(d);
            RealBuilds.register(d);
        });

        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, src, amount) -> {
            try {
                if (e instanceof class_3222 victim && server != null && amount > 0 && src.method_5529() instanceof class_3222 hitter && hitter != victim) {
                    Mind.event(server, "hit", hitter.method_7334().name(), victim.method_7334().name(), victim.method_73189(), null, 16);
                }
            } catch (Throwable ignored) {
            }
            return true;
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((e, src) -> {
            if (!(e instanceof class_3222 dead) || server == null) return;
            class_1297 at = src.method_5529();
            String killer = at instanceof class_3222 k ? k.method_7334().name() : null;
            String how = src.method_5525();
            Mind.event(server, "death", killer, dead.method_7334().name(), dead.method_73189(), how, 40);
            // bots killed by a real player drop what they carried (the mace included)
            if (SmpConfig.get().botLootDrops && killer != null && Bots.isBot(server, dead.method_7334().name()) && !Bots.isBot(server, killer)) {
                try {
                    net.minecraft.class_1661 inv = dead.method_31548();
                    for (int i = 0; i < inv.method_5439(); i++) {
                        net.minecraft.class_1799 st = inv.method_5438(i);
                        if (st == null || st.method_7960()) continue;
                        dead.method_7329(st.method_7972(), true, false);
                        inv.method_5447(i, net.minecraft.class_1799.field_8037);
                    }
                } catch (Throwable t) {
                    UnstableSmp.LOG.debug("[Loot] {}", t.toString());
                }
            }
        });
        PlayerBlockBreakEvents.BEFORE.register((w, p, pos, state, be) -> {
            try {
                if (server != null && p instanceof class_3222 sp) {
                    String id = class_7923.field_41175.method_10221(state.method_26204()).toString();
                    Mind.event(server, "break", sp.method_7334().name(), null, new class_243(pos.method_10263() + 0.5, pos.method_10264(), pos.method_10260() + 0.5), id, 14);
                }
            } catch (Throwable ignored) {
            }
            return true;
        });
        ServerPlayConnectionEvents.JOIN.register((h, sender, s) -> {
            class_3222 p = h.field_14140;
            if (Pregen.turnAway(p)) return;
            FfaLife.later(s, 60, () -> Mind.event(s, "join", p.method_7334().name(), null, p.method_73189(), null, 64));
        });
        ServerMessageEvents.CHAT_MESSAGE.register((msg, p, params) -> {
            if (server == null) return;
            Mind.event(server, "chat", p.method_7334().name(), null, p.method_73189(), null, 24);
        });
        ServerEntityEvents.ENTITY_LOAD.register((ent, w) -> {
            if (server == null || !(ent instanceof class_1541)) return;
            Mind.event(server, "tnt", null, null, ent.method_73189(), null, 14);
        });
    }
}
