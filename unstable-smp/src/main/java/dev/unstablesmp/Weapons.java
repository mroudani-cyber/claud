package dev.unstablesmp;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.class_124;
import net.minecraft.class_1268;
import net.minecraft.class_1269;
import net.minecraft.class_1282;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_1297;
import net.minecraft.class_1299;
import net.minecraft.class_1304;
import net.minecraft.class_1308;
import net.minecraft.class_1309;
import net.minecraft.class_1493;
import net.minecraft.class_1541;
import net.minecraft.class_1657;
import net.minecraft.class_1665;
import net.minecraft.class_1667;
import net.minecraft.class_1675;
import net.minecraft.class_1687;
import net.minecraft.class_1799;
import net.minecraft.class_1802;
import net.minecraft.class_1937;
import net.minecraft.class_2170;
import net.minecraft.class_2398;
import net.minecraft.class_239;
import net.minecraft.class_243;
import net.minecraft.class_2487;
import net.minecraft.class_2902;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3417;
import net.minecraft.class_3419;
import net.minecraft.class_3730;
import net.minecraft.class_3966;
import net.minecraft.class_9279;
import net.minecraft.class_9334;
import net.minecraft.server.MinecraftServer;

/**
 * The SMP cannons. Right-click to fire at what you look at (up to 200 blocks):
 *  - orbital   rings of TNT rain down on the spot after a beam warns everyone
 *  - wither    Spoke's wither cannon: a burst of wither skulls
 *  - wolf      a pack of tamed wolves is launched and goes for the target
 *  - arrow     a volley of crit arrows
 *  - nullarmy  Spoke's Null army: soldiers (VexBot players, or Null wither skeletons) fight for you
 * They only work on the SMP map (operators can use them anywhere) and never inside the arena or lobby.
 * With smpCannonsBreakBlocks off, nothing they do breaks blocks.
 */
final class Weapons {
    private static final Random RNG = new Random();
    private static long tick;

    private Weapons() {}

    // ---------------------------------------------------------------- items

    private static String name(String kind) {
        return switch (kind) {
            case "orbital" -> "Orbital Strike Cannon";
            case "wither" -> "Wither Cannon";
            case "wolf" -> "Wolf Cannon";
            case "arrow" -> "Arrow Cannon";
            default -> "Null Army Horn";
        };
    }

    /** The cannon as a /give item string. */
    static String item(String kind) {
        String model, color, l1;
        switch (kind) {
            case "orbital" -> { model = "blaze_rod"; color = "gold"; l1 = "Right-click: TNT rains on where you look"; }
            case "wither" -> { model = "wither_skeleton_skull"; color = "dark_gray"; l1 = "Right-click: a burst of wither skulls"; }
            case "wolf" -> { model = "bone"; color = "green"; l1 = "Right-click: launch a pack of wolves"; }
            case "arrow" -> { model = "crossbow"; color = "yellow"; l1 = "Right-click: a volley of arrows"; }
            default -> { model = "echo_shard"; color = "dark_purple"; l1 = "Right-click: call the Null army"; }
        }
        return "minecraft:carrot_on_a_stick[item_model=\"minecraft:" + model + "\","
            + "custom_name={text:\"" + name(kind) + "\",color:\"" + color + "\",bold:true,italic:false},"
            + "lore=[{text:\"" + l1 + "\",color:\"gray\",italic:false},{text:\"Aim at a block or a player\",color:\"dark_gray\",italic:false}],"
            + "enchantment_glint_override=true,unbreakable={},"
            + "use_cooldown={seconds:1,cooldown_group:\"unstablesmp:" + kind + "\"},"
            + "custom_data={usmp_weapon:\"" + kind + "\"}]";
    }

    static String kindOf(class_1799 st) {
        if (st == null || st.method_7960()) return null;
        class_9279 cd = st.method_58694(class_9334.field_49628);
        if (cd == null) return null;
        class_2487 t = cd.method_57461();
        String k = t.method_68564("usmp_weapon", "");
        return k.isEmpty() ? null : k;
    }

    // ---------------------------------------------------------------- firing

    private static boolean registered;
    private static final Map<String, Long> USED = new HashMap<>(); // uuid|kind -> ms

    static void register() {
        if (registered) return;
        registered = true;
        UseItemCallback.EVENT.register((player, world, hand) -> {
            try {
                return use(player, world, hand);
            } catch (Throwable t) {
                UnstableSmp.LOG.error("Cannon failed", t);
                return class_1269.field_5811;
            }
        });
    }

    private static boolean op(class_3222 p) {
        return class_2170.method_71774(class_2170.field_31839).test(p.method_64396());
    }

    private static class_1269 use(class_1657 pl, class_1937 w, class_1268 hand) {
        if (w.method_8608() || !(pl instanceof class_3222 p)) return class_1269.field_5811;
        class_1799 st = p.method_5998(hand);
        String kind = kindOf(st);
        if (kind == null) return class_1269.field_5811;
        if (!Mode.smp() && !op(p)) {
            p.method_7353(Txt.text("Cannons only work on the SMP map.", class_124.field_1061), true);
            return class_1269.field_5814;
        }
        if (Builder.inMission(p) && !op(p)) return class_1269.field_5814;
        String key = p.method_5667() + "|" + kind;
        long cd = SmpConfig.get().weaponCooldownSeconds * 1000L, now = System.currentTimeMillis();
        Long last = USED.get(key);
        if (last != null && now - last < cd) {
            p.method_7353(Txt.text(name(kind) + " recharging: " + ((cd - (now - last)) / 1000 + 1) + "s", class_124.field_1054), true);
            return class_1269.field_5814;
        }
        class_3218 level = p.method_51469();
        Aim aim = aim(p, 200);
        if (aim == null) {
            p.method_7353(Txt.text("Nothing in range to aim at.", class_124.field_1061), true);
            return class_1269.field_5814;
        }
        if ((Protect.protectedAt(level, aim.at.field_1352, aim.at.field_1350) || Protect.protectedAt(level, p.method_23317(), p.method_23321())) && !op(p)) {
            p.method_7353(Txt.text("No cannons at the arena or lobby.", class_124.field_1061), true);
            return class_1269.field_5814;
        }
        boolean ok = switch (kind) {
            case "orbital" -> orbital(p, aim);
            case "wither" -> wither(p, aim);
            case "wolf" -> wolves(p, aim);
            case "arrow" -> arrows(p, aim);
            case "nullarmy" -> nullArmy(p, aim);
            default -> false;
        };
        if (!ok) return class_1269.field_5814;
        USED.put(key, now);
        if (cd > 0) p.method_7357().method_62835(st, (int) (cd / 50));
        return class_1269.field_5812;
    }

    record Aim(class_243 at, class_1309 target) {}

    /** What the player looks at: a living thing in the line of sight, else the block hit. */
    private static Aim aim(class_3222 p, double range) {
        class_243 eye = p.method_33571(), look = p.method_5720();
        class_239 block = p.method_5745(range, 1.0F, false);
        double blockDist = block.method_17783() == class_239.class_240.field_1333 ? range : block.method_17784().method_1022(eye);
        class_243 end = eye.method_1019(look.method_1021(blockDist));
        class_3966 eh = class_1675.method_18075(p, eye, end, p.method_5829().method_18804(look.method_1021(blockDist)).method_1014(1.0),
            e -> e instanceof class_1309 l && l.method_5805() && e != p && !(e instanceof class_3222 sp && sp.method_7325()), blockDist * blockDist);
        if (eh != null && eh.method_17782() instanceof class_1309 l) return new Aim(new class_243(l.method_23317(), l.method_23318(), l.method_23321()), l);
        if (block.method_17783() == class_239.class_240.field_1333) return null;
        return new Aim(block.method_17784(), null);
    }

    private static boolean breaks() {
        return SmpConfig.get().smpCannonsBreakBlocks;
    }

    private static void sound(class_3218 l, class_243 at, net.minecraft.class_3414 s, float vol, float pitch) {
        l.method_43128(null, at.field_1352, at.field_1351, at.field_1350, s, class_3419.field_15251, vol, pitch);
    }

    // ---------------------------------------------------------------- orbital

    private record Strike(class_3218 level, class_243 at, UUID owner, long beamFrom, long fireAt) {}

    private record Blast(class_3218 level, double x, double y, double z, UUID owner, long at) {}

    private static final List<Strike> STRIKES = new ArrayList<>();
    private static final List<Blast> BLASTS = new ArrayList<>();

    private static int ground(class_3218 l, double x, double z) {
        return l.method_8624(class_2902.class_2903.field_13203, (int) Math.floor(x), (int) Math.floor(z));
    }

    private static boolean orbital(class_3222 p, Aim a) {
        STRIKES.add(new Strike(p.method_51469(), a.at, p.method_5667(), tick, tick + 40));
        sound(p.method_51469(), a.at, class_3417.field_14703, 6f, 0.6f);
        p.method_7353(Txt.text("Orbital strike incoming...", class_124.field_1065), true);
        return true;
    }

    private static void fireOrbital(MinecraftServer server, Strike s) {
        class_3218 l = s.level;
        class_3222 owner = server.method_3760().method_14602(s.owner);
        int g = ground(l, s.at.field_1352, s.at.field_1350);
        int rings = SmpConfig.get().orbitalPower;
        for (int r = 0; r <= rings; r++) {
            int n = r == 0 ? 1 : 6 * r;
            for (int i = 0; i < n; i++) {
                double ang = Math.PI * 2 * i / n + r * 0.4, rad = r * 3.6;
                double x = s.at.field_1352 + Math.cos(ang) * rad, z = s.at.field_1350 + Math.sin(ang) * rad;
                if (breaks()) {
                    class_1541 tnt = new class_1541(l, x, g + 45 + RNG.nextDouble() * 4, z, owner);
                    tnt.method_6967(22 + RNG.nextInt(8));
                    tnt.method_18800(0, -2.2, 0);
                    l.method_8649(tnt);
                } else {
                    BLASTS.add(new Blast(l, x, ground(l, x, z) + 0.5, z, s.owner, tick + 18 + r * 2L + RNG.nextInt(3)));
                }
            }
        }
        sound(l, new class_243(s.at.field_1352, g, s.at.field_1350), class_3417.field_14891, 8f, 0.5f);
    }

    // ---------------------------------------------------------------- wither

    private record Shot(class_3222 owner, class_243 at, class_1309 target, long when) {}

    private static final List<Shot> SHOTS = new ArrayList<>();

    private static boolean wither(class_3222 p, Aim a) {
        for (int i = 0; i < 6; i++) SHOTS.add(new Shot(p, a.at, a.target, tick + i * 3L));
        return true;
    }

    private static void witherShot(MinecraftServer server, Shot s) {
        class_3222 p = s.owner;
        if (p.method_31481() || p.method_29504()) return;
        class_3218 l = p.method_51469();
        class_243 eye = p.method_33571();
        class_243 to = s.target != null && s.target.method_5805() ? new class_243(s.target.method_23317(), s.target.method_23318() + 1, s.target.method_23321()) : s.at;
        class_243 dir = to.method_1020(eye).method_1029();
        sound(l, eye, class_3417.field_14588, 2f, 0.9f + RNG.nextFloat() * 0.2f);
        if (breaks()) {
            class_1687 skull = new class_1687(l, p, dir.method_1021(1.6));
            skull.method_33574(eye.method_1019(dir.method_1021(1.5)));
            skull.method_7502(true);
            l.method_8649(skull);
            return;
        }
        // no block damage: the skull flies as particles and bursts where it lands
        double dist = Math.min(200, to.method_1022(eye));
        for (double d = 1.5; d < dist; d += 1.0) {
            class_243 q = eye.method_1019(dir.method_1021(d));
            l.method_65096(class_2398.field_11251, q.field_1352, q.field_1351, q.field_1350, 1, 0.05, 0.05, 0.05, 0);
        }
        l.method_8437(p, to.field_1352, to.field_1351, to.field_1350, 1.6f, class_1937.class_7867.field_40888);
        for (class_1309 e : l.method_8390(class_1309.class, new net.minecraft.class_238(to.field_1352 - 3, to.field_1351 - 3, to.field_1350 - 3,
            to.field_1352 + 3, to.field_1351 + 3, to.field_1350 + 3), e -> e != p && e.method_5805())) {
            e.method_6092(new class_1293(class_1294.field_5920, 160, 1));
        }
    }

    // ---------------------------------------------------------------- summons (wolves, Null army)

    private record Summon(class_1297 entity, String bot, UUID owner, class_1309 target, long until) {}

    private static final List<Summon> SUMMONS = new ArrayList<>();
    private static int botSeq;

    private static boolean wolves(class_3222 p, Aim a) {
        class_3218 l = p.method_51469();
        class_243 eye = p.method_33571(), look = p.method_5720();
        for (int i = 0; i < 4; i++) {
            class_1297 e = class_1299.field_6055.method_5883(l, class_3730.field_16471);
            if (!(e instanceof class_1493 w)) continue;
            w.method_5814(eye.field_1352 + look.field_1352, eye.field_1351 - 0.3, eye.field_1350 + look.field_1350);
            w.method_6170(p);
            w.method_5665(Txt.text(p.method_7334().name() + "'s wolf", class_124.field_1060));
            class_243 v = look.method_1019(new class_243((RNG.nextDouble() - 0.5) * 0.3, 0.25, (RNG.nextDouble() - 0.5) * 0.3)).method_1021(1.8);
            w.method_18799(v);
            w.method_5780("usmp_summon");
            l.method_8649(w);
            if (a.target != null) w.method_5980(a.target);
            SUMMONS.add(new Summon(w, null, p.method_5667(), a.target, tick + 45 * 20));
        }
        sound(l, eye, class_3417.field_15187, 2f, 0.7f);
        return true;
    }

    private static boolean arrows(class_3222 p, Aim a) {
        class_3218 l = p.method_51469();
        class_243 eye = p.method_33571();
        class_243 dir = a.at.method_1020(eye).method_1029();
        for (int i = 0; i < 24; i++) {
            class_1667 arrow = new class_1667(l, p, new class_1799(class_1802.field_8107), null);
            arrow.method_33574(eye.method_1019(dir));
            arrow.method_7485(dir.field_1352, dir.field_1351 + 0.02 * (a.at.method_1022(eye) / 20), dir.field_1350, 3.6f, 7f);
            arrow.method_7438(3.0);
            arrow.method_7439(true);
            arrow.field_7572 = class_1665.class_1666.field_7592;
            l.method_8649(arrow);
        }
        sound(l, eye, class_3417.field_15187, 2f, 1.2f);
        sound(l, eye, class_3417.field_14600, 2f, 0.8f);
        return true;
    }

    private static boolean nullArmy(class_3222 p, Aim a) {
        class_3218 l = p.method_51469();
        MinecraftServer server = l.method_8503();
        int mine = 0;
        for (Summon s : SUMMONS) if (s.owner.equals(p.method_5667()) && (s.bot != null || !(s.entity instanceof class_1493))) mine++;
        int n = Math.min(5, 8 - mine);
        if (n <= 0) {
            p.method_7353(Txt.text("Your Null army is already out.", class_124.field_1054), true);
            return false;
        }
        sound(l, p.method_33571(), class_3417.field_15193, 3f, 0.6f);
        for (int i = 0; i < n; i++) {
            double ang = Math.PI * 2 * i / n;
            double x = p.method_23317() + Math.cos(ang) * 3, z = p.method_23321() + Math.sin(ang) * 3;
            double y = ground(l, x, z);
            class_243 at = new class_243(x, y, z);
            if (Bots.available()) {
                String name = "Null" + (++botSeq % 1000);
                if (Bots.spawn(server, name, at, p.method_36454(), l, Bots.soldierKit(server, "minecraft:netherite_sword"))) {
                    if (a.target instanceof class_3222 t) Bots.attack(name, t.method_7334().name());
                    SUMMONS.add(new Summon(null, name, p.method_5667(), a.target, tick + 90 * 20));
                    continue;
                }
            }
            class_1297 e = class_1299.field_6076.method_5883(l, class_3730.field_16471);
            if (!(e instanceof class_1308 m)) continue;
            m.method_5814(x, y, z);
            m.method_5665(Txt.text("Null", class_124.field_1063));
            m.method_5880(true);
            m.method_5673(class_1304.field_6173, new class_1799(class_1802.field_22022));
            m.method_5780("usmp_summon");
            l.method_8649(m);
            l.method_65096(class_2398.field_11251, x, y + 1, z, 20, 0.3, 0.6, 0.3, 0.02);
            if (a.target != null && a.target != p) m.method_5980(a.target);
            SUMMONS.add(new Summon(m, null, p.method_5667(), a.target, tick + 90 * 20));
        }
        Txt.tell(p, "The Null army answers.", class_124.field_1063);
        return true;
    }

    /** Your own summons never hurt you, and they don't hurt each other. */
    static boolean allowDamage(class_1309 victim, class_1282 source) {
        if (SUMMONS.isEmpty()) return true;
        class_1297 by = source.method_5529();
        if (by == null) return true;
        UUID byOwner = ownerOf(by), victimOwner = ownerOf(victim);
        if (byOwner == null) return true;
        if (victim.method_5667().equals(byOwner)) return false;
        return victimOwner == null || !victimOwner.equals(byOwner);
    }

    private static UUID ownerOf(class_1297 e) {
        for (Summon s : SUMMONS) {
            if (s.entity == e) return s.owner;
            if (s.bot != null && e instanceof class_3222 p && p.method_7334().name().equals(s.bot)) return s.owner;
        }
        return null;
    }

    static boolean isSummonBot(String name) {
        for (Summon s : SUMMONS) if (name.equals(s.bot)) return true;
        return false;
    }

    // ---------------------------------------------------------------- tick

    static void tick(MinecraftServer server) {
        tick++;
        if (!STRIKES.isEmpty()) {
            for (Iterator<Strike> it = STRIKES.iterator(); it.hasNext(); ) {
                Strike s = it.next();
                if (tick < s.fireAt) {
                    if ((tick - s.beamFrom) % 2 == 0) {
                        int g = ground(s.level, s.at.field_1352, s.at.field_1350);
                        for (int y = 0; y < 80; y += 2)
                            s.level.method_65096(class_2398.field_11207, s.at.field_1352, g + y, s.at.field_1350, 1, 0.1, 0.4, 0.1, 0);
                    }
                    continue;
                }
                it.remove();
                fireOrbital(server, s);
            }
        }
        if (!BLASTS.isEmpty()) {
            for (Iterator<Blast> it = BLASTS.iterator(); it.hasNext(); ) {
                Blast b = it.next();
                if (tick < b.at) continue;
                it.remove();
                class_3222 owner = server.method_3760().method_14602(b.owner);
                b.level.method_8437(owner, b.x, b.y, b.z, 4f, class_1937.class_7867.field_40888);
            }
        }
        if (!SHOTS.isEmpty()) {
            for (Iterator<Shot> it = SHOTS.iterator(); it.hasNext(); ) {
                Shot s = it.next();
                if (tick < s.when) continue;
                it.remove();
                witherShot(server, s);
            }
        }
        if (!SUMMONS.isEmpty() && tick % 10 == 0) {
            for (Iterator<Summon> it = SUMMONS.iterator(); it.hasNext(); ) {
                Summon s = it.next();
                class_3222 owner = server.method_3760().method_14602(s.owner);
                boolean expired = tick >= s.until || owner == null;
                if (s.bot != null) {
                    if (expired || Bots.player(server, s.bot) == null) {
                        Bots.despawn(server, s.bot);
                        it.remove();
                    }
                    continue;
                }
                class_1297 e = s.entity;
                if (expired || e.method_31481() || !e.method_5805()) {
                    if (!e.method_31481()) {
                        if (e.method_73183() instanceof class_3218 l)
                            l.method_65096(class_2398.field_11251, e.method_23317(), e.method_23318() + 1, e.method_23321(), 10, 0.3, 0.5, 0.3, 0.02);
                        e.method_31472();
                    }
                    it.remove();
                    continue;
                }
                if (e instanceof class_1308 m && !(e instanceof class_1493)) {
                    class_1309 t = m.method_5968();
                    if (t == null || t == owner || !t.method_5805() || ownerOf(t) == s.owner) {
                        class_1309 next = nearestEnemy(m, owner, s.owner);
                        m.method_5980(next);
                    }
                    if (owner.method_51469() != m.method_73183() || m.method_5858(owner) > 32 * 32) {
                        m.method_5814(owner.method_23317() + RNG.nextInt(5) - 2, owner.method_23318(), owner.method_23321() + RNG.nextInt(5) - 2);
                    }
                }
            }
        }
    }

    private static class_1309 nearestEnemy(class_1308 m, class_3222 owner, UUID ownerId) {
        class_1309 best = null;
        double bd = Double.MAX_VALUE;
        // first whoever the owner is fighting
        class_1309 hurt = owner.method_6065();
        if (hurt != null && hurt.method_5805() && hurt != m && ownerOf(hurt) != ownerId) return hurt;
        for (class_1309 e : m.method_73183().method_8390(class_1309.class, m.method_5829().method_1014(20),
            e -> e.method_5805() && e != owner && ownerOf(e) != ownerId && (e instanceof net.minecraft.class_1569 || e instanceof class_3222))) {
            if (e instanceof class_3222 sp && (sp.method_7325() || sp.method_68878() || Allies.friends(owner, sp))) continue;
            double d = m.method_5858(e);
            if (d < bd) {
                bd = d;
                best = e;
            }
        }
        return best;
    }

    static void clear(MinecraftServer server) {
        for (Summon s : SUMMONS) {
            if (s.bot != null) Bots.despawn(server, s.bot);
            else if (!s.entity.method_31481()) s.entity.method_31472();
        }
        SUMMONS.clear();
        STRIKES.clear();
        BLASTS.clear();
        SHOTS.clear();
    }
}
