package net.fabricmc.fabric.api.entity.event.v1;
import net.fabricmc.fabric.api.event.Event;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
/** Compile-only stub. */
public final class ServerLivingEntityEvents {
    public static final Event<AllowDamage> ALLOW_DAMAGE = null;
    @FunctionalInterface public interface AllowDamage { boolean allowDamage(class_1309 entity, class_1282 source, float amount); }
}
