package dev.unstablesmp;

import net.minecraft.class_124;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2170;
import net.minecraft.class_3222;

/** Admin menu: every world folder on the server, what it is, and which one the server plays. */
final class Worlds {
    private Worlds() {}

    private static boolean op(class_3222 p) {
        return class_2170.method_71774(class_2170.field_31839).test(p.method_64396());
    }

    static void open(class_3222 p) {
        if (!op(p)) return;
        Gui g = new Gui("Worlds", 4, class_124.field_1075);
        int i = 0;
        for (String w : Mode.worlds()) {
            if (i >= g.innerCount()) break;
            Mode.Kind k = Mode.modeOf(w);
            boolean cur = w.equals(Mode.level());
            class_1799 it = Gui.item(k == Mode.Kind.SMP ? class_1802.field_8371 : k == Mode.Kind.KINGDOMS ? class_1802.field_8137 : class_1802.field_8529,
                w + (cur ? "  (playing now)" : ""), cur ? class_124.field_1060 : class_124.field_1068,
                "Mode: " + label(k), w.equals(SmpConfig.get().mapResetWorld) && SmpConfig.get().mapResetDays > 0
                    ? "Resets every " + SmpConfig.get().mapResetDays + " days" : "Never resets", "Click to change or switch to it");
            g.set(g.inner(i++), cur ? Gui.glow(it) : it, pl -> world(pl, w));
        }
        if (i == 0) g.set(13, Gui.item(class_1802.field_8077, "No worlds found", class_124.field_1061, "World folders sit next to the server jar"), null);
        g.set(g.bottom(4), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), AdminMenu::open);
        g.open(p);
    }

    static String label(Mode.Kind k) {
        return switch (k) {
            case STORY -> "Unstable Story";
            case KINGDOMS -> "Unstable Kingdoms";
            case SMP -> "SMP map (fights, kits, bots - no story)";
        };
    }

    private static void world(class_3222 p, String w) {
        if (!op(p)) return;
        Mode.Kind k = Mode.modeOf(w);
        boolean cur = w.equals(Mode.level());
        Gui g = new Gui("World ┃ " + w, 3, class_124.field_1075);
        Object[][] modes = {{Mode.Kind.STORY, class_1802.field_8529, 10}, {Mode.Kind.KINGDOMS, class_1802.field_8137, 11}, {Mode.Kind.SMP, class_1802.field_8371, 12}};
        for (Object[] m : modes) {
            Mode.Kind mk = (Mode.Kind) m[0];
            class_1799 it = Gui.item((net.minecraft.class_1792) m[1], label(mk), mk == k ? class_124.field_1060 : class_124.field_1080,
                mk == k ? "This world is this" : "Click to make this world " + mk.name().toLowerCase(), cur ? "Applies after a restart" : "");
            g.set((int) m[2], mk == k ? Gui.glow(it) : it, pl -> {
                if (Mode.setMode(w, mk)) Txt.tell(pl, w + " is now: " + label(mk) + (cur ? " - restart to apply." : "."), class_124.field_1060);
                world(pl, w);
            });
        }
        g.set(15, Gui.glow(Gui.item(class_1802.field_8839, cur ? "Restart this world" : "Play this world", class_124.field_1060,
            cur ? "Saves and restarts (15s)" : "Saves, switches the server to " + w, "and restarts (15s)")), pl -> {
                pl.method_7346();
                if (!cur && !Mode.writeLevelName(w)) {
                    Txt.tell(pl, "Could not change server.properties - see the log.", class_124.field_1061);
                    return;
                }
                Restart.schedule(pl.method_51469().method_8503(), cur ? "Restarting " + w : "Switching to the world " + w);
            });
        g.set(g.bottom(4), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Worlds::open);
        g.open(p);
    }
}
