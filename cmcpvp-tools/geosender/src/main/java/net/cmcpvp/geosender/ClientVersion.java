package net.cmcpvp.geosender;

import org.bukkit.Bukkit;
import org.bukkit.entity.Player;

/** The player's real client protocol: from ViaVersion when installed, otherwise the server's own. */
final class ClientVersion {
    private ClientVersion() {}

    static int protocol(Player p) {
        if (Bukkit.getPluginManager().isPluginEnabled("ViaVersion")) {
            try {
                Object api = Class.forName("com.viaversion.viaversion.api.Via").getMethod("getAPI").invoke(null);
                Object v = api.getClass().getMethod("getPlayerVersion", java.util.UUID.class).invoke(api, p.getUniqueId());
                if (v instanceof Integer i && i > 0) return i;
            } catch (Throwable ignored) {
                // fall through
            }
        }
        try {
            return p.getProtocolVersion();
        } catch (Throwable t) {
            return -1; // unknown: treat as too old, never risk a broken transfer
        }
    }
}
