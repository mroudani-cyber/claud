package net.cmcpvp.geosender;

import org.bukkit.Bukkit;
import org.bukkit.entity.Player;

/** The player's real client protocol: from ViaVersion when installed, otherwise the server's own. */
final class ClientVersion {
    private ClientVersion() {}

    /** Before the player exists on the server: -1 when ViaVersion is installed but doesn't know them yet. */
    @SuppressWarnings("deprecation")
    static int early(java.util.UUID id) {
        return Bukkit.getPluginManager().isPluginEnabled("ViaVersion") ? via(id) : Bukkit.getUnsafe().getProtocolVersion();
    }

    private static int via(java.util.UUID id) {
        try {
            Object api = Class.forName("com.viaversion.viaversion.api.Via").getMethod("getAPI").invoke(null);
            Object v = api.getClass().getMethod("getPlayerVersion", java.util.UUID.class).invoke(api, id);
            if (v instanceof Integer i && i > 0) return i;
        } catch (Throwable ignored) {
            // unknown
        }
        return -1;
    }

    static int protocol(Player p) {
        if (Bukkit.getPluginManager().isPluginEnabled("ViaVersion")) {
            int v = via(p.getUniqueId());
            if (v > 0) return v;
        }
        try {
            return p.getProtocolVersion();
        } catch (Throwable t) {
            return -1; // unknown: treat as too old, never risk a broken transfer
        }
    }
}
