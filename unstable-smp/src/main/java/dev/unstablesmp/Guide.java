package dev.unstablesmp;

import dev.unstablefarlands.story.PlayerProgress;
import dev.unstablefarlands.story.StoryDirector;
import dev.unstablefarlands.story.StoryEvents;
import dev.unstablefarlands.story.StoryManager;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1259;
import net.minecraft.class_2338;
import net.minecraft.class_2561;
import net.minecraft.class_3213;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * The story's objective panel, compass and choice pop-ups are drawn by the mod on the player's
 * own game. Players who joined with plain Minecraft get this instead: a bar at the top of the
 * screen with the current objective, how far the target is and which way to turn.
 */
final class Guide {
    private static final Map<UUID, class_3213> BARS = new HashMap<>();
    private static final Set<UUID> TOLD = new HashSet<>();
    private static final String[] ARROWS = {"↑", "↗", "→", "↘", "↓", "↙", "←", "↖"};
    private static long ticks;

    private Guide() {}

    static void tick(MinecraftServer server) {
        if (++ticks % 5 != 0) return;
        Set<UUID> seen = new HashSet<>();
        if (SmpConfig.get().objectiveBar && !Journey.kingdomsWorld()) {
            for (class_3222 p : server.method_3760().method_14571()) {
                try {
                    if (StoryEvents.canReceive(p) || !Prefs.on(p.method_5667(), Prefs.BAR)) continue; // has the mod: it draws its own panel
                    PlayerProgress pr = StoryManager.progress(p);
                    if (pr == null || !pr.started || pr.finished || StoryManager.paused(pr)) continue;
                    String obj = StoryDirector.objective(pr);
                    if (obj == null || obj.isBlank()) continue;
                    seen.add(p.method_5667());
                    show(p, pr, obj);
                } catch (Throwable ignored) {
                }
            }
        }
        BARS.entrySet().removeIf(e -> {
            if (seen.contains(e.getKey())) return false;
            e.getValue().method_14094();
            return true;
        });
    }

    private static void show(class_3222 p, PlayerProgress pr, String obj) {
        class_3213 bar = BARS.computeIfAbsent(p.method_5667(), k -> {
            class_3213 b = new class_3213(class_2561.method_43473(), class_1259.class_1260.field_5782, class_1259.class_1261.field_5795);
            b.method_14088(p);
            if (TOLD.add(p.method_5667())) Txt.tell(p, "Your objective is in the bar at the top of the screen. For the full story screens (journal, squad, choices) "
                + "put the Unstable SMP jar in your own mods folder too (Fabric 1.21.11).", class_124.field_1080);
            return b;
        });
        var name = Txt.text("▶ ", class_124.field_1076).method_10852(Txt.text(obj, class_124.field_1068));
        class_2338 t = null;
        try {
            t = StoryDirector.target(p, pr);
        } catch (Throwable ignored) {
        }
        if (t != null) {
            double dx = t.method_10263() + 0.5 - p.method_23317(), dz = t.method_10260() + 0.5 - p.method_23321();
            double dist = Math.sqrt(dx * dx + dz * dz);
            if (dist > 4) {
                double toTarget = Math.toDegrees(Math.atan2(-dx, dz)); // Minecraft yaw of the direction
                double rel = ((toTarget - p.method_36454()) % 360 + 540) % 360 - 180;
                String arrow = ARROWS[(int) Math.floorMod(Math.round(rel / 45.0), 8)];
                name = name.method_10852(Txt.text("   " + arrow + " " + (int) dist + "m", class_124.field_1054));
            }
        }
        bar.method_5413(name);
        int steps = 0;
        try {
            steps = StoryDirector.stepCount(pr);
        } catch (Throwable ignored) {
        }
        bar.method_5408(steps > 0 ? Math.min(1f, (pr.step + 1f) / steps) : 1f);
        if (!bar.method_14092().contains(p)) bar.method_14088(p); // relogged: new player object
    }

    static void forget(class_3222 p) {
        class_3213 b = BARS.remove(p.method_5667());
        if (b != null) b.method_14094();
    }
}
