package dev.unstablesmp;

import dev.unstablekingdoms.bots.VexBotBridge;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.class_1268;
import net.minecraft.class_1297;
import net.minecraft.class_2338;
import net.minecraft.class_243;
import net.minecraft.class_2680;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_4050;
import net.minecraft.class_7923;
import net.minecraft.server.MinecraftServer;

/** Runs a behaviour's steps on a bot's body, one at a time, every tick. */
final class Body {
    private static long lastGlobalSay;

    private Body() {
    }

    static void tick(MinecraftServer s, class_3222 me, Mind.M m) {
        long t = Mind.ticks;
        continuous(s, me, m);
        if (m.cur == null) {
            idle(me, m);
            return;
        }
        if (t < m.stepUntil) {
            // a walk ends early when the bot arrives
            if ("walk".equals(m.stepKind) && t - m.walkStart > 10 && !Bots.walking(m.name)) m.stepUntil = t;
            else if ("follow".equals(m.stepKind) && t >= m.followUntil) m.stepUntil = t;
            else return;
        }
        if (m.step >= m.cur.steps.size()) {
            end(m);
            m.cur = null;
            return;
        }
        String st = m.cur.steps.get(m.step++);
        m.stepKind = null;
        int d;
        try {
            d = run(s, me, m, st);
        } catch (Throwable e) {
            d = 0;
        }
        m.stepUntil = t + Math.max(0, d);
    }

    /** Cleans up when a behaviour finishes or is cut short. */
    static void end(Mind.M m) {
        if (m.cur == null && m.placed == null) return;
        String n = m.name;
        MinecraftServer s = m.ctx == null ? null : m.ctx.s;
        class_3222 me = m.ctx == null ? null : m.ctx.me;
        if (me != null && m.sneaking) sneak(me, m, false);
        if (me != null) me.method_5728(false);
        if (m.attacking) {
            Director.hold(n);
            m.attacking = false;
        }
        if (m.follow != null) {
            m.follow = null;
            if (m.ctx != null && !m.ctx.duty) Director.stop(n);
        }
        if (m.mineAt != null && me != null) {
            me.method_51469().method_8517(me.method_5628(), m.mineAt, -1);
            m.mineAt = null;
        }
        if (m.placed != null && s != null) {
            List<class_2338> p = m.placed;
            m.placed = null;
            for (int i = p.size() - 1; i >= 0; i--) {
                class_2338 b = p.get(i);
                FfaLife.cmd(s, "setblock " + b.method_10263() + " " + b.method_10264() + " " + b.method_10260() + " air replace");
            }
        }
        m.lookAt = null;
        m.stepKind = null;
    }

    // ---------------------------------------------------------------- per-tick work

    private static void continuous(MinecraftServer s, class_3222 me, Mind.M m) {
        long t = Mind.ticks;
        if (m.lookAt != null && !Bots.walking(m.name)) turnTo(me, m.lookAt, 22f);
        if (m.sneaking) {
            me.method_5660(true);
            me.method_18380(class_4050.field_18081);
        }
        if (m.follow != null && t >= m.followNext) {
            m.followNext = t + 20;
            class_3222 who = s.method_3760().method_14566(m.follow);
            if (who == null || who.method_51469() != me.method_51469()) {
                m.followUntil = t;
            } else if (who.method_5858(me) > 12) {
                class_243 to = towards(me.method_73189(), who.method_73189(), 2.5);
                FfaLife.walk(s, m.name, to);
            }
        }
        if (m.mineAt != null && "mine".equals(m.stepKind)) {
            if ((t & 3) == 0) {
                me.method_6104(class_1268.field_5808);
                m.mineStage++;
                me.method_51469().method_8517(me.method_5628(), m.mineAt, Math.min(9, m.mineStage));
            }
            if (t + 1 >= m.stepUntil) {
                class_2338 b = m.mineAt;
                me.method_51469().method_8517(me.method_5628(), b, -1);
                m.mineAt = null;
                if (natural(me.method_51469(), b)) {
                    FfaLife.cmd(s, "setblock " + b.method_10263() + " " + b.method_10264() + " " + b.method_10260() + " air destroy");
                }
            }
        }
    }

    /** Between behaviours: little head movements so nobody stands like a statue. */
    private static void idle(class_3222 me, Mind.M m) {
        if (Bots.walking(m.name) || FfaLife.R.nextInt(70) != 0) return;
        Mind.Ctx c = m.ctx;
        if (c != null && c.pl != null && c.plDist < 10 && FfaLife.R.nextBoolean()) {
            m.lookAt = c.pl.method_33571();
        } else {
            float yaw = me.method_36454() + (FfaLife.R.nextFloat() - 0.5f) * 120f;
            double r = Math.toRadians(yaw);
            m.lookAt = me.method_33571().method_1031(-Math.sin(r) * 5, (FfaLife.R.nextDouble() - 0.6) * 2, Math.cos(r) * 5);
        }
    }

    // ---------------------------------------------------------------- steps

    private static int run(MinecraftServer s, class_3222 me, Mind.M m, String st) {
        Mind.Ctx c = m.ctx;
        int colon = st.indexOf(':');
        String head = colon < 0 ? st : st.substring(0, colon);
        String arg = colon < 0 ? "" : st.substring(colon + 1);
        switch (head) {
            case "wait":
                return Integer.parseInt(arg);
            case "look":
                look(s, me, m, arg);
                return 4;
            case "pitch": {
                Director.look(m.name, null);
                m.lookAt = null;
                me.method_36457(Float.parseFloat(arg));
                return 0;
            }
            case "yaw": {
                Director.look(m.name, null);
                m.lookAt = null;
                float y = me.method_36454() + Float.parseFloat(arg);
                me.method_36456(y);
                me.method_5847(y);
                me.method_5636(y);
                return 0;
            }
            case "sneak":
                sneak(me, m, arg.equals("on"));
                return 0;
            case "jump":
                if (me.method_24828()) me.method_6043();
                return 0;
            case "swing":
                me.method_6104(class_1268.field_5808);
                return 0;
            case "sprint":
                me.method_5728(arg.equals("on"));
                return 0;
            case "say":
                say(s, me, m, arg);
                return 10;
            case "greet":
                if (c.pl != null) m.greeted().put(c.pl.method_7334().name(), Mind.ticks);
                return 0;
            case "walk":
                return walk(s, me, m, arg);
            case "follow": {
                String who = null;
                int ticks;
                if (arg.startsWith("tg:")) {
                    who = m.target;
                    ticks = Integer.parseInt(arg.substring(3));
                } else if (arg.startsWith("bot2:")) {
                    who = c.bot2 == null ? null : c.bot2.method_7334().name();
                    ticks = Integer.parseInt(arg.substring(5));
                } else {
                    who = c.pl == null ? null : c.pl.method_7334().name();
                    ticks = Integer.parseInt(arg);
                }
                if (who == null) return 0;
                m.follow = who;
                m.followUntil = Mind.ticks + ticks;
                m.followNext = 0;
                m.stepKind = "follow";
                Director.look(m.name, who);
                return ticks;
            }
            case "eat": {
                me.method_7344().method_7585(5, 0.6f);
                me.method_6025(3f);
                m.food = Math.min(1, m.food + 0.5);
                me.method_6104(class_1268.field_5808);
                class_243 p = me.method_33571();
                Director.sound(s, p, "minecraft:entity.generic.eat", 0.8, 1.0);
                FfaLife.later(s, 8, () -> Director.sound(s, p, "minecraft:entity.generic.eat", 0.8, 1.1));
                FfaLife.later(s, 16, () -> Director.sound(s, p, "minecraft:entity.generic.eat", 0.8, 0.95));
                FfaLife.later(s, 26, () -> Director.sound(s, p, "minecraft:entity.player.burp", 0.6, 1.0));
                return 28;
            }
            case "give":
                give(s, me, m, arg);
                return 10;
            case "attack": {
                String who = target(m, c, arg);
                if (who == null || who.equals(m.name)) return 0;
                if (Bots.attack(m.name, who)) m.attacking = true;
                return 0;
            }
            case "calm":
                if (m.attacking) Director.hold(m.name);
                m.attacking = false;
                return 0;
            case "hitmob": {
                if (c.mob == null || !c.mob.method_5805() || c.mob.method_5858(me) > 20) return 0;
                m.lookAt = c.mob.method_33571();
                me.method_6104(class_1268.field_5808);
                FfaLife.cmd(s, "damage " + c.mob.method_5845() + " 4 minecraft:player_attack by " + m.name);
                return 0;
            }
            case "mine":
                return mine(s, me, m);
            case "place":
                place(s, me, arg);
                return 4;
            case "pup": {
                m.pillarBase = new class_243(me.method_23317(), me.method_23318(), me.method_23321());
                if (me.method_24828()) me.method_6043();
                return 0;
            }
            case "pset": {
                if (m.pillarBase == null) return 0;
                class_2338 b = class_2338.method_49638(m.pillarBase);
                class_3218 w = me.method_51469();
                if (w.method_8320(b).method_26215() && !Protect.protectedAt(w, b.method_10263(), b.method_10260())) {
                    me.method_6104(class_1268.field_5808);
                    FfaLife.cmd(s, "setblock " + b.method_10263() + " " + b.method_10264() + " " + b.method_10260() + " minecraft:cobblestone keep");
                    if (m.placed == null) m.placed = new ArrayList<>();
                    m.placed.add(b);
                }
                return 0;
            }
            case "pdown": {
                if (m.placed != null) {
                    List<class_2338> p = m.placed;
                    m.placed = null;
                    for (int i = p.size() - 1; i >= 0; i--) {
                        class_2338 b = p.get(i);
                        int delay = (p.size() - 1 - i) * 6;
                        FfaLife.later(s, delay, () -> FfaLife.cmd(s, "setblock " + b.method_10263() + " " + b.method_10264() + " " + b.method_10260() + " air destroy"));
                    }
                    return p.size() * 6 + 6;
                }
                return 0;
            }
            case "fx": {
                String p = switch (arg) {
                    case "heart" -> "minecraft:heart";
                    case "angry" -> "minecraft:angry_villager";
                    case "note" -> "minecraft:note";
                    case "happy" -> "minecraft:happy_villager";
                    default -> "minecraft:smoke";
                };
                Director.particles(s, me.method_33571().method_1031(0, 0.6, 0), p, 0.3, 4);
                return 0;
            }
            case "aff": {
                String who = m.target != null ? m.target : c.pl == null ? null : c.pl.method_7334().name();
                if (who != null) m.rel(who).aff = Mind.clamp(m.rel(who).aff + Double.parseDouble(arg), -100, 100);
                return 0;
            }
            case "energy":
                m.energy = Mind.clamp(m.energy + Double.parseDouble(arg), 0, 1);
                return 0;
            case "food":
                m.food = Mind.clamp(m.food + Double.parseDouble(arg), 0, 1);
                return 0;
            case "b2look":
            case "b2swing":
            case "b2jump":
            case "b2crouch":
            case "b2say":
                other(s, me, m, head, arg);
                return head.equals("b2say") ? 30 : 2;
            default:
                return 0;
        }
    }

    private static String target(Mind.M m, Mind.Ctx c, String arg) {
        if (arg.equals("tg") && m.target != null) return m.target;
        if (arg.equals("bot2") && c.bot2 != null) return c.bot2.method_7334().name();
        if (c.pl != null) return c.pl.method_7334().name();
        return null;
    }

    private static void look(MinecraftServer s, class_3222 me, Mind.M m, String arg) {
        Mind.Ctx c = m.ctx;
        m.lookAt = null;
        switch (arg) {
            case "pl" -> {
                if (c.pl != null) Director.look(m.name, c.pl.method_7334().name());
            }
            case "tg" -> {
                if (m.target != null) Director.look(m.name, m.target);
            }
            case "bot2" -> {
                if (c.bot2 != null) Director.look(m.name, c.bot2.method_7334().name());
            }
            case "clear" -> Director.look(m.name, null);
            default -> {
                Director.look(m.name, null);
                class_243 eye = me.method_33571();
                switch (arg) {
                    case "item" -> m.lookAt = c.item == null ? null : c.item.method_73189();
                    case "mob" -> m.lookAt = c.mob == null ? null : c.mob.method_33571();
                    case "sky" -> m.lookAt = eye.method_1031(FfaLife.R.nextGaussian() * 3, 20, FfaLife.R.nextGaussian() * 3);
                    case "home" -> m.lookAt = m.home;
                    case "spot" -> m.lookAt = m.spot;
                    case "gaze" -> {
                        if (c.pl != null) m.lookAt = c.pl.method_33571().method_1019(c.pl.method_5720().method_1021(20));
                    }
                    default -> {
                        double a = FfaLife.R.nextDouble() * Math.PI * 2;
                        m.lookAt = eye.method_1031(Math.cos(a) * 8, (FfaLife.R.nextDouble() - 0.6) * 3, Math.sin(a) * 8);
                    }
                }
            }
        }
    }

    static void turnTo(class_3222 me, class_243 to, float max) {
        class_243 eye = me.method_33571();
        double dx = to.field_1352 - eye.field_1352;
        double dy = to.field_1351 - eye.field_1351;
        double dz = to.field_1350 - eye.field_1350;
        double h = Math.sqrt(dx * dx + dz * dz);
        if (h < 1e-3 && Math.abs(dy) < 1e-3) return;
        float wantYaw = (float) (Math.toDegrees(Math.atan2(dz, dx)) - 90.0);
        float wantPitch = (float) -Math.toDegrees(Math.atan2(dy, h));
        float yaw = me.method_36454();
        float d = wrap(wantYaw - yaw);
        yaw += Math.max(-max, Math.min(max, d));
        float pitch = me.method_36455();
        pitch += Math.max(-max, Math.min(max, wantPitch - pitch));
        me.method_36456(yaw);
        me.method_5847(yaw);
        me.method_5636(yaw);
        me.method_36457(pitch);
    }

    private static float wrap(float a) {
        a %= 360f;
        if (a >= 180f) a -= 360f;
        if (a < -180f) a += 360f;
        return a;
    }

    private static void sneak(class_3222 me, Mind.M m, boolean on) {
        m.sneaking = on;
        me.method_5660(on);
        me.method_18380(on ? class_4050.field_18081 : class_4050.field_18076);
    }

    static class_243 towards(class_243 from, class_243 to, double keep) {
        class_243 d = from.method_1020(to);
        double l = d.method_1033();
        if (l < 1e-3) return to;
        return to.method_1019(d.method_1021(Math.min(keep, l) / l));
    }

    private static int walk(MinecraftServer s, class_3222 me, Mind.M m, String arg) {
        Mind.Ctx c = m.ctx;
        String[] a = arg.split(":");
        class_243 here = me.method_73189();
        class_243 to = null;
        switch (a[0]) {
            case "pl" -> {
                if (c.pl != null) to = towards(here, c.pl.method_73189(), a.length > 1 ? Double.parseDouble(a[1]) : 3);
            }
            case "tg" -> {
                class_3222 p = m.target == null ? null : s.method_3760().method_14566(m.target);
                if (p != null && p.method_51469() == me.method_51469()) to = towards(here, p.method_73189(), a.length > 1 ? Double.parseDouble(a[1]) : 3);
            }
            case "bot2" -> {
                if (c.bot2 != null) to = towards(here, c.bot2.method_73189(), a.length > 1 ? Double.parseDouble(a[1]) : 3);
            }
            case "item" -> to = c.item == null ? null : c.item.method_73189();
            case "mob" -> {
                if (c.mob != null) to = towards(here, c.mob.method_73189(), a.length > 1 ? Double.parseDouble(a[1]) : 2);
            }
            case "home" -> to = m.home;
            case "spot" -> to = m.spot == null ? null : towards(here, m.spot, 3);
            case "rand" -> {
                double r = a.length > 1 ? Double.parseDouble(a[1]) : 8;
                double ang = FfaLife.R.nextDouble() * Math.PI * 2;
                double dist = r * (0.4 + FfaLife.R.nextDouble() * 0.6);
                class_243 base = m.home != null && here.method_1022(m.home) > 40 ? m.home : here;
                to = FfaLife.ground(me.method_51469(), base.field_1352 + Math.cos(ang) * dist, base.field_1350 + Math.sin(ang) * dist);
            }
            case "orbit" -> {
                if (c.pl != null) {
                    double r = a.length > 1 ? Double.parseDouble(a[1]) : 3;
                    class_243 p = c.pl.method_73189();
                    double ang = Math.atan2(here.field_1350 - p.field_1350, here.field_1352 - p.field_1352) + 1.3;
                    to = FfaLife.ground(me.method_51469(), p.field_1352 + Math.cos(ang) * r, p.field_1350 + Math.sin(ang) * r);
                }
            }
            case "behind" -> {
                if (c.pl != null) {
                    class_243 look = c.pl.method_5720();
                    class_243 p = c.pl.method_73189();
                    double r = a.length > 1 ? Double.parseDouble(a[1]) : 2;
                    to = FfaLife.ground(me.method_51469(), p.field_1352 - look.field_1352 * r, p.field_1350 - look.field_1350 * r);
                }
            }
            case "high" -> {
                class_243 best = null;
                for (int i = 0; i < 8; i++) {
                    double ang = FfaLife.R.nextDouble() * Math.PI * 2;
                    double d = 6 + FfaLife.R.nextDouble() * 12;
                    class_243 g = FfaLife.ground(me.method_51469(), here.field_1352 + Math.cos(ang) * d, here.field_1350 + Math.sin(ang) * d);
                    if (g != null && (best == null || g.field_1351 > best.field_1351)) best = g;
                }
                to = best;
            }
            case "away" -> {
                class_243 from = null;
                if (a.length > 1) {
                    switch (a[1]) {
                        case "pl" -> from = c.pl == null ? null : c.pl.method_73189();
                        case "mob" -> from = c.mob == null ? null : c.mob.method_73189();
                        case "spot" -> from = m.spot;
                        case "tg" -> {
                            class_3222 p = m.target == null ? null : s.method_3760().method_14566(m.target);
                            from = p == null ? null : p.method_73189();
                        }
                        default -> {
                        }
                    }
                }
                double dist = a.length > 2 ? Double.parseDouble(a[2]) : 8;
                class_243 dir;
                if (from == null) {
                    double ang = FfaLife.R.nextDouble() * Math.PI * 2;
                    dir = new class_243(Math.cos(ang), 0, Math.sin(ang));
                } else {
                    dir = new class_243(here.field_1352 - from.field_1352, 0, here.field_1350 - from.field_1350);
                    if (dir.method_1033() < 0.1) dir = new class_243(1, 0, 0);
                    dir = dir.method_1029();
                }
                double ang = Math.atan2(dir.field_1350, dir.field_1352) + (FfaLife.R.nextDouble() - 0.5) * 0.8;
                to = FfaLife.ground(me.method_51469(), here.field_1352 + Math.cos(ang) * dist, here.field_1350 + Math.sin(ang) * dist);
            }
            default -> {
            }
        }
        if (to == null) return 0;
        if (Protect.protectedAt(me.method_51469(), to.field_1352, to.field_1350) && !Protect.protectedAt(me.method_51469(), here.field_1352, here.field_1350)) {
            return 0;
        }
        FfaLife.walk(s, m.name, to);
        m.walkStart = Mind.ticks;
        m.stepKind = "walk";
        return 240;
    }

    private static boolean natural(class_3218 w, class_2338 b) {
        class_2680 st = w.method_8320(b);
        if (st.method_26215()) return false;
        String id = class_7923.field_41175.method_10221(st.method_26204()).toString();
        return Mind.natural(id) && !id.contains("bedrock") && !id.contains("obsidian") && !id.contains("spawner");
    }

    private static int mine(MinecraftServer s, class_3222 me, Mind.M m) {
        class_3218 w = me.method_51469();
        double r = Math.toRadians(me.method_36454());
        int fx = (int) Math.round(-Math.sin(r));
        int fz = (int) Math.round(Math.cos(r));
        class_2338 feet = me.method_24515();
        class_2338[] tries = {
            feet.method_10069(fx, 0, fz), feet.method_10069(fx, 1, fz), feet.method_10069(fx, -1, fz),
            feet.method_10069(fz, 0, -fx), feet.method_10069(-fz, 0, fx), feet.method_10069(fz, 1, -fx), feet.method_10069(-fz, 1, fx)
        };
        for (class_2338 b : tries) {
            if (natural(w, b) && !Protect.protectedAt(w, b.method_10263(), b.method_10260())) {
                m.mineAt = b;
                m.mineStage = 0;
                m.lookAt = new class_243(b.method_10263() + 0.5, b.method_10264() + 0.5, b.method_10260() + 0.5);
                m.stepKind = "mine";
                return 34;
            }
        }
        return 0;
    }

    private static void place(MinecraftServer s, class_3222 me, String block) {
        class_3218 w = me.method_51469();
        double r = Math.toRadians(me.method_36454());
        class_2338 b = me.method_24515().method_10069((int) Math.round(-Math.sin(r)), 0, (int) Math.round(Math.cos(r)));
        if (!w.method_8320(b).method_26215() || w.method_8320(b.method_10074()).method_26215()) return;
        if (Protect.protectedAt(w, b.method_10263(), b.method_10260())) return;
        me.method_6104(class_1268.field_5808);
        FfaLife.cmd(s, "setblock " + b.method_10263() + " " + b.method_10264() + " " + b.method_10260() + " minecraft:" + block + " keep");
    }

    private static void give(MinecraftServer s, class_3222 me, Mind.M m, String arg) {
        Mind.Ctx c = m.ctx;
        String to = arg;
        class_1297 who = c.pl;
        int at = arg.indexOf('@');
        if (at >= 0) {
            to = arg.substring(0, at);
            if (arg.substring(at + 1).equals("bot2")) who = c.bot2;
        }
        if (who == null) return;
        String[] p = to.trim().split(" ");
        String item = p[0];
        int count = p.length > 1 ? Integer.parseInt(p[1]) : 1;
        class_243 eye = me.method_33571();
        class_243 d = who.method_73189().method_1020(eye);
        double l = Math.max(0.1, d.method_1033());
        double vx = d.field_1352 / l * 0.25, vz = d.field_1350 / l * 0.25;
        me.method_6104(class_1268.field_5808);
        FfaLife.cmd(s, String.format(Locale.ROOT, "summon minecraft:item %.2f %.2f %.2f {Item:{id:\"%s\",count:%d},PickupDelay:10,Motion:[%.3f,0.25,%.3f]}",
            eye.field_1352, eye.field_1351 - 0.3, eye.field_1350, item, count, vx, vz));
    }

    private static void say(MinecraftServer s, class_3222 me, Mind.M m, String arg) {
        Mind.Ctx c = m.ctx;
        if (c.pl == null || c.plDist > 28) return; // nobody to hear it: don't waste the voice
        if (Convo.talking(m.name)) return;        // he's in a conversation: no random remarks
        long t = Mind.ticks;
        if (t - m.lastSaid < 1200 || t - lastGlobalSay < 240) return;
        String cat = arg;
        Map<String, String> v = new HashMap<>(c.v);
        int at = arg.indexOf('@');
        if (at >= 0) {
            cat = arg.substring(0, at);
            if (arg.substring(at + 1).equals("bot2") && c.bot2 != null) v.put("p", c.bot2.method_7334().name().toLowerCase(Locale.ROOT));
        }
        if (m.target != null && (cat.startsWith("warn") || cat.equals("fight_back") || cat.equals("revenge") || cat.equals("suspicious"))) {
            v.put("p", m.target.toLowerCase(Locale.ROOT));
        }
        String line = null;
        if (m.llmSay != null && t < m.llmUntil) {
            line = m.llmSay;
            m.llmSay = null;
        }
        if (line == null) line = Phrases.say(m.name, cat, v);
        if (line == null || line.isBlank()) return;
        m.lastSaid = t;
        lastGlobalSay = t;
        Director.speak(s, m.name, line);
    }

    private static void other(MinecraftServer s, class_3222 me, Mind.M m, String head, String arg) {
        class_3222 b = m.ctx.bot2;
        if (b == null || !b.method_5805()) return;
        String n = b.method_7334().name();
        Mind.M o = Mind.MINDS.get(n);
        if (o != null && o.cur != null && o.cur.prio >= 5) return; // busy with something that matters
        switch (head) {
            case "b2look" -> Director.look(n, m.name);
            case "b2swing" -> b.method_6104(class_1268.field_5808);
            case "b2jump" -> {
                if (b.method_24828()) b.method_6043();
            }
            case "b2crouch" -> {
                b.method_5660(true);
                b.method_18380(class_4050.field_18081);
                FfaLife.later(s, 5, () -> {
                    b.method_5660(false);
                    b.method_18380(class_4050.field_18076);
                });
            }
            case "b2say" -> FfaLife.later(s, 25 + FfaLife.R.nextInt(20), () -> {
                if (m.ctx == null || m.ctx.pl == null) return;
                Map<String, String> v = new HashMap<>(m.ctx.v);
                v.put("me", n.toLowerCase(Locale.ROOT));
                v.put("p", m.name.toLowerCase(Locale.ROOT));
                v.put("friend", m.name.toLowerCase(Locale.ROOT));
                String line = Phrases.say(n, arg, v);
                if (line != null && !line.isBlank()) {
                    lastGlobalSay = Mind.ticks;
                    if (o != null) o.lastSaid = Mind.ticks;
                    Director.speak(s, n, line);
                }
            });
            default -> {
            }
        }
    }
}
