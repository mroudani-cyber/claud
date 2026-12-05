package dev.unstablesmp;

import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import net.minecraft.class_124;
import net.minecraft.class_1270;
import net.minecraft.class_1277;
import net.minecraft.class_1657;
import net.minecraft.class_1661;
import net.minecraft.class_1707;
import net.minecraft.class_1713;
import net.minecraft.class_1792;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2561;
import net.minecraft.class_3222;
import net.minecraft.class_3917;
import net.minecraft.class_5250;
import net.minecraft.class_747;
import net.minecraft.class_9290;
import net.minecraft.class_9296;
import net.minecraft.class_9334;

/**
 * Small chest-menu builder: put items in slots, give each one a click action.
 * Works with an unmodded client too (it's a normal chest screen); nothing can be taken out.
 */
final class Gui {
    private final int rows;
    private final String title;
    private final class_1277 inv;
    private final Map<Integer, Consumer<class_3222>> actions = new HashMap<>();
    private class_124 accent = class_124.field_1065;

    Gui(String title, int rows) {
        this.title = title;
        this.rows = rows;
        this.inv = new class_1277(rows * 9);
    }

    Gui(String title, int rows, class_124 accent) {
        this(title, rows);
        this.accent = accent;
    }

    /** Stained glass in the menu's colour. */
    private static class_1792 glass(class_124 c) {
        if (c == class_124.field_1065) return class_1802.field_8761; // gold -> orange
        if (c == class_124.field_1054) return class_1802.field_8703; // yellow
        if (c == class_124.field_1060 || c == class_124.field_1077) return class_1802.field_8581; // green -> lime
        if (c == class_124.field_1075 || c == class_124.field_1062) return class_1802.field_8196; // aqua -> light blue
        if (c == class_124.field_1061 || c == class_124.field_1079) return class_1802.field_8879; // red
        if (c == class_124.field_1076) return class_1802.field_8119; // light purple -> magenta
        if (c == class_124.field_1064) return class_1802.field_8739; // purple
        return class_1802.field_8736; // white
    }

    int size() {
        return rows * 9;
    }

    Gui set(int slot, class_1799 item, Consumer<class_3222> onClick) {
        inv.method_5447(slot, item);
        if (onClick != null) actions.put(slot, onClick);
        return this;
    }

    /** Index (0..) -> slot inside the frame (rows 1..rows-2, columns 1..7). */
    int inner(int i) {
        return (1 + i / 7) * 9 + 1 + i % 7;
    }

    int innerCount() {
        return Math.max(0, rows - 2) * 7;
    }

    int bottom(int col) {
        return (rows - 1) * 9 + col;
    }

    /**
     * MCPVP-style frame: top and bottom rows in the menu's colour with black between,
     * black sides, coloured corners. Inside stays clean.
     */
    private void frame() {
        class_1792 col = glass(accent), dark = class_1802.field_8157;
        if (rows < 3) {
            for (int i = 0; i < size(); i++) if (inv.method_5438(i).method_7960()) inv.method_5447(i, pane(i % 2 == 0 ? col : dark));
            return;
        }
        for (int i = 0; i < size(); i++) {
            if (!inv.method_5438(i).method_7960()) continue;
            int r = i / 9, c = i % 9;
            boolean topBottom = r == 0 || r == rows - 1, side = c == 0 || c == 8;
            if (topBottom) inv.method_5447(i, pane(c % 2 == 0 ? col : dark));
            else if (side) inv.method_5447(i, pane(dark));
        }
    }

    private static class_1799 pane(class_1792 it) {
        class_1799 s = new class_1799(it);
        s.method_57379(class_9334.field_49631, class_2561.method_43470(" "));
        s.method_57379(class_9334.field_56400, new net.minecraft.class_10712(true, new java.util.LinkedHashSet<>())); // no tooltip at all
        return s;
    }

    /** Clean icons: no "+7 Attack Damage" lines under swords etc. */
    static class_1799 clean(class_1799 s) {
        java.util.LinkedHashSet<net.minecraft.class_9331<?>> hide = new java.util.LinkedHashSet<>();
        hide.add(class_9334.field_49636);
        s.method_57379(class_9334.field_56400, new net.minecraft.class_10712(false, hide));
        return s;
    }

    static final String LINE = "\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac\u25ac";

    /** Lore in the MCPVP look: divider, grey text, yellow "\u00bb Click ..." prompts. */
    static List<class_2561> lore(String... lines) {
        List<class_2561> l = new ArrayList<>();
        l.add(plain(LINE, class_124.field_1063));
        for (String line : lines) {
            boolean click = line.startsWith("Click") || line.startsWith("Pick") || line.startsWith("Same as");
            if (click) {
                l.add(plain(" ", class_124.field_1080));
                l.add(class_2561.method_43470("\u00bb ").method_27694(st -> st.method_10977(class_124.field_1054).method_10978(false))
                    .method_10852(plain(line, class_124.field_1054)));
            } else {
                l.add(plain(line, class_124.field_1080));
            }
        }
        return l;
    }

    static void ding(class_3222 p) {
        sound(p, net.minecraft.class_3417.field_14622, 1.2F);
    }

    private static final Map<java.util.UUID, Long> LAST_CLICK = new java.util.concurrent.ConcurrentHashMap<>();

    private static void sound(class_3222 p, net.minecraft.class_6880<net.minecraft.class_3414> snd, float pitch) {
        if (!Prefs.on(p.method_5667(), Prefs.SOUNDS)) return;
        try {
            p.field_13987.method_14364(new net.minecraft.class_2767(snd, net.minecraft.class_3419.field_15250,
                p.method_23317(), p.method_23318(), p.method_23321(), 0.5F, pitch, p.method_59922().method_43055()));
        } catch (Throwable ignored) {
        }
    }

    /** Selected look: enchant glow. */
    static class_1799 glow(class_1799 s) {
        s.method_57379(class_9334.field_49641, Boolean.TRUE);
        return s;
    }

    /** Bold coloured name, MCPVP style. */
    static class_5250 title(String s, class_124 color) {
        return class_2561.method_43470(s).method_27694(st -> st.method_10977(color).method_10978(false).method_10982(true));
    }

    void open(class_3222 p) {
        frame();
        class_3917<?> type = switch (rows) {
            case 1 -> class_3917.field_18664;
            case 2 -> class_3917.field_18665;
            case 3 -> class_3917.field_17326;
            case 4 -> class_3917.field_18666;
            case 5 -> class_3917.field_18667;
            default -> class_3917.field_17327;
        };
        p.method_17355(new class_747(
            (class_1270) (syncId, playerInv, pl) -> new Menu(type, syncId, playerInv, inv, rows, actions),
            class_2561.method_43470("\u00bb ").method_27694(st -> st.method_10977(class_124.field_1063))
                .method_10852(class_2561.method_43470(title).method_27694(st -> st.method_10977(accent).method_10982(true)))));
        sound(p, net.minecraft.class_3417.field_14622, 1.6F);
    }

    // ------------------------------------------------------------ items

    static class_5250 plain(String s, class_124 color) {
        return class_2561.method_43470(s).method_27694(st -> st.method_10977(color).method_10978(false));
    }

    static class_1799 item(class_1792 it, String name, class_124 color, String... lore) {
        class_1799 s = new class_1799(it);
        s.method_57379(class_9334.field_49631, title(name, color));
        if (lore.length > 0) s.method_57379(class_9334.field_49632, new class_9290(lore(lore)));
        return clean(s);
    }

    /** Head with a player's real skin. */
    static class_1799 head(GameProfile profile, String name, class_124 color, String... lore) {
        class_1799 s = item(class_1802.field_8575, name, color, lore);
        s.method_57379(class_9334.field_49617, class_9296.method_73307(profile));
        return s;
    }

    /**
     * Head wearing a story character's real skin: the same signed texture the story
     * dresses its bot in (config/unstablefarlands/skins/<ign>.json, fetched by the story
     * from Mojang). Falls back to looking the account up by name.
     */
    static class_1799 skinHead(String ign) {
        class_1799 s = new class_1799(class_1802.field_8575);
        String[] tex = Skins.get(ign);
        if (tex != null) {
            com.google.common.collect.Multimap<String, com.mojang.authlib.properties.Property> m = com.google.common.collect.LinkedHashMultimap.create();
            m.put("textures", new com.mojang.authlib.properties.Property("textures", tex[0], tex[1]));
            GameProfile gp = new GameProfile(java.util.UUID.nameUUIDFromBytes(("unstablesmp:" + ign).getBytes()), ign.length() > 16 ? ign.substring(0, 16) : ign,
                new com.mojang.authlib.properties.PropertyMap(m));
            s.method_57379(class_9334.field_49617, class_9296.method_73307(gp));
        } else {
            s.method_57379(class_9334.field_49617, class_9296.method_74889(ign));
        }
        return s;
    }

    /** Head looked up by name (for players who are offline). */
    static class_1799 head(String ign, String name, class_124 color, String... lore) {
        class_1799 s = item(class_1802.field_8575, name, color, lore);
        s.method_57379(class_9334.field_49617, class_9296.method_74889(ign));
        return s;
    }

    private static final class Menu extends class_1707 {
        private final Map<Integer, Consumer<class_3222>> actions;
        private final int slots;

        Menu(class_3917<?> type, int syncId, class_1661 playerInv, class_1277 inv, int rows, Map<Integer, Consumer<class_3222>> actions) {
            super(type, syncId, playerInv, inv, rows);
            this.actions = actions;
            this.slots = rows * 9;
        }

        @Override
        public void method_7593(int slot, int button, class_1713 type, class_1657 player) {
            if (!(player instanceof class_3222 p)) return;
            this.method_34252(); // undo the client's "picked up the item" prediction
            Consumer<class_3222> a = slot >= 0 && slot < slots ? actions.get(slot) : null;
            if (a == null) return;
            long now = System.currentTimeMillis();
            Long last = LAST_CLICK.get(p.method_5667());
            if (last != null && now - last < SmpConfig.get().menuClickCooldownMs) return; // spam-clicking
            LAST_CLICK.put(p.method_5667(), now);
            sound(p, net.minecraft.class_3417.field_15015, 1.0F);
            try {
                a.accept(p);
            } catch (Throwable t) {
                UnstableSmp.LOG.warn("Menu click failed", t);
            }
        }

        @Override
        public class_1799 method_7601(class_1657 player, int slot) {
            return class_1799.field_8037;
        }

        @Override
        public boolean method_7597(class_1657 player) {
            return true;
        }
    }
}
