package net.fabricmc.fabric.api.event;
/** Compile-only stub of Fabric API's Event. */
public abstract class Event<T> {
    protected volatile T invoker;
    public static final net.minecraft.class_2960 DEFAULT_PHASE = null;
    public final T invoker() { return invoker; }
    public abstract void register(T listener);
    public void register(net.minecraft.class_2960 phase, T listener) {}
    public void addPhaseOrdering(net.minecraft.class_2960 first, net.minecraft.class_2960 second) {}
}
