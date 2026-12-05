package net.fabricmc.fabric.api.event.player;
import net.fabricmc.fabric.api.event.Event;
/** Compile-only stub. */
@FunctionalInterface
public interface UseBlockCallback {
    Event<UseBlockCallback> EVENT = null;
    net.minecraft.class_1269 interact(net.minecraft.class_1657 player, net.minecraft.class_1937 world, net.minecraft.class_1268 hand, net.minecraft.class_3965 hit);
}
