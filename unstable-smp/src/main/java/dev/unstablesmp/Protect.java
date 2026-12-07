package dev.unstablesmp;

import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.class_124;
import net.minecraft.class_1269;
import net.minecraft.class_1657;
import net.minecraft.class_1742;
import net.minecraft.class_1747;
import net.minecraft.class_1752;
import net.minecraft.class_1755;
import net.minecraft.class_1774;
import net.minecraft.class_1778;
import net.minecraft.class_1786;
import net.minecraft.class_1790;
import net.minecraft.class_1792;
import net.minecraft.class_1826;
import net.minecraft.class_1937;
import net.minecraft.class_2170;
import net.minecraft.class_2338;
import net.minecraft.class_3222;

/**
 * The arena and lobby the mod built can't be griefed: only operators break blocks there or
 * place blocks, water, lava, fire, TNT, armor stands, crystals or spawn eggs. Doors, buttons,
 * the clickable signs and chests still work for everyone.
 */
final class Protect {
    private static boolean registered;

    private Protect() {}

    static void register() {
        if (registered) return;
        registered = true;
        PlayerBlockBreakEvents.BEFORE.register((world, player, pos, state, be) -> {
            try {
                if (!blocked(player, world, pos)) return true;
                Txt.tell((class_3222) player, "This place is protected.", class_124.field_1061);
                return false;
            } catch (Throwable t) {
                return true;
            }
        });
        net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents.ENTITY_LOAD.register((e, w) -> {
            try {
                onLoad(e, w);
            } catch (Throwable ignored) {
            }
        });
        UseBlockCallback.EVENT.register((player, world, hand, hit) -> {
            try {
                class_1792 it = player.method_5998(hand).method_7909();
                boolean places = it instanceof class_1747 || it instanceof class_1755 || it instanceof class_1786 || it instanceof class_1778
                    || it instanceof class_1790 || it instanceof class_1742 || it instanceof class_1774 || it instanceof class_1826 || it instanceof class_1752;
                if (!places || !blocked(player, world, hit.method_17777())) return class_1269.field_5811;
                if (player instanceof class_3222 p) {
                    p.method_7353(Txt.text("This place is protected.", class_124.field_1061), true);
                    p.field_7512.method_34252(); // put the item back on their screen
                }
                return class_1269.field_5814;
            } catch (Throwable t) {
                return class_1269.field_5811;
            }
        });
    }

    private static final java.util.List<net.minecraft.class_1297> SWEEP = new java.util.ArrayList<>();

    /** Hostile vanilla mobs (creepers!) appearing in the lobby are removed on the next tick. Named ones are left alone. */
    private static void onLoad(net.minecraft.class_1297 e, net.minecraft.class_3218 w) {
        if (!SmpConfig.get().protectBuilds || !(e instanceof net.minecraft.class_1569) || e.method_16914()) return;
        if (!"minecraft".equals(net.minecraft.class_7923.field_41177.method_10221(e.method_5864()).method_12836())) return;
        String dim = w.method_27983().method_29177().toString();
        Builder.Place lobby = null;
        for (Builder.Place r : Builder.regions()) if (r.dim().equals(dim) && r.yaw() == 64) lobby = r;
        if (lobby == null) return;
        if (Math.abs(e.method_23317() - lobby.x()) <= lobby.yaw() && Math.abs(e.method_23321() - lobby.z()) <= lobby.yaw()) SWEEP.add(e);
    }

    static void tick() {
        if (SWEEP.isEmpty()) return;
        for (net.minecraft.class_1297 e : SWEEP) if (!e.method_31481()) e.method_31472();
        SWEEP.clear();
    }

    /** Inside the arena or lobby (cannons can't be aimed there). */
    static boolean protectedAt(class_1937 world, double x, double z) {
        if (!SmpConfig.get().protectBuilds) return false;
        String dim = world.method_27983().method_29177().toString();
        for (Builder.Place r : Builder.regions())
            if (r.dim().equals(dim) && Math.abs(x - r.x()) <= r.yaw() + 8 && Math.abs(z - r.z()) <= r.yaw() + 8) return true;
        return false;
    }

    private static boolean blocked(class_1657 player, class_1937 world, class_2338 pos) {
        if (!SmpConfig.get().protectBuilds || !(player instanceof class_3222 p) || world.method_8608()) return false;
        if (class_2170.method_71774(class_2170.field_31839).test(p.method_64396())) return false; // operators build freely
        String dim = world.method_27983().method_29177().toString();
        for (Builder.Place r : Builder.regions())
            if (r.dim().equals(dim) && Math.abs(pos.method_10263() - r.x()) <= r.yaw() && Math.abs(pos.method_10260() - r.z()) <= r.yaw()) return true;
        return false;
    }
}
