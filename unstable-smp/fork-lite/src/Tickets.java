package dev.unstablesmp;

import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.minecraft.class_1923;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import net.minecraft.class_3230;
import net.minecraft.class_5321;
import net.minecraft.class_7924;
import net.minecraft.server.MinecraftServer;

/**
 * Keeps chunks loaded the way /forceload does, but without its catch: in 1.21.11 "forceload add" loads (and
 * generates) every chunk right there on the main thread, so a batch of new land can freeze the server for a
 * minute and the watchdog kills it. A chunk ticket only asks for the chunks; the generator threads make them in
 * the background while the server keeps ticking, and callers wait for them to be loaded.
 */
final class Tickets {
    private static final Pattern FL = Pattern.compile("execute in (\\S+) run forceload (add|remove) (-?\\d+) (-?\\d+) (-?\\d+) (-?\\d+)");

    private Tickets() {
    }

    /** Takes the same text as a forceload command ("execute in DIM run forceload add|remove x0 z0 x1 z1"). */
    static void cmd(MinecraftServer s, String command) {
        Matcher m = FL.matcher(command);
        if (!m.matches()) {
            FfaLife.cmd(s, command);
            return;
        }
        class_3218 w = s.method_3847(class_5321.method_29179(class_7924.field_41223, class_2960.method_60654(m.group(1))));
        if (w == null) return;
        boolean add = m.group(2).equals("add");
        int x0 = Math.floorDiv(Math.min(Integer.parseInt(m.group(3)), Integer.parseInt(m.group(5))), 16);
        int x1 = Math.floorDiv(Math.max(Integer.parseInt(m.group(3)), Integer.parseInt(m.group(5))), 16);
        int z0 = Math.floorDiv(Math.min(Integer.parseInt(m.group(4)), Integer.parseInt(m.group(6))), 16);
        int z1 = Math.floorDiv(Math.max(Integer.parseInt(m.group(4)), Integer.parseInt(m.group(6))), 16);
        if ((long) (x1 - x0 + 1) * (z1 - z0 + 1) > 1024) return; // never more than a 32x32 area
        for (int x = x0; x <= x1; x++) {
            for (int z = z0; z <= z1; z++) {
                class_1923 c = new class_1923(x, z);
                if (add) w.method_14178().method_66009(class_3230.field_14031, c, 0);
                else w.method_14178().method_66010(class_3230.field_14031, c, 0);
            }
        }
    }
}
