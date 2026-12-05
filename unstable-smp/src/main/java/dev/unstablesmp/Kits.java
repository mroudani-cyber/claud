package dev.unstablesmp;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.StringReader;
import dev.unstablefarlands.characters.StoryCharacter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.class_124;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_2168;
import net.minecraft.class_2170;
import net.minecraft.class_2290;
import net.minecraft.class_2291;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;

/**
 * SMP map: /kits - play as one of the Unstable SMP characters with their max gear and their
 * signature weapons. The kit replaces your inventory; you look like the character (name + skin)
 * to everyone else. Items are written the way /give writes them, so they're easy to change.
 */
final class Kits {
    record Kit(StoryCharacter who, String title, class_124 color, String[] lore, String[] items) {}

    // ---------------------------------------------------------------- shared pieces

    static final String ARMOR = "protection:4,unbreaking:3,mending:1";

    static String armor(String piece, String extra) {
        return "minecraft:netherite_" + piece + "[enchantments={" + ARMOR + (extra.isEmpty() ? "" : "," + extra) + "},unbreakable={}]";
    }

    static final String HELMET = armor("helmet", "respiration:3,aqua_affinity:1");
    static final String CHEST = armor("chestplate", "");
    static final String LEGS = armor("leggings", "swift_sneak:3");
    static final String BOOTS = armor("boots", "feather_falling:4,depth_strider:3");
    static final String SWORD = "minecraft:netherite_sword[enchantments={sharpness:5,fire_aspect:2,looting:3,sweeping_edge:3,unbreaking:3,mending:1},unbreakable={}]";
    static final String AXE = "minecraft:netherite_axe[enchantments={sharpness:5,efficiency:5,unbreaking:3,mending:1},unbreakable={}]";
    static final String PICK = "minecraft:netherite_pickaxe[enchantments={efficiency:5,fortune:3,unbreaking:3,mending:1},unbreakable={}]";
    static final String BOW = "minecraft:bow[enchantments={power:5,punch:2,flame:1,infinity:1,unbreaking:3},unbreakable={}]";
    static final String GAPPLES = "minecraft:golden_apple 64";
    static final String NOTCH = "minecraft:enchanted_golden_apple 8";
    static final String PEARLS = "minecraft:ender_pearl 16";
    static final String TOTEMS = "minecraft:totem_of_undying 1";
    static final String STEAK = "minecraft:cooked_beef 64";
    static final String BLOCKS = "minecraft:cobblestone 64";
    static final String WATER = "minecraft:water_bucket 1";

    /** Spoke's totem: pops like a totem but leaves you much stronger. */
    static final String SPOKE_TOTEM = "minecraft:totem_of_undying[custom_name={text:\"Spoke's Enchanted Totem\",color:\"gold\",bold:true,italic:false},"
        + "lore=[{text:\"Pops like a totem - then Strength II,\",color:\"gray\",italic:false},{text:\"Resistance II and Regeneration III\",color:\"gray\",italic:false}],"
        + "enchantment_glint_override=true,custom_data={usmp_totem:1b},"
        + "death_protection={death_effects:[{type:\"minecraft:clear_all_effects\"},{type:\"minecraft:apply_effects\",effects:["
        + "{id:\"minecraft:regeneration\",duration:900,amplifier:2},{id:\"minecraft:absorption\",duration:200,amplifier:3},"
        + "{id:\"minecraft:strength\",duration:600,amplifier:1},{id:\"minecraft:resistance\",duration:600,amplifier:1},"
        + "{id:\"minecraft:fire_resistance\",duration:1200,amplifier:0}]}]}]";

    // ---------------------------------------------------------------- the kits

    static final List<Kit> KITS = List.of(
        new Kit(StoryCharacter.WEMMBU, "Wemmbu", class_124.field_1065, new String[] {"The mace and the wind", "Orbital strike cannon"},
            new String[] {HELMET, CHEST, LEGS, BOOTS, "minecraft:mace[enchantments={density:5,wind_burst:3,unbreaking:3,mending:1},unbreakable={}]", SWORD,
                "minecraft:wind_charge 64", Weapons.item("orbital"), PEARLS, GAPPLES, NOTCH, TOTEMS, TOTEMS, STEAK, BLOCKS, WATER, PICK,
                "offhand:" + TOTEMS}),
        new Kit(StoryCharacter.SPOKE, "Spoke", class_124.field_1080, new String[] {"Enchanted totems and the Null army", "Wither cannon"},
            new String[] {HELMET, CHEST, LEGS, BOOTS, SWORD, AXE, Weapons.item("wither"), Weapons.item("nullarmy"), SPOKE_TOTEM, SPOKE_TOTEM,
                PEARLS, GAPPLES, NOTCH, STEAK, BLOCKS, WATER, PICK, "offhand:" + SPOKE_TOTEM}),
        new Kit(StoryCharacter.PARROTX2, "ParrotX2", class_124.field_1060, new String[] {"Trident and the skies", "Wolf cannon"},
            new String[] {HELMET, CHEST, LEGS, BOOTS, SWORD,
                "minecraft:trident[enchantments={loyalty:3,impaling:5,channeling:1,unbreaking:3,mending:1},unbreakable={}]", Weapons.item("wolf"),
                "minecraft:elytra[enchantments={unbreaking:3,mending:1},unbreakable={}]", "minecraft:firework_rocket[fireworks={flight_duration:3}] 64",
                PEARLS, GAPPLES, NOTCH, TOTEMS, STEAK, BLOCKS, WATER, "offhand:" + TOTEMS}),
        new Kit(StoryCharacter.SAPARATA, "King Saps", class_124.field_1054, new String[] {"The king's crossbow", "Arrow cannon"},
            new String[] {HELMET, CHEST, LEGS, BOOTS, SWORD,
                "minecraft:crossbow[enchantments={quick_charge:3,multishot:1,unbreaking:3,mending:1},unbreakable={}]", Weapons.item("arrow"), BOW,
                "minecraft:arrow 64", "minecraft:spectral_arrow 64", PEARLS, GAPPLES, NOTCH, TOTEMS, STEAK, BLOCKS, WATER, "offhand:" + TOTEMS}),
        new Kit(StoryCharacter.CLOWNPIERCE, "ClownPierce", class_124.field_1061, new String[] {"Chaos, TNT and crossbows", "Orbital strike + arrow cannon"},
            new String[] {HELMET, CHEST, LEGS, BOOTS, SWORD,
                "minecraft:crossbow[enchantments={quick_charge:3,piercing:4,unbreaking:3,mending:1},unbreakable={}]", Weapons.item("orbital"),
                Weapons.item("arrow"), "minecraft:tnt 64", "minecraft:flint_and_steel[unbreakable={}]", "minecraft:arrow 64", PEARLS, GAPPLES, NOTCH,
                TOTEMS, STEAK, BLOCKS, "offhand:" + TOTEMS}));

    // ---------------------------------------------------------------- state

    private static final Map<UUID, Long> LAST = new HashMap<>();
    private static final Map<UUID, StoryCharacter> PLAYS = new HashMap<>();

    private Kits() {}

    static StoryCharacter plays(UUID id) {
        return PLAYS.get(id);
    }

    static void register(CommandDispatcher<class_2168> d) {
        d.register(class_2170.method_9247("kits").executes(c -> open(c.getSource().method_9207())));
        d.register(class_2170.method_9247("kit").executes(c -> open(c.getSource().method_9207())));
    }

    static int open(class_3222 p) {
        if (!Mode.smp()) {
            Txt.tell(p, "Kits are for the SMP map.", class_124.field_1080);
            return 0;
        }
        Gui g = new Gui("Kits", 4, class_124.field_1061);
        int[] slots = {11, 12, 13, 14, 15};
        for (int i = 0; i < KITS.size() && i < slots.length; i++) {
            Kit k = KITS.get(i);
            boolean mine = PLAYS.get(p.method_5667()) == k.who;
            String[] lore = new String[k.lore.length + 3];
            System.arraycopy(k.lore, 0, lore, 0, k.lore.length);
            lore[k.lore.length] = "Max netherite gear, totems, gapples";
            lore[k.lore.length + 1] = "Replaces your inventory";
            lore[k.lore.length + 2] = mine ? "You play " + k.title : "Click to play as " + k.title;
            class_1799 head = Gui.skinHead(k.who.ign);
            class_1799 it = Gui.head(k.who.ign, k.title, k.color, lore);
            g.set(slots[i], mine ? Gui.glow(it) : it, pl -> give(pl, k));
        }
        long left = cooldownLeft(p);
        g.set(g.bottom(2), Gui.item(class_1802.field_8557, left > 0 ? "Next kit in " + (left / 60 + 1) + " min" : "Kit ready", left > 0 ? class_124.field_1054 : class_124.field_1060,
            "Kit cooldown: " + SmpConfig.get().kitCooldownMinutes + " min"), null);
        g.set(g.bottom(4), Gui.item(class_1802.field_8371, "War", class_124.field_1061, "Declare war on another player", "/war"), War::open);
        g.set(g.bottom(6), Gui.item(class_1802.field_8137, "Back", class_124.field_1080), Menus::hub);
        g.open(p);
        return 1;
    }

    private static long cooldownLeft(class_3222 p) {
        if (op(p)) return 0;
        Long t = LAST.get(p.method_5667());
        long cd = SmpConfig.get().kitCooldownMinutes * 60_000L;
        return t == null ? 0 : Math.max(0, (t + cd - System.currentTimeMillis()) / 1000);
    }

    private static boolean op(class_3222 p) {
        return class_2170.method_71774(class_2170.field_31839).test(p.method_64396());
    }

    static void give(class_3222 p, Kit k) {
        p.method_7346();
        long left = cooldownLeft(p);
        if (left > 0) {
            Txt.tell(p, "You can take a kit again in " + (left / 60) + "m " + (left % 60) + "s.", class_124.field_1061);
            return;
        }
        if (Essentials.combatLeft(p) > 0 && !op(p)) {
            Txt.tell(p, "Not in the middle of a fight.", class_124.field_1061);
            return;
        }
        MinecraftServer server = p.method_51469().method_8503();
        class_1799[] inv = build(server, k);
        if (inv == null) {
            Txt.tell(p, "That kit couldn't be made - see the server log.", class_124.field_1061);
            return;
        }
        var pi = p.method_31548();
        pi.method_5448(); // clear
        for (int i = 0; i < inv.length; i++) if (inv[i] != null && !inv[i].method_7960()) pi.method_5447(i, inv[i]);
        p.field_7512.method_7623();
        LAST.put(p.method_5667(), System.currentTimeMillis());
        PLAYS.put(p.method_5667(), k.who);
        if (SmpConfig.get().characterLook) {
            Disguise.KIT_LOOK.put(p.method_5667(), k.who.ign);
            Skins.fetch(k.who.ign);
        }
        Missions.title(List.of(p), Gui.title(k.title.toUpperCase(), k.color), Gui.plain("Kit equipped - /war to start a battle", class_124.field_1080), 50);
        Gui.ding(p);
    }

    /** Kit contents as a 41-slot inventory: 0-35 main, 36 feet, 37 legs, 38 chest, 39 head, 40 offhand. */
    static class_1799[] build(MinecraftServer server, Kit k) {
        class_1799[] inv = new class_1799[41];
        int next = 0;
        for (String raw : k.items) {
            String s = raw;
            int slot = -1;
            if (s.startsWith("offhand:")) {
                slot = 40;
                s = s.substring(8);
            } else if (s.startsWith("minecraft:netherite_helmet")) slot = 39;
            else if (s.startsWith("minecraft:netherite_chestplate")) slot = 38;
            else if (s.startsWith("minecraft:netherite_leggings")) slot = 37;
            else if (s.startsWith("minecraft:netherite_boots")) slot = 36;
            class_1799 st = item(server, s);
            if (st == null) return null;
            if (slot < 0) slot = next++;
            inv[slot] = st;
        }
        return inv;
    }

    /** "minecraft:item[components] count" -> stack, the same way /give reads it. */
    static class_1799 item(MinecraftServer server, String s) {
        try {
            int count = 1;
            int sp = s.lastIndexOf(' ');
            if (sp > 0 && s.substring(sp + 1).matches("\\d+")) {
                count = Integer.parseInt(s.substring(sp + 1));
                s = s.substring(0, sp);
            }
            var r = new class_2291(server.method_30611()).method_9789(new StringReader(s));
            return new class_2290(r.comp_628(), r.comp_2439()).method_9781(count, false);
        } catch (Exception e) {
            UnstableSmp.LOG.error("Kit item '{}' is wrong: {}", s, e.getMessage());
            return null;
        }
    }

    static void forget(UUID id) {
        PLAYS.remove(id);
        Disguise.KIT_LOOK.remove(id);
    }
}
