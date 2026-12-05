package dev.unstablesmp;

import net.minecraft.class_124;
import net.minecraft.class_3222;

/** Wars between characters on the SMP map. (Filled in by the war update.) */
final class War {
    private War() {}

    static void open(class_3222 p) {
        p.method_7346();
        Txt.tell(p, "Wars are coming in the next update.", class_124.field_1054);
    }
}
