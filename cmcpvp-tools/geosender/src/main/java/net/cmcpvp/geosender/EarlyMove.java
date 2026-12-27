package net.cmcpvp.geosender;

import io.papermc.paper.connection.PlayerConfigurationConnection;
import io.papermc.paper.event.connection.configuration.AsyncPlayerConnectionConfigureEvent;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;

/**
 * Moves a player while they are still on the connecting screen, before this server sends them its world.
 * On its own, so an older Paper without this event just keeps moving people after they join.
 */
final class EarlyMove implements Listener {
    private final GeoSender plugin;

    EarlyMove(GeoSender plugin) { this.plugin = plugin; }

    /** Runs off the main thread, and the player only goes on once this returns. */
    @EventHandler(priority = EventPriority.HIGHEST)
    public void onConfigure(AsyncPlayerConnectionConfigureEvent e) {
        PlayerConfigurationConnection c = e.getConnection();
        if (c.isTransferred() || !c.isConnected() || c.getProfile().getId() == null || c.getProfile().getName() == null) return;
        GeoSender.Move m = plugin.earlyMove(c.getProfile().getId(), c.getProfile().getName(), c.getClientAddress());
        if (m == null) return;
        c.storeCookie(plugin.cookieKey(), m.ticket());
        c.transfer(m.host(), m.port());
        // the client hangs up by itself; if it doesn't, let them in here
        long end = System.currentTimeMillis() + 5000;
        try {
            while (c.isConnected() && System.currentTimeMillis() < end) Thread.sleep(25);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        }
        if (c.isConnected()) plugin.earlyMoveFailed(c.getProfile().getId(), c.getProfile().getName());
    }
}
