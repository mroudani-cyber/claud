package dev.unstablesmp;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.util.Collection;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.Set;
import net.minecraft.server.MinecraftServer;

/**
 * Bots that another system is in charge of: the Kingdoms royal army following its king, guards on
 * their posts, skirmishes, defenders, road travellers, base crews, assassins, quest NPCs. The bot minds
 * leave their movement alone (they still look around, gesture and talk).
 */
final class Owned {
    private static final String[][] FIELDS = {
        {"dev.unstablekingdoms.game.RoyalArmy", "FIELD"}, {"dev.unstablekingdoms.game.RoyalArmy", "HOLD_AT"},
        {"dev.unstablekingdoms.game.RoyalArmy", "FOE"}, {"dev.unstablekingdoms.game.Guards", "POSTS"},
        {"dev.unstablekingdoms.game.CapitalGuard", "RAID"}, {"dev.unstablekingdoms.game.Living", "SKIRMISH"},
        {"dev.unstablekingdoms.game.Living", "DEFENDERS"}, {"dev.unstablekingdoms.game.King", "GUARDS"},
        {"dev.unstablekingdoms.game.Royal", "ASSASSINS"}, {"dev.unstablekingdoms.game.RoadLife", "GROUPS"},
        {"dev.unstablekingdoms.game.BaseLife", "CREWS"}, {"dev.unstablekingdoms.game.Npcs", "busyUntil"},
    };
    private static boolean warned;

    private Owned() {
    }

    static Set<String> names(MinecraftServer s) {
        Set<String> out = new HashSet<>();
        for (String[] f : FIELDS) {
            try {
                Field fl = Class.forName(f[0]).getDeclaredField(f[1]);
                fl.setAccessible(true);
                collect(fl.get(null), out, 0, new IdentityHashMap<>());
            } catch (Throwable t) {
                if (!warned) {
                    warned = true;
                    UnstableSmp.LOG.debug("[Mind] can't read {}.{}: {}", f[0], f[1], t.toString());
                }
            }
        }
        try { // quest NPCs and companions stay where the Kingdoms mod wants them
            Class<?> npcs = Class.forName("dev.unstablekingdoms.game.Npcs");
            Method store = npcs.getDeclaredMethod("store", MinecraftServer.class);
            store.setAccessible(true);
            Object st = store.invoke(null, s);
            Field all = st.getClass().getDeclaredField("all");
            all.setAccessible(true);
            Object m = all.get(st);
            if (m instanceof Map<?, ?> map) {
                for (Object k : map.keySet()) if (k instanceof String n) out.add(n);
            }
        } catch (Throwable ignored) {
        }
        return out;
    }

    private static void collect(Object o, Set<String> out, int depth, Map<Object, Boolean> seen) {
        if (o == null || depth > 3) return;
        if (o instanceof String str) {
            if (str.length() >= 3 && str.length() <= 16 && str.matches("[A-Za-z0-9_]+")) out.add(str);
            return;
        }
        if (o instanceof Number || o instanceof Boolean || o instanceof Enum<?> || o.getClass().getName().startsWith("net.minecraft")) return;
        if (seen.put(o, Boolean.TRUE) != null) return;
        if (o instanceof Map<?, ?> map) {
            for (Map.Entry<?, ?> e : map.entrySet()) {
                collect(e.getKey(), out, depth + 1, seen);
                collect(e.getValue(), out, depth + 1, seen);
            }
            return;
        }
        if (o instanceof Collection<?> c) {
            for (Object x : c) collect(x, out, depth + 1, seen);
            return;
        }
        if (o.getClass().isArray()) {
            if (o instanceof Object[] arr) for (Object x : arr) collect(x, out, depth + 1, seen);
            return;
        }
        if (o.getClass().getName().startsWith("dev.unstablekingdoms")) {
            for (Field f : o.getClass().getDeclaredFields()) {
                if (Modifier.isStatic(f.getModifiers())) continue;
                try {
                    f.setAccessible(true);
                    collect(f.get(o), out, depth + 1, seen);
                } catch (Throwable ignored) {
                }
            }
        }
    }
}
