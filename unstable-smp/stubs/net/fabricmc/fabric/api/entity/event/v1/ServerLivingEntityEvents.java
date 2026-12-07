package net.fabricmc.fabric.api.entity.event.v1;
import net.fabricmc.fabric.api.event.Event;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
/** Compile-only stub. */
public final class ServerLivingEntityEvents {
    public static final Event<AllowDamage> ALLOW_DAMAGE = null;
    @FunctionalInterface public interface AllowDamage { boolean allowDamage(class_1309 entity, class_1282 source, float amount); }
    public static final Event<AllowDeath> ALLOW_DEATH = null;
    @FunctionalInterface public interface AllowDeath { boolean allowDeath(class_1309 entity, class_1282 damageSource, float damageAmount); }
    public static final Event<AfterDeath> AFTER_DEATH = null;
    @FunctionalInterface public interface AfterDeath { void afterDeath(class_1309 entity, class_1282 damageSource); }
}
