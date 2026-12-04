package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import dev.unstablefarlands.story.Squad;
import net.minecraft.class_124;
import net.minecraft.class_1792;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_3222;

/**
 * The story's squad orders (its G-key screen) as a chest menu, so players WITHOUT the
 * mod can command their allies too. Same orders, same code: Squad.command.
 *   /squad  or  /orders
 */
final class SquadMenu {
    private SquadMenu() {}

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("squad").executes(c -> open(c.getSource().method_9207())));
        d.register(class_2170.method_9247("orders").executes(c -> open(c.getSource().method_9207())));
    }

    static int open(class_3222 p) {
        if (Journey.kingdomsWorld()) {
            Txt.tell(p, "Squad orders are for Unstable Story.", class_124.field_1080);
            return 0;
        }
        Gui g = new Gui("Squad Orders", 3, class_124.field_1061);
        order(g, 10, class_1802.field_8719, "FOLLOW ME", "Back to your side", "follow");
        order(g, 12, class_1802.field_8251, "GO THERE", "Where you're looking (look first, then /squad)", "goto");
        order(g, 14, class_1802.field_8371, "CHARGE", "Attack the nearest enemies", "charge");
        order(g, 16, class_1802.field_8255, "GUARD ME", "Form a ring around you", "guard");
        g.set(22, Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
        g.open(p);
        return 1;
    }

    private static void order(Gui g, int slot, class_1792 icon, String name, String what, String id) {
        g.set(slot, Gui.item(icon, name, class_124.field_1065, what, "Allies within 160 blocks obey"), pl -> {
            pl.method_7346();
            try {
                Squad.command(pl, id);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("Squad order {} failed: {}", id, t.toString());
            }
        });
    }
}
