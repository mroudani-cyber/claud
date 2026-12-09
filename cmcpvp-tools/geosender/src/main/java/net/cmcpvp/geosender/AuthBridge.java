package net.cmcpvp.geosender;

import org.bukkit.Bukkit;
import org.bukkit.entity.Player;

import java.lang.reflect.Method;

/** Talks to AuthMe when it is installed, without depending on it at build time. Never throws. */
final class AuthBridge {
    private AuthBridge() {}

    private static Object api() {
        if (!Bukkit.getPluginManager().isPluginEnabled("AuthMe")) return null;
        try {
            Class<?> c = Class.forName("fr.xephi.authme.api.v3.AuthMeApi");
            return c.getMethod("getInstance").invoke(null);
        } catch (Throwable t) {
            return null;
        }
    }

    /** Without AuthMe there is no login to keep, so this is false. */
    static boolean isAuthenticated(Player p) {
        Object api = api();
        if (api == null) return false;
        try {
            Method m = api.getClass().getMethod("isAuthenticated", Player.class);
            return Boolean.TRUE.equals(m.invoke(api, p));
        } catch (Throwable t) {
            return false;
        }
    }

    /** Logs the player in, only if they are already registered in the shared AuthMe database. */
    static boolean forceLogin(Player p) {
        Object api = api();
        if (api == null) return false;
        try {
            Method reg = api.getClass().getMethod("isRegistered", String.class);
            if (!Boolean.TRUE.equals(reg.invoke(api, p.getName()))) return false;
            api.getClass().getMethod("forceLogin", Player.class).invoke(api, p);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }
}
