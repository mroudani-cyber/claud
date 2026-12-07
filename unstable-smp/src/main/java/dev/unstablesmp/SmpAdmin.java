package dev.unstablesmp;

import net.minecraft.class_124;
import net.minecraft.class_3222;

/** Admin page for the SMP map: bots, wars, places, map reset. (Filled in by the bots update.) */
final class SmpAdmin {
    private SmpAdmin() {}

    static void open(class_3222 p) {
        p.method_7346();
        long next = Mode.nextReset();
        Txt.tell(p, "SMP map '" + Mode.level() + "'. Next reset: " + (next < 0 ? "not planned" : new java.util.Date(next).toString()), class_124.field_1065);
    }
}
