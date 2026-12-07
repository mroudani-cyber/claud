package net.fabricmc.loader.api;
public interface FabricLoader {
    static FabricLoader getInstance() { throw new UnsupportedOperationException(); }
    java.nio.file.Path getConfigDir();
}
