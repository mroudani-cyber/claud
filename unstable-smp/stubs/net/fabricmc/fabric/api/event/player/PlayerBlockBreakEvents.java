package net.fabricmc.fabric.api.event.player;
import net.fabricmc.fabric.api.event.Event;
/** Compile-only stub. */
public final class PlayerBlockBreakEvents {
    public static final Event<Before> BEFORE = null;
    @FunctionalInterface public interface Before {
        boolean beforeBlockBreak(net.minecraft.class_1937 world, net.minecraft.class_1657 player, net.minecraft.class_2338 pos, net.minecraft.class_2680 state, net.minecraft.class_2586 blockEntity);
    }
}
