package net.cmcpvp.geosender;

import org.bukkit.entity.Player;

/** PvP bots (VexBot) are players for the server, but nobody can log in as one of them: they skip the login and the region choice. */
public final class Bots {
    private Bots() {}

    /** Looks at the kind of player the server made, never at the name, so a person can't pretend to be a bot. */
    public static boolean is(Player p) {
        try {
            for (Class<?> c = p.getClass().getMethod("getHandle").invoke(p).getClass(); c != null; c = c.getSuperclass()) {
                if (c.getName().startsWith("vexbot.")) return true;
            }
        } catch (ReflectiveOperationException e) {
            // not a CraftPlayer: a normal player for us
        }
        return false;
    }
}
