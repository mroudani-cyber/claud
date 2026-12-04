package dev.unstablesmp;

import net.minecraft.class_124;
import net.minecraft.class_2558;
import net.minecraft.class_2561;
import net.minecraft.class_3222;
import net.minecraft.class_5250;

/** Chat helpers (Minecraft names are Fabric intermediary names). */
final class Txt {
    private Txt() {}

    static class_5250 text(String s, class_124 color) {
        return class_2561.method_43470(s).method_27692(color);
    }

    /** Clickable [BUTTON] that runs a command. */
    static class_5250 button(String label, String command, class_124 color) {
        return class_2561.method_43470(label)
            .method_27694(st -> st.method_10977(color).method_10982(true).method_10958(new class_2558.class_10609(command)));
    }

    static void tell(class_3222 p, String s, class_124 color) {
        p.method_64398(text(s, color));
    }
}
