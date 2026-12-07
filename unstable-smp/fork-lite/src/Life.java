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

    @Override
    public void onInitialize() {
        ServerLifecycleEvents.SERVER_STARTED.register(s -> {
            server = s;
            Mind.load(s);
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
                Mind.tick(s);
            } catch (Throwable t) {
                if (Mind.ticks % 1200 == 0) UnstableSmp.LOG.warn("[Mind] tick: {}", t.toString());
            }
        });
        CommandRegistrationCallback.EVENT.register((d, reg, env) -> Mind.register(d));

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
